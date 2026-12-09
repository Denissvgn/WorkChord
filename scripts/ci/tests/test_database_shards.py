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

    def test_a_shard_refuses_parallel_workers(self):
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
            (root / "test_case.py").write_text("def test_case(): pass\n")
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "-n", "2", "-p", "support.database_shards",
                 "--database-shard", "rest", "--shard-manifest", str(root / "shard.json")],
                cwd=root, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 4, result.stdout + result.stderr)
            self.assertIn("--database-shard runs in one process", result.stderr)
            self.assertFalse((root / "shard.json").exists())
