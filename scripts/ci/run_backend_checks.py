"""Run local checks against the candidate using the frozen backend environment."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from select_backend_tests import select


ROOT = Path(__file__).resolve().parents[2]


class CheckError(Exception):
    def __init__(self, message, status=2):
        super().__init__(message)
        self.status = status


def git(root, *args):
    result = subprocess.run(
        ["git", "--no-optional-locks", *args], cwd=root, capture_output=True, text=True, errors="surrogateescape"
    )
    if result.returncode:
        raise CheckError(f"git {args[0]} failed: {result.stderr.strip() or 'no result'}")
    return result.stdout.strip()


def selected_paths(root, base_ref, head):
    try:
        base_commit = git(root, "rev-parse", "--verify", "--end-of-options", f"{base_ref}^{{commit}}")
        base = git(root, "merge-base", base_commit, head)
    except CheckError as exc:
        raise CheckError(
            f"Cannot find a merge base for {base_ref!r} and the candidate HEAD. "
            f"Fetch the base and shared history, or pass --base REF. {exc}"
        ) from exc
    if not git(root, "diff", "--name-only", "-z", base, head, "--"):
        raise CheckError(f"No backend tests selected: no committed changes since {base}.", 5)

    selection = select(root, base, head)
    mode = selection["mode"]
    reasons = selection["reasons"]
    print(f"Backend selection from {base}: {mode} ({', '.join(reasons)})", flush=True)
    if mode == "full":
        return ["tests"]
    paths = selection["tests"]
    if not paths:
        raise CheckError("No backend tests selected.", 5)
    return [path.removeprefix("backend/") for path in paths]


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    explicit = modes.add_parser("pytest", help="run explicit paths relative to backend/")
    explicit.add_argument("paths", nargs="+", help="test paths or node IDs; quote paths with spaces")
    selected = modes.add_parser("selected", help="run the committed candidate's backend test selection")
    selected.add_argument("--base", default="refs/remotes/origin/main", help="comparison ref (default: origin/main)")
    modes.add_parser("helpers", help="discover and run scripts/ci/tests with backend dependencies")
    parser.epilog = "Pass pytest options after -- as in `pytest tests/test_example.py -- -n 4`."

    options = []
    if "--" in argv:
        separator = argv.index("--")
        argv, options = argv[:separator], argv[separator + 1:]
    args = parser.parse_args(argv)
    if args.mode == "helpers" and options:
        parser.error("helpers takes no pytest options")
    return args, options


def check_paths(backend, paths):
    for path in paths:
        filename = path.partition("::")[0]
        target = (backend / filename).resolve()
        if not filename or not target.is_relative_to(backend) or not target.exists():
            raise CheckError(f"Test path {path!r} must exist inside the candidate backend directory: {backend}")


def exit_status(returncode):
    return returncode if returncode >= 0 else 128 - returncode


def run_pytest(python, backend, env, paths, options):
    # CI's test lanes put only backend/ on the path. With more here, a test passes locally and cannot import in CI.
    env = {**env, "PYTHONPATH": str(backend)}
    status = exit_status(subprocess.run(
        [python, __file__, "--run-pytest-session", *options, "--", *paths],
        cwd=backend, env=env,
    ).returncode)
    if status == 5:
        print("No backend tests ran.", file=sys.stderr)
    return status


def coverage_notes(stats, succeeded, postgresql_url):
    """Say what the counts alone do not: that no test ran, and whether PostgreSQL tests did."""
    # Imported here: pytest loads the plugin itself first, and warns when a plugin was imported before it.
    from postgresql_usage import OPENED

    ran = [report for key in ("passed", "failed", "xfailed", "xpassed") for report in stats.get(key, ())]
    if succeeded and not ran:
        yield "No backend tests ran: each one was skipped or only listed."
    # Reports carry marker names as keywords and what the test opened as properties, also from pytest-xdist workers.
    on_postgresql, marked_only = 0, []
    for report in ran:
        if postgresql_url and (OPENED, True) in getattr(report, "user_properties", ()):
            on_postgresql += 1
        elif "postgresql" in getattr(report, "keywords", {}):
            marked_only.append(report.nodeid)
    skipped = sum("postgresql" in getattr(report, "keywords", {}) for report in stats.get("skipped", ()))
    if on_postgresql:
        yield f"PostgreSQL tests: {on_postgresql} ran, {skipped} skipped"
    else:
        reason = "" if postgresql_url else ", POSTGRES_ADMIN_URL is not set"
        yield f"PostgreSQL NOT covered: no PostgreSQL test ran ({skipped} skipped{reason})"
    if marked_only:
        yield f"Marked postgresql, but opened no PostgreSQL database: {len(marked_only)}"
        yield from (f"  {nodeid}" for nodeid in marked_only[:5])
        if len(marked_only) > 5:
            yield f"  and {len(marked_only) - 5} more"


def run_pytest_session(args):
    # Python put this file's folder on the path, and CI's lanes have no test that sees it. Only the plugin's folder stays.
    here = Path(__file__).resolve().parent
    sys.path[:] = [str(here / "session_plugins") if Path(entry or ".").resolve() == here else entry for entry in sys.path]
    # Already imported by this file, so a test would find it without the folder.
    sys.modules.pop("select_backend_tests", None)
    try:
        import pytest
    except ImportError as exc:
        print(f"Could not import pytest in the isolated backend environment: {exc}", file=sys.stderr)
        return 1

    class Report:
        terminal = None
        collected = None

        def pytest_sessionfinish(self, session):
            self.terminal = session.config.pluginmanager.get_plugin("terminalreporter")
            self.collected = session.testscollected

    report = Report()
    status = pytest.main(["-p", "postgresql_usage", *args], plugins=[report])
    if report.terminal is not None:
        # Terminal stats record passing calls and teardown errors independently.
        stats = report.terminal.stats
        passed, failed, skipped, errors = (len(stats.get(key, ())) for key in ("passed", "failed", "skipped", "error"))
        error_label = "error" if errors == 1 else "errors"
        print(f"pytest results: {passed} passed, {failed} failed, {skipped} skipped, {errors} {error_label}", flush=True)
        succeeded = status == pytest.ExitCode.OK and report.collected != 0
        for note in coverage_notes(stats, succeeded, os.environ.get("POSTGRES_ADMIN_URL")):
            print(note, flush=True)
    elif report.collected is not None or status == pytest.ExitCode.OK:
        print("pytest terminal counts are unavailable. Enable the terminal reporter for counts.", file=sys.stderr)
    if status == pytest.ExitCode.OK:
        if report.collected == 0:
            return pytest.ExitCode.NO_TESTS_COLLECTED
        if report.terminal is None:
            return 2
    return status


class HelperTestResult(unittest.TextTestResult):
    passed = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed += 1


def run_helpers():
    suite = unittest.defaultTestLoader.discover("scripts/ci/tests")
    if not suite.countTestCases():
        print("No CI helper tests discovered in scripts/ci/tests.", file=sys.stderr)
        return 5
    result = unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult).run(suite)
    print(f"unittest results: {result.passed} passed, {len(result.failures)} failed, "
          f"{len(result.skipped)} skipped, {len(result.errors)} errors, "
          f"{len(result.expectedFailures)} expected failures, {len(result.unexpectedSuccesses)} unexpected successes",
          flush=True)
    return 0 if result.wasSuccessful() else 1


def run_checks(root, args, options):
    backend = root / "backend"
    head = git(root, "rev-parse", "--verify", "HEAD^{commit}")
    state = "with local changes" if git(root, "status", "--porcelain") else "clean"
    print(f"Candidate checkout: {root}\nCandidate HEAD: {head} ({state})\nTooling Python: {sys.executable}", flush=True)
    if args.mode == "helpers":
        if not shutil.which("node"):
            raise CheckError("Node.js is required on PATH for the CI helper tests.")
    else:
        paths = selected_paths(root, args.base, head) if args.mode == "selected" else args.paths
        check_paths(backend, paths)

    with tempfile.TemporaryDirectory(prefix="workchord-backend-checks-") as temp:
        scratch = Path(temp).resolve()
        environment = scratch / "venv"
        env = os.environ.copy()
        env.pop("PYTHONHOME", None)
        env.update(UV_PROJECT_ENVIRONMENT=str(environment), PYTHONDONTWRITEBYTECODE="1",
                   PYTHONPATH=os.pathsep.join(map(str, (backend, root))))
        uv = Path(sys.executable).with_name("uv")
        profile = ["--frozen", "--all-extras", "--all-groups"]
        print(f"Backend environment: {environment} ({' '.join(profile)})", flush=True)
        setup = subprocess.run([uv, "sync", *profile], cwd=backend, env=env)
        if setup.returncode:
            raise CheckError(
                "Backend environment setup failed. See uv’s error above. Check that uv can find a Python version "
                "supported by backend/pyproject.toml. Check the candidate lockfile and access to its locked dependencies.",
                exit_status(setup.returncode),
            )

        python = environment / "bin" / "python"
        origin = subprocess.run(
            [python, "-IB", "-c", "import app; print(app.__file__)"],
            cwd=backend, env=env, capture_output=True, text=True,
        )
        if origin.returncode or Path(origin.stdout.strip()).resolve() != backend / "app" / "__init__.py":
            detail = origin.stderr.strip() or origin.stdout.strip() or "no import origin"
            raise CheckError(f"The isolated environment could not import the installed candidate backend. {detail}",
                             exit_status(origin.returncode) or 2)
        print(f"Installed backend source: {origin.stdout.strip()}", flush=True)
        env["PATH"] = os.pathsep.join((str(python.parent), env.get("PATH", os.defpath)))
        if args.mode == "helpers":
            return exit_status(subprocess.run(
                [python, __file__, "--discover-ci-helpers"], cwd=root, env=env,
            ).returncode)
        return run_pytest(python, backend, env, paths, options)


def main(argv):
    if argv == ["--discover-ci-helpers"]:
        return run_helpers()
    if argv[:1] == ["--run-pytest-session"]:
        return run_pytest_session(argv[1:])
    args, options = parse_args(argv)
    try:
        return run_checks(ROOT, args, options)
    except CheckError as exc:
        print(exc, file=sys.stderr)
        return exc.status
    except OSError as exc:
        print(f"Could not set up or start the backend check: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
