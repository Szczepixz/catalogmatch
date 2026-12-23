"""Synthetic M1.1 runner checks. No sockets, GPU, firewall changes or weights."""

from contextlib import contextmanager
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import model_comparison_run as runner
from comparison_gpu import Samples, parse_sample


def completion(text='{"candidates":["A"]}'):
    return {
        "model": "local-qwen35-4b",
        "choices": [{"finish_reason": "stop", "message": {"content": text}}],
        "usage": {"prompt_tokens": 42, "completion_tokens": 6},
    }


def example(index):
    data = json.dumps({
        "model": "local-qwen35-4b",
        "messages": [{"role": "system", "content": "Select"},
                     {"role": "user", "content": "PRIVATE-" + str(index)}],
    }).encode()
    row = {"file": f"4b-{index:03}.json", "tokens": 42, "body_sha256": runner.sha(data),
           "rendered_sha256": runner.sha(b"expected")}
    return row, data


class RunnerTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.args = SimpleNamespace(mode="Measure", tag="4b", output=self.root / "out",
                                    freeze=self.root, guard_id="test")
        self.batch = [example(1), example(2)]
        self.gpu = Mock(rows=[{"used_mib": 123}])
        self.gpu.summary.return_value = {"samples": 5, "peak_used_mib": 500}
        self.server = Mock()
        self.server.call.side_effect = [
            completion(), {"prompt": "expected"}, {"prompt": "expected"},
            completion("malformed"), completion(),
        ]
        self.stopped = False

        @contextmanager
        def server(*args):
            try:
                yield self.server
            finally:
                self.stopped = True

        self.enterContext(patch.object(runner, "local_server", server))
        self.inspect = self.enterContext(patch.object(runner, "inspect_isolation", return_value=[10013]))

    def run_fixture(self):
        return runner.execute(self.args, {"vram_sample_ms": 200, "server_args": []},
                              self.batch, self.gpu)

    def test_exact_dispatch_order_and_seal_before_grading(self):
        digest = self.run_fixture()
        output = self.args.output
        data = (output / "seal.json").read_bytes()
        self.assertEqual(digest, runner.sha(data))
        seal = json.loads(data)
        self.assertEqual(runner.sha((output / "gpu.json").read_bytes()), seal["telemetry_sha256"])
        calls = self.server.call.call_args_list
        self.assertEqual([c.args[0] for c in calls], [
            "/v1/chat/completions", "/apply-template", "/apply-template",
            "/v1/chat/completions", "/v1/chat/completions",
        ])
        self.assertNotIn(b"PRIVATE", calls[0].args[1])
        self.assertEqual([c.args[1] for c in calls[-2:]], [d for _, d in self.batch])
        for name, checksum in seal["response_sha256"].items():
            self.assertEqual(checksum, runner.sha((output / name).read_bytes()))
        self.assertIn(b"malformed", (output / "4b-001.json").read_bytes())
        self.assertNotIn("grade", seal)
        self.assertTrue(self.stopped)
        self.args.output = self.root / "other"
        self.server.call.side_effect = [completion(), {"prompt": "expected"}, {"prompt": "expected"}]
        with self.assertRaises(FileExistsError):
            self.run_fixture()

    def test_warmup_only_never_transmits_private_data_or_claims_batch(self):
        self.args.mode = "Warmup"
        self.run_fixture()
        self.server.call.assert_called_once()
        self.assertNotIn(b"PRIVATE", self.server.call.call_args.args[1])
        self.assertFalse((self.root / "4b.started").exists())

    def test_isolation_failure_stops_before_warmup(self):
        self.inspect.side_effect = RuntimeError("unverified")
        with self.assertRaises(RuntimeError):
            self.run_fixture()
        self.server.call.assert_not_called()
        self.assertTrue(self.stopped)

    def test_invalid_warmup_or_render_mismatch_prevents_batch(self):
        for i, sequence in enumerate(([completion('{"candidates":["X"]}')],
                                      [completion(), {"prompt": "modified"}])):
            self.args.output = self.root / str(i)
            self.server.call.side_effect = sequence
            with self.assertRaises(RuntimeError):
                self.run_fixture()
            self.assertFalse((self.root / "4b.started").exists())
            self.assertFalse((self.args.output / "seal.json").exists())

    def test_timeout_keeps_attempt_and_stops_without_retry_or_seal(self):
        self.server.call.side_effect = [completion(), {"prompt": "expected"},
                                        {"prompt": "expected"}, TimeoutError()]
        with self.assertRaises(TimeoutError):
            self.run_fixture()
        self.assertEqual(self.server.call.call_count, 4)
        self.assertTrue((self.root / "4b.started").exists())
        self.assertTrue((self.args.output / "4b-001.json.started").exists())
        self.assertFalse((self.args.output / "seal.json").exists())
        self.assertTrue(self.stopped)

    def test_changed_usage_stops_before_second_attempt(self):
        wrong = completion()
        wrong["usage"]["prompt_tokens"] += 1
        self.server.call.side_effect = [wrong]
        with self.assertRaises(RuntimeError):
            runner.measure(self.server, self.batch, self.gpu, self.root, "4b")
        self.server.call.assert_called_once()
        self.assertFalse((self.root / "4b-002.json.started").exists())

    def test_lost_gpu_stream_prevents_dispatch(self):
        self.gpu.check.side_effect = RuntimeError("lost stream")
        with self.assertRaises(RuntimeError):
            self.run_fixture()
        self.server.call.assert_not_called()
        self.assertFalse(self.stopped)

    def test_isolation_change_after_warmup_prevents_private_rendering(self):
        self.inspect.side_effect = [[10013, 10051], RuntimeError("block lost")]
        with self.assertRaises(RuntimeError):
            self.run_fixture()
        self.server.call.assert_called_once()
        self.assertNotIn(b"PRIVATE", self.server.call.call_args.args[1])
        self.assertTrue(self.stopped)

    def test_probe_rejects_reachable_network_and_ambiguous_timeouts(self):
        with patch.object(runner.socket, "socket") as socket:
            connect = socket.return_value.__enter__.return_value.connect_ex
            for codes in ([0], [10060], [10013, 0], [10051]):
                connect.side_effect = codes
                with self.assertRaises(RuntimeError):
                    runner.probe_egress()
            connect.side_effect = [10013, 10051]
            self.assertEqual(runner.probe_egress(), [10013, 10051])

    def test_wrong_freeze_rejected(self):
        (self.root / "manifest.json").write_bytes(b"{}")
        with self.assertRaises(ValueError):
            runner.load_batch(self.root, "4b")


class TelemetryTests(unittest.TestCase):
    def test_device_and_memory_validation(self):
        sample = "timestamp, 0, NVIDIA GeForce RTX 3090, 610.88, 24576, 1100, 23000, 7"
        self.assertEqual(parse_sample(sample)["used_mib"], 1100)
        for invalid in ("N/A", "25000"):
            with self.assertRaises(ValueError):
                parse_sample(sample.replace("1100", invalid))
        with self.assertRaises(ValueError):
            parse_sample(sample.replace("3090", "4090"))

    def test_peak_and_gap_are_scoped_to_phase(self):
        gpu = Samples()
        gpu.rows = [{"monotonic": t, "used_mib": v}
                    for t, v in [(1, 2000), (2, 500), (2.2, 700), (3, 900)]]
        self.assertEqual(gpu.summary(1.9, 2.3), {
            "samples": 2, "peak_used_mib": 700, "max_gap_ms": 200.0,
        })
        self.assertIsNone(gpu.summary(4, 5)["peak_used_mib"])
        gpu.ready.set()
        with patch.object(runner.time, "monotonic", return_value=6), self.assertRaises(RuntimeError):
            gpu.check()
