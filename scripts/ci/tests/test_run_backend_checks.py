"""Exercise the local backend runner without installing dependencies."""

import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_backend_checks as checks


class ToolingCheckout(unittest.TestCase):
    def test_primary_and_linked_checkouts_keep_tooling_and_candidate_separate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            primary = root / "primary checkout"
            linked = root / "linked checkout"
            scripts = primary / "scripts/ci"
            scripts.mkdir(parents=True)
            shutil.copyfile(Path(checks.__file__).with_suffix(".sh"), scripts / "run_backend_checks.sh")
            (scripts / "run_backend_checks.py").write_text(
                "import json, sys\nprint(json.dumps([sys.executable, *sys.argv]))\n"
            )

            def git(*args):
                subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                                "-c", "commit.gpgsign=false", *args], cwd=primary, check=True, capture_output=True)

            git("init", "-q")
            git("add", "scripts")
            git("commit", "-qm", "Add local runner")
            git("worktree", "add", "-q", "--detach", str(linked))

            args = ["pytest", "tests/path with spaces.py", "--", "-k", "one or two"]
            tools = primary / ".venv/bin"
            tools.mkdir(parents=True)
            python = tools / "python"
            python.symlink_to(sys.executable)
            uv = tools / "uv"

            def invoke(checkout):
                return subprocess.run(["bash", checkout / "scripts/ci/run_backend_checks.sh", *args],
                                      cwd=checkout, capture_output=True, text=True)

            result = invoke(linked)
            self.assertEqual(result.returncode, 2)
            self.assertIn(f"Missing {uv}", result.stderr)
            self.assertIn("uv selects the backend Python", result.stderr)
            uv.touch(mode=0o755)

            for checkout in (primary, linked):
                with self.subTest(checkout=checkout):
                    result = invoke(checkout)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout),
                                     [str(python), str(checkout / "scripts/ci/run_backend_checks.py"), *args])


class TestSelection(unittest.TestCase):
    def test_full_and_empty_selections_are_distinct(self):
        with contextlib.redirect_stdout(io.StringIO()), \
             mock.patch.object(checks, "git", side_effect=["base", "merge-base", "change\0"] * 3), \
             mock.patch.object(checks, "select", side_effect=[
                 {"mode": "full", "reasons": ["shared ground changed"], "tests": []},
                 {"mode": "selected", "reasons": [], "tests": ["backend/tests/path with spaces.py"]},
                 {"mode": "selected", "reasons": [], "tests": []},
             ]):
            self.assertEqual(checks.selected_paths(checks.ROOT, "main", "head"), ["tests"])
            self.assertEqual(checks.selected_paths(checks.ROOT, "main", "head"), ["tests/path with spaces.py"])
            with self.assertRaisesRegex(checks.CheckError, "No backend tests selected") as error:
                checks.selected_paths(checks.ROOT, "main", "head")
            self.assertEqual(error.exception.status, 5)

    def test_missing_history_never_calls_selector(self):
        with mock.patch.object(checks, "git", side_effect=["base", checks.CheckError("no merge base")]), \
             mock.patch.object(checks, "select") as select:
            with self.assertRaisesRegex(checks.CheckError, "Fetch the base and shared history"):
                checks.selected_paths(checks.ROOT, "main", "head")
        select.assert_not_called()

    def test_empty_committed_diff_never_calls_selector(self):
        with mock.patch.object(checks, "git", side_effect=["base", "merge-base", ""]), \
             mock.patch.object(checks, "select") as select:
            with self.assertRaisesRegex(checks.CheckError, "no committed changes") as error:
                checks.selected_paths(checks.ROOT, "main", "head")
        self.assertEqual(error.exception.status, 5)
        select.assert_not_called()

    def test_pytest_requires_a_path_before_options(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            checks.parse_args(["pytest", "--", "-n", "4"])
        self.assertEqual(error.exception.code, 2)

    def test_empty_path_does_not_select_the_backend_directory(self):
        with self.assertRaisesRegex(checks.CheckError, "Test path '' must exist"):
            checks.check_paths(checks.ROOT / "backend", [""])


class TestExecution(unittest.TestCase):
    def test_setup_lets_uv_select_backend_python_and_explains_failure(self):
        args, options = checks.parse_args(["pytest", "tests"])
        output = io.StringIO()
        with mock.patch.object(checks, "git", side_effect=["head", ""]), \
             mock.patch.object(checks.subprocess, "run", return_value=mock.Mock(returncode=17)) as run, \
             contextlib.redirect_stdout(output), self.assertRaises(checks.CheckError) as error:
            checks.run_checks(checks.ROOT, args, options)

        self.assertEqual(error.exception.status, 17)
        self.assertIn("version supported by backend/pyproject.toml", str(error.exception))
        self.assertIn("locked dependencies", str(error.exception))
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0],
                         [Path(sys.executable).with_name("uv"), "sync", "--frozen", "--all-extras", "--all-groups"])
        self.assertEqual(run.call_args.kwargs["cwd"], checks.ROOT / "backend")
        self.assertFalse(Path(run.call_args.kwargs["env"]["UV_PROJECT_ENVIRONMENT"]).exists())
        self.assertIn(f"Candidate checkout: {checks.ROOT}", output.getvalue())
        self.assertIn("Candidate HEAD: head (clean)", output.getvalue())

    def test_pytest_preserves_paths_exit_status_and_result_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "results.xml"
            report.write_text("<testsuite><testcase/><testcase><failure/></testcase>"
                              "<testcase><skipped/></testcase></testsuite>")
            paths = ["tests/path with spaces.py"]
            options = ["-k", "one or two"]
            output = io.StringIO()
            with mock.patch.object(checks.subprocess, "run", return_value=mock.Mock(returncode=1)) as run, \
                 contextlib.redirect_stdout(output):
                status = checks.run_pytest("test-python", checks.ROOT, {}, paths, options, report)
            self.assertEqual(status, 1)
            self.assertIn("1 passed, 1 failed, 1 skipped, 0 errors", output.getvalue())
            run.assert_called_once_with(["test-python", "-m", "pytest", *options, f"--junitxml={report}", "--", *paths],
                                        cwd=checks.ROOT, env={})

            report.write_text("<testsuite/>")
            error = io.StringIO()
            with mock.patch.object(checks.subprocess, "run", return_value=mock.Mock(returncode=0)), \
                 contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(error):
                self.assertEqual(checks.run_pytest("test-python", checks.ROOT, {}, paths, [], report), 5)
            self.assertIn("No backend tests ran", error.getvalue())

    def test_empty_helper_discovery_fails(self):
        output = io.StringIO()
        with mock.patch.object(checks.unittest.defaultTestLoader, "discover", return_value=unittest.TestSuite()), \
             contextlib.redirect_stderr(output):
            self.assertEqual(checks.run_helpers(), 5)
        self.assertIn("No CI helper tests discovered", output.getvalue())
