"""The early backend signal cannot shrink, skip or stop counting without notice."""

import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

import yaml

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[1]
sys.path.insert(0, str(SCRIPTS))
import run_early_signal as early

# Only the shape is checked: the sample tests never open a connection.
ADMIN_URL = "postgresql+psycopg://fixture@127.0.0.1:55432/postgres"
NAMED = {"tests/test_sample.py": ("test_guarded",)}
COMPLETE = "def test_guarded():\n    pass\n\ndef test_other():\n    pass\n"


class CheckedInSet(unittest.TestCase):
    def test_every_named_file_and_test_is_collected_from_this_checkout(self):
        with tempfile.TemporaryFile("w+") as output:
            status = early.run(REPO, early.EARLY_SIGNAL, collect_only=True, output=output)
            output.seek(0)
            self.assertEqual(status, 0, output.read())


class IncompleteSignal(unittest.TestCase):
    def signal(self, source, required=NAMED, admin_url=ADMIN_URL):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile("w+") as output:
            backend = Path(directory) / "backend"
            (backend / "tests").mkdir(parents=True)
            (backend / "pyproject.toml").write_text("[tool.pytest.ini_options]\n")
            if source is not None:
                (backend / "tests/test_sample.py").write_text(source)
            with mock.patch.dict(os.environ, {"POSTGRES_ADMIN_URL": admin_url}):
                status = early.run(directory, required, output=output)
            output.seek(0)
            return status, output.read()

    def assert_refused(self, source, message, **options):
        status, text = self.signal(source, **options)
        self.assertNotEqual(status, 0, text)
        self.assertIn(message, text)

    def test_a_complete_signal_passes(self):
        status, text = self.signal(COMPLETE)
        self.assertEqual(status, 0, text)
        self.assertIn("2 passed", text)

    def test_a_missing_file_fails(self):
        self.assert_refused(None, "names missing files")

    def test_a_missing_named_test_fails_although_the_others_pass(self):
        self.assert_refused("def test_other():\n    pass\n", "tests/test_sample.py::test_guarded was not collected")

    def test_a_file_that_collects_nothing_fails_beside_one_that_passes(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile("w+") as output:
            tests = Path(directory) / "backend/tests"
            tests.mkdir(parents=True)
            (tests.parent / "pyproject.toml").write_text("[tool.pytest.ini_options]\n")
            (tests / "test_sample.py").write_text(COMPLETE)
            (tests / "test_emptied.py").write_text("")
            status = early.run(directory, {**NAMED, "tests/test_emptied.py": ()}, collect_only=True, output=output)
            output.seek(0)
            text = output.read()
        self.assertNotEqual(status, 0, text)
        self.assertIn("tests/test_emptied.py collected no test", text)

    def test_a_skipped_case_fails(self):
        self.assert_refused("import pytest\n\n@pytest.mark.skip\ndef test_guarded():\n    pass\n",
                            "tests/test_sample.py::test_guarded was skipped")

    def test_a_failing_case_fails(self):
        self.assert_refused("def test_guarded():\n    assert False, 'planted'\n", "1 failed")

    def test_the_postgresql_cases_need_a_disposable_local_server(self):
        self.assert_refused(COMPLETE, "POSTGRES_ADMIN_URL", admin_url="")


class WorkflowStep(unittest.TestCase):
    def test_the_packaging_job_runs_the_signal_and_its_failure_fails_the_job(self):
        jobs = yaml.safe_load((REPO / ".github/workflows/ci.yml").read_text())["jobs"]
        found = [(key, step) for key, job in jobs.items() for step in job.get("steps", [])
                 if "run_early_signal.py" in step.get("run", "")]
        self.assertEqual([key for key, _ in found], ["packaging"])
        step = found[0][1]
        self.assertEqual(step["run"], ".venv/bin/python scripts/ci/run_early_signal.py")
        self.assertNotIn("continue-on-error", step)
        self.assertNotIn("continue-on-error", jobs["packaging"])
        # A failed packaging check above must not hide the signal.
        self.assertEqual(step["if"], "always()")
        self.assertIn("packaging", jobs["build"]["needs"])
        names = [item.get("name") for item in jobs["packaging"]["steps"]]
        for setup in ("Set up native PostgreSQL", "Install the backend"):
            self.assertLess(names.index(setup), names.index(step["name"]))
        self.assertLess(names.index(step["name"]), names.index("Stop the job-owned PostgreSQL cluster"))


if __name__ == "__main__":
    unittest.main()
