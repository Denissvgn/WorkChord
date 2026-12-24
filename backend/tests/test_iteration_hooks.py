"""Drive committed repository hooks through the installed CLI and local Git provider."""

import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys
import time

import pytest


CLI = Path(sys.executable).with_name("workchord-iteration")


def git(root, *args):
    return subprocess.check_output(
        ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
         "-c", "commit.gpgsign=false", "-C", str(root), *args], text=True).strip()


def commit(repo, message):
    git(repo, "add", ".")
    git(repo, "commit", "--allow-empty", "-qm", message)
    return git(repo, "rev-parse", "HEAD")


def hook(name, *, writer=None, ordered=False, after=(), timeout=5, image=None):
    section = (f'[hooks.{name}]\nargv = ["runtime", "check.py", "{name}", "one literal ; $argument"]\n'
               f'workdir = "src"\ninputs = ["src/check.py", "src/input"]\nlockfiles = ["deps.lock"]\n'
               f'timeout_seconds = {timeout}\nreceipt = "checks/{name}"\nafter = {json.dumps(after)}\n')
    if not writer:
        section += "reuse = true\n"
    if writer:
        section += f'writer = "{writer}"\nordered = {str(ordered).lower()}\n'
    if image:
        section += f'image = "{image}"\n'
    return section


SCRIPT = '''
import json
import os
from pathlib import Path
import subprocess
import sys
import time
root = Path(FIXTURE_DIR)
name = sys.argv[1]
assert sys.argv[2] == "one literal ; $argument"
assert Path.cwd().name == "src"
assert not ({"AGENT_API_KEY", "WORKCHORD_ADMIN_API_KEY", "GH_TOKEN", "SSH_AUTH_SOCK", "PYTHONPATH"} & os.environ.keys())
assert Path(os.environ["HOME"]).is_relative_to(root)
revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
def event(kind):
    with (root / "events").open("a") as out:
        out.write(json.dumps([name, revision, kind, time.time_ns(), str(Path.cwd())]) + "\\n")
event("start")
while (root / ("hold-" + name)).exists() and not (root / ("release-" + name)).exists():
    time.sleep(0.03)
if name == "broken" and not (root / "repaired").exists():
    sys.exit(7)
if name in ("interrupt", "timeout") and not (root / "repaired").exists():
    child = ("import fcntl, sys, time; from pathlib import Path; "
             "handle = open(sys.argv[1], 'a'); fcntl.flock(handle, fcntl.LOCK_EX); "
             "Path(sys.argv[2]).touch(); time.sleep(60)")
    subprocess.Popen([sys.executable, "-c", child, str(root / "child.lock"), str(root / "child")])
    time.sleep(60)
if name == "generate":
    Path("input").write_text("generated")
time.sleep(0.35)
print(Path("input").read_text())
event("end")
'''


class Fixture:
    def __init__(self, tmp, sections, *, slots=2):
        self.tmp = tmp
        self.root = tmp / "candidate"
        self.remote = tmp / "provider.git"
        self.host = tmp / "host.toml"
        self.events = tmp / "events"
        self.events.touch()
        self.root.mkdir()
        git(self.root, "init", "-qb", "trunk")
        git(tmp, "init", "-q", "--bare", str(self.remote))
        git(self.root, "remote", "add", "origin", str(self.remote))
        self.repo_policy = self.root / ".workchord/repository.toml"
        self.repo_policy.parent.mkdir()
        self.repo_policy.write_text(
            f'remote = "origin"\nremote_url = "{self.remote}"\nbase_branch = "trunk"\n'
            'authorized_stages = ["verify"]\n' + sections)
        (self.root / "src").mkdir()
        (self.root / "src/check.py").write_text(SCRIPT.replace("FIXTURE_DIR", repr(str(tmp))))
        (self.root / "src/input").write_text("source")
        (self.root / "deps.lock").write_text("dep=1")
        self.base = commit(self.root, "base")
        git(self.root, "push", "origin", "trunk:refs/heads/trunk")
        git(self.root, "switch", "--no-track", "-qc", "feature", "trunk")
        assert git(self.root, "status", "-sb") == "## feature"
        assert not git(self.root, "for-each-ref", "--format=%(upstream:short)", "refs/heads/feature")
        self.head = commit(self.root, "candidate")
        (tmp / "toolchain.lock").write_text("native runtime environment")
        self.host.write_text(
            f'target_url = "{self.remote}"\ntarget_branch = "trunk"\nauthorized_stages = ["verify"]\n'
            f'state_root = "{tmp / "state"}"\nevidence_root = "{tmp / "evidence"}"\nmax_jobs = {slots}\nqueue_timeout_seconds = 8\n'
            f'[tools]\nruntime = "{sys.executable}"\n[toolchain_probes]\nruntime = ["--version"]\n'
            f'[toolchain_files]\nruntime = ["{tmp / "toolchain.lock"}"]\n')

    def launch(self, *names, root=None, head=None, extra=()):
        argv = [str(CLI), "run-hooks", "--repository", str(root or self.root), "--host-profile", str(self.host),
                "--head", head or self.head, "--base-head", self.base, *extra]
        for name in names:
            argv += ["--hook", name]
        return subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                env={**os.environ, "AGENT_API_KEY": "fixture-role-value",
                                     "GH_TOKEN": "fixture-provider-value", "SSH_AUTH_SOCK": "fixture-socket"})

    def run(self, *names, code=0, **kwargs):
        return finish(self.launch(*names, **kwargs), code)

    def trace(self):
        return [json.loads(line) for line in self.events.read_text().splitlines()]

    def stack(self):
        following = self.tmp / "following"
        git(self.root, "worktree", "add", "--detach", str(following), self.head)
        return following, commit(following, "following candidate")


def finish(process, code=0):
    stdout, stderr = process.communicate(timeout=40)
    assert process.returncode == code, (stdout, stderr)
    return json.loads(stdout)["hooks"] if stdout else stderr


def wait_until(predicate):
    deadline = time.monotonic() + 12
    while not predicate():
        assert time.monotonic() < deadline, "timed out waiting for fixture process"
        time.sleep(0.03)


def record(row):
    return json.loads(Path(row["receipt"]).read_bytes())


def test_concurrent_candidates_respect_writers_stack_and_host_capacity(tmp_path):
    f = Fixture(tmp_path, hook("fast") + hook("lint") + hook("wiki", writer="wiki")
                + hook("migration", writer="database", ordered=True)
                + hook("final", writer="integration", ordered=True, after=["migration", "wiki"]))
    second, head = f.stack()
    order = json.dumps([f.head, head])
    with f.host.open("a") as out:
        out.write(f'[stack_order]\nmigration = {order}\nfinal = {order}\n')
    # Start the successor first. Its independent work can proceed immediately.
    successor = f.launch(root=second, head=head)
    wait_until(lambda: any(e[2] == "start" for e in f.trace()))
    first = f.run()
    later = finish(successor)
    trace = sorted(f.trace(), key=lambda e: e[3])
    active = set()
    peak = 0
    for name, sha, action, _, _ in trace:
        if action == "start":
            assert (name, sha) not in active
            if name in ("wiki", "migration", "final"):
                assert not any(job == name for job, _ in active)
            active.add((name, sha))
            peak = max(peak, len(active))
        else:
            active.remove((name, sha))
    assert not active and peak == 2
    for name in ("migration", "final"):
        assert [(e[1], e[2]) for e in trace if e[0] == name] == [
            (f.head, "start"), (f.head, "end"), (head, "start"), (head, "end")]
    for sha in (f.head, head):
        start = next(e[3] for e in trace if e[:3] == ["final", sha, "start"])
        assert all(e[3] < start for e in trace if e[0] in ("migration", "wiki") and e[1:3] == [sha, "end"])
    assert {e[4] for e in trace if e[0] == "wiki"} == {str(tmp_path / "state/checkouts/wiki/src")}
    for row in [*first.values(), *later.values()]:
        assert row["status"] == "passed"
        assert record(row)["resources"]["max_jobs"] == 2
        assert record(row)["resources"]["slot"] in (0, 1)
    assert f.run("migration")["migration"]["status"] == "reused"
    assert git(tmp_path / "state/checkouts/database", "rev-parse", "HEAD") == head
    replay = f.run("final", root=second, head=head)
    assert replay["migration"]["status"] == "reused"
    assert replay["final"]["status"] == "passed"
    assert replay["final"]["receipt"] != later["final"]["receipt"]
    assert record(later["final"])["status"] == "passed"


@pytest.mark.parametrize("how", ["timeout", "interrupt"])
def test_process_group_cleanup_and_writer_retry(tmp_path, how):
    f = Fixture(tmp_path, hook(how, writer="wiki", timeout=2))
    process = f.launch()
    wait_until(lambda: (tmp_path / "child").exists())
    if how == "interrupt":
        process.kill()
        process.communicate(timeout=3)
        assert process.returncode == -signal.SIGKILL
    else:
        result = finish(process, 2)
        assert record(result[how])["status"] == "timed_out"
    import fcntl

    def stopped():
        with (tmp_path / "child.lock").open() as handle:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return False
            return True

    wait_until(stopped)
    (tmp_path / "repaired").touch()
    assert f.run()[how]["status"] == "passed"
    receipts = [json.loads(p.read_bytes()) for p in (tmp_path / "evidence").rglob("receipt.json")]
    assert sorted(r["status"] for r in receipts) == sorted(["passed", "interrupted" if how == "interrupt" else "timed_out"])
    assert not list((tmp_path / "state/scratch").iterdir())


def test_exact_native_receipts_invalidation_and_failed_evidence(tmp_path):
    f = Fixture(tmp_path, hook("broken"))
    failed = f.run(code=2)["broken"]
    assert record(failed)["exit_code"] == 7
    (tmp_path / "repaired").touch()

    def run():
        row = f.run()["broken"]
        assert row["status"] == "passed"
        return record(row)["identity"]

    original = run()
    assert f.run()["broken"]["status"] == "reused"
    f.head = commit(f.root, "equal tree")
    same_tree = run()
    assert same_tree["head"] != original["head"] and same_tree["tree"] == original["tree"]
    (f.root / "deps.lock").write_text("dep=2")
    assert "clean checkout" in f.run(code=2)
    f.head = commit(f.root, "lockfile only")
    locked = run()
    assert locked["lockfiles"] != original["lockfiles"] and locked["inputs"] == original["inputs"]
    (f.root / "src/input").write_text("changed input")
    f.head = commit(f.root, "input only")
    changed = run()
    assert changed["inputs"] != locked["inputs"] and changed["lockfiles"] == locked["lockfiles"]
    (tmp_path / "toolchain.lock").write_text("updated environment")
    runtime = run()
    assert changed["head"] == runtime["head"] and changed["runtime"] != runtime["runtime"]
    assert runtime["runtime"]["version"].startswith("Python ")
    assert len(list((tmp_path / "evidence").rglob("receipt.json"))) == 6
    assert record(failed)["status"] == "failed"
    log = Path(f.run()["broken"]["receipt"]).with_name("command.log")
    log.write_text("damaged")
    assert "failed verification" in f.run(code=2)["broken"]["reason"]


def test_moved_target_and_dirty_shared_checkout_hold(tmp_path):
    f = Fixture(tmp_path, hook("generate", writer="wiki"))
    git(f.remote, "fetch", "-q", str(f.root), f.head)
    git(f.remote, "update-ref", "refs/heads/trunk", f.head)
    assert "Authorized target moved" in f.run(code=2)
    assert f.trace() == []
    git(f.remote, "update-ref", "refs/heads/trunk", f.base)
    row = f.run()["generate"]
    assert "generated.patch" in record(row)["artifacts"]
    assert (tmp_path / "state/checkouts/wiki/src/input").read_text() == "generated"
    assert "reconciliation" in f.run(code=2)["generate"]["reason"]
    assert len(f.trace()) == 2


def test_image_reuse_binds_inspected_id_and_actual_run_arguments(tmp_path):
    import hashlib

    f = Fixture(tmp_path, hook("container", image="runner"))
    # A local command adapter exercises the Docker argv contract without a daemon.
    # Each image ID addresses different bytes which the subprocess actually reads.
    docker = tmp_path / "docker-fixture"
    adapter = tmp_path / "docker-fixture.py"
    adapter.write_text('''
import hashlib
import json
from pathlib import Path
import sys
root = Path(__file__).parent
args = sys.argv[1:]
with (root / "docker-calls").open("a") as out:
    out.write(json.dumps(args) + "\\n")
if args == ["--version"]:
    print("fixture client")
elif args[:2] == ["image", "inspect"]:
    image = (root / args[-1][7:]).read_bytes()
    print("sha256:" + hashlib.sha256(image).hexdigest(), "linux/arm64")
elif args[0] == "run":
    assert "--pull=never" in args and "--network=none" in args
    assert args[args.index("--platform") + 1] == "linux/arm64"
    assert args[args.index("--workdir") + 1] == "/workspace/src"
    pos = args.index("--entrypoint")
    assert args[pos+1] == "runtime" and args[pos+3:] == ["check.py", "container", "one literal ; $argument"]
    image = (root / args[pos+2][7:]).read_bytes()
    print(image.decode())
elif args[:2] == ["rm", "-f"] and (root / "cleanup-fault").exists():
    sys.exit(1)
elif args[:2] != ["rm", "-f"]:
    sys.exit(3)
''')
    # An interpreter line cannot carry a path with a space, and systems limit its length.
    docker.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(adapter))} "$@"\n')
    docker.chmod(0o700)
    # The launcher must hand every argument on exactly as received.
    awkward = ["two words", "a 'single' and \"double\" quote", "semi;colon $argument", "back\\slash *", ""]
    assert subprocess.run([str(docker), *awkward], timeout=30).returncode == 3
    assert json.loads((tmp_path / "docker-calls").read_text()) == awkward
    (tmp_path / "docker-calls").unlink()

    def image(contents):
        sha = hashlib.sha256(contents.encode()).hexdigest()
        (tmp_path / sha).write_text(contents)
        return "sha256:" + sha

    first, second = image("first image"), image("second image")
    f.host.write_text(f.host.read_text().replace("[tools]", f'[tools]\ndocker = "{docker}"')
                      .replace("[toolchain_probes]", '[toolchain_probes]\ndocker = ["--version"]')
                      + f'[images.runner]\nid = "{first}"\nplatform = "linux/arm64"\n')
    one = f.run()["container"]
    assert f.run()["container"]["status"] == "reused"
    f.host.write_text(f.host.read_text().replace(first, second))
    two = f.run()["container"]
    assert one["receipt"] != two["receipt"]
    for row, expected in [(one, "first image"), (two, "second image")]:
        assert Path(row["receipt"]).with_name("command.log").read_text().strip() == expected
    a, b = record(one)["identity"], record(two)["identity"]
    assert a["runtime"].pop("image")["id"] == first
    assert b["runtime"].pop("image")["id"] == second
    assert a == b
    f.host.write_text(f.host.read_text().replace("linux/arm64", "linux/other"))
    assert "platform differs" in f.run(code=2)["container"]["reason"]
    calls = [json.loads(line) for line in (tmp_path / "docker-calls").read_text().splitlines()]
    assert len([argv for argv in calls if argv[0] == "run"]) == 2

    f.host.write_text(f.host.read_text().replace("linux/other", "linux/arm64"))
    f.head = commit(f.root, "new candidate")
    fault = tmp_path / "cleanup-fault"
    fault.touch()
    failed = f.run(code=2)["container"]
    assert "cleanup requires reconciliation" in record(failed)["error"]
    assert "cleanup requires reconciliation" in f.run(code=2)["container"]["reason"]
    fault.unlink()
    assert f.run()["container"]["status"] == "passed"
    assert not list((tmp_path / "state/containers").glob("*/*"))
    assert record(failed)["status"] == "failed"


def test_active_host_budget_and_unsatisfied_stack_hold_without_running_side_effect(tmp_path):
    f = Fixture(tmp_path, hook("interrupt", writer="first", timeout=15) +
                hook("migration", writer="database", ordered=True), slots=1)
    with f.host.open("a") as out:
        out.write(f'[stack_order]\nmigration = ["{f.base}", "{f.head}"]\n')
    process = f.launch("interrupt")
    wait_until(lambda: (tmp_path / "child").exists())
    try:
        updated = f.host.read_text().replace("max_jobs = 1", "max_jobs = 2").replace(
            "queue_timeout_seconds = 8", "queue_timeout_seconds = 1")
        f.host.write_text(updated)
        assert "different host job budget" in f.run("migration", code=2)
    finally:
        process.terminate()
        result = finish(process, 2)
    assert result["interrupt"]["status"] == "interrupted"
    held = f.run("migration", code=2)
    assert "stack predecessor" in held["migration"]["reason"]
    assert not any(e[0] == "migration" for e in f.trace())


def test_waiting_writer_leaves_capacity_for_independent_readers(tmp_path):
    import fcntl

    names = ("wiki", "fast", "lint")
    f = Fixture(tmp_path, hook("wiki", writer="wiki", timeout=20) + hook("fast", timeout=20)
                + hook("lint", timeout=20), slots=3)
    second, head = f.stack()
    for name in names:
        (tmp_path / ("hold-" + name)).touch()
    first = f.launch("wiki")
    try:
        wait_until(lambda: bool(f.trace()))
        other = f.launch(*names, root=second, head=head)
        try:
            wait_until(lambda: {e[0] for e in f.trace() if e[1] == head} >= {"fast", "lint"})
            assert [(e[0], e[2]) for e in f.trace()].count(("wiki", "start")) == 1
            assert all(e[2] == "start" for e in f.trace())
            with (tmp_path / "state/locks/writer-wiki").open() as lock:
                with pytest.raises(BlockingIOError):
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        finally:
            for name in names:
                (tmp_path / ("release-" + name)).touch()
            finish(other)
    finally:
        (tmp_path / "release-wiki").touch()
        finish(first)
    assert [e[1:3] for e in f.trace() if e[0] == "wiki"] == [
        [f.head, "start"], [f.head, "end"], [head, "start"], [head, "end"]]
