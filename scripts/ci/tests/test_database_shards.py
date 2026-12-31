"""Exercise the database partition with pytest's real collector and marker selection."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[3]


class DatabaseShards(unittest.TestCase):
    def test_every_file_of_the_heavy_shard_exists(self):
        sys.path.insert(0, str(ROOT / "backend/tests/support"))
        try:
            import database_shards
        except ImportError:
            self.skipTest("pytest is not installed")
        finally:
            sys.path.pop(0)
        missing = sorted(name for name in database_shards.HEAVY_FILES if not (ROOT / "backend/tests" / name).is_file())
        self.assertEqual(missing, [], "a renamed or removed file would move to the other shard without notice")

    def test_shards_cover_the_unsharded_marker_selection_once(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            helpers = root / "support"
            helpers.mkdir()
            (helpers / "__init__.py").touch()
            shutil.copyfile(ROOT / "backend/tests/support/database_shards.py", helpers / "database_shards.py")
            for name in ("iteration_supervisor", "supervised_shadow_rework", "execution_planning_window", "new_file"):
                (root / f"test_{name}.py").write_text(
                    'import pytest\n\n@pytest.mark.parametrize("n", [1, 2])\n'
                    'def test_case(n): assert n > 0\n\n@pytest.mark.postgresql\ndef test_pg(): pass\n'
                    '\n@pytest.mark.skip(reason="fixture")\ndef test_skip(): pass\n'
                )
            for marker in ("postgresql", "not postgresql"):
                results = {}
                partition = {}
                manifests = []
                for shard in ("all", "heavy", "rest"):
                    xml = root / f"{shard}.xml"
                    cmd = [sys.executable, "-m", "pytest", "-q", "-m", marker, f"--junitxml={xml}"]
                    if shard != "all":
                        cmd += ["-p", "support.database_shards", "--database-shard", shard,
                                "--shard-manifest", str(root / "shard.json")]
                    subprocess.run(cmd, cwd=root, check=True, capture_output=True)
                    results[shard] = Counter((case.get("classname"), case.get("name"), case.find("skipped") is not None)
                                             for case in ElementTree.parse(xml).iter("testcase"))
                    if shard != "all":
                        receipt = json.loads((root / "shard.json").read_text())
                        partition[shard] = receipt["nodeids"]
                        manifests.append(receipt["inventory_sha256"])
                        self.assertTrue(all(node.startswith("test_new_file.py") == (shard == "rest")
                                            for node in receipt["nodeids"]))
                self.assertFalse(results["heavy"] & results["rest"])
                self.assertEqual(results["heavy"] + results["rest"], results["all"])
                expected = hashlib.sha256(json.dumps(partition, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                self.assertEqual(manifests, [expected, expected])

    def test_a_parallel_shard_records_the_serial_inventory(self):
        try:
            import xdist  # noqa: F401
        except ImportError:
            self.skipTest("pytest-xdist is not installed")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            helpers = root / "support"
            helpers.mkdir()
            (helpers / "__init__.py").touch()
            shutil.copyfile(ROOT / "backend/tests/support/database_shards.py", helpers / "database_shards.py")
            for name in ("iteration_supervisor", "first", "second"):
                (root / f"test_{name}.py").write_text(
                    'import pytest\n\n@pytest.mark.parametrize("n", range(5))\ndef test_case(n): assert n >= 0\n'
                    '\n@pytest.mark.skip(reason="fixture")\ndef test_skip(): pass\n')

            def run(*options):
                manifest = root / "shard.json"
                manifest.unlink(missing_ok=True)
                result = subprocess.run(
                    [sys.executable, "-m", "pytest", "-q", *options, "-p", "support.database_shards",
                     "--database-shard", "rest", "--shard-manifest", str(manifest)],
                    cwd=root, capture_output=True, text=True)
                return result, json.loads(manifest.read_text()) if manifest.exists() else None

            serial, expected = run()
            parallel, recorded = run("-n", "2", "--dist", "worksteal")
            self.assertEqual((serial.returncode, parallel.returncode), (0, 0), parallel.stdout + parallel.stderr)
            self.assertEqual(len(expected["nodeids"]), 12)
            self.assertEqual(recorded, expected)

            (root / "test_second.py").write_text("def test_case(): assert False\n")
            failed, recorded = run("-n", "2")
            self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
            self.assertIsNone(recorded)

    def test_a_test_that_runs_alone_never_overlaps_another_worker(self):
        try:
            import xdist  # noqa: F401
        except ImportError:
            self.skipTest("pytest-xdist is not installed")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            helpers = root / "support"
            helpers.mkdir()
            (helpers / "__init__.py").touch()
            shutil.copyfile(ROOT / "backend/tests/support/database_shards.py", helpers / "database_shards.py")
            (root / "test_turns.py").write_text(
                'import json, pathlib, time\nimport pytest\n\n'
                'def record(name):\n    start = time.monotonic()\n    time.sleep(0.1)\n'
                '    pathlib.Path(__file__).with_name(f"{name}.span").write_text(json.dumps([start, time.monotonic()]))\n\n'
                '@pytest.mark.parametrize("n", range(12))\ndef test_shared(n): record(f"shared-{n}")\n\n'
                '@pytest.mark.runs_alone\n@pytest.mark.parametrize("n", range(2))\ndef test_alone(n): record(f"alone-{n}")\n')
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "-n", "3", "--dist", "worksteal",
                 "-p", "support.database_shards", "--database-shard", "rest", "--shard-manifest", str(root / "shard.json")],
                cwd=root, capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            spans = {path.stem: json.loads(path.read_text()) for path in root.glob("*.span")}
            self.assertEqual(len(spans), 14)

            def overlaps(name):
                start, end = spans[name]
                return [other for other, (begin, finish) in spans.items() if other != name and begin < end and start < finish]

            self.assertEqual([overlaps("alone-0"), overlaps("alone-1")], [[], []])
            self.assertTrue(any(overlaps(name) for name in spans), "the other tests should still run in parallel")

    def test_a_parallel_shard_requires_equal_plans_and_every_planned_case(self):
        sys.path.insert(0, str(ROOT / "backend/tests/support"))
        try:
            import database_shards
            import pytest
        except ImportError:
            self.skipTest("pytest is not installed")
        finally:
            sys.path.pop(0)
        plan = {"heavy": ["h::a"], "rest": ["r::a", "r::b"]}
        other = {"heavy": [], "rest": ["r::a", "r::b", "h::a"]}
        for plans, finished, accepted in (
            ([plan, plan], ["r::b", "r::a"], True),
            ([plan, plan], ["r::a"], False),
            ([plan, plan], ["r::a", "r::b", "r::b"], False),
            ([plan, other], ["r::a", "r::b"], False),
            ([plan, None], ["r::a", "r::b"], False),
            ([], ["r::a", "r::b"], False),
        ):
            with self.subTest(plans=plans, finished=finished), tempfile.TemporaryDirectory() as directory:
                shard = database_shards.DatabaseShard("rest", Path(directory) / "shard.json")
                shard.role, shard.worker_plans, shard.finished = "controller", plans, finished
                if accepted:
                    shard.pytest_sessionfinish(None, pytest.ExitCode.OK)
                else:
                    with self.assertRaises(pytest.UsageError):
                        shard.pytest_sessionfinish(None, pytest.ExitCode.OK)
                self.assertEqual(shard.output.exists(), accepted)
