"""Run repeatable repository hooks on a credential-free POSIX qualification host."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import tomllib
from graphlib import TopologicalSorter
from uuid import uuid4

from app.cli.iteration_ci import Hold, digest, load_json, verify_qualification, write_json_atomic
from app.cli.iteration_hook_process import remove_container
from app.cli.iteration_profiles import _path, load_profiles


@dataclass
class HookRun:
    root: Path
    state: Path
    evidence: Path
    host: dict
    head: str
    base: str
    tree: str
    target: str
    branch: str
    env: dict[str, str]
    limit: int
    wait: int
    runner: dict[str, str]
    ci: str | None = None
    stop: threading.Event = field(default_factory=threading.Event)
    budget_fd: int = -1

    @property
    def scratch(self):
        return self.state / "scratch"


def _name(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", value):
        raise Hold("Expected a simple hook, tool or resource name")
    return value


def _relative(value):
    if not isinstance(value, str) or not value or Path(value).is_absolute() or ".." in Path(value).parts or ".git" in Path(value).parts:
        raise Hold("Expected a path inside the declared checkout or evidence directory")
    return value


def _strings(value):
    if not isinstance(value, list) or not all(isinstance(s, str) and s and "\0" not in s for s in value):
        raise Hold("Expected an array of nonempty strings")
    return value


def _bounded(value, key, maximum=None):
    if type(value) is not int or value < 1 or (maximum and value > maximum):
        raise Hold(f"Invalid positive bound for {key}")
    return value


def _sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _git(cwd, env, *args):
    result = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, env=env,
                            capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    if result.returncode:
        raise Hold(f"Git {args[0]} could not verify the hook checkout or target")
    return result.stdout


def _environment(home):
    return {"PATH": os.defpath, "LC_ALL": "C", "HOME": str(home), "TMPDIR": str(home),
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0",
            "GIT_NO_REPLACE_OBJECTS": "1", "GIT_ALLOW_PROTOCOL": "file:https", "PYTHONDONTWRITEBYTECODE": "1"}


def _inside(root, value):
    path = root / _relative(value)
    if not path.resolve().is_relative_to(root.resolve()) or ".git" in path.resolve().relative_to(root.resolve()).parts:
        raise Hold(f"Path escapes its configured root: {value}")
    return path


def hook_dependencies(name, spec):
    _name(name)
    allowed = {"argv", "workdir", "inputs", "lockfiles", "timeout_seconds", "receipt", "writer",
               "ordered", "after", "image", "reuse"}
    required = {"argv", "workdir", "inputs", "lockfiles", "timeout_seconds", "receipt"}
    if not isinstance(spec, dict) or not required <= spec.keys() <= allowed:
        raise Hold(f"Incomplete or unknown repository hook settings for {name}")
    if not _strings(spec["argv"]) or not _strings(spec["inputs"]):
        raise Hold(f"Hook {name} needs argv and exact input files")
    _relative(spec["workdir"])
    if Path(_relative(spec["receipt"])) == Path("."):
        raise Hold("Set a hook receipt directory beneath the evidence root")
    for path in spec["inputs"] + _strings(spec["lockfiles"]):
        _relative(path)
    _bounded(spec["timeout_seconds"], "timeout_seconds", 3600)
    for field in ("writer", "image"):
        if field in spec:
            _name(spec[field])
    if type(spec.get("ordered", False)) is not bool or (spec.get("ordered") and not spec.get("writer")):
        raise Hold("Ordered hooks must name a shared writer")
    if type(spec.get("reuse", False)) is not bool or (spec.get("reuse") and spec.get("writer")):
        raise Hold("Only read-only hooks may opt into receipt reuse")
    if "image" not in spec:
        _name(spec["argv"][0])
    return [_name(parent) for parent in _strings(spec.get("after", []))]


def _target(context):
    ref = "refs/heads/" + context.branch
    out = _git(context.state, context.env, "ls-remote", "--refs", "--exit-code", "--",
               context.target, ref).decode().splitlines()
    if out != [context.base + "\t" + ref]:
        raise Hold("Authorized target moved; refresh the base and committed candidate")


def _acquire(stack, path):
    import fcntl

    path.parent.mkdir(parents=True, exist_ok=True)
    handle = path.open("ab")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        handle.close()
        return None
    stack.enter_context(handle)
    return handle.fileno()


@contextmanager
def _capacity(state, limit):
    """Change the shared host budget only after every user of the old budget exits."""
    import fcntl

    policy = state / "capacity.json"
    with (state / "capacity.lock").open("ab") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        if not policy.exists() or load_json(policy)["max_jobs"] != limit:
            fcntl.flock(lock, fcntl.LOCK_UN)
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                # A concurrent first use may just have installed this same budget.
                pass
            else:
                write_json_atomic(policy, {"max_jobs": limit})
            fcntl.flock(lock, fcntl.LOCK_SH)
            if not policy.exists() or load_json(policy)["max_jobs"] != limit:
                raise Hold("Active hook processes are using a different host job budget")
        yield lock.fileno()


def _checkout(path, context):
    # Only runner-owned checkouts under the host state root are switched.
    env = context.env
    if not path.exists():
        path.mkdir(parents=True)
        _git(path, env, "init", "-q")
    if (_git(path, env, "status", "--porcelain", "--untracked-files=all", "--ignored")
            or Path(_git(path, env, "rev-parse", "--show-toplevel").decode().strip()).resolve() != path.resolve()):
        raise Hold(f"Shared checkout requires reconciliation: {path}")
    _git(path, env, "fetch", "-q", "--depth=1", "--no-tags", "--", str(context.root), context.head)
    _git(path, env, "checkout", "-q", "--detach", context.head)
    if _git(path, env, "rev-parse", "HEAD").decode().strip() != context.head:
        raise Hold("Hook checkout moved")


def _runtime(spec, context):
    host = context.host
    tool = "docker" if "image" in spec else _name(spec["argv"][0])
    executable = Path(host["tools"][tool])
    if not executable.is_absolute() or not executable.is_file() or not os.access(executable, os.X_OK):
        raise Hold(f"Configure an executable absolute host.tools.{tool}")
    files = [Path(p) for p in _strings(host.get("toolchain_files", {}).get(tool, []))]
    if not all(p.is_absolute() for p in files):
        raise Hold("Host toolchain files must use absolute paths")
    runtime = {"executable": str(executable), "sha256": _sha(executable),
               "platform": platform.platform(), "machine": platform.machine(),
               "files": {str(p): _sha(p) for p in files}}
    probe = _strings(host["toolchain_probes"][tool])
    if not probe:
        raise Hold(f"Configure a version probe for {tool}")
    runtime["probe"] = [str(executable), *probe]
    runtime["version"] = subprocess.check_output(runtime["probe"], cwd=context.state,
                                                 env=context.env, stdin=subprocess.DEVNULL,
                                                 timeout=15, text=True).strip()
    if not runtime["version"]:
        raise Hold(f"Empty toolchain version for {tool}")
    if "image" in spec:
        image = host["images"][spec["image"]]
        if not re.fullmatch("sha256:[0-9a-f]{64}", image["id"]):
            raise Hold("Docker hooks require an immutable local image ID")
        actual = subprocess.check_output([str(executable), "image", "inspect", "--format",
                                         "{{.Id}} {{.Os}}/{{.Architecture}}", image["id"]],
                                        env=context.env, cwd=context.state, timeout=15, text=True)
        if actual.strip() != image["id"] + " " + image["platform"]:
            raise Hold("Installed Docker image identity or platform differs from the host profile")
        runtime["image"] = {"id": image["id"], "platform": image["platform"]}
    return runtime


def _inputs(root, paths):
    result = {}
    for relative in paths:
        path = _inside(root, relative)
        if not path.is_file() or path.resolve() != path:
            raise Hold(f"Hook input must be a regular file in the committed checkout: {relative}")
        result[relative] = _sha(path)
    return result


def _verified(path, key=None, *, lane=None):
    if not path.exists():
        return None
    pointer = load_json(path)
    receipt = Path(pointer["receipt"])
    record = load_json(receipt)
    if (_sha(receipt) != pointer["sha256"] or record["status"] != "passed" or record.get("exit_code") != 0
            or (lane and (record["identity"]["order"] != lane or record["identity"]["head"] != path.name))
            or digest(record["identity"]) != record["key"] or (key and record["key"] != key)
            or not {"command.log", "process.json"} <= record["artifacts"].keys()
            or any(_sha(_inside(receipt.parent, f)) != sha for f, sha in record["artifacts"].items())):
        raise Hold(f"Retained hook evidence failed verification: {receipt}")
    return pointer


def _command(spec, runtime, checkout, attempt, cwd):
    argv = [runtime["executable"], *spec["argv"][1:]]
    container = None
    if "image" in runtime:
        image = runtime["image"]
        name = "workchord-hook-" + attempt.name
        container = [runtime["executable"], name]
        argv = [runtime["executable"], "run", "--rm", "--pull=never", "--network=none", "--name", name,
                "--platform", image["platform"], "--volume", f"{checkout}:/workspace",
                "--workdir", str(Path("/workspace") / cwd.relative_to(checkout)), "--entrypoint", spec["argv"][0],
                image["id"], *spec["argv"][1:]]
    return argv, container


def _execute(context, name, spec, pending, fds, scratch, dependencies, lane, slot):
    writer = spec.get("writer")
    checkout = context.state / "checkouts" / writer if writer else scratch / "checkout"
    runtime = _runtime(spec, context)
    identity = {"schema": 1, "name": name, "head": context.head, "tree": context.tree,
                "base": context.base, "target": context.target, "branch": context.branch,
                "spec": spec, "inputs": _inputs(context.root, spec["inputs"]),
                "runner": context.runner,
                "lockfiles": _inputs(context.root, spec["lockfiles"]), "runtime": runtime,
                "ci_export": context.ci, "after": dependencies, "order": lane}
    key = digest(identity)
    cache = context.state / "passed" / key
    _target(context)
    checkpoint = context.state / "orders" / digest(lane) / context.head if lane else None
    if checkpoint:
        saved = _verified(checkpoint, lane=lane)
        if saved:
            if load_json(Path(saved["receipt"]))["key"] == key:
                return {**saved, "status": "reused"}
            successors = lane["heads"][lane["heads"].index(context.head) + 1:]
            if any((checkpoint.parent / head).exists() for head in successors):
                raise Hold("Ordered hook inputs changed after a successor ran; reconcile the stack")
            # Retire the completion pointer before replay. Keep every attempt.
            checkpoint.unlink()
    elif spec.get("reuse"):
        saved = _verified(cache, key)
        if saved:
            return {**saved, "status": "reused"}
    _checkout(checkout, context)
    cwd = _inside(checkout, spec["workdir"]).resolve()
    if (not cwd.is_dir() or _inputs(checkout, spec["inputs"]) != identity["inputs"]
            or _inputs(checkout, spec["lockfiles"]) != identity["lockfiles"]):
        raise Hold("Hook workdir or files differ from the frozen candidate")
    output = _inside(context.evidence, spec["receipt"]) / key / uuid4().hex
    output.mkdir(parents=True)
    receipt = output / "receipt.json"
    argv, container = _command(spec, runtime, checkout, output, cwd)
    env = _environment(scratch)
    record = {"identity": identity, "key": key, "argv": argv, "cwd": str(cwd), "started_ns": time.time_ns(),
              "resources": {"max_jobs": context.limit, "slot": slot, "writer": writer,
                            "queue_timeout_seconds": context.wait},
              "status": "running", "artifacts": {}}
    write_json_atomic(receipt, record, create_only=True)
    marker = context.state / "containers" / str(slot) / output.name if container else None
    write_json_atomic(pending, {"receipt": str(receipt), "scratch": str(scratch),
                                "container_marker": str(marker) if marker else None})
    if marker:
        write_json_atomic(marker, {"container": container}, create_only=True)
    try:
        spec_file = {"argv": argv, "cwd": str(cwd), "env": env, "log": str(output / "command.log"),
                     "timeout": spec["timeout_seconds"], "container": container}
        outcome = output / "process.json"
        with subprocess.Popen([sys.executable, "-I", str(Path(__file__).with_name("iteration_hook_process.py")),
                               str(outcome)], env=env, cwd=scratch, stdin=subprocess.PIPE,
                              start_new_session=True, pass_fds=fds) as guardian:
            try:
                guardian.stdin.write(json.dumps(spec_file).encode() + b"\n")
                guardian.stdin.flush()
                while guardian.poll() is None and not context.stop.wait(0.05):
                    pass
            finally:
                guardian.stdin.close()
        result = load_json(outcome)
        record.update(result)
        if marker and "error" not in result:
            marker.unlink()
        if record["status"] == "passed":
            if _runtime(spec, context) != runtime:
                raise Hold("Hook runtime changed during execution")
            if not writer and (_git(checkout, env, "diff", "--name-only", "HEAD")
                               or _inputs(checkout, spec["inputs"]) != identity["inputs"]
                               or _inputs(checkout, spec["lockfiles"]) != identity["lockfiles"]):
                raise Hold("Verification hook changed its committed inputs")
            if _git(checkout, env, "rev-parse", "HEAD").decode().strip() != context.head:
                raise Hold("Hook moved its candidate head")
            if writer:
                record["changed_paths"] = _git(checkout, env, "status", "--porcelain", "--untracked-files=all").decode().splitlines()
                with (output / "generated.patch").open("wb") as patch:
                    subprocess.run(["git", "diff", "--binary", "HEAD"], cwd=checkout, env=env,
                                   stdout=patch, check=True, timeout=60)
            _target(context)
    except (Hold, OSError, ValueError, subprocess.SubprocessError) as exc:
        record.update(status="failed", error=str(exc))
    finally:
        record.update(finished_ns=time.time_ns(), artifacts={
            p.name: _sha(p) for p in (output / "command.log", output / "process.json", output / "generated.patch") if p.is_file()})
        write_json_atomic(receipt, record)
    pointer = {"receipt": str(receipt), "sha256": _sha(receipt)}
    if record["status"] == "passed":
        write_json_atomic(checkpoint or cache, pointer)
    if not marker or not marker.exists():
        pending.unlink()
    return {**pointer, "status": record["status"]}


def _recover_container(marker, env):
    try:
        container = json.loads(marker.read_bytes())["container"]
    except FileNotFoundError:
        return
    try:
        remove_container(container, env)
    except RuntimeError as exc:
        raise Hold(str(exc)) from exc
    marker.unlink(missing_ok=True)


def _recover(pending, context):
    # Acquiring the same resource lock proves the old supervisor finished cleanup.
    if not pending.exists():
        return
    abandoned = load_json(pending)
    if abandoned.get("container_marker"):
        _recover_container(Path(abandoned["container_marker"]), context.env)
    receipt = Path(abandoned["receipt"])
    record = load_json(receipt)
    if record["status"] == "running":
        record.update(status="interrupted", finished_ns=time.time_ns(),
                      error="Scheduling process exited before verifying the result",
                      artifacts={p.name: _sha(p) for p in receipt.parent.iterdir() if p.name in
                                 {"process.json", "command.log", "generated.patch"}})
        write_json_atomic(receipt, record)
    scratch = Path(abandoned["scratch"])
    if scratch.parent != context.scratch:
        raise Hold("Unexpected abandoned scratch directory")
    if scratch.exists():
        shutil.rmtree(scratch)
    pending.unlink()


def _run_one(context, name, spec, dependencies):
    writer = spec.get("writer")
    locks = context.state / "locks"
    resource = "writer-" + writer if writer else "reader-" + digest([name, context.head])
    pending = context.state / "pending" / resource
    lane = None
    previous = None
    if spec.get("ordered"):
        heads = _strings(context.host["stack_order"][name])
        if (any(not re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", head) for head in heads)
                or len(set(heads)) != len(heads) or context.head not in heads):
            raise Hold(f"Declare each exact candidate once in host.stack_order.{name}")
        lane = {"name": name, "writer": writer, "heads": heads, "target": context.target,
                "branch": context.branch, "base": context.base}
        position = heads.index(context.head)
        if position:
            previous = context.state / "orders" / digest(lane) / heads[position - 1]
    deadline = time.monotonic() + context.wait
    while not context.stop.is_set():
        with ExitStack() as stack:
            fd = _acquire(stack, locks / resource)
            if fd is not None:
                _recover(pending, context)
            predecessor = _verified(previous, lane=lane) if fd is not None and previous else None
            if predecessor:
                prior = load_json(Path(predecessor["receipt"]))["identity"]
                if prior["runner"] != context.runner or _runtime(prior["spec"], context) != prior["runtime"]:
                    raise Hold("Stack predecessor runtime changed; reconcile its qualification")
            if fd is not None and (not previous or predecessor):
                for slot in range(context.limit):
                    slot_fd = _acquire(stack, locks / f"slot-{slot}")
                    if slot_fd is not None:
                        for marker in (context.state / "containers" / str(slot)).glob("*"):
                            _recover_container(marker, context.env)
                        scratch = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=context.scratch)))
                        fds = (fd, slot_fd, context.budget_fd)
                        return _execute(context, name, spec, pending, fds, scratch, dependencies, lane, slot)
        if time.monotonic() >= deadline:
            raise Hold(f"Queue timeout waiting for {name} writer, stack predecessor or host capacity")
        context.stop.wait(0.05)
    raise Hold("Hook scheduling interrupted")


def add_hook_arguments(commands):
    command = commands.add_parser("run-hooks", help="Run the committed repository hooks on an isolated host")
    command.add_argument("--repository", type=Path, default=Path.cwd())
    command.add_argument("--host-profile", type=Path, required=True)
    command.add_argument("--head", required=True, help="Exact committed candidate")
    command.add_argument("--base-head", required=True, help="Expected current authorized target commit")
    command.add_argument("--ci-receipt", type=Path, help="Project-issued CI export to verify and bind")
    command.add_argument("--hook", action="append", help="Select a hook with its prerequisites (default: all)")


def run_hooks(args):
    if os.name != "posix":
        raise Hold("Repository hook locking requires a POSIX host")
    root = args.repository.resolve()
    if args.host_profile.resolve().is_relative_to(root):
        raise Hold("Use an operator-owned host profile outside the candidate")
    profiles = load_profiles(root, None, args.host_profile)
    repo, host = profiles["repository"], profiles["host"]
    if any("verify" not in _strings(profile.get("authorized_stages", [])) for profile in (repo, host)):
        raise Hold("Repository and host must authorize local verification")
    target, branch = host["target_url"], host["target_branch"]
    if ((target, branch) != (repo["remote_url"], repo["base_branch"])
            or not (Path(target).is_absolute() or re.fullmatch(r"https://[\w.-]+(?::\d+)?/[\w./-]+", target))):
        raise Hold("Repository target must match the authorized host URL and branch")
    if not all(re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", h) for h in (args.head, args.base_head)):
        raise Hold("Supply exact commit IDs for head and base-head")
    state, evidence = [_path(host[key], root) for key in ("state_root", "evidence_root")]
    if any(p is None or p.is_relative_to(root) or root.is_relative_to(p) for p in (state, evidence)):
        raise Hold("State and evidence must be outside candidate checkouts")
    state.mkdir(parents=True, exist_ok=True)
    env = _environment(state)
    committed_profile = _git(root, env, "show", args.head + ":.workchord/repository.toml")
    if (_git(root, env, "rev-parse", "HEAD").decode().strip() != args.head
            or _git(root, env, "status", "--porcelain", "--untracked-files=all")
            or committed_profile != Path(profiles["repository_file"]).read_bytes()
            or tomllib.loads(committed_profile.decode()) != repo):
        raise Hold("Use a clean checkout of the exact committed hook profile and candidate")
    if _git(root, env, "remote", "get-url", "--", repo["remote"]).decode().strip() != target:
        raise Hold("Selected remote differs from the authorized target")
    _git(root, env, "check-ref-format", "refs/heads/" + branch)
    _git(root, env, "merge-base", "--is-ancestor", args.base_head, args.head)
    context = HookRun(
        root, state, evidence, host, args.head, args.base_head,
        _git(root, env, "rev-parse", "HEAD^{tree}").decode().strip(), target, branch, env,
        limit=_bounded(host["max_jobs"], "max_jobs"),
        wait=_bounded(host["queue_timeout_seconds"], "queue_timeout_seconds"),
        runner={p.name: _sha(p) for p in (Path(__file__), Path(__file__).with_name("iteration_hook_process.py"))},
    )
    _target(context)
    if args.ci_receipt or repo.get("require_ci_export") or host.get("require_ci_export"):
        if not args.ci_receipt:
            raise Hold("This repository requires a retained CI export")
        ci = load_json(args.ci_receipt)
        auth = {**host["qualification"], "branch": _git(root, env, "branch", "--show-current").decode().strip(),
                "base": branch, "base_head": args.base_head}
        if ci["revision"] != args.head or ci["project"] != auth["project"]:
            raise Hold("CI export differs from the exact project or candidate")
        verify_qualification(ci, auth, Path(auth["root"]), root)
        context.ci = digest(ci)

    hooks = repo["hooks"]
    graph = {name: hook_dependencies(name, spec) for name, spec in hooks.items()}
    ordered = list(TopologicalSorter(graph).static_order())
    chosen = set(args.hook or hooks)
    if not chosen or (chosen | set(ordered)) - hooks.keys():
        raise Hold("Unknown or missing repository hook or prerequisite")
    for name in reversed(ordered):
        if name in chosen:
            chosen.update(graph[name])
    context.scratch.mkdir(exist_ok=True)

    def run(name, parents):
        try:
            results = {p: task.result() for p, task in parents.items()}
            if not all(row["status"] in ("passed", "reused") for row in results.values()):
                raise Hold("Prerequisite hook did not pass")
            return _run_one(context, name, hooks[name], {p: row["sha256"] for p, row in results.items()})
        except (Hold, OSError, KeyError, ValueError, subprocess.SubprocessError) as exc:
            return {"status": "held", "reason": str(exc)}

    # Waiters consume neither a job slot nor a shared checkout lock.
    previous_handlers = {}
    try:
        for sig in (signal.SIGTERM, signal.SIGINT):
            previous_handlers[sig] = signal.signal(sig, lambda *_: context.stop.set())
        with _capacity(state, context.limit) as budget, ThreadPoolExecutor(max_workers=len(chosen)) as pool:
            context.budget_fd = budget
            tasks = {}
            for name in ordered:
                if name in chosen:
                    tasks[name] = pool.submit(run, name, {p: tasks[p] for p in graph[name]})
            results = {name: future.result() for name, future in tasks.items()}
    finally:
        for sig, handler in previous_handlers.items():
            signal.signal(sig, handler)
    summary = {"revision": args.head, "base": args.base_head, "hooks": results}
    journal = evidence / "runs" / (uuid4().hex + ".json")
    write_json_atomic(journal, summary, create_only=True)
    print(json.dumps({**summary, "journal": str(journal)}))
    return 0 if all(row["status"] in ("passed", "reused") for row in results.values()) else 2
