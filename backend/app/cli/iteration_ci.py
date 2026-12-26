"""Read the candidate's PR policy and a project-issued CI qualification export."""

from __future__ import annotations

from collections.abc import Iterable
from contextlib import contextmanager
from contextvars import ContextVar
import errno
from functools import cache
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

import httpx
import yaml

from app import ci_scope
from app.cli.iteration_ci_jobs import Hold, WorkflowJob, aggregate_components, digest, execution_plan


def write_json_atomic(path: Path, value: dict, *, create_only: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        if create_only:
            os.link(name, path)
        else:
            os.replace(name, path)
        if hasattr(os, "O_DIRECTORY"):
            directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
    finally:
        if os.path.exists(name):
            os.unlink(name)


# The directory a command started in, and the directories whose files a journal may name; all of it absolute text.
_NAMED_PLACES: ContextVar[tuple[str, frozenset[str]]] = ContextVar("named_places", default=("", frozenset()))


@contextmanager
def naming_files_beside(directory: Path, release_journals: Iterable[Path] = ()):
    """Let the texts for the journals in this directory name the files that move to another host with them.

    These are the files directly beside a journal and those in the evidence directory of a release journal. The
    directories are resolved here, when the command starts, so that nothing has to be looked up after a failure.
    """
    try:
        start = os.getcwd()
    except OSError:
        # It was removed. Then a relative path cannot be used, and an absolute one does not need it.
        start = ""
    places = {os.path.join(start, directory), os.path.realpath(directory)}
    places.update(f"{place}/{journal.name}.evidence" for place in tuple(places) for journal in release_journals)
    token = _NAMED_PLACES.set((start, frozenset(map(os.path.normpath, places))))
    try:
        yield
    finally:
        _NAMED_PLACES.reset(token)


def _called(purpose: str | None, path: str | Path | None) -> str:
    """What a journal calls a file: what it is for, and its name only when it lies in one of the named places."""
    start, places = _NAMED_PLACES.get()
    directory, name = os.path.split(os.path.normpath(os.path.join(start, path))) if path else ("", "")
    return " ".join(filter(None, (purpose, name if directory in places else "")))


def failure_kind(exc: BaseException) -> str:
    """The kind of an exception, with the code of an error of the operating system."""
    try:
        code = errno.errorcode.get(exc.errno)
    except Exception:
        # Most exceptions have no number, and one could hold anything in its place.
        code = None
    return f"{type(exc).__name__} {code}" if code else type(exc).__name__


def load_json(path: Path, purpose: str = "a JSON input") -> dict:
    """Read a JSON object. The person is told its path, and a journal what the file is for."""
    try:
        value = json.loads(path.read_bytes())
    except (OSError, ValueError) as exc:
        raise Hold(f"Cannot read JSON input {path}",
                   journal_text=f"Cannot read {_called(purpose, path)} ({failure_kind(exc)})") from exc
    if not isinstance(value, dict):
        raise Hold(f"Expected a JSON object in {path}", journal_text=f"Expected a JSON object in {_called(purpose, path)}")
    return value


@contextmanager
def reading(purpose: str):
    """Let an error of the operating system carry what the file is for."""
    try:
        yield
    except OSError as exc:
        exc.purpose = purpose
        raise


def journal_text(exc: BaseException) -> str:
    """What a journal that another host may continue keeps of an exception.

    A hold brings its own text for the journal. What the operating system, Git
    or a client library says can name any path of this host, so it is never
    repeated: only its facts are kept. The text is made of what the exception
    carries. Nothing is looked up, and an exception with unusual contents
    leaves its kind.
    """
    try:
        text = _facts(exc)
    except Exception:
        text = ""
    return text or type(exc).__name__


def _facts(exc: BaseException) -> str:
    if isinstance(exc, Hold):
        return exc.journal_text if exc.journal_text.strip() else ""
    if isinstance(exc, (subprocess.CalledProcessError, subprocess.TimeoutExpired)):
        # These two are followed by a word of their own. The name of any other program is a name of this host.
        words = " ".join(map(str, exc.cmd[:2])) if isinstance(exc.cmd, (list, tuple)) else ""
        command = words if re.fullmatch("(git|gh)( -?[A-Za-z][a-z-]*)?", words) else "a command"
        end = (f"exit code {exc.returncode:d}" if isinstance(exc, subprocess.CalledProcessError) else
               f"no result after {exc.timeout:g} seconds")
        return f"{command}: {end}"
    if isinstance(exc, httpx.HTTPError):
        status = getattr(getattr(exc, "response", None), "status_code", None)
        request = getattr(exc, "_request", None)
        what = type(exc).__name__ if status is None else f"HTTP {status:d}"
        return what if request is None else f"{what} at {request.url.path}"
    if isinstance(exc, OSError):
        called = _called(getattr(exc, "purpose", None), exc.filename if isinstance(exc.filename, str) else None)
        return f"{failure_kind(exc)} for {called}" if called else failure_kind(exc)
    return type(exc).__name__


def repeated(kind: type[Hold], exc: BaseException, *args, before: str = "", after: str = "") -> Hold:
    """A hold that gives another exception as its reason, to the person and to the journal in their own text."""
    try:
        said = str(exc)
    except Exception:
        said = type(exc).__name__
    hold = kind(f"{before}{said}{after}", *args)
    hold.journal_text = f"{before}{journal_text(exc)}{after}"
    return hold


def _git_bytes(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, timeout=15).stdout


def _workflow_checks(read_blob, path, classify, parents=(), top_level=None):
    if path in parents:
        raise Hold("Recursive reusable CI workflow")
    workflow = yaml.safe_load(read_blob(path))
    # PyYAML also accepts the YAML 1.1 boolean spelling of the "on" key.
    triggers = workflow.get("on", workflow.get(True))
    event = "workflow_call" if parents else "pull_request"
    if isinstance(triggers, str):
        triggers = [triggers]
    if event not in triggers or (isinstance(triggers, dict) and triggers[event]):
        raise Hold(f"Missing or unsupported {event} trigger in {path}")
    if any(key in workflow for key in ("env", "defaults")):
        raise Hold(f"Unsupported workflow environment or defaults in {path}")
    jobs = workflow["jobs"]
    selected = {}

    def add(name, spec):
        if name in selected or not isinstance(name, str) or "${{" in name:
            raise Hold(f"Ambiguous or unsupported job name in {path}")
        selected[name] = spec

    for job_id, job in jobs.items():
        condition = job.get("if")
        if condition in ("needs.changes.outputs.docs_only == 'true'", "needs.changes.outputs.docs_only != 'true'"):
            if classify() != (condition == "needs.changes.outputs.docs_only == 'true'"):
                continue
        elif condition == "always() && needs.changes.outputs.docs_only != 'true'" and job_id in ("sqlite", "postgresql"):
            if classify():
                continue
        elif isinstance(condition, str) and re.fullmatch(r"github\.event_name == 'workflow_dispatch' && inputs\.\w+", condition):
            continue
        elif condition not in (None, "always()"):
            raise Hold(f"Unsupported PR job condition in {path} for {job_id}; qualify the updated policy")
        name = job.get("name", job_id)
        if "uses" in job:
            if set(job) - {"name", "uses", "needs", "if"}:
                raise Hold(f"Unsupported reusable workflow inputs in {path}")
            target = job["uses"]
            if not re.fullmatch(r"\./\.github/workflows/[\w.-]+\.ya?ml", target) or "strategy" in job:
                raise Hold(f"Unsupported reusable workflow in {path} for {job_id}")
            children = _workflow_checks(read_blob, target[2:], classify, (*parents, path), top_level or job_id)
            for child, spec in children.items():
                add(f"{name} / {child}", spec)
        elif "strategy" in job:
            matrix = job["strategy"]["matrix"]
            if set(matrix) != {"include"} or not matrix["include"]:
                raise Hold(f"Unsupported CI job matrix in {path} for {job_id}")
            for row in matrix["include"]:
                add(re.sub(r"\$\{\{\s*matrix\.(\w+)\s*\}\}", lambda match: str(row[match[1]]), name),
                    WorkflowJob(path, job_id, job, row, top_level or job_id))
        else:
            add(name, WorkflowJob(path, job_id, job, {}, top_level or job_id))
    if not selected:
        raise Hold(f"Empty, ambiguous or unsupported job names in {path}")
    return selected


def project_ci_jobs(repository_root: Path, head: str, base: str):
    """Bind the complete committed policy tree, diff basis and selected PR jobs."""
    try:
        head = _git_bytes(repository_root, "rev-parse", "--verify", "--end-of-options", f"{head}^{{commit}}").decode().strip()
        base = _git_bytes(repository_root, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}").decode().strip()
        if subprocess.run(["git", "merge-base", "--is-ancestor", base, head], cwd=repository_root,
                          capture_output=True, timeout=15).returncode != 0:
            raise Hold("The qualification base is not an ancestor of the candidate; refresh the target and candidate")
        def read_blob(path):
            return _git_bytes(repository_root, "show", f"{head}:{path}")
        def documentation_only():
            # Never execute the candidate classifier in a credentialed process.
            if read_blob("backend/app/ci_scope.py") != Path(ci_scope.__file__).read_bytes():
                raise Hold("Installed change-scope policy differs from the candidate; install the qualified wheel")
            checked = ci_scope.inventory_documents(read_blob(ci_scope.INVENTORY_PATH)).union(ci_scope.POSTGRESQL_DOCUMENTS)
            paths = ci_scope.changed_paths(base, head, repository_root)
            return ci_scope.docs_only(paths, checked)

        jobs = _workflow_checks(read_blob, ".github/workflows/ci.yml", cache(documentation_only))
        tree = _git_bytes(repository_root, "rev-parse", f"{head}^{{tree}}").decode().strip()
    except (OSError, subprocess.SubprocessError, yaml.YAMLError, ValueError, AttributeError, KeyError, TypeError) as exc:
        raise Hold("Cannot derive the candidate project's PR checks from its committed CI policy") from exc
    # The tree covers local actions, imported classifiers, workflow scripts,
    # dependency locks and future transitive policy inputs as well as YAML.
    return digest({"tree": tree, "base": base, "head": head, "checks": list(jobs)}), jobs


def project_ci_contract(repository_root: Path, head: str, base: str) -> tuple[str, list[str]]:
    contract, jobs = project_ci_jobs(repository_root, head, base)
    return contract, list(jobs)


def validate_ci_receipt(receipt, head, project, required_checks, contract_sha256):
    if receipt.get("status") != "passed" or receipt.get("revision") != head:
        raise Hold("CI receipt is not passed for this exact candidate head")
    if receipt.get("project") != project:
        raise Hold("CI receipt belongs to a different WorkChord project")
    checks = receipt.get("checks")
    if not isinstance(checks, list) or not required_checks or sorted(checks) != sorted(required_checks):
        raise Hold("CI receipt must cover every required project CI check exactly once")
    if receipt.get("ci_contract_sha256") != contract_sha256:
        raise Hold("CI receipt is not bound to the authorized project CI contract")
    return digest(receipt)


def committed_source_digest(root: Path, head: str) -> str:
    """Match run_disposable_checks.source_digest using immutable Git blobs."""
    entries = []
    for record in _git_bytes(root, "ls-tree", "-rz", head).split(b"\0"):
        if not record:
            continue
        meta, path = record.split(b"\t", 1)
        if path.startswith(b"docs/llm_wiki/"):
            continue
        mode, kind, oid = meta.split()
        if mode not in (b"100644", b"100755") or kind != b"blob":
            raise Hold("Candidate contains a non-regular source input; project digest reconciliation is required")
        entries.append((path, oid))
    entries.sort()
    result = hashlib.sha256()
    # Spool once so a large tree cannot fill either pipe or exhaust memory.
    with tempfile.TemporaryFile() as blobs:
        subprocess.run(["git", "cat-file", "--batch"], cwd=root, check=True, timeout=120, stderr=subprocess.PIPE,
                       input=b"".join(oid + b"\n" for _, oid in entries), stdout=blobs)
        blobs.seek(0)
        for path, expected_oid in entries:
            oid, kind, size = blobs.readline().split()
            if oid != expected_oid or kind != b"blob":
                raise Hold("Cannot verify committed source bytes against the CI qualification")
            result.update(path + b"\0")
            remaining = int(size)
            while remaining:
                block = blobs.read(min(remaining, 1024 * 1024))
                if not block:
                    raise Hold("Incomplete committed source while verifying CI qualification")
                result.update(block)
                remaining -= len(block)
            if blobs.read(1) != b"\n":
                raise Hold("Invalid Git blob response while verifying CI qualification")
    return result.hexdigest()


def _member(directory: Path, name: str, purpose: str) -> Path:
    with reading(purpose):
        member = (directory / name).resolve()
        if Path(name).is_absolute() or not member.is_relative_to(directory) or not member.is_file():
            missing = "CI qualification evidence must be a file inside the retained export"
            raise Hold(missing, journal_text=f"{missing}: {purpose}")
    return member


def _verify_file(directory, name, expected_hash, purpose):
    path = _member(directory, name, purpose)
    with reading(purpose), path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_hash:
            raise Hold(f"CI qualification evidence digest mismatch for {name}",
                       journal_text=f"CI qualification evidence digest mismatch in {purpose}")
    return path


def verify_qualification(receipt: dict, authorization: dict, root: Path | None, repository_root: Path) -> dict:
    """Verify a portable copy against the coordinator's independent, read-only store."""
    run_id = receipt.get("qualification_id")
    if not isinstance(run_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", run_id):
        raise Hold("CI receipt must identify a retained project qualification")
    if root is None or not root.is_absolute() or root.resolve().is_relative_to(repository_root):
        raise Hold("Configure WORKCHORD_CI_QUALIFICATION_ROOT to the trusted project store outside the candidate")
    root = root.resolve()
    bundle = (root / authorization["repository"] / run_id).resolve()
    if not bundle.is_relative_to(root) or bundle.is_relative_to(repository_root):
        raise Hold("Qualification export is outside the trusted project store")
    purpose = "the qualification receipt"
    if digest(load_json(_member(bundle, "receipt.json", purpose), purpose)) != digest(receipt):
        raise Hold("Supplied CI receipt differs from the trusted project qualification")
    for field in ("instance", "repository", "base", "base_head", "branch", "project_id"):
        if receipt.get(field) != authorization[field]:
            raise Hold(f"CI qualification differs from the authorized {field}")
    verify_job_evidence(receipt, bundle, repository_root)
    return {key: receipt[key] for key in ("qualification_id", "source_sha256", "jobs", "ci_contract_sha256")}


def _completed_run(path, head, source_hash, name, purpose):
    run = load_json(path, purpose)
    if (run.get("schema_version") != 2 or run.get("environment") != "native-processes"
            or run.get("status") != "passed" or run.get("current_stage") != "complete" or not run.get("finished_at")
            or run.get("revision") != head or not run.get("commands") or not run.get("artifacts")
            or run.get("artifact_errors") or run.get("cleanup_errors")
            or (run.get("source_sha256"), run.get("source_sha256_after")) != (source_hash, source_hash)):
        raise Hold(f"Missing or unsuccessful project run evidence for {name}")
    for command in run["commands"]:
        if command.get("kind") == "service":
            passed = command.get("status") == "stopped"
        else:
            passed = (command.get("kind") == "command" and command.get("status") == "passed"
                      and type(command.get("exit_code")) is int and command["exit_code"] == 0)
        if not passed or not command.get("argv") or command.get("log") not in run["artifacts"]:
            raise Hold(f"Incomplete or failed CI command evidence for {name}")
    for filename, sha in run["artifacts"].items():
        _verify_file(path.parent, filename, sha, purpose)
    return run


def _verify_native_result(path, head, source_hash, name, selection, plan, purpose):
    run = _completed_run(path, head, source_hash, name, purpose)
    scope, access = selection
    if run.get("checks") != [scope] or run.get("access") != access:
        raise Hold(f"Native scope or access differs for {name}")
    actual = {cmd["label"]: cmd for cmd in run["commands"]}
    for cmd in plan.commands:
        if cmd.argv in (["python", "--version"], ["node", "--version"]):
            probe = actual.get(cmd.argv[0] + "-version", {})
            if (probe.get("argv", [])[1:] != ["--version"]
                    or _member(path.parent, probe["log"], purpose).read_text().strip() != cmd.stdout):
                raise Hold(f"Native runtime differs from the workflow for {name}")
    if scope == "browser":
        artifact = "managed-browser.json" if access == "managed" else "browser.json"
        if run.get("browser_report") != artifact:
            raise Hold(f"Missing native browser result for {name}")
    else:
        artifact = scope + ".xml"
        counts = (run.get("junit") or {}).get(artifact, {})
        if (counts.get("failures") != 0 or counts.get("errors") != 0
                or counts.get("tests", 0) <= counts.get("skipped", 0)):
            raise Hold(f"Missing successful executed native tests for {name}")
    if artifact not in run["artifacts"]:
        raise Hold(f"Missing native result artifact for {name}")


def verify_job_evidence(receipt, bundle, repository_root):
    head, base = receipt["revision"], receipt["base_head"]
    contract, selected = project_ci_jobs(repository_root, head, base)
    validate_ci_receipt(receipt, head, receipt["project"], list(selected), contract)
    jobs = receipt.get("jobs")
    if not isinstance(jobs, dict) or set(jobs) != set(selected):
        raise Hold("CI qualification requires retained evidence for each selected job")
    source_hash = committed_source_digest(repository_root, head)
    if receipt.get("source_sha256") != source_hash:
        raise Hold("Project qualification must bind the tested candidate source digest")
    aggregates = aggregate_components(selected)
    partitions = {}
    for name, spec in selected.items():
        entry = jobs[name]
        if name in aggregates:
            if entry != {"derived_from": aggregates[name]}:
                raise Hold(f"{name} must derive from every selected component result")
            continue
        if set(entry) != {"path", "sha256"}:
            raise Hold(f"Project run evidence does not identify a distinct result for {name}")
        evidence, native_receipt = f"the run evidence for {name}", f"the disposable runner receipt for {name}"
        path = _verify_file(bundle, entry["path"], entry["sha256"], evidence)
        run = _completed_run(path, head, source_hash, name, evidence)
        plan = execution_plan(spec, base, head, lambda p: _git_bytes(repository_root, "show", f"{head}:{p}"))
        if (run.get("checks") != [name] or run.get("base_revision") != base
                or run.get("workflow_job") != plan.identity or len(run["commands"]) != len(plan.commands)):
            raise Hold(f"CI commands differ from the committed execution contract for {name}")
        for index, (actual, expected) in enumerate(zip(run["commands"], plan.commands, strict=True)):
            label = f"step-{index + 1}"
            if (actual["kind"] != "command" or actual["argv"] != expected.argv or actual.get("label") != label
                    or actual["log"] != f"{label}.log"):
                raise Hold(f"CI command {label} differs from the committed execution contract for {name}")
            if expected.stdout is not None:
                log = _member(path.parent, actual["log"], evidence)
                if log.read_text().strip() != expected.stdout:
                    raise Hold(f"CI runtime, dependency or checkout evidence differs for {name} at {label}")
        if aggregates and spec.top_level_id == "changes":
            docs_only = any(component.top_level_id == "docs" for component in selected.values())
            expected_output = f"docs_only={str(docs_only).lower()}"
            if ("job-outputs.txt" not in run["artifacts"]
                    or _member(path.parent, "job-outputs.txt", evidence).read_text().splitlines() != [expected_output]):
                raise Hold("Executed change scope disagrees with the selected aggregate components")
        for index, src in enumerate(plan.uploads):
            prefix = f"upload-{index + 1}/"
            if not any(file.startswith(prefix) for file in run["artifacts"]):
                raise Hold(f"Required workflow artifacts missing for {name}")
            # RunReceipt excludes files named receipt.json from its digest map.
            # The issuer retains the native receipt under a hashed filename.
            native = prefix + "native-receipt.json"
            if src in plan.native_outputs:
                if native not in run["artifacts"]:
                    raise Hold(f"Missing disposable runner receipt for {name}")
                _verify_native_result(_member(path.parent, native, native_receipt), head, source_hash, name,
                                      plan.native_outputs[src], plan, native_receipt)
                if spec.top_level_id in ("sqlite_shards", "postgresql_shards"):
                    manifest = prefix + "shard.json"
                    if manifest not in run["artifacts"]:
                        raise Hold(f"Missing database partition for {name}")
                    shard = f"the database partition for {name}"
                    selection = load_json(_member(path.parent, manifest, shard), shard)
                    scope, part = spec.matrix["scope"], spec.matrix["shard"]
                    counts = load_json(_member(path.parent, native, native_receipt), native_receipt)["junit"][scope + ".xml"]
                    ids = selection.get("nodeids")
                    if (selection.get("shard") != part or not isinstance(ids, list)
                            or not all(isinstance(x, str) for x in ids)
                            or len(ids) != counts["tests"] or len(set(ids)) != len(ids)):
                        raise Hold(f"Invalid executed database partition for {name}")
                    partitions.setdefault(scope, {})[part] = selection
    if any(f"Backend ({db})" in aggregates and db not in partitions for db in ("sqlite", "postgresql")):
        raise Hold("Missing database partition evidence")
    for scope, parts in partitions.items():
        partition = {part: sorted(record["nodeids"]) for part, record in parts.items()}
        if (set(parts) != {"heavy", "rest"} or set(partition["heavy"]).intersection(partition["rest"])
                or any(record.get("inventory_sha256") != digest(partition) for record in parts.values())):
            raise Hold(f"Database shard coverage differs from the collected lane for {scope}")


def collect_qualification(repository_root, bundle, *, instance, repository, project, project_id, branch, base, base_head, head):
    """Assemble only independently completed job directories, before side-effect authorization."""
    contract, selected = project_ci_jobs(repository_root, head, base_head)
    aggregates = aggregate_components(selected)
    jobs = {}
    for name in selected:
        if name in aggregates:
            jobs[name] = {"derived_from": aggregates[name]}
        else:
            relative = f"jobs/{digest(name)}/receipt.json"
            path = _member(bundle, relative, f"the run evidence for {name}")
            jobs[name] = {"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    receipt = {"qualification_id": bundle.name, "instance": instance, "repository": repository,
               "project": project, "project_id": project_id, "branch": branch, "base": base,
               "base_head": base_head, "revision": head, "status": "passed", "ci_contract_sha256": contract,
               "source_sha256": committed_source_digest(repository_root, head), "checks": list(selected), "jobs": jobs}
    verify_job_evidence(receipt, bundle, repository_root)
    return receipt
