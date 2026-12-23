"""Sample device-wide memory on the single M1.1 GPU without loading a model."""

from contextlib import contextmanager
import csv
from pathlib import Path
import os
import subprocess
import threading
import time


def parse_sample(line):
    fields = next(csv.reader([line], skipinitialspace=True))
    timestamp, index, name, driver, total, used, free, utilization = fields
    if index != "0" or name != "NVIDIA GeForce RTX 3090" or int(total) != 24576:
        raise ValueError("Unexpected GPU")
    if not (0 <= int(used) <= int(total) and 0 <= int(free) <= int(total)):
        raise ValueError("Invalid memory reading")
    return dict(timestamp=timestamp, device=name, driver=driver, total_mib=int(total),
                used_mib=int(used), free_mib=int(free), utilization_pct=int(utilization))


class Samples:
    def __init__(self):
        self.rows = []
        self.ready = threading.Event()
        self.stopped = threading.Event()

    def collect(self, stream):
        try:
            for line in stream:
                row = parse_sample(line)
                self.rows.append(dict(row, monotonic=time.monotonic()))
                self.ready.set()
        except (ValueError, OSError, csv.Error):
            pass
        finally:
            self.stopped.set()
            self.ready.set()

    def check(self):
        if (not self.ready.wait(5) or self.stopped.is_set() or not self.rows
                or time.monotonic() - self.rows[-1]["monotonic"] > 2):
            raise RuntimeError("GPU sampling unavailable")

    def summary(self, start, end):
        rows = [r for r in self.rows if start <= r["monotonic"] <= end]
        if not rows:
            return {"samples": 0, "peak_used_mib": None, "max_gap_ms": None}
        times = [start, *(r["monotonic"] for r in rows), end]
        return {
            "samples": len(rows),
            "peak_used_mib": max(r["used_mib"] for r in rows),
            "max_gap_ms": round(1000 * max(b - a for a, b in zip(times, times[1:])), 1),
        }


@contextmanager
def monitor(interval_ms):
    smi = Path(os.environ["SystemRoot"]) / "System32/nvidia-smi.exe"
    query = "timestamp,index,name,driver_version,memory.total,memory.used,memory.free,utilization.gpu"
    command = [smi, "--query-gpu=" + query, "--format=csv,noheader,nounits",
               f"--loop-ms={interval_ms}"]
    samples = Samples()
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, creationflags=subprocess.CREATE_NO_WINDOW) as process:
        thread = threading.Thread(target=samples.collect, args=(process.stdout,), daemon=True)
        thread.start()
        try:
            samples.check()
            yield samples
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=5)
            thread.join(timeout=5)
