"""Run with the wheel environment's Python and -I, separately from source tests."""

from importlib.metadata import distribution
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import unittest

import catalogmatch
from catalogmatch.batch_store import initialize_store, store_batch
from catalogmatch.workflow import build_results, prepare_batch


EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "synthetic-monitors"


class InstalledWheelTests(unittest.TestCase):
    def test_only_product_files_and_optional_api_dependencies(self):
        site = Path(sysconfig.get_path("purelib")).resolve()
        self.assertEqual(Path(catalogmatch.__file__).resolve(), site / "catalogmatch" / "__init__.py")
        package = distribution("catalogmatch")
        self.assertEqual(package.version, "0.3.0")
        self.assertEqual(package.metadata.get_all("Provides-Extra"), ["api"])
        self.assertCountEqual(package.requires, [
            'fastapi<0.170,>=0.169.1; extra == "api"',
            'pydantic<2.15,>=2.14.4; extra == "api"',
            'python-multipart==0.0.37; extra == "api"',
        ])
        for module in ("fastapi", "pydantic", "starlette", "httpx", "httpx2", "uvicorn", "python_multipart"):
            self.assertIsNone(find_spec(module), module)
        files = {
            str(path) for path in package.files
            if not path.parts[0].endswith(".dist-info") and path.suffix != ".pyc"
        }
        self.assertEqual(files, {
            "catalogmatch/__init__.py", "catalogmatch/api.py", "catalogmatch/batch.py",
            "catalogmatch/batch_store.py",
            "catalogmatch/csv_input.py",
            "catalogmatch/decision_json.py", "catalogmatch/form.py", "catalogmatch/register.py",
            "catalogmatch/review.py", "catalogmatch/upload.py", "catalogmatch/workflow.py",
            "catalogmatch/templates/operator-review.template.html",
            "monitor_batch.py", "operator_decision_import.py", "operator_demo.py", "operator_review.py",
            "deterministic_baseline.py", "title_identifier_baseline.py", "title_review_shortlist.py",
        })

    def test_installed_store_reopens_without_source_or_csv_files(self):
        offers = (EXAMPLES / "offers.csv").read_bytes()
        catalog = (EXAMPLES / "catalog.csv").read_bytes()
        with tempfile.TemporaryDirectory(prefix="catalogmatch restart ") as directory:
            database = Path(directory) / "store.sqlite"
            initialize_store(database)
            key, _ = store_batch(database, offers, catalog)
            script = """
import json, sys
from catalogmatch.batch_store import load_batch
from catalogmatch.workflow import read_decisions
database, key = sys.argv[1:]
packet = load_batch(database, key)
print(json.dumps([packet, read_decisions(packet, database)]))
"""
            child = subprocess.run(
                [sys.executable, "-I", "-c", script, database, key],
                cwd=directory, capture_output=True, text=True,
            )
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertEqual(json.loads(child.stdout), [prepare_batch(offers, catalog), {}])

    def test_installed_commands_and_workflow_share_the_register(self):
        with tempfile.TemporaryDirectory(prefix="catalogmatch wheel ") as directory:
            root = Path(directory)

            def cli(module, *args):
                result = subprocess.run(
                    [sys.executable, "-I", "-m", module, *args], cwd=root,
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout.strip()

            for name in ("offers.csv", "catalog.csv"):
                shutil.copyfile(EXAMPLES / name, root / name)
            packet = prepare_batch((root / "offers.csv").read_bytes(), (root / "catalog.csv").read_bytes())
            cli("operator_demo", "demo.html")
            self.assertIn("open-box", (root / "demo.html").read_text(encoding="utf-8"))
            cli("monitor_batch", "prepare", "offers.csv", "catalog.csv", "review.html")
            decision = {
                "format": "catalogmatch-decision-v1", "packet": packet["version"], "query": "0002",
                "catalog_ids": {"R1": "screen-21", "R2": "screen-22"},
                "action": "unresolved", "inspected": "R1", "references": [],
                "reason": "The offer is open box and the reference is new.",
                "evidence": {"R1": {"left": ["condition"], "right": ["condition"]}},
            }
            (root / "decision.json").write_text(json.dumps(decision), encoding="utf-8")
            args = ("decision.json", "review.html", "decisions.sqlite")
            self.assertEqual(cli("operator_decision_import", *args), "Imported")
            self.assertEqual(cli("operator_decision_import", *args), "Already imported")
            cli("monitor_batch", "export", "offers.csv", "catalog.csv", "decisions.sqlite", "out.json")
            result = json.loads((root / "out.json").read_bytes())
            self.assertEqual(result, build_results(packet, root / "decisions.sqlite"))
            self.assertEqual([(row["offer_id"], row["status"]) for row in result["results"]],
                             [("0001", "pending"), ("0002", "unresolved"), ("0003", "pending")])


if __name__ == "__main__":
    unittest.main()
