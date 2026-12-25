#!/usr/bin/env python3
"""Run a small, fixed set of backend tests that reports shared breakage early.

CI runs this inside one job while the database shards run the whole suite. The
set is an addition to the suite, never a replacement for any part of it: a
broken permission matrix or a migration run that takes over the application's
logging shows within minutes instead of at the end of a shard.

``EARLY_SIGNAL`` names whole test files and, for each, the tests that carry the
signal; ``MINIMUM_CASES`` states how many cases must run on each database path.
The run fails when a named file or test disappears, when a file collects
nothing, when a case is skipped and when fewer cases run than the minimum.
PostgreSQL cases run too, so ``POSTGRES_ADMIN_URL`` must name a disposable
local server.

The numbers do not see everything. A case that only claims to run on PostgreSQL
counts as one that does. A removed ``EARLY_SIGNAL`` entry, a lost parameter or a
lost case passes when cases added since the numbers were set make up for it, or
when a number is lowered with it.
"""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from run_disposable_checks import SHARD_WORKERS, runtime_environment, validate_admin_url


ROOT = Path(__file__).resolve().parents[2]

# Test files relative to backend/, each with the test functions it must still hold.
EARLY_SIGNAL = {
    # every agent write route asks for a write scope before it reads the request
    "tests/test_agent_write_route_authority.py": (
        "test_every_agent_write_route_checks_authority_before_its_body",
        "test_an_agent_without_the_scope_gets_403_on_every_agent_write_route_whatever_the_body",
    ),
    # every listed admin read, with and without the read scope, and no write
    "tests/test_agent_admin_read.py": (
        "test_an_agent_with_the_scope_reads_every_listed_route_and_without_it_is_refused",
        "test_the_scope_never_satisfies_a_write",
    ),
    # every admin route class against each kind of credential
    "tests/test_workspace_admin_authority.py": (
        "test_non_admin_sessions_are_refused_every_admin_route",
        "test_read_only_admin_session_reads_but_never_writes",
    ),
    # sensitive writes need a fresh sign-in
    "tests/test_admin_step_up.py": (
        "test_sensitive_writes_need_a_fresh_sign_in_that_lasts_a_fixed_time",
    ),
    # an agent key with only read scopes may not write outside /agent
    "tests/test_support_authority.py": (
        "test_one_client_switches_authority_per_call_and_the_real_checks_decide",
    ),
    # project roles, scoped reads and command denials in managed access
    "tests/test_managed_authority.py": (
        "test_scoped_nonmanager_deletion_is_denied_without_domain_changes",
        "test_execution_actor_cannot_accept_via_ordinary_status_route",
        "test_viewer_denials_cover_alternate_commands_and_private_reads",
    ),
    # agent keys in trusted-local access, the default deployment
    "tests/test_trusted_local_agent_authority.py": (
        "test_agent_keys_keep_reads_and_lose_availability_management_over_http",
    ),
    # every MCP tool that writes or removes needs a mutating scope
    "tests/test_runtime_boundaries.py": (
        "test_every_write_annotated_mcp_tool_requires_a_mutating_scope",
    ),
    # an in-process migration leaves the application's logging alone
    "tests/migrations/test_migration_logging.py": (
        "test_upgrade_preserves_configured_logging",
        "test_repeated_upgrades_keep_console_logging_safe",
    ),
}

# The fewest cases that must run on each database path. A case with the
# ``postgresql`` marker is on that path, every other case on the ``sqlite`` path.
# More cases pass, so an added test needs no change here.
MINIMUM_CASES = {"sqlite": 245, "postgresql": 147}


def problems(required, collected, skipped, minimum, ran):
    """Return why a run is not a complete signal; empty when it is one.

    ``collected`` holds the node IDs that were collected or reported, ``skipped``
    those that did not check anything. ``ran`` maps each case whose body ran to
    its database path, and ``minimum`` states how many each path needs.
    """
    counts = Counter(ran.values())
    found = [f"{path}: {counts[path]} cases ran, the minimum is {least}"
             for path, least in minimum.items() if counts[path] < least]
    for file, names in required.items():
        cases = [node.partition("::")[2] for node in collected if node.partition("::")[0] == file]
        if not cases:
            found.append(f"{file} collected no test")
            continue
        functions = {case.partition("[")[0] for case in cases}
        found.extend(f"{file}::{name} was not collected" for name in names if name not in functions)
    found.extend(f"{node} was skipped" for node in sorted(skipped))
    return found


class Guard:
    """Fail the session when a named test is missing, a case is skipped or too few ran."""

    def __init__(self, required, minimum):
        self.required = required
        self.minimum = minimum
        self.collected = set()
        self.skipped = set()
        self.ran = {}

    def pytest_collection_finish(self, session):
        # Under pytest-xdist the workers collect, so this stays empty there and
        # the reports below name the cases.
        self.collected.update(item.nodeid for item in session.items)

    def pytest_runtest_logreport(self, report):
        self.collected.add(report.nodeid)
        if report.skipped:
            self.skipped.add(report.nodeid)
        elif report.when == "call":
            # A report carries the case's markers as keywords, also from a worker.
            self.ran[report.nodeid] = "postgresql" if "postgresql" in report.keywords else "sqlite"

    def pytest_sessionfinish(self, session):
        found = problems(self.required, self.collected, self.skipped, self.minimum, self.ran)
        counts = Counter(self.ran.values())
        if self.minimum:
            print("\nEarly signal cases run:", ", ".join(f"{counts[path]} {path}" for path in self.minimum), flush=True)
        if not found:
            return
        print("\nThe early signal is incomplete:", *found, sep="\n  ", file=sys.stderr, flush=True)
        if session.exitstatus == 0:
            session.exitstatus = 1


def run_session(expected, args):
    import pytest

    return int(pytest.main(args, plugins=[Guard(*json.loads(expected))]))


def run(root, required, *, minimum=None, collect_only=False, timeout=300, output=None):
    """Run ``required`` from ``root``/backend in an isolated environment.

    ``output`` receives what pytest prints; by default it goes to the console.
    """
    backend = Path(root) / "backend"
    missing = [file for file in required if not (backend / file).is_file()]
    if missing:
        print("The early signal names missing files:", *missing, sep="\n  ", file=output or sys.stderr)
        return 1
    env = runtime_environment()
    if not collect_only:
        try:
            validate_admin_url(env.get("POSTGRES_ADMIN_URL", ""))
        except ValueError as exc:
            print(exc, file=output or sys.stderr)
            return 2
    with tempfile.TemporaryDirectory(prefix="workchord-early-signal-") as temp:
        scratch = Path(temp)
        env.update(
            WORKCHORD_AUTH_MODE="trusted_local", DEPLOYMENT_ENVIRONMENT="test", DATABASE_SSL_MODE="disable",
            DATABASE_URL=f"sqlite+aiosqlite:///{scratch / 'workchord_test_import.db'}",
            PYTHONPATH=str(backend), PYTHONPYCACHEPREFIX=str(scratch / "pycache"),
        )
        workers = min(SHARD_WORKERS["postgresql"], os.cpu_count() or 1)
        mode = ["--collect-only"] if collect_only else ["-n", str(workers), "--dist", "worksteal"]
        # A collection runs no case, so there is nothing to count.
        expected = [required, {} if collect_only else minimum or {}]
        command = [sys.executable, str(Path(__file__).resolve()), "--session", json.dumps(expected),
                   "-q", "-o", f"cache_dir={scratch / 'pytest-cache'}", *mode, *required]
        try:
            return subprocess.run(command, cwd=backend, env=env, timeout=timeout, stdout=output,
                                  stderr=subprocess.STDOUT if output else None).returncode
        except subprocess.TimeoutExpired:
            print(f"The early signal did not finish within {timeout} seconds.", file=output or sys.stderr)
            return 1


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--session"]:
        return run_session(argv[1], argv[2:])
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--collect-only", action="store_true", help="only check that the named tests exist")
    args = parser.parse_args(argv)
    return run(ROOT, EARLY_SIGNAL, minimum=MINIMUM_CASES, collect_only=args.collect_only)


if __name__ == "__main__":
    raise SystemExit(main())
