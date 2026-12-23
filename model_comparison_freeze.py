"""Freeze paired M1.1 request bytes and offline token counts without generating answers."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from development_replay import R45, R48, R51, keyed, verified


WEIGHTS = {
    "4b": "217002fa8008ef4fc6d548353a3aebef055a96e6ff8e0e2c0953ef8254a89c14",
    "27b": "728960e4dda52d4f2af5bee09b2cbe86addfa93220fe9324bfac9dc727605c17",
}
RUNTIME = "c37bb36494b04c44a71dbd9151cabd251509df040daf08ee1c7d50f462b32193"
CONTEXT = 2048
RESERVE = 80
SERVER_ARGS = [
    "--offline", "--host", "127.0.0.1", "--port", "18846", "--no-webui",
    "--parallel", "1", "--ctx-size", str(CONTEXT), "--gpu-layers", "all",
    "--fit", "off", "--no-warmup", "--jinja",
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_runtime(runtime, models):
    files = [*runtime.glob("*.dll"), runtime / "llama-server.exe", runtime / "llama-tokenize.exe"]
    inventory = "".join(f"{file_sha(p)}  {p.name}\n" for p in sorted(files, key=lambda p: p.name))
    if sha(inventory.encode()) != RUNTIME:
        raise ValueError("Unexpected runtime")
    for tag, path in models.items():
        if file_sha(path) != WEIGHTS[tag]:
            raise ValueError("Unexpected weights")


def ordered_requests(r45, r48, r51):
    """Use R51 case order. Alternate the leading instruction within each condition."""
    full = verified(r45 / "manifest.json", R45)
    reduced = verified(r48 / "manifest.json", R48)
    strict = verified(r51 / "manifest.json", R51)
    names = {f"request-{i:02}.json" for i in range(1, 18)}
    present = keyed(full["requests"], names)
    absent = keyed(reduced["eligible_requests"], {"eligible/" + n for n in names}, "body")
    paired = {f"{c}-{n}" for n in names for c in ("present", "absent")}
    prompts = keyed(strict["requests"], paired)
    for i, (name, entry) in enumerate(prompts.items()):
        condition, base = name.split("-", 1)
        if condition == "present":
            original = (r45 / base, present[base])
        else:
            original = (r48 / "eligible" / base, absent["eligible/" + base])
        if original[1]["sha256"] != entry["original_sha256"]:
            raise ValueError("Mismatched paired source")
        pair = [("original", *original), ("strict", r51 / name, entry)]
        if (i // 2) % 2:
            pair.reverse()
        for instruction, path, source in pair:
            data = path.read_bytes()
            if sha(data) != source["sha256"]:
                raise ValueError("Changed request")
            yield name, instruction, data, source, full["template"]


def prepare(data, template, tag):
    """Preserve the exact serialized body except for the model alias."""
    body = json.loads(data)
    if body["max_tokens"] != RESERVE or body["model"] != "local-qwen35-4b":
        raise ValueError("Unexpected request settings")
    system, user = body["messages"]
    wrapper = (f"<|im_start|>system\n{system['content']}<|im_end|>\n"
               "<|im_start|>user\nCM_USER_CONTENT_MARKER<|im_end|>\n"
               "<|im_start|>assistant\n<think>\n\n</think>\n\n")
    if template.split("<|im_end|>", 1)[1] != wrapper.split("<|im_end|>", 1)[1]:
        raise ValueError("Unexpected chat wrapper")
    rendered = wrapper.replace("CM_USER_CONTENT_MARKER", user["content"]).encode()
    alias = f"local-qwen35-{tag}"
    updated = data.replace(b'"model":"local-qwen35-4b"', f'"model":"{alias}"'.encode(), 1)
    if json.loads(updated) != dict(body, model=alias):
        raise ValueError("Unexpected request mutation")
    return updated, rendered


def token_ids(tokenizer, model, rendered):
    result = subprocess.run(
        [tokenizer, "--offline", "-m", model, "--ids", "--stdin", "--no-escape"],
        input=rendered, capture_output=True, timeout=60, check=True,
    )
    ids = json.loads(result.stdout)
    if not ids or not isinstance(ids, list) or not all(type(i) is int for i in ids):
        raise ValueError("Invalid tokenizer output")
    return ids


def freeze(r45, r48, r51, runtime, models, output):
    if output.exists() or any(name.startswith("LLAMA_ARG_") for name in os.environ):
        raise ValueError("Existing output or runtime overrides")
    verify_runtime(runtime, models)
    requests = list(ordered_requests(r45, r48, r51))
    files = {}
    records = []
    for tag, model in models.items():
        for i, (name, prompt, data, source, template) in enumerate(requests):
            payload, rendered = prepare(data, template, tag)
            if prompt == "original" and sha(rendered) != source["rendered_sha256"]:
                raise ValueError("Render mismatch")
            ids = token_ids(runtime / "llama-tokenize.exe", model, rendered)
            if len(ids) + RESERVE > CONTEXT or (tag == "4b" and len(ids) != source["tokens"]):
                raise ValueError("Context or historical token count mismatch")
            filename = f"{tag}-{i+1:03}.json"
            files[filename] = payload
            records.append({
                "file": filename, "source": name, "prompt": prompt,
                "body_sha256": sha(payload), "rendered_sha256": sha(rendered),
                "tokens": len(ids), "ids_sha256": sha(json.dumps(ids).encode()),
            })
    manifest = {
        "weights_sha256": WEIGHTS, "runtime_sha256": RUNTIME,
        "server_args": SERVER_ARGS, "output_reserve": RESERVE,
        "vram_sample_ms": 200, "timeout_seconds": 120,
        "warmups_per_model": 1, "retries": 0, "requests": records,
    }
    output.mkdir()
    for name, data in files.items():
        with (output / name).open("xb") as stream:
            stream.write(data)
    encoded = json.dumps(manifest, indent=2, sort_keys=True).encode()
    with (output / "manifest.json").open("xb") as stream:
        stream.write(encoded)
    return sha(encoded)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("r45", "r48", "r51", "runtime", "model-4b", "model-27b", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    models = {"4b": args.model_4b, "27b": args.model_27b}
    try:
        digest = freeze(args.r45, args.r48, args.r51, args.runtime, models, args.output)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Freeze failed ({type(exc).__name__}). No run authorized.", file=sys.stderr)
        return 1
    print(f"Manifest SHA-256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
