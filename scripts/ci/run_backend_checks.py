"""Run local checks against the candidate using the frozen backend environment."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time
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
    helpers = modes.add_parser("helpers", help="discover and run scripts/ci/tests with backend dependencies")
    runner = modes.add_parser("runner", help="run the checkout's run_disposable_checks.py with the options after --")
    for mode in (explicit, selected, helpers, runner):
        mode.add_argument("--checkout", type=Path, help="run this checkout instead of the one that holds this file")
        mode.add_argument("--evidence", type=Path, required=mode is runner,
                          help="new folder outside the checkout for the reports and a record of commit and platform")
    for name in ("plan", "compare"):
        modes.add_parser(name, help=f"check_plan.py {name}; see --help after it", add_help=False)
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


def run_helpers(counts_file=None):
    suite = unittest.defaultTestLoader.discover("scripts/ci/tests")
    if not suite.countTestCases():
        print("No CI helper tests discovered in scripts/ci/tests.", file=sys.stderr)
        return 5
    result = unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult).run(suite)
    print(f"unittest results: {result.passed} passed, {len(result.failures)} failed, "
          f"{len(result.skipped)} skipped, {len(result.errors)} errors, "
          f"{len(result.expectedFailures)} expected failures, {len(result.unexpectedSuccesses)} unexpected successes",
          flush=True)
    if counts_file:
        Path(counts_file).write_text(json.dumps({
            "passed": result.passed + len(result.expectedFailures), "skipped": len(result.skipped),
            "failed": len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)}))
    return 0 if result.wasSuccessful() else 1


def this_platform():
    return f"{platform.system()}/{platform.machine()}"


def present_tools(env):
    return {"POSTGRES_ADMIN_URL": bool(env.get("POSTGRES_ADMIN_URL")),
            **{name: bool(shutil.which(name, path=env.get("PATH", os.defpath))) for name in ("docker", "node")}}


def narrowing(paths, options, env):
    """What can keep a test of a listed file from running. The number of workers cannot."""
    found, options = [path for path in paths if "::" in path], list(options)
    while options:
        option = options.pop(0)
        if option in ("-n", "--numprocesses"):
            options[:1] = []
        elif not option.startswith(("-n", "--numprocesses=")):
            found.append(option)
    if env.get("PYTEST_ADDOPTS"):
        found.append(f"PYTEST_ADDOPTS={env['PYTEST_ADDOPTS']}")
    return found


def clean(root):
    return not git(root, "status", "--porcelain", "--untracked-files=all")


def recorded(root, args, options, paths, env, run):
    """Run ``run`` and write where, on what and how it ran, with a digest of every report it left."""
    record = {"record_version": 1, "command": args.mode, "system": platform.system(), "machine": platform.machine(),
              "revision": git(root, "rev-parse", "HEAD"), "clean_before": clean(root), "options": options, "files": paths,
              "narrowed": narrowing(paths, options, env) if args.mode in ("pytest", "selected") else [],
              "tools": present_tools(env)}
    started = time.monotonic()
    status = run()
    counts = args.evidence / "helpers.json"
    record.update(exit_status=status, seconds=round(time.monotonic() - started, 1), clean_after=clean(root),
                  counts=json.loads(counts.read_text()) if counts.is_file() else None,
                  artifacts={str(path.relative_to(args.evidence)): hashlib.sha256(path.read_bytes()).hexdigest()
                             for path in sorted(args.evidence.rglob("*")) if path.is_file()})
    (args.evidence / "native.json").write_text(json.dumps(record, indent=1) + "\n")
    return status


def prepare_environment(backend, root, scratch):
    """Install the backend of ``root`` from its frozen lockfile. Return its Python and the variables for a run."""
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
    return python, env


def run_check_plan(argv):
    """Run check_plan.py of this checkout in its own backend environment, from the caller's folder."""
    with tempfile.TemporaryDirectory(prefix="workchord-check-plan-") as temp:
        python, env = prepare_environment(ROOT / "backend", ROOT, Path(temp).resolve())
        return exit_status(subprocess.run([python, ROOT / "scripts/ci/check_plan.py", *argv], env=env).returncode)


def run_checks(root, args, options):
    backend = root / "backend"
    head = git(root, "rev-parse", "--verify", "HEAD^{commit}")
    state = "with local changes" if git(root, "status", "--porcelain") else "clean"
    print(f"Candidate checkout: {root}\nCandidate HEAD: {head} ({state})\nTooling Python: {sys.executable}", flush=True)
    if args.mode == "helpers":
        if not shutil.which("node"):
            raise CheckError("Node.js is required on PATH for the CI helper tests.")
    paths = []
    if args.mode in ("pytest", "selected"):
        paths = selected_paths(root, args.base, head) if args.mode == "selected" else args.paths
        check_paths(backend, paths)

    if args.evidence:
        args.evidence = args.evidence.resolve()
        if args.evidence.is_relative_to(root) or (args.evidence.exists() and any(args.evidence.iterdir())):
            raise CheckError(f"--evidence needs a new folder outside the checkout: {args.evidence}")
        args.evidence.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="workchord-backend-checks-") as temp:
        python, env = prepare_environment(backend, root, Path(temp).resolve())
        if args.mode == "helpers":
            counts = [str(args.evidence / "helpers.json")] if args.evidence else []
            command = [python, __file__, "--discover-ci-helpers", *counts]
        elif args.mode == "runner":
            command = [python, root / "scripts/ci/run_disposable_checks.py", *options, "--output", args.evidence / "runner"]
        else:
            report = [f"--junitxml={args.evidence / 'backend.xml'}"] if args.evidence else []

        def run():
            if args.mode in ("helpers", "runner"):
                return exit_status(subprocess.run(command, cwd=root, env=env).returncode)
            return run_pytest(python, backend, env, paths, [*options, *report])

        return recorded(root, args, options, paths, env, run) if args.evidence else run()


def main(argv):
    if argv[:1] == ["--discover-ci-helpers"]:
        return run_helpers(*argv[1:])
    if argv[:1] == ["--run-pytest-session"]:
        return run_pytest_session(argv[1:])
    try:
        if argv[:1] in (["plan"], ["compare"]):
            return run_check_plan(argv)
        args, options = parse_args(argv)
        return run_checks(args.checkout.resolve() if args.checkout else ROOT, args, options)
    except CheckError as exc:
        print(exc, file=sys.stderr)
        return exc.status
    except OSError as exc:
        print(f"Could not set up or start the backend check: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
