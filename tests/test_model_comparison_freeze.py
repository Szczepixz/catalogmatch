"""Synthetic model-comparison fixtures. No weights, GPU or server required."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import model_comparison_freeze as comparison


TEMPLATE = ("<|im_start|>system\noriginal<|im_end|>\n"
            "<|im_start|>user\nCM_USER_CONTENT_MARKER<|im_end|>\n"
            "<|im_start|>assistant\n<think>\n\n</think>\n\n")


def request(system):
    return json.dumps({
        "model": "local-qwen35-4b", "max_tokens": 80,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": "Fictional local-qwen35-4b display"},
        ],
    }, separators=(",", ":")).encode()


class ModelComparisonTests(unittest.TestCase):
    def test_schedule_pairs_instructions_in_frozen_case_order(self):
        names = [f"request-{i:02}.json" for i in range(1, 18)]
        cases = [f"{c}-{n}" for n in names for c in ("absent", "present")]
        data = request("original")
        digest = comparison.sha(data)
        full = {"template": TEMPLATE, "requests": [
            {"file": n, "sha256": digest} for n in reversed(names)
        ]}
        reduced = {"eligible_requests": [
            {"body": "eligible/" + n, "sha256": digest} for n in names
        ]}
        strict = {"requests": [
            {"file": c, "original_sha256": digest, "sha256": digest} for c in cases
        ]}
        with (patch.object(comparison, "verified", side_effect=[full, reduced, strict]),
              patch.object(Path, "read_bytes", return_value=data)):
            rows = list(comparison.ordered_requests(Path("a"), Path("b"), Path("c")))
        self.assertEqual([r[0] for r in rows], [case for case in cases for _ in range(2)])
        self.assertEqual([r[1] for r in rows[:8]],
                         ["original", "strict"] * 2 + ["strict", "original"] * 2)
        self.assertEqual(len({(r[0], r[1]) for r in rows}), 68)

    def test_alias_changes_only_the_model_and_preserves_rendering(self):
        data = request("strict")
        old, rendered = comparison.prepare(data, TEMPLATE, "4b")
        new, other = comparison.prepare(data, TEMPLATE, "27b")
        self.assertEqual(old, data)
        self.assertEqual(new, data.replace(b"local-qwen35-4b", b"local-qwen35-27b", 1))
        self.assertEqual(rendered, other)
        self.assertIn(b"system\nstrict<|im_end|>", rendered)
        self.assertIn(b"Fictional local-qwen35-4b display", rendered)

    def test_changed_reserve_is_rejected(self):
        with self.assertRaises(ValueError):
            comparison.prepare(request("original").replace(b":80", b":81"), TEMPLATE, "4b")

    def test_context_limit_includes_reserved_output_for_both_models(self):
        data = request("strict")
        limit = 2048 - 80
        row = ("sample", "strict", data, {"tokens": limit}, TEMPLATE)
        models = {"4b": Path("small"), "27b": Path("large")}
        with (TemporaryDirectory() as directory,
              patch.dict("os.environ", {}, clear=True),
              patch.object(comparison, "verify_runtime"),
              patch.object(comparison, "ordered_requests", return_value=[row]),
              patch.object(comparison, "token_ids") as tokenize):
            out = Path(directory) / "private"
            args = (None, None, None, Path(directory), models, out)
            tokenize.side_effect = [[1] * limit, [1] * (limit + 1)]
            with self.assertRaises(ValueError):
                comparison.freeze(*args)
            self.assertFalse(out.exists())

            tokenize.side_effect = [[1] * limit] * 2
            digest = comparison.freeze(*args)
            manifest = out / "manifest.json"
            self.assertEqual(comparison.file_sha(manifest), digest)
            rows = json.loads(manifest.read_bytes())["requests"]
            self.assertEqual([r["tokens"] for r in rows], [limit, limit])
            for item in rows:
                self.assertEqual(comparison.file_sha(out / item["file"]), item["body_sha256"])
            with self.assertRaises(ValueError):
                comparison.freeze(*args)
            self.assertEqual(comparison.file_sha(manifest), digest)

    def test_bad_runtime_is_rejected_before_tokenization(self):
        with TemporaryDirectory() as directory:
            runtime = Path(directory)
            for name in ("llama-server.exe", "llama-tokenize.exe"):
                (runtime / name).write_bytes(b"fixture")
            with self.assertRaisesRegex(ValueError, "Unexpected runtime"):
                comparison.verify_runtime(runtime, {})
