"""Partition a fully collected, marker-selected database lane by whole file."""

from collections import Counter
import hashlib
import json
from pathlib import Path

import pytest


# Sized so each half stays well inside the job budget on the slower database.
HEAVY_FILES = {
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
    # The shard check compares every executed case with the plan, so it needs
    # the whole shard in one process.
    if getattr(config.option, "numprocesses", None):
        raise pytest.UsageError("--database-shard runs in one process; drop -n")
    config.pluginmanager.register(DatabaseShard(config.option.database_shard, config.option.shard_manifest))


class DatabaseShard:
    def __init__(self, name, output):
        self.name = name
        self.output = output
        self.plan = {"heavy": [], "rest": []}
        self.finished = []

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

    def pytest_runtest_logfinish(self, nodeid):
        self.finished.append(nodeid)

    def pytest_sessionfinish(self, session, exitstatus):
        if exitstatus != pytest.ExitCode.OK:
            return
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
