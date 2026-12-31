"""Partition a fully collected, marker-selected database lane by whole file.

With pytest-xdist every worker collects the whole lane, plans the same
partition and reports its plan to the controller. The controller requires equal
plans and compares them with every case the workers finished, so a parallel
shard proves the same coverage as a serial one. A test marked ``runs_alone``
never overlaps a test of another worker.
"""

from collections import Counter
from contextlib import contextmanager
import fcntl
import hashlib
import json
from pathlib import Path
import tempfile

import pytest


# Chosen so that both halves take about the same time, well inside the job budget on the slower database.
# A file named here must exist: the CI helper tests fail otherwise.
HEAVY_FILES = {
    "test_live_attempt_updates.py",
    "test_iteration_supervisor.py",
    "test_supervised_shadow_rework.py",
    "test_execution_planning_window.py",
    "test_iteration_dispatch.py",
    "test_iteration_review.py",
    "test_planning_only_edit_fence.py",
}


def pytest_addoption(parser):
    parser.addoption("--database-shard", choices=("heavy", "rest"))
    parser.addoption("--shard-manifest", type=Path)


def pytest_configure(config):
    shard = DatabaseShard(config.option.database_shard, config.option.shard_manifest)
    config.pluginmanager.register(shard)
    if hasattr(config, "workerinput"):
        shard.role = "worker"
        config.pluginmanager.register(TurnTaking(config.workerinput["testrunuid"]))
    elif getattr(config.option, "numprocesses", None):
        shard.role = "controller"
        config.pluginmanager.register(WorkerPlans(shard))


@contextmanager
def locked(file, mode):
    fcntl.flock(file, mode)
    try:
        yield
    finally:
        fcntl.flock(file, fcntl.LOCK_UN)


class TurnTaking:
    """Let the workers of one run share the machine, except during a ``runs_alone`` test."""

    def __init__(self, run_id):
        base = Path(tempfile.gettempdir()) / f"shard-turns-{run_id}"
        self.gate = open(f"{base}-gate", "w")
        self.floor = open(f"{base}-floor", "w")

    @pytest.hookimpl(hookwrapper=True, tryfirst=True)
    def pytest_runtest_protocol(self, item):
        if item.get_closest_marker("runs_alone"):
            # Holding the gate stops new tests from starting while the running ones finish.
            with locked(self.gate, fcntl.LOCK_EX), locked(self.floor, fcntl.LOCK_EX):
                yield
        else:
            with locked(self.gate, fcntl.LOCK_EX):
                fcntl.flock(self.floor, fcntl.LOCK_SH)
            try:
                yield
            finally:
                fcntl.flock(self.floor, fcntl.LOCK_UN)

    def pytest_unconfigure(self):
        for file in (self.gate, self.floor):
            file.close()
            Path(file.name).unlink(missing_ok=True)


class WorkerPlans:
    """Collect the plan of each worker; registered only when pytest-xdist runs workers."""

    def __init__(self, shard):
        self.shard = shard

    def pytest_testnodedown(self, node, error):
        self.shard.worker_plans.append(getattr(node, "workeroutput", {}).get("database_shard_plan"))


class DatabaseShard:
    def __init__(self, name, output):
        self.name = name
        self.output = output
        self.plan = {"heavy": [], "rest": []}
        self.finished = []
        self.role = "serial"
        self.worker_plans = []

    @pytest.hookimpl(hookwrapper=True, tryfirst=True)
    def pytest_collection_modifyitems(self, config, items):
        # Partition after ordinary marker selection and all other collection hooks.
        yield
        root = Path(__file__).resolve().parents[1]
        keep, omit = [], []
        for item in items:
            group = "heavy" if item.path.relative_to(root).as_posix() in HEAVY_FILES else "rest"
            self.plan[group].append(item.nodeid)
            (keep if group == self.name else omit).append(item)
        config.hook.pytest_deselected(items=omit)
        items[:] = keep
        if self.role == "worker":
            config.workeroutput["database_shard_plan"] = self.plan

    def pytest_runtest_logfinish(self, nodeid):
        self.finished.append(nodeid)

    def pytest_sessionfinish(self, session, exitstatus):
        if exitstatus != pytest.ExitCode.OK or self.role == "worker":
            return
        if self.role == "controller":
            if not self.worker_plans or not all(plan and plan == self.worker_plans[0] for plan in self.worker_plans):
                raise pytest.UsageError("Workers planned different database shards")
            self.plan = self.worker_plans[0]
        expected = self.plan[self.name]
        if not expected or len(set(expected)) != len(expected) or Counter(expected) != Counter(self.finished):
            raise pytest.UsageError("Executed database cases differ from the selected shard")
        partition = {name: sorted(nodes) for name, nodes in self.plan.items()}
        data = json.dumps(partition, sort_keys=True, separators=(",", ":")).encode()
        self.output.write_text(json.dumps({
            "shard": self.name,
            "inventory_sha256": hashlib.sha256(data).hexdigest(),
            "nodeids": sorted(self.finished),
        }) + "\n")
