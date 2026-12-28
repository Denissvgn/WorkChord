"""Exercise the local backend runner without installing dependencies."""

import contextlib
import functools
import importlib.util
import io
import json
import os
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
             mock.patch.object(checks, "git", side_effect=["base", "merge-base", "change\0"] * 4), \
             mock.patch.object(checks, "select", side_effect=[
                 {"mode": "full", "reasons": ["shared ground changed"], "tests": []},
                 {"mode": "full", "reasons": ["cannot parse backend/app/model.py: SyntaxError"], "tests": []},
                 {"mode": "selected", "reasons": [], "tests": ["backend/tests/path with spaces.py"]},
                 {"mode": "selected", "reasons": [], "tests": []},
             ]):
            self.assertEqual(checks.selected_paths(checks.ROOT, "main", "head"), ["tests"])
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

    def test_pytest_forwards_argument_boundaries_and_no_tests_status(self):
        paths = ["tests/path with spaces.py"]
        options = ["-k", "one or two"]
        error = io.StringIO()
        with mock.patch.object(checks.subprocess, "run", return_value=mock.Mock(returncode=5)) as run, \
             contextlib.redirect_stderr(error):
            status = checks.run_pytest("test-python", checks.ROOT, {}, paths, options)
        self.assertEqual(status, 5)
        self.assertIn("No backend tests ran", error.getvalue())
        run.assert_called_once_with(
            ["test-python", checks.__file__, "--run-pytest-session", *options, "--", *paths],
            cwd=checks.ROOT, env={"PYTHONPATH": str(checks.ROOT)},
        )

    @unittest.skipUnless(importlib.util.find_spec("pytest") and importlib.util.find_spec("xdist"),
                         "pytest and pytest-xdist are required in the backend environment")
    def test_a_test_imports_from_backend_only_as_in_ci(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            backend = root / "backend"
            backend.mkdir()
            (root / "at_the_root.py").write_text("")
            (backend / "in_backend.py").write_text("")
            (backend / "pytest.ini").write_text("[pytest]\n")
            (backend / "test_path.py").write_text(
                "from importlib.util import find_spec\n\n"
                "def test_path():\n"
                "    assert find_spec('in_backend')\n"
                "    assert not find_spec('at_the_root'), 'the repository root is on the path'\n"
                "    assert not find_spec('run_disposable_checks'), 'the folder of the runner is on the path'\n"
                "    assert not find_spec('select_backend_tests'), 'what the runner imported can be imported'\n"
            )
            env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="", PYTEST_PLUGINS="",
                       PYTHONPATH=os.pathsep.join(map(str, (backend, root))))
            for case, options in (("one process", []), ("parallel workers", ["-p", "xdist.plugin", "-n", "2"])):
                with self.subTest(case), contextlib.redirect_stderr(io.StringIO()):
                    log = root / "output.txt"
                    with log.open("w") as output, mock.patch.object(
                        checks.subprocess, "run", functools.partial(subprocess.run, stdout=output, stderr=output)
                    ):
                        status = checks.run_pytest(sys.executable, backend, env, ["test_path.py"], options)
                    self.assertEqual(status, 0, log.read_text())

    @unittest.skipUnless(importlib.util.find_spec("pytest"), "pytest is required in the backend environment")
    def test_pytest_terminal_counts_include_pass_and_teardown_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test outcomes.py"
            path.write_text(
                "import pytest\n\n"
                "@pytest.fixture\n"
                "def resource():\n    yield\n    raise RuntimeError('teardown error')\n\n"
                "def test_teardown(resource):\n    pass\n\n"
                "def test_pass():\n    pass\n\n"
                "def test_fail():\n    assert False\n\n"
                "@pytest.mark.skip(reason='fixture')\ndef test_skip():\n    pass\n"
            )
            env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="", PYTEST_PLUGINS="")
            for expression, status, counts in (
                ("teardown", 1, "1 passed, 0 failed, 0 skipped, 1 error"),
                ("pass or fail or skip", 1, "1 passed, 1 failed, 1 skipped, 0 errors"),
                ("matches_nothing", 5, "0 passed, 0 failed, 0 skipped, 0 errors"),
            ):
                with self.subTest(expression=expression):
                    result = subprocess.run(
                        [sys.executable, checks.__file__, "--run-pytest-session", "-q", "-k", expression, "--", path.name],
                        cwd=directory, env=env, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                    self.assertIn(f"pytest results: {counts}", result.stdout)

    @unittest.skipUnless(importlib.util.find_spec("pytest") and importlib.util.find_spec("xdist"),
                         "pytest and pytest-xdist are required in the backend environment")
    def test_a_run_says_when_no_test_or_no_postgresql_test_ran(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pytest.ini").write_text("[pytest]\naddopts = -ra --strict-markers\nmarkers = postgresql: server\n")
            # Stands in for Psycopg: the server answers every address but "closed".
            (root / "psycopg.py").write_text(
                "def answer(address):\n"
                "    if address == 'closed':\n"
                "        raise OSError('connection refused')\n\n"
                "class Connection:\n"
                "    @classmethod\n"
                "    def connect(cls, address):\n"
                "        answer(address)\n"
                "        return cls()\n\n"
                "class AsyncConnection:\n"
                "    @classmethod\n"
                "    async def connect(cls, address):\n"
                "        answer(address)\n"
                "        return cls()\n\n"
                "connect = Connection.connect\n"
            )
            (root / "test_dialects.py").write_text(
                "import asyncio\nimport os\nimport psycopg\nimport pytest\n\n"
                "def server():\n"
                "    return os.environ.get('POSTGRES_ADMIN_URL') or pytest.skip('no server')\n\n"
                "def test_plain():\n    pass\n\n"
                "@pytest.mark.postgresql\n"
                "def test_server():\n    psycopg.connect(server())\n\n"
                "@pytest.mark.postgresql\n"
                "def test_server_async():\n    asyncio.run(psycopg.AsyncConnection.connect(server()))\n\n"
                "@pytest.fixture\n"
                "def connection():\n    return psycopg.Connection.connect(server())\n\n"
                "@pytest.mark.postgresql\n"
                "def test_server_fails(connection):\n    assert False\n\n"
                "@pytest.mark.postgresql\n"
                "def test_mislabelled():\n    pass\n\n"
                "def test_own_address():\n    psycopg.connect('elsewhere')\n\n"
                "@pytest.mark.xfail\n"
                "def test_known_defect():\n    assert False\n"
            )
            env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="", PYTEST_PLUGINS="")
            env["PYTHONPATH"] = os.pathsep.join(filter(None, (str(root), env.get("PYTHONPATH"))))
            env.pop("POSTGRES_ADMIN_URL", None)
            empty, server, closed = (dict(env, POSTGRES_ADMIN_URL=address) for address in ("", "server", "closed"))
            parallel = ["-p", "xdist.plugin", "-n", "2"]
            usual = ["-k", "not fails and not mislabelled and not own_address"]
            none_ran = "No backend tests ran: each one was skipped or only listed."
            unset = "PostgreSQL NOT covered: no PostgreSQL test ran ({} skipped, POSTGRES_ADMIN_URL is not set)"
            unopened = "PostgreSQL NOT covered: no PostgreSQL test ran (0 skipped)"

            def marked_only(*names):
                heading = f"Marked postgresql, but opened no PostgreSQL database: {len(names)}"
                return [heading, *(f"  test_dialects.py::{name}" for name in names)]

            for case, environment, options, status, notes in (
                ("skipped without a server", env, usual, 0, [unset.format(2)]),
                ("empty address", empty, usual, 0, [unset.format(2)]),
                ("skipped by parallel workers", env, [*usual, *parallel], 0, [unset.format(2)]),
                ("only skipped tests", env, ["-k", "test_server"], 0, [none_ran, unset.format(3)]),
                ("only listed tests", env, ["--collect-only"], 0, [none_ran, unset.format(0)]),
                ("deselected", env, ["-m", "not postgresql"], 0, [unset.format(0)]),
                ("an expected failure ran", env, ["-k", "known"], 0, [unset.format(0)]),
                ("no match", env, ["-k", "nothing"], 5, [unset.format(0)]),
                ("marked, passes without a server", env, ["-k", "mislabelled"], 0,
                 [unset.format(0), *marked_only("test_mislabelled")]),
                ("opens a database, no address set", env, ["-k", "own_address"], 0, [unset.format(0)]),
                ("server", server, usual, 0, ["PostgreSQL tests: 2 ran, 0 skipped"]),
                ("server and parallel workers", server, [*usual, *parallel], 0, ["PostgreSQL tests: 2 ran, 0 skipped"]),
                ("failed tests ran too", server, ["-k", "test_server"], 1, ["PostgreSQL tests: 3 ran, 0 skipped"]),
                ("server but deselected", server, ["-m", "not postgresql"], 0,
                 ["PostgreSQL tests: 1 ran, 0 skipped"]),
                ("marked, never opens the database", server, ["-k", "mislabelled or plain"], 0,
                 [unopened, *marked_only("test_mislabelled")]),
                ("server does not answer", closed, ["-k", "test_server"], 1,
                 [unopened, *marked_only("test_server", "test_server_async")]),
            ):
                with self.subTest(case):
                    result = subprocess.run(
                        [sys.executable, checks.__file__, "--run-pytest-session", "-q", *options, "--",
                         "test_dialects.py"],
                        cwd=root, env=environment, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                    lines = result.stdout.splitlines()
                    counted = next(i for i, line in enumerate(lines) if line.startswith("pytest results:"))
                    self.assertEqual(lines[counted + 1:], notes, result.stdout)

    @unittest.skipUnless(importlib.util.find_spec("pytest"), "pytest is required in the backend environment")
    def test_disabled_pytest_terminal_never_returns_success_without_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "pytest.ini").write_text("[pytest]\naddopts = -ra --strict-markers\n")
            path = root / "test outcomes.py"
            path.write_text("def test_pass():\n    pass\n\ndef test_fail():\n    assert False\n")
            env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="", PYTEST_PLUGINS="")
            for options, status, message in (
                ([], 4, "unrecognized arguments: -ra"),
                (["-o", "addopts=", "-k", "pass"], 2, "pytest terminal counts are unavailable"),
                (["-o", "addopts=", "-k", "fail"], 1, "pytest terminal counts are unavailable"),
            ):
                with self.subTest(options=options):
                    result = subprocess.run(
                        [sys.executable, checks.__file__, "--run-pytest-session", "-p", "no:terminal",
                         *options, "--", path.name],
                        cwd=root, env=env, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                    self.assertIn(message, result.stderr)

    def test_empty_helper_discovery_fails(self):
        output = io.StringIO()
        with mock.patch.object(checks.unittest.defaultTestLoader, "discover", return_value=unittest.TestSuite()), \
             contextlib.redirect_stderr(output):
            self.assertEqual(checks.run_helpers(), 5)
        self.assertIn("No CI helper tests discovered", output.getvalue())
