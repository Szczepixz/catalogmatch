"""M1.1 local client. Live modes require the guarded Windows launcher."""

import argparse
from contextlib import contextmanager
import http.client
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import time
import uuid

from comparison_gpu import monitor
from decision_simulation import prompt_candidates
from development_replay import verified
from model_comparison_freeze import CONTEXT, RESERVE, SERVER_ARGS, sha, verify_runtime


FREEZE = "46bddae7fac5dd92fea416be66b0ad0cf3f2b738d9586ef12b711ccaf56f99b8"
PORT = 18846


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def load_batch(root, tag):
    manifest = verified(root / "manifest.json", FREEZE)
    require(manifest["server_args"] == SERVER_ARGS, "Server settings changed")
    batch = []
    for row in manifest["requests"]:
        if not row["file"].startswith(tag + "-"):
            continue
        data = (root / row["file"]).read_bytes()
        require(sha(data) == row["body_sha256"], "Request checksum mismatch")
        require(row["tokens"] + RESERVE <= CONTEXT, "Context overflow")
        batch.append((row, data))
    require(len(batch) == 68, "Incomplete schedule")
    return manifest, batch


def write_json(path, obj):
    data = json.dumps(obj, sort_keys=True, allow_nan=False).encode()
    with path.open("xb") as stream:
        stream.write(data)
    return sha(data)


def probe_egress():
    """Probe only documentation addresses without sending application data."""
    codes = []
    for family, address in [(socket.AF_INET, "192.0.2.1"), (socket.AF_INET6, "2001:db8::1")]:
        with socket.socket(family) as sock:
            sock.settimeout(2)
            code = sock.connect_ex((address, 443))
            require(code == 10013 or (family == socket.AF_INET6 and code in (10051, 10065)),
                    "Client outbound block unconfirmed")
            codes.append(code)
    return codes


def inspect_isolation(args, process):
    script = Path(__file__).with_name("comparison_firewall.ps1").resolve()
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    subprocess.run([
        shell, "-NoProfile", "-NonInteractive", "-File", script, "-Action", "Inspect",
        "-Id", str(args.guard_id), "-Server", args.runtime / "llama-server.exe",
        "-Client", sys.executable, "-ServerId", str(process.pid),
    ], check=True, timeout=30, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
    require(process.poll() is None, "Server stopped")
    return probe_egress()


class LocalServer:
    def __init__(self, process, key, timeout):
        self.process = process
        self.key = key
        self.timeout = timeout

    def call(self, endpoint, data=None):
        require(self.process.poll() is None, "Server stopped")
        conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=self.timeout)
        try:
            headers = {"Content-Type": "application/json", "Authorization": "Bearer " + self.key}
            conn.request("GET" if data is None else "POST", endpoint, data, headers)
            response = conn.getresponse()
            payload = response.read()
            if response.status == 503 and endpoint == "/health":
                return None
            require(response.status == 200, "Unexpected local server response")
            return json.loads(payload)
        finally:
            conn.close()

    def wait_ready(self, alias):
        deadline = time.monotonic() + self.timeout
        while time.monotonic() < deadline:
            try:
                status = self.call("/health")
            except ConnectionRefusedError:
                status = None
            if status and status.get("status") == "ok":
                models = self.call("/v1/models")["data"]
                require([m["id"] for m in models] == [alias], "Unexpected model")
                return
            time.sleep(0.25)
        raise TimeoutError("Server startup timed out")


@contextmanager
def local_server(args, manifest):
    alias = "local-qwen35-" + args.tag
    key = secrets.token_hex(32)
    command = [args.runtime / "llama-server.exe", "-m", args.model,
               "--alias", alias, *manifest["server_args"]]
    env = dict(os.environ, LLAMA_API_KEY=key)
    with (args.output / "server.log").open("xb") as log:
        process = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT,
                                   creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            server = LocalServer(process, key, manifest["timeout_seconds"])
            server.wait_ready(alias)
            yield server
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=10)


def warmup(server, prototype):
    """Replace the entire offer and catalog before any synthetic generation."""
    body = json.loads(prototype)
    example = {"offer": {"title": "Fictional Monitor QA123"},
               "catalog": {"A": {"title": "Fictional Monitor QA123"},
                           "B": {"title": "Fictional Monitor QB456"}}}
    body["messages"][1]["content"] = json.dumps(example, separators=(",", ":"))
    result = server.call("/v1/chat/completions", json.dumps(body).encode())
    choice, = result["choices"]
    picks = prompt_candidates(choice["message"]["content"])
    require(isinstance(picks, list) and all(x in ("A", "B") for x in picks)
            and len(picks) == len(set(picks)), "Invalid warm-up JSON")
    usage = result["usage"]
    require(result["model"] == body["model"] and choice["finish_reason"] == "stop"
            and 0 < usage["completion_tokens"] <= RESERVE
            and usage["prompt_tokens"] + RESERVE <= CONTEXT, "Warm-up failed")


def verify_rendering(server, batch, gpu):
    for row, data in batch:
        gpu.check()
        rendered = server.call("/apply-template", data)["prompt"]
        require(sha(rendered.encode()) == row["rendered_sha256"], "Live chat template mismatch")


def measure(server, batch, gpu, output, tag):
    """Reserve each attempt before POST. Failures are retained and never retried."""
    results = {}
    for row, data in batch:
        gpu.check()
        name = row["file"]
        write_json(output / (name + ".started"), {"body_sha256": row["body_sha256"]})
        start = time.perf_counter()
        try:
            response = server.call("/v1/chat/completions", data)
        except Exception as error:
            write_json(output / name, {"error": type(error).__name__,
                                       "seconds": time.perf_counter() - start})
            raise
        elapsed = time.perf_counter() - start
        results[name] = write_json(output / name, {"seconds": elapsed, "response": response})
        usage = response["usage"]
        require(response["model"] == "local-qwen35-" + tag
                and usage["prompt_tokens"] == row["tokens"]
                and 0 < usage["completion_tokens"] <= RESERVE, "Unexpected model or usage")
    gpu.check()
    return results


def execute(args, manifest, batch, gpu):
    output = args.output
    output.mkdir()
    stats = {"mode": args.mode, "model": args.tag, "freeze_sha256": FREEZE,
             "baseline": gpu.rows[-1], "sample_target_ms": manifest["vram_sample_ms"],
             "server_args": manifest["server_args"], "rule_id": str(args.guard_id)}
    gpu.check()
    start = time.monotonic()
    with local_server(args, manifest) as server:
        ready = time.monotonic()
        stats["startup_seconds"] = ready - start
        stats["startup_gpu"] = gpu.summary(start, ready)
        stats["probe"] = inspect_isolation(args, server.process)
        gpu.check()
        start = time.monotonic()
        warmup(server, batch[0][1])
        end = time.monotonic()
        stats["warmup_seconds"] = end - start
        stats["warmup_gpu"] = gpu.summary(start, end)
        gpu.check()
        if args.mode == "Measure":
            stats["pre_render_probe"] = inspect_isolation(args, server.process)
            verify_rendering(server, batch, gpu)
            stats["pre_measure_probe"] = inspect_isolation(args, server.process)
            gpu.check()
            # A second output directory must not allow replay of the same freeze.
            write_json(args.freeze / (args.tag + ".started"), {"freeze_sha256": FREEZE})
            start = time.monotonic()
            stats["response_sha256"] = measure(server, batch, gpu, output, args.tag)
            end = time.monotonic()
            stats["batch_seconds"] = end - start
            stats["batch_gpu"] = gpu.summary(start, end)
            require(stats["batch_gpu"]["samples"] > 0, "Missing batch telemetry")
            stats["post_measure_probe"] = inspect_isolation(args, server.process)
    stats["telemetry_sha256"] = write_json(output / "gpu.json", gpu.rows.copy())
    return write_json(output / "seal.json", stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["Check", "Warmup", "Measure"], default="Check")
    parser.add_argument("--tag", choices=["4b", "27b"], required=True)
    for option in ("freeze", "model", "runtime"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--guard-id", type=uuid.UUID)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    stage = "preflight"
    try:
        if args.mode != "Check":
            require(args.guard_id and args.output and
                    Path(sys.executable).name == f"cm-client-{args.guard_id}.exe",
                    "Live execution requires the guarded launcher")
            require(not (args.freeze / (args.tag + ".started")).exists(), "Already attempted")
        require(not any(k.startswith("LLAMA_ARG_") for k in os.environ), "Runtime overrides")
        manifest, batch = load_batch(args.freeze, args.tag)
        verify_runtime(args.runtime, {args.tag: args.model})
        stage = "GPU monitoring"
        with monitor(manifest["vram_sample_ms"]) as gpu:
            if args.mode == "Check":
                time.sleep(1.2)
                gpu.check()
                print(json.dumps({"tag": args.tag, "requests": len(batch),
                                  "gpu": gpu.rows[-1], "samples": len(gpu.rows)}))
            else:
                stage = args.mode
                print("Private run seal SHA-256", execute(args, manifest, batch, gpu))
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.SubprocessError,
            http.client.HTTPException) as error:
        reason = str(error) if type(error) is RuntimeError else type(error).__name__
        print(f"Stopped during {stage} ({reason}). No automatic retry.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
