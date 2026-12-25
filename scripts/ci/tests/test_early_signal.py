"""The early backend signal fails on a lost, skipped or failing case."""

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
# A named test with two roles on each database path, as the shared delivery fixture parametrizes it.
BOTH_PATHS = """
import pytest

@pytest.fixture(params=[
    pytest.param("sqlite"),
    pytest.param("postgresql", marks=pytest.mark.postgresql),
])
def store(request):
    return request.param

@pytest.mark.parametrize("role", ["viewer", "editor"])
def test_guarded(store, role):
    pass
"""
MINIMUM = {"sqlite": 2, "postgresql": 2}


class CheckedInSet(unittest.TestCase):
    def test_every_named_file_and_test_is_collected_from_this_checkout(self):
        with tempfile.TemporaryFile("w+") as output:
            status = early.run(REPO, early.EARLY_SIGNAL, collect_only=True, output=output)
            output.seek(0)
            self.assertEqual(status, 0, output.read())


class SampleRun:
    """Run the signal on a one-file checkout of its own."""

    def signal(self, source, required=NAMED, admin_url=ADMIN_URL, minimum=None):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile("w+") as output:
            backend = Path(directory) / "backend"
            (backend / "tests").mkdir(parents=True)
            (backend / "pyproject.toml").write_text("[tool.pytest.ini_options]\n")
            if source is not None:
                (backend / "tests/test_sample.py").write_text(source)
            with mock.patch.dict(os.environ, {"POSTGRES_ADMIN_URL": admin_url}):
                status = early.run(directory, required, minimum=minimum, output=output)
            output.seek(0)
            return status, output.read()

    def assert_refused(self, source, message, **options):
        status, text = self.signal(source, **options)
        self.assertNotEqual(status, 0, text)
        self.assertIn(message, text)


class IncompleteSignal(SampleRun, unittest.TestCase):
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


class MinimumCases(SampleRun, unittest.TestCase):
    def assert_accepted(self, source, counted):
        status, text = self.signal(source, minimum=MINIMUM)
        self.assertEqual(status, 0, text)
        self.assertIn(f"Early signal cases run: {counted}", text)

    def test_the_cases_are_counted_on_each_database_path(self):
        self.assert_accepted(BOTH_PATHS, "2 sqlite, 2 postgresql")

    def test_an_added_test_passes_without_a_new_number(self):
        self.assert_accepted(BOTH_PATHS + "\ndef test_added(store):\n    pass\n", "3 sqlite, 3 postgresql")

    def test_a_lost_postgresql_parameter_fails(self):
        source = BOTH_PATHS.replace('    pytest.param("postgresql", marks=pytest.mark.postgresql),\n', "")
        self.assert_refused(source, "postgresql: 0 cases ran, the minimum is 2", minimum=MINIMUM)

    def test_a_named_test_that_loses_cases_fails(self):
        source = BOTH_PATHS.replace('["viewer", "editor"]', '["viewer"]')
        self.assert_refused(source, "sqlite: 1 cases ran, the minimum is 2", minimum=MINIMUM)

    def test_a_collected_case_that_never_runs_is_not_counted(self):
        source = BOTH_PATHS.replace("    return request.param\n",
                                    "    assert request.param == 'sqlite'\n    return request.param\n")
        self.assert_refused(source, "postgresql: 0 cases ran, the minimum is 2", minimum=MINIMUM)

    def test_the_checked_in_run_holds_both_minimum_numbers(self):
        with mock.patch.object(early, "run", return_value=0) as run:
            early.main([])
        self.assertEqual(run.call_args.kwargs["minimum"], early.MINIMUM_CASES)
        self.assertEqual(set(early.MINIMUM_CASES), {"sqlite", "postgresql"})
        self.assertTrue(all(early.MINIMUM_CASES.values()))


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
        # A failed packaging check above must not hide the signal; a cancelled run must not perform it.
        self.assertEqual(step["if"], "${{ !cancelled() }}")
        self.assertIn("packaging", jobs["build"]["needs"])
        names = [item.get("name") for item in jobs["packaging"]["steps"]]
        for setup in ("Set up native PostgreSQL", "Install the backend"):
            self.assertLess(names.index(setup), names.index(step["name"]))
        self.assertLess(names.index(step["name"]), names.index("Stop the job-owned PostgreSQL cluster"))


if __name__ == "__main__":
    unittest.main()
