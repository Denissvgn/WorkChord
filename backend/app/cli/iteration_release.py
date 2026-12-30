"""Close out a release through separately authorized stages.

The coordinator writes a release plan once. Each stage runs only after a
recorded decision authorizes it, and the runner stops at the first stage that
has none. Every external effect is read back before and after it is issued, so
a resumed command reconciles instead of repeating it.
"""

from __future__ import annotations

import base64
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import quote

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import httpx

from app.cli import iteration_publish
from app.cli.iteration_ci import Hold, digest, failure_kind, journal_text, load_json, reading
from app.cli.iteration_publish import _check_remote, _endpoint, _journal_lock, _write_atomic
from app.schemas.release import RECOVERY_POINT_REFERENCE_PATTERN, RECOVERY_POINT_SECRET_MARKERS
from app.utils.command_reason import encode_command_reason


STAGES = ("cut", "docs", "tag", "provider_release", "deployment", "cleanup")
# Stages whose decision must name the exact release commit.
COMMIT_STAGES = {"tag", "provider_release", "deployment"}
SHIP_BOUNDARIES = ("tag", "provider_release", "deployment")
HOOKS = ("maintenance", "deploy", "acceptance")
# A verified deployment also names a read-only hook that reports what the target runs.
TARGET = "target"
RESOURCE_KINDS = ("worktree", "local_branch", "remote_branch")
OPEN_RELEASE_STATES = {"planned", "building"}
WITHDRAWN = {"canceled", "superseded"}
SHA = re.compile("[0-9a-f]{40}")
# A hook sees only these host variables, the release variables and the names
# the plan lists; the coordinator's own credentials are never passed on.
HOOK_ENVIRONMENT = {"PATH", "HOME", "LANG", "TMPDIR"}
PRIVATE_ENVIRONMENT = {"WORKCHORD_ADMIN_API_KEY", "AGENT_API_KEY", "WORKCHORD_BASE_URL"}
ENVIRONMENT_NAME = re.compile(r"[A-Z_][A-Z0-9_]{0,127}")
# The server advertises this when it can record a release's deployments.
RELEASE_DEPLOYMENTS_FEATURE = "release-deployments-v1"
DEPLOYMENT_ENVIRONMENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}")
REMOTE_NAME = re.compile(r"[a-zA-Z0-9_][\w.-]*")
SHA256 = re.compile("[0-9a-f]{64}")
HOOK_NAME = re.compile(r"[a-z0-9][a-z0-9_.-]{0,63}")
JOURNAL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.json")
# Credentials that WorkChord and GitHub issue, and the claim token of a worker's fence.
PROTECTED_TEXT = re.compile(rb"(?:wcpm-[a-z]\.|pmag_|gh[pousr]_|github_pat_)[A-Za-z0-9_-]+"
                            rb"|(?<=\"claim_id\": \")[^\"]+|(?<=\"claim_id\":\")[^\"]+")
REDACTED = b"[redacted]"
# What an unanswered read of a provider, a server or the host raises.
UNREAD = (OSError, subprocess.SubprocessError, httpx.HTTPError)
# What a damaged journal or an answer of another shape raises.
UNEXPECTED = (KeyError, TypeError, ValueError, AttributeError)


class Stop(Hold):
    """A hold that names who acts next; any other hold is the coordinator's to reconcile."""

    def __init__(self, message: str, owner: str, action: str = "reconcile", *, journal_text: str | None = None):
        super().__init__(message, journal_text=journal_text)
        self.owner, self.action = owner, action


class StaleOwner(Hold):
    """A newer coordinator owns this work; this process must not write anything."""


class ForeignOwner(Stop, StaleOwner):
    """Another PM's coordinator owns this journal."""


class TaskReopened(Stop):
    """A task of this release lost its acceptance; the PM acts before the release continues."""

    def __init__(self, message: str):
        super().__init__(message, "pm")


class DecisionNeeded(Stop):
    """Only a decision of the release approver lets this stage continue."""

    def __init__(self, stage: str, message: str):
        super().__init__(message, "release approver", f"authorize_{stage}")
        self.stage = stage


class AwaitingDecision(DecisionNeeded):
    """The runner reached a stage that no recorded decision authorizes."""

    def __init__(self, stage: str):
        super().__init__(stage, f"Stopped before {stage}: record an authorized {stage} decision to continue")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _time(value: str | None) -> datetime | None:
    if not value:
        return None
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _sha(value: object) -> bool:
    return isinstance(value, str) and SHA.fullmatch(value) is not None


def notes_sha256(text: str) -> str:
    """Digest release notes as the provider stores them, whatever their line endings."""
    return hashlib.sha256(text.replace("\r\n", "\n").replace("\r", "\n").encode()).hexdigest()


def branch_name(name: object) -> bool:
    """A plain branch name that Git accepts and that names exactly itself."""
    if not isinstance(name, str) or not name or name.startswith("-") or "@{" in name or name == "@":
        return False
    try:
        result = subprocess.run(["git", "check-ref-format", "--branch", name], capture_output=True, text=True,
                                stdin=subprocess.DEVNULL, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0 and result.stdout.strip() == name


# -- adapters ------------------------------------------------------------------


class ReleaseWorkChord:
    """The coordinator's operator-scoped WorkChord reads and release writes."""

    def __init__(self, origin: str, key: str, *, transport: httpx.BaseTransport | None = None):
        self.origin = _endpoint(origin, os.environ.get("WORKCHORD_API_PREFIX"))
        self.client = httpx.Client(base_url=self.origin + "/", timeout=20, transport=transport,
                                   headers={"X-Admin-API-Key": key})

    def _send(self, method, path, **kwargs):
        try:
            response = self.client.request(method, path, **kwargs)
        except httpx.HTTPError as exc:
            raise Hold(f"WorkChord {method} {path} did not complete; resume to reconcile") from exc
        if not response.is_success:
            refused = Hold(f"WorkChord {method} {path} refused with HTTP {response.status_code}; reconcile and resume")
            refused.status = response.status_code
            raise refused
        try:
            return response.json()
        except ValueError as exc:
            raise Hold(f"WorkChord {method} {path} answered without JSON; check the address and any proxy, then resume") from exc

    def post(self, path: str, payload: dict, reason: str):
        return self._send("POST", path, json=payload, headers={"X-Command-Reason": encode_command_reason(reason)})

    def get(self, path: str, params: dict | None = None):
        return self._send("GET", path, params=params)

    def put(self, path: str, payload: dict, reason: str):
        return self._send("PUT", path, json=payload, headers={"X-Command-Reason": encode_command_reason(reason)})

    def close(self):
        self.client.close()


class ReleaseGitHub:
    """Release reads and writes through the host's authenticated gh."""

    def __init__(self):
        self.cli = iteration_publish.GitHubCli()

    def current_base(self, repository: str, base: str) -> str:
        return self.cli.current_base(repository, base)

    def target_contains(self, repository: str, revision: str, target: str) -> bool:
        return self.cli.target_contains(repository, revision, target)

    def _api(self, path: str, *, method: str = "GET", payload: dict | None = None):
        argv = ["gh", "api", "--hostname", "github.com", "--method", method, path]
        if payload is not None:
            argv += ["--input", "-"]
        output = self.cli._run(argv, stdin=json.dumps(payload) if payload is not None else None)
        return json.loads(output) if output else None

    def commit_checks(self, repository: str, commit: str) -> dict[str, str]:
        value = self._api(f"repos/{repository}/commits/{commit}/check-runs?per_page=100&filter=latest")
        runs = value["check_runs"]
        if value["total_count"] > len(runs):
            raise Hold("Too many check runs on the release commit to read in one page")
        results: dict[str, set[str]] = {}
        for run in runs:
            outcome = ("pending" if run["status"] != "completed" else
                       "pass" if run["conclusion"] == "success" else "fail")
            results.setdefault(run["name"], set()).add(outcome)
        return {name: "fail" if "fail" in seen else "pending" if "pending" in seen else "pass"
                for name, seen in results.items()}

    def file_bytes(self, repository: str, commit: str, path: str) -> bytes:
        value = self._api(f"repos/{repository}/contents/{quote(path)}?ref={commit}")
        if not isinstance(value, dict) or value.get("type") != "file" or value.get("encoding") != "base64":
            raise Hold(f"GitHub did not return {path} at {commit} as a readable file")
        return base64.b64decode(value["content"])

    def changed_files(self, repository: str, base: str, head: str) -> set[str]:
        value = self._api(f"repos/{repository}/compare/{base}...{head}?per_page=100")
        files = value["files"]
        if len(files) >= 300 or value["merge_base_commit"]["sha"] != base:
            raise Hold("Cannot list every change between the cut and the docs commit")
        return {name for row in files for name in (row["filename"], row.get("previous_filename")) if name}

    def tag(self, repository: str, tag: str) -> dict | None:
        rows = self._api(f"repos/{repository}/git/matching-refs/tags/{quote(tag, safe='')}")
        rows = [row for row in rows if row["ref"] == f"refs/tags/{tag}"]
        if not rows:
            return None
        target = rows[0]["object"]
        if target["type"] == "commit":
            return {"commit": target["sha"], "annotated": False}
        value = self._api(f"repos/{repository}/git/tags/{target['sha']}")
        if value["object"]["type"] != "commit":
            raise Hold("Release tag does not point to a commit")
        return {"commit": value["object"]["sha"], "annotated": True, "object": target["sha"]}

    def create_tag(self, repository: str, tag: str, commit: str, message: str) -> None:
        created = self._api(f"repos/{repository}/git/tags", method="POST", payload={
            "tag": tag, "message": message, "object": commit, "type": "commit"})
        self._api(f"repos/{repository}/git/refs", method="POST", payload={"ref": f"refs/tags/{tag}", "sha": created["sha"]})

    @staticmethod
    def _release(row):
        return {"id": row["id"], "url": row["html_url"], "tag": row["tag_name"], "name": row["name"],
                "draft": row["draft"], "prerelease": row["prerelease"],
                "body_sha256": notes_sha256(row.get("body") or "")}

    def release(self, repository: str, tag: str) -> dict | None:
        rows = [row for row in self._api(f"repos/{repository}/releases?per_page=100") if row["tag_name"] == tag]
        if len(rows) > 1:
            raise Hold("More than one provider release uses the release tag")
        return self._release(rows[0]) if rows else None

    def create_release(self, repository: str, tag: str, name: str, notes: str) -> None:
        self._api(f"repos/{repository}/releases", method="POST", payload={
            "tag_name": tag, "name": name, "body": notes, "draft": False, "prerelease": False})


class LocalGit:
    """Recorded local and remote Git resources in the coordinator's repository."""

    def __init__(self, root: Path):
        self.root = root

    def _git(self, *args: str, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
        try:
            return subprocess.run(["git", *args], cwd=cwd or self.root, check=check, capture_output=True,
                                  text=True, timeout=120)
        except (OSError, subprocess.SubprocessError) as exc:
            raise Hold(f"git {args[0]} failed; inspect the repository and resume") from exc

    def check_remote(self, remote: str, repository: str) -> list[str]:
        _check_remote(self.root, remote, repository)
        return self.remote_urls(remote)

    def remote_urls(self, remote: str) -> list[str]:
        return [self._git("remote", "get-url", *direction, "--all", remote).stdout.strip()
                for direction in ([], ["--push"])]

    def worktrees(self) -> dict[str, dict]:
        rows, current = {}, None
        for line in self._git("worktree", "list", "--porcelain").stdout.splitlines():
            key, _, value = line.partition(" ")
            if key == "worktree":
                current = rows[str(Path(value).resolve())] = {"head": None, "branch": None, "locked": False}
            elif current is not None and key == "HEAD":
                current["head"] = value
            elif current is not None and key == "branch":
                current["branch"] = value.removeprefix("refs/heads/")
            elif current is not None and key == "locked":
                current["locked"] = True
        return rows

    def dirty(self, path: str, *, allow_ignored: bool = False) -> bool:
        # Removing a worktree deletes its ignored files (.env, .venv), so they count unless allowed.
        ignored = ["--ignored=no"] if allow_ignored else ["--ignored=matching"]
        return bool(self._git("status", "--porcelain", "--untracked-files=all", *ignored, cwd=Path(path)).stdout.strip())

    def remove_worktree(self, path: str) -> None:
        # Without --force Git refuses a worktree with changes or untracked files, or a locked one.
        self._git("worktree", "remove", "--", path)

    def branch_head(self, name: str) -> str | None:
        ref = f"refs/heads/{name}"
        rows = self._git("for-each-ref", "--format=%(refname) %(objectname)", ref).stdout.splitlines()
        heads = [line.split(" ", 1)[1] for line in rows if line.split(" ", 1)[0] == ref]
        return heads[0] if heads else None

    def delete_branch(self, name: str, expected: str) -> None:
        # Deletes only while the branch still points at the expected commit.
        self._git("update-ref", "-d", f"refs/heads/{name}", expected)

    def remote_head(self, remote: str, name: str) -> str | None:
        ref = f"refs/heads/{name}"
        rows = [line.split("\t") for line in self._git("ls-remote", "--refs", "--", remote, ref).stdout.splitlines()]
        heads = [row[0] for row in rows if len(row) == 2 and row[1] == ref]
        if len(heads) > 1:
            raise Hold(f"The remote reported {ref} more than once")
        return heads[0] if heads else None

    def delete_remote_branch(self, remote: str, name: str, expected: str) -> None:
        self._git("push", "--no-verify", f"--force-with-lease=refs/heads/{name}:{expected}", "--",
                  remote, f":refs/heads/{name}")


# -- plan and decisions -----------------------------------------------------------


def _strings(value) -> bool:
    return isinstance(value, list) and bool(value) and all(isinstance(item, str) and item for item in value)


def _hook_valid(hook) -> bool:
    return (isinstance(hook, dict) and set(hook) <= {"argv", "cwd", "timeout_seconds"} and _strings(hook.get("argv"))
            and (hook.get("cwd") is None or isinstance(hook["cwd"], str) and Path(hook["cwd"]).is_absolute())
            and type(hook.get("timeout_seconds", 1)) is int and 1 <= hook.get("timeout_seconds", 1) <= 86400)


def _reference_valid(hook) -> bool:
    """A hook named by its host-configured name and the digest of its approved file."""
    return (set(hook) <= {"ref", "sha256", "args", "timeout_seconds"} and HOOK_NAME.fullmatch(hook["ref"]) is not None
            and SHA256.fullmatch(hook["sha256"]) is not None
            and isinstance(hook.get("args", []), list) and all(isinstance(item, str) for item in hook.get("args", []))
            and type(hook.get("timeout_seconds", 1)) is int and 1 <= hook.get("timeout_seconds", 1) <= 86400)


def _hooks_valid(deployment: dict) -> bool:
    hooks = deployment["hooks"]
    if not any("ref" in hook for hook in hooks.values()):
        return (set(hooks) <= set(HOOKS) and {"deploy", "acceptance"} <= set(hooks) and "acceptance_key" not in deployment
                and all(_hook_valid(hook) for hook in hooks.values()))
    return (set(hooks) == {*HOOKS, TARGET} and all(_reference_valid(hook) for hook in hooks.values())
            and deployment.get("environment") and len(base64.b64decode(deployment["acceptance_key"], validate=True)) == 32)


def portable(plan: dict) -> bool:
    """Whether the plan names its hooks by reference and so holds no path of one host.

    Its deployment is verified: the target reports what it runs before and
    after every hook, so a restart can tell a lost reply from a missing effect.
    """
    return TARGET in (plan.get("deployment") or {}).get("hooks", {})


def _journal_reference(plan: dict, value: str) -> bool:
    return Path(value).is_absolute() or portable(plan) and JOURNAL_NAME.fullmatch(value) is not None


def validate_plan(plan: dict) -> dict:
    """Return the normalized plan, or hold on anything the runner cannot act on exactly."""
    try:
        known = {"schema_version", "instance", "project_id", "release_id", "version", "tag", "repository", "target",
                 "required_ci_checks", "tasks", "closeout_tasks", "protected_docs", "provider_release", "deployment",
                 "ship_at", "cleanup"}
        tag = plan["tag"]
        ok = (set(plan) <= known and plan["schema_version"] == 1 and type(plan["project_id"]) is int
              and type(plan["release_id"]) is int and isinstance(plan["version"], str) and plan["version"]
              and isinstance(tag, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", tag) is not None
              and not tag.endswith((".lock", ".")) and ".." not in tag
              and re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", plan["repository"]) is not None
              and isinstance(plan["target"], str) and re.fullmatch(r"[A-Za-z0-9._/-]+", plan["target"]) is not None
              and _strings(plan["required_ci_checks"]) and isinstance(plan["tasks"], list) and plan["tasks"])
        if not ok:
            raise ValueError
        instance = _endpoint(plan["instance"])
        ids = [entry["task_id"] for entry in plan["tasks"]]
        closeout = plan.get("closeout_tasks", [])
        if (any(type(item) is not int for item in [*ids, *closeout]) or len(set(ids)) != len(ids)
                or len(set(closeout)) != len(closeout) or set(ids) & set(closeout)):
            raise ValueError
        resources = []
        for entry in plan["tasks"]:
            if not set(entry) <= {"task_id", "journal", "resources"} or (
                    "journal" in entry and not _journal_reference(plan, entry["journal"])):
                raise ValueError
            for resource in entry.get("resources", []):
                kind = resource["kind"]
                key = "path" if kind == "worktree" else "name"
                if (kind not in RESOURCE_KINDS or set(resource) != {"kind", key} or not isinstance(resource[key], str)
                        or not resource[key] or (kind == "worktree" and not Path(resource[key]).is_absolute())
                        or (kind != "worktree" and (resource[key] == plan["target"] or not branch_name(resource[key])))):
                    raise ValueError
                resources.append(resource)
        docs = plan.get("protected_docs")
        if docs is not None and (set(docs) != {"paths"} or not _strings(docs["paths"])
                                 or any(Path(path).is_absolute() or ".." in Path(path).parts for path in docs["paths"])):
            raise ValueError
        release = plan.get("provider_release")
        if release is not None and (set(release) != {"name", "notes"} or not isinstance(release["name"], str)
                                    or docs is None or release["notes"] not in docs["paths"]):
            raise ValueError
        deployment = plan.get("deployment")
        if deployment is not None:
            passthrough = deployment.get("pass_environment", [])
            if (not set(deployment) <= {"environment", "maintenance_window_id", "hooks", "pass_environment",
                                        "acceptance_key"}
                    or ("environment" in deployment
                        and DEPLOYMENT_ENVIRONMENT.fullmatch(str(deployment["environment"])) is None)
                    or not isinstance(passthrough, list)
                    or any(not isinstance(name, str) or ENVIRONMENT_NAME.fullmatch(name) is None
                           or name in PRIVATE_ENVIRONMENT for name in passthrough)
                    or type(deployment.get("maintenance_window_id", 1)) is not int
                    or not _hooks_valid(deployment)):
                raise ValueError
        cleanup = plan.get("cleanup")
        if resources and (not isinstance(cleanup, dict)
                          or set(cleanup) - {"repository_root", "remote", "allow_ignored_files"}
                          or type(cleanup.get("allow_ignored_files", False)) is not bool
                          or not (portable(plan) or Path(cleanup.get("repository_root", "")).is_absolute())
                          or (any(item["kind"] == "remote_branch" for item in resources)
                              and (not isinstance(cleanup.get("remote"), str)
                                   or REMOTE_NAME.fullmatch(cleanup["remote"]) is None))):
            raise ValueError
        if not resources and cleanup is not None:
            raise ValueError
        if portable(plan) and (any(Path(entry["journal"]).is_absolute() for entry in plan["tasks"] if "journal" in entry)
                               or any(item["kind"] == "worktree" for item in resources)
                               or "repository_root" in (cleanup or {})):
            raise Hold("A plan with hook references is portable: name journals by file name and leave host paths out")
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise Hold("Release plan is incomplete or names an unsupported stage, hook or resource") from exc
    stages = _stages(plan)
    if plan["ship_at"] not in SHIP_BOUNDARIES or plan["ship_at"] not in stages:
        raise Hold("Set ship_at to a configured tag, provider_release or deployment stage")
    return {**plan, "instance": instance}


def _stages(plan: dict) -> list[str]:
    configured = {"cut": True, "docs": "protected_docs" in plan, "tag": True,
                  "provider_release": "provider_release" in plan, "deployment": "deployment" in plan,
                  "cleanup": any(entry.get("resources") for entry in plan["tasks"])}
    return [stage for stage in STAGES if configured[stage]]


def _record_decision(journal: dict, packet: dict) -> None:
    plan = journal["plan"]
    stage = packet.get("stage")
    allowed = {"authorized", "stage", "release_id", "plan_sha256", "decided_by", "reason", "commit", "attempt"}
    if (not set(packet) <= allowed or packet.get("authorized") is not True or stage not in _stages(plan)
            or packet.get("release_id") != plan["release_id"] or packet.get("plan_sha256") != journal["plan_sha256"]
            or not isinstance(packet.get("decided_by"), str) or not packet["decided_by"].strip()
            or not isinstance(packet.get("reason"), str) or not packet["reason"].strip()):
        due = next((name for name in _stages(plan) if name not in journal["stages"]), "deployment")
        raise DecisionNeeded(stage if stage in _stages(plan) else due, "A decision must authorize one configured stage of "
                             "this exact release plan, with its approver and reason")
    if (stage in COMMIT_STAGES or stage == "docs") != ("commit" in packet) or ("commit" in packet and not _sha(packet["commit"])):
        raise DecisionNeeded(stage, "Docs, tag, provider release and deployment decisions name the exact full commit; others name none")
    if (stage == "deployment") != ("attempt" in packet) or ("attempt" in packet and (type(packet["attempt"]) is not int or packet["attempt"] < 1)):
        raise DecisionNeeded(stage, "A deployment decision names its attempt number, starting at 1")
    sha = digest(packet)
    if any(row["sha256"] == sha for row in journal["decisions"]):
        return
    if journal["stages"].get(stage, {}).get("state") == "complete":
        raise Hold(f"The {stage} stage is already complete; a new decision cannot change it")
    journal["decisions"].append({"stage": stage, "sha256": sha, "recorded_at": _now(), "packet": packet})


def _decision(journal: dict, stage: str) -> dict | None:
    rows = [row for row in journal["decisions"] if row["stage"] == stage]
    return rows[-1] if rows else None


def _release_commit(journal: dict) -> str:
    stages = journal["stages"]
    return stages["docs"]["receipt"]["commit"] if "docs" in stages else stages["cut"]["receipt"]["target_head"]


def completed(journal: dict) -> bool:
    """Whether this release was deployed and shipped. It is history then: only its cleanup can still be due."""
    return bool(journal["stages"].get("deployment", {}).get("state") == "complete"
                and (journal["operations"].get("ship") or {}).get("receipt"))


def _commit_decision(journal: dict, decision: dict, commit: str) -> None:
    if decision["packet"]["commit"] != commit:
        raise DecisionNeeded(decision["stage"], f"The recorded {decision['stage']} decision names {decision['packet']['commit']}, "
                             f"not the release commit {commit}; record a decision for the release commit")


# -- context ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Host:
    """What the coordinator's host adds to a portable plan: its ownership, hook files and credentials."""

    actor_id: int
    installation_id: str
    generation: int
    confirm: Callable[[], None] = field(repr=False)
    hooks: dict[str, Path] = field(default_factory=dict)
    secrets: tuple[str, ...] = field(default=(), repr=False)
    repository_root: Path | None = None

    @property
    def identity(self) -> dict:
        return {"actor_id": self.actor_id, "installation_id": self.installation_id, "generation": self.generation}

    @property
    def fence(self) -> str:
        return f"{self.actor_id}:{self.generation}"

    def command(self, name: str, spec: dict) -> list[str]:
        """The approved hook file on this host; another file, even with the same name, is refused."""
        path = self.hooks.get(spec["ref"])
        if path is None or not os.access(path, os.X_OK):
            raise Hold(f"This host configures no executable for the {name} hook ({spec['ref']})")
        if _file_sha256(path) != spec["sha256"]:
            raise Hold(f"The {name} hook on this host differs from the build the release plan approves")
        return [str(path), *spec.get("args", [])]


def check_owner(journal: dict, host: Host | None) -> None:
    """Refuse a journal that a newer coordinator, or a coordinator of another PM, already continued."""
    owner = journal.get("owner")
    if owner is None:
        return
    if host is None:
        raise Hold("A supervised delivery owns this journal; continue it with deliver")
    if owner["actor_id"] != host.actor_id:
        raise ForeignOwner(f"This journal belongs to PM actor {owner['actor_id']}; have the operator reconcile it", "operator")
    if owner["generation"] > host.generation:
        raise StaleOwner(f"Coordinator generation {owner['generation']} continued this journal; "
                         f"generation {host.generation} is stale")


class Context:
    def __init__(self, path: Path, journal: dict, workchord, provider, git, host: Host | None = None):
        self.path, self.journal = path, journal
        self.plan = journal["plan"]
        self.workchord, self.provider, self.git, self.host = workchord, provider, git, host

    def save(self):
        if self.host is not None and self.path.exists():
            check_owner(load_json(self.path, "the release journal"), self.host)
        _write_atomic(self.path, self.journal)

    @property
    def saved_text(self) -> Callable[[Hold], str]:
        """How this journal keeps the reason of a hold. Only a supervised journal can move to another host."""
        return str if self.host is None else journal_text

    def confirm_owner(self):
        """Read the writer from WorkChord right before an effect; a replaced coordinator stops here."""
        if self.host is not None:
            self.host.confirm()

    @property
    def cleanup_root(self) -> Path:
        return Path((self.plan.get("cleanup") or {}).get("repository_root") or self.host.repository_root)

    def secrets(self) -> list[bytes]:
        passed = [name for name in self.plan.get("deployment", {}).get("pass_environment", [])
                  if any(marker in name.lower().replace("_", "-") for marker in (*RECOVERY_POINT_SECRET_MARKERS, "key"))]
        values = [os.environ.get(name, "") for name in (*(PRIVATE_ENVIRONMENT - {"WORKCHORD_BASE_URL"}), *passed)]
        return [value.encode() for value in (*values, *self.host.secrets) if len(value) >= 8]

    @property
    def evidence_dir(self) -> Path:
        return self.path.with_name(self.path.name + ".evidence")

    def operation(self, name: str, intent: dict) -> dict:
        operations = self.journal["operations"]
        operation = operations.setdefault(name, {"intent": intent, "attempts": [], "receipt": None})
        if operation["intent"] != intent:
            raise Hold(f"The {name} operation no longer matches its recorded intent; reconcile the journal")
        return operation

    def dispatch(self, operation: dict, action):
        _confirm_release(self)
        _confirm_tasks(self)
        self.confirm_owner()
        attempt = {"number": len(operation["attempts"]) + 1, "outcome": "in_flight", "started_at": _now()}
        operation["attempts"].append(attempt)
        self.save()
        try:
            result = action()
        except (Hold, *UNREAD) as exc:
            attempt.update(outcome="unconfirmed", finished_at=_now(), error=type(exc).__name__)
            self.save()
            raise Hold("The provider command did not confirm; resume to read back its effect") from exc
        attempt.update(outcome="returned", finished_at=_now())
        self.save()
        return result


def _issue_once(ctx: Context, name: str, intent: dict, read, create, matches):
    """Create one provider object, reading it back before and after the single permitted retry."""
    operation = ctx.operation(name, intent)
    current = read()
    if current is not None:
        if not matches(current):
            raise Hold(f"The provider already has a different {name.replace('_', ' ')}; reconcile it by hand")
    else:
        if operation["receipt"] is not None:
            raise Hold(f"The recorded {name.replace('_', ' ')} is missing at the provider; reconcile it by hand")
        if any(item["outcome"] == "returned" for item in operation["attempts"]) or len(operation["attempts"]) >= 2:
            raise Hold(f"The provider accepted the {name.replace('_', ' ')} command but shows no result; reconcile it by hand")
        ctx.dispatch(operation, create)
        current = read()
        if current is None or not matches(current):
            raise Hold(f"Provider readback does not confirm the {name.replace('_', ' ')}")
    if operation["receipt"] is None:
        operation["receipt"] = {"observed_at": _now(), **current}
    return operation["receipt"]


# -- stages -----------------------------------------------------------------------------


def _capabilities(ctx: Context) -> dict:
    """Discover the live server's operator identity and advertised features."""
    me = ctx.workchord.get("auth/me")
    if not me.get("principal") or me.get("workspace_role") != "operator":
        raise Hold("Release closeout needs the coordinator's WorkChord operator credential")
    features = me.get("features") if isinstance(me.get("features"), list) else []
    return {"features": sorted(features), "observed_at": _now()}


def _release(ctx: Context) -> dict:
    plan = ctx.plan
    release = ctx.workchord.get(f"releases/{plan['release_id']}")
    if release["id"] != plan["release_id"] or release["project_id"] != plan["project_id"]:
        raise Hold("WorkChord release identity differs from the plan")
    if release.get("version") not in (None, plan["version"]):
        raise Hold("WorkChord release version differs from the plan")
    expected = {entry["task_id"] for entry in plan["tasks"]} | set(plan.get("closeout_tasks", []))
    if set(release["task_ids"]) != expected:
        raise Hold("WorkChord release tasks differ from the plan's required and closeout tasks")
    return release


def _confirm_release(ctx: Context) -> None:
    """Hold a supervised release that somebody canceled, shipped or reopened outside this delivery."""
    if ctx.host is not None:
        _check_status(ctx, _release(ctx)["status"])


def _check_status(ctx: Context, status: str) -> None:
    shipped = (ctx.journal["operations"].get("ship") or {}).get("receipt")
    if status in ({"shipped"} if shipped else OPEN_RELEASE_STATES):
        return
    if status in OPEN_RELEASE_STATES:
        raise Stop(f"This delivery already shipped the WorkChord release, and it was set back to {status} since. It is not "
                   "shipped again. The PM must mark it as shipped again or withdraw the release", "pm")
    if status == "shipped":
        raise Stop("WorkChord release was shipped by another operation, not by this delivery. A GitHub webhook does this when "
                   "the GitHub release is published. Unless another host finished this delivery, the PM must set the "
                   "release back to building, so that the outstanding steps can run", "pm")
    raise Stop(f"WorkChord release is {status}; nothing more is done for it. The PM must reopen or withdraw it", "pm")


def merged_links(task: dict) -> list[tuple[dict, dict]]:
    """The links of a task to merged pull requests, each with what WorkChord observed of it."""
    links = [(link, link.get("metadata_json") or {}) for link in task.get("external_links", [])]
    return [(link, facts) for link, facts in links if link.get("provider") == "github"
            and facts.get("github_type") == "pull_request" and facts.get("merged") is True]


def _merged_pulls(plan: dict, task: dict) -> list[dict]:
    pulls = []
    for link, facts in merged_links(task):
        elsewhere = (str(facts.get("repo_full_name", "")).casefold() != plan["repository"].casefold()
                     or facts.get("base_ref") != plan["target"])
        if (elsewhere or facts.get("status_refresh_error")
                or not _sha(facts.get("merge_commit_sha")) or not _sha(facts.get("head_sha"))):
            way_out = ("Remove this link from the task and record the task's acceptance again" if elsewhere else
                       "Refresh this link in WorkChord")
            raise Stop(f"Task {task['id']} has a merged pull request WorkChord did not observe on the release target: "
                       f"{link['url']}. {way_out}", "pm")
        pulls.append({"url": link["url"], "head": facts["head_sha"], "branch": facts.get("head_ref"),
                      "merge_commit": facts["merge_commit_sha"], "merged_at": facts.get("merged_at"),
                      "observation_source": facts.get("observation_source")})
    return pulls


def _task_journal_merge(plan: dict, entry: dict, pulls: list[dict], directory: Path) -> dict:
    # A portable plan names the task journal beside the release journal.
    record = load_json(directory / entry["journal"], f"the journal of task {entry['task_id']}")
    receipt = (record.get("supervisor") or {}).get("operations", {}).get("merge", {}).get("receipt")
    if (record.get("schema_version") != 2 or record.get("task_id") != entry["task_id"]
            or record.get("repository") != plan["repository"] or record.get("base") != plan["target"]
            or not receipt or not _sha(receipt.get("merge_head"))):
        raise Hold(f"Task {entry['task_id']} journal holds no verified merge into the release target")
    pull = next((row for row in pulls if row["url"] == record["pr"]["url"]), None)
    if pull is None or pull["merge_commit"] != receipt["merge_head"] or pull["head"] != record["head"]:
        raise Hold(f"WorkChord's merge observation for task {entry['task_id']} differs from its journaled merge")
    return {"journal_sha256": digest(record), "merge_head": receipt["merge_head"], "branch": record["branch"]}


def _task(ctx: Context, entry: dict) -> tuple[dict, bool]:
    """Read a task and whether it is accepted; withdrawn work stops the release for the PM."""
    task_id = entry["task_id"]
    task = ctx.workchord.get(f"tasks/{task_id}")
    if task["id"] != task_id or task["project_id"] != ctx.plan["project_id"]:
        raise Hold(f"Task {task_id} identity differs from the release plan")
    accepted = task["status"] == "closed" and task.get("is_accepted") is True and bool(task.get("accepted_at"))
    state = task.get("displayed_state") or task["status"]
    if (not accepted or state in WITHDRAWN) and (
            "cut" in ctx.journal["stages"] or ctx.host and _accepted_before(ctx, task_id)):
        raise TaskReopened(f"Task {task_id} was reopened after its acceptance; it is now {state} and not accepted. The PM must "
                           f"reconcile it before release {ctx.plan['version']} continues")
    if state in WITHDRAWN:
        raise TaskReopened(f"Required task {task_id} is {state}; the PM must reconcile it or revise the release plan")
    return task, accepted


def _task_readback(ctx: Context, entry: dict) -> dict:
    task_id = entry["task_id"]
    task, accepted = _task(ctx, entry)
    if not accepted:
        raise Hold(f"Required task {task_id} is not accepted and closed")
    pulls = _merged_pulls(ctx.plan, task)
    if not pulls:
        raise Hold(f"Required task {task_id} has no merged pull request recorded by WorkChord")
    readback = {"task_id": task_id, "version": task["version"], "accepted_at": task["accepted_at"], "pulls": pulls}
    branches = {row["branch"] for row in pulls if row["branch"]}
    if entry.get("journal"):
        readback["journal"] = _task_journal_merge(ctx.plan, entry, pulls, ctx.path.parent)
        branches.add(readback["journal"]["branch"])
    readback["branches"] = sorted(branches)
    return readback


def recorded(directory: Path) -> list[dict]:
    """Every readable delivery and release journal of this host, and the files beside them."""
    journals = []
    for path in sorted(directory.glob("*.json")):
        try:
            journals.append(load_json(path))
        except Hold:
            continue
    return journals


def scope(journal: dict) -> tuple:
    """The WorkChord instance, project and repository that a delivery or release journal belongs to."""
    names = journal if "supervisor" in journal else journal["plan"]
    return names["instance"], names["project_id"], names["repository"]


def _accepted_before(ctx: Context, task_id: int) -> bool:
    """Whether a journal on this host recorded an acceptance of the task, in its delivery or at a cut."""
    for journal in recorded(ctx.path.parent):
        try:
            if scope(journal) != scope(ctx.journal):
                continue
            if "supervisor" in journal:
                found = journal["task_id"] == task_id and journal["supervisor"]["operations"].get("acceptance", {}).get("receipt")
            else:
                found = any(task["task_id"] == task_id for task in journal["stages"]["cut"]["receipt"]["tasks"])
        except UNEXPECTED:
            # Another file, a release that is not cut, or a damaged journal that the pass names on its own.
            continue
        if found:
            return True
    return False


def _confirm_tasks(ctx: Context) -> None:
    """Confirm that every task is still accepted, with the work that the release commit contains.

    The acceptance was read at the cut. A task reopened since then stops a supervised release before its next effect.
    Before the cut, only withdrawn work stops it here; the cut itself reads everything else.
    """
    if ctx.host is None:
        return
    if "cut" not in ctx.journal["stages"]:
        for entry in ctx.plan["tasks"]:
            _task(ctx, entry)
        return
    commit = _release_commit(ctx.journal)
    cut = {pull["merge_commit"] for task in ctx.journal["stages"]["cut"]["receipt"]["tasks"] for pull in task["pulls"]}
    for entry in ctx.plan["tasks"]:
        for pull in _task_readback(ctx, entry)["pulls"]:
            if pull["merge_commit"] not in cut and not ctx.provider.target_contains(
                    ctx.plan["repository"], pull["merge_commit"], commit):
                raise Hold(f"Task {entry['task_id']} has the merge {pull['merge_commit']}, which the release commit {commit} "
                           "does not contain; cut the release again with a new release journal")


def _final_ci(ctx: Context, commit: str) -> dict:
    results = ctx.provider.commit_checks(ctx.plan["repository"], commit)
    required = ctx.plan["required_ci_checks"]
    failed = sorted(name for name in required if results.get(name) == "fail")
    if failed:
        raise Hold(f"Final CI failed on {ctx.plan['target']} at {commit} ({', '.join(failed)}); fix the target and resume")
    waiting = sorted(name for name in required if results.get(name) != "pass")
    if waiting:
        raise Hold(f"Final CI on {ctx.plan['target']} at {commit} is pending or missing ({', '.join(waiting)}); resume when it passes")
    return {"commit": commit, "checks": {name: "pass" for name in required}, "observed_at": _now()}


def _cut(ctx: Context, decision: dict) -> dict:
    plan, provider = ctx.plan, ctx.provider
    release = _release(ctx)
    if release["status"] not in OPEN_RELEASE_STATES:
        raise Stop(f"WorkChord release is {release['status']}; only a planned or building release can be cut", "pm")
    tasks = [_task_readback(ctx, entry) for entry in plan["tasks"]]
    head = provider.current_base(plan["repository"], plan["target"])
    if not _sha(head):
        raise Hold("The provider returned no release target head")
    for task in tasks:
        for pull in task["pulls"]:
            if not provider.target_contains(plan["repository"], pull["merge_commit"], head):
                raise Hold(f"The release target does not contain task {task['task_id']}'s merge {pull['merge_commit']}")
            pull["head_contained"] = provider.target_contains(plan["repository"], pull["head"], head)
    receipt = {"release": {key: release[key] for key in ("id", "project_id", "status", "version", "task_ids")},
               "tasks": tasks, "target_head": head, "final_ci": _final_ci(ctx, head),
               "server": ctx.journal["server"]}
    receipt["resources"] = _record_resources(ctx, tasks)
    return receipt


def _record_resources(ctx: Context, tasks: list[dict]) -> list[dict]:
    """Bind each declared resource to its task's merged heads; anything else stays untouched."""
    by_task = {task["task_id"]: task for task in tasks}
    resources = []
    for entry in ctx.plan["tasks"]:
        task = by_task[entry["task_id"]]
        for resource in entry.get("resources", []):
            if resource["kind"] == "remote_branch" and resource["name"] not in task["branches"]:
                raise Hold(f"Remote branch {resource['name']} is not task {task['task_id']}'s published branch")
            resources.append({**resource, "task_id": task["task_id"],
                              "heads": sorted({pull["head"] for pull in task["pulls"]}),
                              "merged_heads": sorted({pull["head"] for pull in task["pulls"] if pull["head_contained"]})})
    cleanup = ctx.plan.get("cleanup") or {}
    if any(item["kind"] == "remote_branch" for item in resources):
        cleanup_remote = {"remote": cleanup["remote"],
                          "urls": ctx.git.check_remote(cleanup["remote"], ctx.plan["repository"])}
        ctx.journal["cleanup_remote"] = cleanup_remote
    return resources


def _docs(ctx: Context, decision: dict) -> dict:
    plan, provider = ctx.plan, ctx.provider
    commit, cut = decision["packet"]["commit"], ctx.journal["stages"]["cut"]["receipt"]["target_head"]
    head = provider.current_base(plan["repository"], plan["target"])
    if not provider.target_contains(plan["repository"], commit, head):
        raise Hold(f"The protected docs commit {commit} is not on {plan['target']}; merge it through review first")
    if not provider.target_contains(plan["repository"], cut, commit):
        raise Hold("The protected docs commit does not contain the cut release commit")
    # Only docs may land after the cut: anything else was not part of the read-back release.
    changed = set() if commit == cut else provider.changed_files(plan["repository"], cut, commit)
    outside = sorted(changed - set(plan["protected_docs"]["paths"]))
    if outside:
        raise Hold(f"The docs commit changes files outside the protected docs since the cut ({', '.join(outside[:10])}); "
                   "cut the release again or approve a docs-only commit")
    files = {path: hashlib.sha256(provider.file_bytes(plan["repository"], commit, path)).hexdigest()
             for path in plan["protected_docs"]["paths"]}
    return {"commit": commit, "files": files, "changed_since_cut": sorted(changed), "final_ci": _final_ci(ctx, commit)}


def _tag(ctx: Context, decision: dict) -> dict:
    plan, provider = ctx.plan, ctx.provider
    commit = _release_commit(ctx.journal)
    _commit_decision(ctx.journal, decision, commit)
    repository, tag = plan["repository"], plan["tag"]
    if not provider.target_contains(repository, commit, provider.current_base(repository, plan["target"])):
        raise Hold("The release commit is no longer on the release target")
    return _issue_once(ctx, "tag", {"tag": tag, "commit": commit}, lambda: provider.tag(repository, tag),
                       lambda: provider.create_tag(repository, tag, commit, f"Release {plan['version']}"),
                       lambda found: found["commit"] == commit)


def _provider_release(ctx: Context, decision: dict) -> dict:
    plan, provider = ctx.plan, ctx.provider
    commit = _release_commit(ctx.journal)
    _commit_decision(ctx.journal, decision, commit)
    repository, tag, settings = plan["repository"], plan["tag"], plan["provider_release"]
    notes = provider.file_bytes(repository, commit, settings["notes"])
    recorded = ctx.journal["stages"]["docs"]["receipt"]["files"][settings["notes"]]
    if hashlib.sha256(notes).hexdigest() != recorded:
        raise Hold("Release notes differ from the approved protected docs")
    found = provider.tag(repository, tag)
    if found is None or found["commit"] != commit:
        raise Hold("The release tag no longer points to the release commit")
    body_sha256 = notes_sha256(notes.decode())
    return _issue_once(ctx, "provider_release", {"tag": tag, "commit": commit, "notes_sha256": recorded},
                       lambda: provider.release(repository, tag),
                       lambda: provider.create_release(repository, tag, settings["name"], notes.decode()),
                       lambda row: (row["tag"] == tag and row["draft"] is False and row["prerelease"] is False
                                    and row["body_sha256"] == body_sha256))


def _hook_environment(ctx: Context, commit: str, evidence: Path) -> dict:
    allowed = HOOK_ENVIRONMENT | set(ctx.plan["deployment"].get("pass_environment", []))
    env = {key: value for key, value in os.environ.items()
           if (key in allowed or key.startswith("LC_")) and key not in PRIVATE_ENVIRONMENT}
    env.update(WORKCHORD_RELEASE_ID=str(ctx.plan["release_id"]), WORKCHORD_RELEASE_VERSION=ctx.plan["version"],
               WORKCHORD_RELEASE_TAG=ctx.plan["tag"], WORKCHORD_RELEASE_COMMIT=commit,
               WORKCHORD_RELEASE_EVIDENCE=str(evidence))
    environment = ctx.plan["deployment"].get("environment")
    if environment:
        env["WORKCHORD_RELEASE_ENVIRONMENT"] = environment
    return env


def _evidence(name: str, path: Path, commit: str, version: str) -> dict:
    if not path.is_file():
        if name == "maintenance":
            return {}
        raise Hold(f"The {name} hook wrote no evidence")
    data = path.read_bytes()
    try:
        value = json.loads(data)
    except ValueError:
        value = None
    if name != "maintenance" and (not isinstance(value, dict) or value.get("commit") != commit
                                  or value.get("version") != version
                                  or (name == "acceptance" and value.get("accepted") is not True)):
        raise Hold(f"The {name} evidence does not confirm {'acceptance of ' if name == 'acceptance' else ''}"
                   f"version {version} at {commit}")
    path.chmod(0o444)
    return {"evidence": str(path), "evidence_sha256": hashlib.sha256(data).hexdigest()}


def _maintenance_window(ctx: Context) -> dict | None:
    window_id = ctx.plan["deployment"].get("maintenance_window_id")
    if window_id is None:
        return None
    window = ctx.workchord.get(f"maintenance-windows/{window_id}")
    if window["id"] != window_id or window["state"] != "in_progress" or window["release_label"] != ctx.plan["version"]:
        raise Hold("The configured maintenance window for this release is not in progress")
    return {"id": window_id, "state": window["state"], "started_at": window.get("started_at"), "observed_at": _now()}


def _accepted_attempt(ctx: Context) -> dict | None:
    """A supervised deployment that was accepted, while its record in WorkChord is still outstanding."""
    return next((row for name, row in ctx.journal["operations"].items()
                 if ctx.host and name.startswith("deployment-") and row["receipt"]), None)


def _deployment(ctx: Context, decision: dict) -> dict:
    plan = ctx.plan
    commit = _release_commit(ctx.journal)
    if accepted := _accepted_attempt(ctx):
        return _accepted_deployment(ctx, accepted, accepted["intent"]["attempt"], commit)
    _commit_decision(ctx.journal, decision, commit)
    attempt = decision["packet"]["attempt"]
    operations = ctx.journal["operations"]
    earlier = [int(name.rsplit("-", 1)[1]) for name in operations if name.startswith("deployment-")]
    if any(number > attempt for number in earlier):
        raise DecisionNeeded("deployment", "A later deployment attempt is already recorded; record a decision for a new attempt")
    if attempt not in earlier and attempt != max(earlier, default=0) + 1:
        raise DecisionNeeded("deployment", f"Record a deployment decision for attempt {max(earlier, default=0) + 1}")
    operation = ctx.operation(f"deployment-{attempt}", {"commit": commit, "attempt": attempt,
                                                         "decision_sha256": decision["sha256"]})
    if portable(plan):
        return _verified_deployment(ctx, operation, attempt, commit)
    hooks = operation.setdefault("hooks", {})
    for name, state in hooks.items():
        if state["outcome"] in {"in_flight", "interrupted"}:
            state["outcome"] = "interrupted"
        if state["outcome"] != "succeeded":
            ctx.save()
            raise DecisionNeeded("deployment", f"Deployment attempt {attempt} {state['outcome']} at the {name} hook; "
                                 f"record a deployment decision for attempt {attempt + 1} to retry")
    if "maintenance_window" not in operation:
        operation["maintenance_window"] = _maintenance_window(ctx)
        ctx.save()
    configured = plan["deployment"]["hooks"]
    for name in (hook for hook in HOOKS if hook in configured):
        if name not in hooks:
            _run_hook(ctx, operation, attempt, name, commit, configured[name]["argv"])
    return _accepted_deployment(ctx, operation, attempt, commit)


def _run_hook(ctx: Context, operation: dict, attempt: int, name: str, commit: str, argv: list[str], *,
              retry: bool = False, lock: int | None = None) -> None:
    """Run one deployment hook once, with its intent saved before it starts."""
    spec, hooks = ctx.plan["deployment"]["hooks"][name], operation["hooks"]
    ctx.evidence_dir.mkdir(parents=True, exist_ok=True)
    stem = f"deployment-{attempt}-{name}{'-retry' if retry else ''}"
    evidence, log = (ctx.evidence_dir / f"{stem}.{suffix}" for suffix in ("json", "log"))
    if evidence.exists() or log.exists():
        raise Hold(f"Evidence for deployment attempt {attempt} already exists; reconcile it by hand")
    ctx.confirm_owner()
    # A journal another host may continue names its evidence without this host's directory.
    state = {"outcome": "in_flight", "started_at": _now(), "log": log.name if ctx.host else str(log)}
    env = _hook_environment(ctx, commit, evidence)
    if ctx.host:
        state.update(installation_id=ctx.host.installation_id, generation=ctx.host.generation, evidence_name=evidence.name)
        env.update(_target_environment(ctx, operation))
    if retry:
        operation.setdefault("interrupted_hooks", []).append({"hook": name, **hooks[name]})
    hooks[name] = state
    ctx.save()
    try:
        with os.fdopen(os.open(log, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as stream:
            result = subprocess.run(argv, cwd=spec.get("cwd"), env=env,
                                    stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT,
                                    timeout=spec.get("timeout_seconds", 3600), pass_fds=() if lock is None else (lock,))
        state.update(exit_code=result.returncode)
    except (OSError, subprocess.SubprocessError) as exc:
        state.update(error=type(exc).__name__)
    state["finished_at"] = _now()
    if ctx.host:
        _scrub(ctx, log)
    if state.get("exit_code") == 0:
        try:
            state.update(_hook_evidence(ctx, operation, name, evidence, commit), outcome="succeeded")
        except Hold as exc:
            state.update(outcome="failed", reason=ctx.saved_text(exc))
    else:
        state["outcome"] = "failed"
        if ctx.host:
            _scrub(ctx, evidence)
    ctx.save()
    if state["outcome"] != "succeeded":
        raise DecisionNeeded("deployment", f"Deployment attempt {attempt} failed at the {name} hook; the release is not shipped. "
                             f"Record a deployment decision for attempt {attempt + 1} to retry")


def _accepted_deployment(ctx: Context, operation: dict, attempt: int, commit: str) -> dict:
    plan, hooks = ctx.plan, operation["hooks"]
    for name, state in hooks.items():
        # Evidence recorded earlier must still be the bytes the hook wrote.
        # A host's journal names the file; any other journal holds the path as it was given.
        path = state.get("evidence") and (ctx.evidence_dir if ctx.host else Path()) / state["evidence"]
        if path and _file_sha256(path) != state["evidence_sha256"]:
            raise Hold(f"The recorded {name} evidence changed since the hook wrote it; reconcile it by hand")
    operation["receipt"] = {"attempt": attempt, "commit": commit, "accepted_at": hooks["acceptance"]["finished_at"],
                            "deployed_at": hooks["deploy"]["finished_at"],
                            "environment": plan["deployment"].get("environment"),
                            "maintenance_window": operation.get("maintenance_window"),
                            "hooks": {name: {key: hooks[name].get(key) for key in ("evidence", "evidence_sha256", "exit_code")}
                                      for name in hooks}}
    if portable(plan):
        operation["receipt"].update(deployment_id=operation["deployment_id"], backup=operation["backup"],
                                    rollback=operation["rollback"], target=operation["target_reads"][-1])
    ctx.save()
    ctx.confirm_owner()
    operation["receipt"]["workchord_record"] = _record_deployment(ctx, operation["receipt"])
    return operation["receipt"]


# -- verified deployment ------------------------------------------------------------------


def _target_environment(ctx: Context, operation: dict) -> dict:
    """What lets a target refuse a replaced coordinator or a change it did not expect."""
    before = operation.get("before") or {}
    return {"WORKCHORD_RELEASE_DEPLOYMENT_ID": operation["deployment_id"], "WORKCHORD_RELEASE_FENCE": ctx.host.fence,
            "WORKCHORD_RELEASE_PREVIOUS_COMMIT": before.get("commit") or ""}


def _redact(ctx: Context, data: bytes) -> bytes:
    data = PROTECTED_TEXT.sub(REDACTED, data)
    for secret in ctx.secrets():
        data = data.replace(secret, REDACTED)
    return data


def _scrub(ctx: Context, path: Path) -> bool:
    """Remove credentials and claim tokens from a hook's output; report whether there were any."""
    try:
        data = path.read_bytes()
        clean = _redact(ctx, data)
        if clean != data:
            # The hook may have left the file read-only, so replace it instead of writing into it.
            copy = path.with_name(path.name + ".clean")
            copy.unlink(missing_ok=True)
            copy.touch(0o600)
            copy.write_bytes(clean)
            copy.chmod(path.stat().st_mode & 0o777)
            copy.replace(path)
    except FileNotFoundError:
        return False
    except OSError as exc:
        failed = f"The hook output {path.name} cannot be checked for credentials"
        raise Stop(f"{failed}; restore access to it", "operator",
                   journal_text=f"{failed} ({failure_kind(exc)}); restore access to it") from exc
    return clean != data


def _clean_files(ctx: Context) -> None:
    """Clean what a hook wrote while its coordinator died; the caller holds the lock that shows no hook still runs."""
    # Accepted evidence was cleaned before its digest was recorded.
    accepted = {state.get("evidence") for row in ctx.journal["operations"].values() for state in row.get("hooks", {}).values()}
    for path in (*ctx.evidence_dir.glob("*.log"), *ctx.evidence_dir.glob("*.json")):
        if path.name not in accepted:
            _scrub(ctx, path)


def _hook_evidence(ctx: Context, operation: dict, name: str, path: Path, commit: str) -> dict:
    if ctx.host and _scrub(ctx, path):
        raise Hold(f"The {name} evidence carried a credential, which was removed; fix the hook")
    purpose = f"the {name} evidence"
    with reading(purpose):
        receipt = _evidence(name, path, commit, ctx.plan["version"])
    if not ctx.host:
        return receipt
    receipt["evidence"] = path.name
    value = load_json(path, purpose)
    if value.get("deployment_id") != operation["deployment_id"]:
        raise Hold(f"The {name} evidence belongs to a different deployment")
    if name == "maintenance":
        receipt["backup"] = _backup(value.get("backup"), operation["deployment_id"])
    if name == "acceptance":
        if value.get("healthy") is not True:
            raise Hold("The acceptance evidence does not report a healthy target")
        key = base64.b64decode(ctx.plan["deployment"]["acceptance_key"])
        try:
            signature = base64.b64decode(path.with_name(path.name + ".sig").read_bytes().strip(), validate=True)
            Ed25519PublicKey.from_public_bytes(key).verify(signature, path.read_bytes())
        except (OSError, ValueError, InvalidSignature) as exc:
            raise Hold("The acceptance evidence is not signed with the key the release plan names") from exc
        receipt.update(signature_verified=True, acceptance_key_sha256=hashlib.sha256(key).hexdigest())
    return receipt


def _backup(value, deployment_id: str) -> dict:
    """A backup counts only when it was read back whole and belongs to this deployment."""
    try:
        verified = (value["verified"] is True and value["deployment_id"] == deployment_id
                    and SHA256.fullmatch(value["sha256"]) is not None
                    and re.fullmatch(RECOVERY_POINT_REFERENCE_PATTERN, value["reference"]) is not None
                    and not any(marker in value["reference"].lower() for marker in RECOVERY_POINT_SECRET_MARKERS))
    except (KeyError, TypeError):
        verified = False
    if not verified:
        raise Hold("No verified backup of this deployment is confirmed")
    return {key: value[key] for key in ("reference", "sha256", "verified", "deployment_id")}


def _read_target(ctx: Context, operation: dict, commit: str, step: str) -> dict:
    """Ask the target what it runs. An unreadable target is uncertain, never empty."""
    spec = ctx.plan["deployment"]["hooks"][TARGET]
    argv = ctx.host.command(TARGET, spec)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "target.json"
        try:
            result = subprocess.run(argv, env={**_hook_environment(ctx, commit, path), **_target_environment(ctx, operation)},
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    timeout=spec.get("timeout_seconds", 120))
            value = json.loads(path.read_bytes()) if result.returncode == 0 else None
        except (OSError, subprocess.SubprocessError, ValueError):
            value = None
    try:
        fence = value["fence"] and re.fullmatch(r"([1-9][0-9]*):([1-9][0-9]*)", value["fence"])
        # Nothing deployed must be stated by an explicit null, never by a missing field.
        version = value["version"]
        named = _sha(value["commit"]) and isinstance(version, str) and version
        if (not (named or value["commit"] is None and version is None)
                or type(value["idle"]) is not bool or type(value["healthy"]) is not bool
                or (value["fence"] is not None and not fence)
                or (value["deployment_id"] is not None and SHA256.fullmatch(value["deployment_id"]) is None)
                or not (value["backup"] is None or isinstance(value["backup"], dict))):
            raise ValueError
    except (KeyError, TypeError, ValueError) as exc:
        raise Hold(f"The deployment target could not be read ({step}), so its state is uncertain. Restore the target "
                   "readback before anything else runs") from exc
    read = {"step": step, "observed_at": _now(), **{key: value[key] for key in (
        "commit", "version", "idle", "healthy", "fence", "deployment_id")}}
    if value["backup"] is not None:
        read["backup"] = {key: value["backup"].get(key) for key in ("reference", "sha256", "verified", "deployment_id")}
    read = json.loads(_redact(ctx, json.dumps(read).encode()))
    operation.setdefault("target_reads", []).append(read)
    ctx.save()
    if fence and int(fence[1]) == ctx.host.actor_id and int(fence[2]) > ctx.host.generation:
        raise StaleOwner(f"The target already serves coordinator generation {fence[2]}; "
                         f"generation {ctx.host.generation} is stale")
    return read


def _runs(read: dict, state: dict) -> bool:
    return all(read[key] == state[key] for key in ("commit", "version", "deployment_id"))


class HookRunning(Hold):
    """A deployment hook for the same target has not ended on this host."""


@contextmanager
def _hook_lock(ctx: Context):
    """Held by this process and every hook it starts, so a hook that outlives its runner stays visible.

    All releases of one project share the lock of the target environment they deploy to.
    """
    import fcntl

    name = f"{ctx.plan['project_id']}-{ctx.plan['deployment']['environment']}.hooks.lock"
    descriptor = os.open(ctx.path.with_name(name), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise HookRunning("A deployment hook of an earlier run is still running on this host; "
                              "let it finish and resume") from exc
        yield descriptor
    finally:
        os.close(descriptor)


def _first_read(ctx: Context, operation: dict, commit: str, read: dict) -> None:
    """Record what the target ran before this attempt, which is also what a rollback restores."""
    earlier = {row["deployment_id"]: row for row in ctx.journal["operations"].values() if "deployment_id" in row}
    own = earlier.get(read["deployment_id"])
    if read["deployment_id"] == operation["deployment_id"]:
        raise Hold("The target already runs this deployment but this journal does not record it; "
                   "continue with the newest copy of the journal")
    if read["commit"] == commit and own is None:
        raise Hold(f"The target already runs the release commit {commit} from a deployment this journal does not know. Follow "
                   "the runbook for a second release with the same commit, or have the operator reconcile the target")
    if read["commit"] is not None and own is None:
        _refuse_older(ctx, commit, read["commit"])
    if not read["idle"]:
        raise Hold("The deployment target is not idle; resume when its running work has ended")
    operation["before"] = {key: read[key] for key in ("commit", "version", "deployment_id")}
    # After a failed attempt the build to go back to is the one from before that attempt, with its backup.
    operation["rollback"] = own["rollback"] if own else dict(operation["before"])


def _refuse_older(ctx: Context, commit: str, running: str) -> None:
    """Hold when the target's build already contains this release; deploying it would go back."""
    try:
        newer = ctx.provider.target_contains(ctx.plan["repository"], commit, running)
    except (Hold, *UNREAD) as exc:
        raise Hold(f"GitHub cannot compare the commit {running} that the target runs with the release commit {commit}, so the "
                   "state of the target is uncertain. Nothing is deployed") from exc
    if newer:
        raise Stop(f"The target runs the newer commit {running}, which contains the release commit {commit}. This older release "
                   "is not deployed over it. Withdraw the release as the runbook describes", "release approver")


def _reconcile_hook(ctx: Context, operation: dict, attempt: int, name: str, commit: str, read: dict) -> bool:
    """Adopt an interrupted hook whose effect the target proves; True means it may run once more."""
    state, deployment_id = operation["hooks"][name], operation["deployment_id"]
    state["outcome"] = "interrupted"
    evidence, proven = ctx.evidence_dir / state["evidence_name"], {}
    try:
        if name == "maintenance" and (read.get("backup") or {}).get("deployment_id") == deployment_id:
            proven = {"backup": _backup(read["backup"], deployment_id)}
        elif name == "deploy" and _runs(read, {"commit": commit, "version": ctx.plan["version"], "deployment_id": deployment_id}):
            proven = {"deployment_id": deployment_id}
        elif name == "acceptance":
            proven = _hook_evidence(ctx, operation, name, evidence, commit)
    except Hold:
        pass
    if proven:
        state.update(proven, outcome="succeeded", confirmed_by="signed evidence" if name == "acceptance" else "target readback",
                     finished_at=_now())
        ctx.save()
        return False
    ctx.save()
    unchanged = name == "acceptance" or _runs(read, operation["before"])
    if (not unchanged or not read["idle"] or operation.get("interrupted_hooks")
            or state["installation_id"] != ctx.host.installation_id):
        raise DecisionNeeded("deployment", f"Deployment attempt {attempt} was interrupted at the {name} hook and the target does "
                             "not confirm its effect. Check that the hook has ended on the host that started it, then record a "
                             f"deployment decision for attempt {attempt + 1}")
    return True


def _verified_deployment(ctx: Context, operation: dict, attempt: int, commit: str) -> dict:
    """Deploy with a target readback before and after every hook.

    A restart asks the target, not the journal alone, whether an interrupted
    hook took effect. It runs a hook a second time only on the host that
    started it, after that hook has ended, and while the target is unchanged.
    """
    plan = ctx.plan
    operation.setdefault("deployment_id", digest({"plan": ctx.journal["plan_sha256"], **operation["intent"]}))
    hooks = operation.setdefault("hooks", {})
    for name, state in hooks.items():
        if state["outcome"] == "failed":
            raise DecisionNeeded("deployment", f"Deployment attempt {attempt} failed at the {name} hook; "
                                 f"record a deployment decision for attempt {attempt + 1} to retry")
    deployed = {"commit": commit, "version": plan["version"], "deployment_id": operation["deployment_id"]}
    with _hook_lock(ctx) as lock:
        _clean_files(ctx)
        if not ctx.provider.target_contains(plan["repository"], commit,
                                            ctx.provider.current_base(plan["repository"], plan["target"])):
            raise Hold("The release commit is no longer on the release target")
        # Check every configured build before the first hook has an effect.
        commands = {name: ctx.host.command(name, plan["deployment"]["hooks"][name]) for name in HOOKS}
        read = _read_target(ctx, operation, commit, "resume" if hooks else "before")
        if not hooks:
            # A pass that held before the first hook proves nothing about the target now.
            _first_read(ctx, operation, commit, read)
            ctx.save()
        for name in HOOKS:
            state = hooks.get(name)
            if state is None or (state["outcome"] != "succeeded"
                                 and _reconcile_hook(ctx, operation, attempt, name, commit, read)):
                _confirm_release(ctx)
                _confirm_tasks(ctx)
                if name != "acceptance":
                    # The window covers every hook that changes the target, on every pass. Acceptance only
                    # inspects what was deployed inside it, so a window that ended cannot strand that build.
                    operation["maintenance_window"] = _maintenance_window(ctx)
                _run_hook(ctx, operation, attempt, name, commit, commands[name], retry=state is not None, lock=lock)
                read = _read_target(ctx, operation, commit, f"after {name}")
            if name == "maintenance":
                # Until the deploy hook starts, the target must hold still behind a verified backup.
                operation["backup"] = hooks[name]["backup"]
                operation["rollback"].setdefault("backup", operation["backup"])
                if _backup(read.get("backup"), operation["deployment_id"]) != operation["backup"]:
                    raise Hold("The target holds a different backup than the maintenance hook made")
                if "deploy" not in hooks and not (read["idle"] and _runs(read, operation["before"])):
                    raise Hold("The target changed or is not idle after the backup; nothing is deployed")
            elif not _runs(read, deployed):
                raise Hold("The target does not run the released build; it needs an operator before anything else runs")
        if not (read["healthy"] and read["idle"]):
            raise Hold("The target is not healthy on the released build after acceptance; it needs an operator")
        return _accepted_deployment(ctx, operation, attempt, commit)


def _file_sha256(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _record_deployment(ctx: Context, receipt: dict) -> dict:
    """Record the accepted deployment on the server when it advertises release deployments.

    A server without the feature keeps the evidence in this journal only.
    """
    plan = ctx.plan
    if RELEASE_DEPLOYMENTS_FEATURE not in (ctx.journal.get("server") or {}).get("features", []):
        return {"recorded": False, "reason": f"WorkChord does not advertise {RELEASE_DEPLOYMENTS_FEATURE}; "
                                             "the deployment evidence is kept in this journal only"}
    environment = plan["deployment"].get("environment")
    if not environment:
        return {"recorded": False, "reason": "The plan names no deployment environment; "
                                             "the deployment evidence is kept in this journal only"}
    deployed_at = _time(receipt["deployed_at"]).replace(microsecond=0)
    payload = {"environment": environment, "source_revision": receipt["commit"],
               "deployed_at": deployed_at.isoformat(), "acceptance_decision": "accepted",
               "receipt_digest": receipt["hooks"]["acceptance"]["evidence_sha256"]}
    if receipt.get("backup"):
        payload["recovery_point_reference"] = receipt["rollback"]["backup"]["reference"]
    path = f"projects/{plan['project_id']}/releases/{plan['release_id']}/deployments"
    # The server keys a deployment by environment, revision and time, so a replay returns the same event.
    row = ctx.workchord.post(path, payload, f"Release {plan['version']} accepted in {environment}")
    if (row.get("release_id") != plan["release_id"] or row.get("project_id") != plan["project_id"]
            or any(row.get(key) != payload[key] for key in ("environment", "source_revision", "acceptance_decision",
                                                             "receipt_digest", "recovery_point_reference") if key in payload)
            or _time(row.get("deployed_at")) != deployed_at):
        raise Hold("WorkChord recorded a different deployment than the accepted one")
    return {"recorded": True, "id": row["id"], "deployment_key": row.get("deployment_key"), "payload": payload}


def _ship(ctx: Context) -> dict:
    """Mark the WorkChord release shipped once, at the configured acceptance boundary."""
    plan, journal = ctx.plan, ctx.journal
    boundary = journal["stages"][plan["ship_at"]]
    receipt = boundary["receipt"]
    shipped_at = receipt.get("accepted_at") or boundary["completed_at"]
    operation = ctx.operation("ship", {"release_id": plan["release_id"], "shipped_at": shipped_at,
                                       "boundary": plan["ship_at"]})
    release = _release(ctx)
    ours = _time(release.get("shipped_at")) == _time(shipped_at)
    if ctx.host is not None:
        if operation["receipt"] is None and ours and (release["status"] == "shipped" or operation["attempts"]):
            # Shipped at exactly this time by an attempt whose reply was lost, even if a person changed the status since.
            operation["receipt"] = _shipped(plan, release)
            ctx.save()
        if not completed(journal):
            _check_status(ctx, release["status"])
        if operation["receipt"] is not None:
            return operation["receipt"]
    elif release["status"] == "shipped":
        if not ours:
            raise Hold("WorkChord release was shipped by another operation; reconcile it by hand")
    elif release["status"] not in OPEN_RELEASE_STATES:
        raise Hold(f"WorkChord release is {release['status']}; it cannot be marked shipped")
    if release["status"] != "shipped":
        payload = {"status": "shipped", "shipped_at": shipped_at}
        if plan.get("deployment", {}).get("environment") and plan["ship_at"] == "deployment":
            payload["environment"] = plan["deployment"]["environment"]
        ctx.dispatch(operation, lambda: ctx.workchord.put(
            f"releases/{plan['release_id']}", payload, f"Release {plan['version']} accepted at its {plan['ship_at']} boundary"))
        release = _release(ctx)
        if release["status"] != "shipped" or _time(release.get("shipped_at")) != _time(shipped_at):
            raise Hold("WorkChord readback does not confirm the shipped release")
    if operation["receipt"] is None:
        operation["receipt"] = _shipped(plan, release)
        ctx.save()
    return operation["receipt"]


def _shipped(plan: dict, release: dict) -> dict:
    return {"observed_at": _now(), "status": "shipped", "shipped_at": release["shipped_at"], "boundary": plan["ship_at"]}


def _inventory(ctx: Context, resources: list[dict]) -> list[dict]:
    worktrees = ctx.git.worktrees()
    remote = (ctx.journal.get("cleanup_remote") or {}).get("remote")
    rows = []
    for resource in resources:
        if resource["kind"] == "worktree":
            tree = worktrees.get(str(Path(resource["path"]).resolve()))
            rows.append({**_key(resource), "present": tree is not None, "head": tree and tree["head"]})
        elif resource["kind"] == "local_branch":
            head = ctx.git.branch_head(resource["name"])
            rows.append({**_key(resource), "present": head is not None, "head": head})
        else:
            head = ctx.git.remote_head(remote, resource["name"])
            rows.append({**_key(resource), "present": head is not None, "head": head})
    return rows


def _key(resource: dict) -> dict:
    return {key: resource[key] for key in ("task_id", "kind", "path", "name") if key in resource}


def _cleanup_one(ctx: Context, resource: dict, task: dict) -> str:
    git, root = ctx.git, ctx.cleanup_root.resolve()
    if (task["status"] != "closed" or ctx.host and task.get("is_accepted") is not True
            or task.get("displayed_state") in WITHDRAWN):
        return "skipped_active"
    worktrees = git.worktrees()
    if resource["kind"] == "worktree":
        path = str(Path(resource["path"]).resolve())
        tree = worktrees.get(path)
        if tree is None:
            return "absent"
        if path == str(root):
            return "skipped_active"
        if tree["head"] not in resource["heads"]:
            return "skipped_changed"
        if tree["head"] not in resource["merged_heads"]:
            return "skipped_unmerged"
        if tree["locked"] or git.dirty(path, allow_ignored=ctx.plan["cleanup"].get("allow_ignored_files", False)):
            return "skipped_active"
        git.remove_worktree(path)
        return "removed"
    if resource["kind"] == "local_branch":
        head = git.branch_head(resource["name"])
        if head is None:
            return "absent"
        if head not in resource["heads"]:
            return "skipped_changed"
        if head not in resource["merged_heads"]:
            return "skipped_unmerged"
        if any(tree["branch"] == resource["name"] for tree in worktrees.values()):
            return "skipped_active"
        git.delete_branch(resource["name"], head)
        return "removed"
    recorded = ctx.journal["cleanup_remote"]
    if git.remote_urls(recorded["remote"]) != recorded["urls"]:
        raise Hold("The cleanup remote changed since the cut; reconcile it before removing remote branches")
    head = git.remote_head(recorded["remote"], resource["name"])
    if head is None:
        return "absent"
    if head not in resource["heads"]:
        return "skipped_changed"
    if head not in resource["merged_heads"]:
        return "skipped_unmerged"
    git.delete_remote_branch(recorded["remote"], resource["name"], head)
    return "removed"


def _cleanup(ctx: Context, decision: dict) -> dict:
    """Remove only recorded, owned resources of merged and closed tasks; safe to repeat."""
    resources = ctx.journal["stages"]["cut"]["receipt"]["resources"]
    order = {kind: index for index, kind in enumerate(RESOURCE_KINDS)}
    resources = sorted(resources, key=lambda item: order[item["kind"]])
    before = _inventory(ctx, resources)
    tasks = {task_id: ctx.workchord.get(f"tasks/{task_id}") for task_id in {item["task_id"] for item in resources}}
    run = {"started_at": _now(), "decision_sha256": decision["sha256"], "before": before, "results": []}
    ctx.journal.setdefault("cleanup_runs", []).append(run)
    ctx.save()
    for resource in resources:
        # A supervised host reads the task again right before each removal.
        task = ctx.workchord.get(f"tasks/{resource['task_id']}") if ctx.host else tasks[resource["task_id"]]
        ctx.confirm_owner()
        result = _cleanup_one(ctx, resource, task)
        run["results"].append({**_key(resource), "result": result})
        ctx.save()
    run.update(after=_inventory(ctx, resources), finished_at=_now())
    ctx.save()
    # A changed or unmerged resource is no longer provably the task's merged
    # work, so it stays in place for good. Active work may settle later.
    active = [row for row in run["results"] if row["result"] == "skipped_active"]
    if active:
        names = ", ".join(f"{row['kind']} {row.get('path') or row.get('name')}" for row in active)
        raise Hold(f"Cleanup left active resources in place: {names}. Resume after their work ends")
    return {"results": run["results"], "after": run["after"]}


HANDLERS = {"cut": _cut, "docs": _docs, "tag": _tag, "provider_release": _provider_release,
            "deployment": _deployment, "cleanup": _cleanup}


# -- command ---------------------------------------------------------------------------


def status_view(journal: dict) -> dict:
    plan = journal["plan"]
    stages = [{"stage": stage, "state": journal["stages"].get(stage, {}).get("state", "pending"),
               "authorized": _decision(journal, stage) is not None} for stage in _stages(plan)]
    shipped = (journal["operations"].get("ship") or {}).get("receipt")
    done = journal["stages"]
    commit = (done["docs"]["receipt"]["commit"] if "docs" in done else
              None if "docs" in _stages(plan) or "cut" not in done else done["cut"]["receipt"]["target_head"])
    deployment = (done.get("deployment") or {}).get("receipt") or {}
    attempts = [row for name, row in journal["operations"].items() if name.startswith("deployment-")]
    attempt = max(attempts, key=lambda row: row["intent"]["attempt"], default=None)
    return {"release_id": plan["release_id"], "version": plan["version"], "ship_at": plan["ship_at"],
            "release_commit": commit, "shipped": shipped, "stages": stages, "next": journal.get("next"),
            "deployment_record": deployment.get("workchord_record"),
            "deployment": attempt and {
                "attempt": attempt["intent"]["attempt"],
                "hooks": {name: row["outcome"] for name, row in attempt.get("hooks", {}).items()},
                "rollback": attempt.get("rollback"), "target": (attempt.get("target_reads") or [None])[-1]}}


def _open(args) -> dict:
    if args.journal.exists():
        journal = load_json(args.journal)
        if journal.get("schema_version") != 1 or journal.get("kind") != "release-closeout":
            raise Hold("Unsupported release journal")
        if args.plan is not None and digest(validate_plan(load_json(args.plan))) != journal["plan_sha256"]:
            raise Hold("This journal belongs to a different release plan")
        interrupted(journal)
        return journal
    if args.plan is None:
        raise Hold("Supply --plan to start a release journal")
    return new_journal(validate_plan(load_json(args.plan)))


def interrupted(journal: dict) -> None:
    for operation in journal["operations"].values():
        for attempt in operation["attempts"]:
            if attempt["outcome"] == "in_flight":
                attempt.update(outcome="interrupted", finished_at=_now())


def new_journal(plan: dict) -> dict:
    return {"schema_version": 1, "kind": "release-closeout", "plan": plan, "plan_sha256": digest(plan),
            "created_at": _now(), "decisions": [], "stages": {}, "operations": {}, "next": None, "server": None}


def _clients(plan: dict, resources):
    origin, key = os.environ.get("WORKCHORD_BASE_URL"), os.environ.get("WORKCHORD_ADMIN_API_KEY")
    if not origin or not key:
        raise Hold("Set WORKCHORD_BASE_URL and WORKCHORD_ADMIN_API_KEY in the coordinator process")
    workchord = ReleaseWorkChord(origin, key)
    resources.append(workchord.close)
    root = (plan.get("cleanup") or {}).get("repository_root")
    return workchord, ReleaseGitHub(), LocalGit(Path(root)) if root else None


def release(args, *, workchord=None, provider=None, git=None) -> int:
    with _journal_lock(args.journal):
        journal = _open(args)
        plan = journal["plan"]
        check_owner(journal, None)
        if portable(plan):
            raise Hold("This plan names its hooks by reference; run it with deliver on a configured host")
        closers: list = []
        try:
            if workchord is None:
                workchord, provider, git = _clients(plan, closers)
            continue_release(Context(args.journal, journal, workchord, provider, git), args.decision)
        except AwaitingDecision:
            print(json.dumps(status_view(journal), indent=2, sort_keys=True))
            raise
        finally:
            for close in closers:
                close()
    print(json.dumps(status_view(journal), indent=2, sort_keys=True))
    return 0


def continue_release(ctx: Context, decisions: list[Path] | None = None, plan: dict | None = None) -> None:
    """Record new decisions, then run every stage they authorize; the caller holds the journal's lock."""
    journal, host = ctx.journal, ctx.host
    check_owner(journal, host)
    if host is None:
        # A call that is refused here writes nothing, so a first call leaves no journal and its plan can be corrected.
        _check_call(ctx, decisions, plan)
    with _next_step(ctx):
        if host is not None:
            try:
                with _hook_lock(ctx):
                    _clean_files(ctx)
            except HookRunning:
                pass
            _check_call(ctx, decisions, plan)
        if host is not None and completed(journal) and all(stage in journal["stages"] for stage in _stages(ctx.plan)):
            # A completed release is history: WorkChord is not asked about it any more.
            journal["next"] = None
            ctx.save()
            return
        if host is not None:
            journal["owner"] = host.identity
        ctx.save()
        journal["server"] = _capabilities(ctx)
    _advance(ctx)


def _check_call(ctx: Context, decisions: list[Path] | None, plan: dict | None) -> None:
    """Refuse a call that does not belong to this release, and record its decisions."""
    if ctx.workchord.origin != ctx.plan["instance"]:
        raise Hold("Configured WorkChord endpoint differs from the release plan instance")
    if plan is not None and digest(plan) != ctx.journal["plan_sha256"]:
        raise Stop("This release already has a journal for a different plan", "coordinator")
    for path in decisions or []:
        _record_decision(ctx.journal, load_json(path, "a decision"))


@contextmanager
def _next_step(ctx: Context):
    """Record who acts next for the cause that stopped this pass, never for one that stopped an earlier pass."""
    journal = ctx.journal
    try:
        yield
    except StaleOwner:
        raise
    except (Hold, *UNREAD, *UNEXPECTED) as exc:
        stage = next((name for name in _stages(ctx.plan) if name not in journal["stages"]), ctx.plan["ship_at"])
        journal["next"] = {**next_step(exc, ctx.saved_text), "stage": stage}
        ctx.save()
        raise


def next_step(exc: BaseException, text: Callable[[Hold], str] = str) -> dict:
    """Who acts next after a hold or an unanswered read, and what stopped the release."""
    if not isinstance(exc, (Hold, *UNREAD)):
        return {"owner": "operator", "action": "reconcile", "blocker": f"An answer has an unexpected form ({type(exc).__name__})"}
    return {"owner": getattr(exc, "owner", "coordinator"), "action": getattr(exc, "action", "reconcile_and_resume"),
            "blocker": text(exc) if isinstance(exc, Hold) else
            f"Read unavailable ({journal_text(exc)}); retry the pass"}


def _advance(ctx: Context) -> None:
    journal, plan = ctx.journal, ctx.plan
    with _next_step(ctx):
        for stage in _stages(plan):
            if stage not in journal["stages"]:
                accepted = _accepted_attempt(ctx) if stage == "deployment" else None
                # What happened is still recorded, and what was delivered is still cleaned up, whatever changed since.
                if not (accepted or completed(journal)):
                    _confirm_release(ctx)
                    _confirm_tasks(ctx)
                decision = _decision(journal, stage) if accepted is None else next(
                    row for row in journal["decisions"] if row["sha256"] == accepted["intent"]["decision_sha256"])
                if decision is None:
                    raise AwaitingDecision(stage)
                receipt = HANDLERS[stage](ctx, decision)
                journal["stages"][stage] = {"state": "complete", "completed_at": _now(),
                                            "decision_sha256": decision["sha256"], "receipt": receipt}
                ctx.save()
            if stage == plan["ship_at"] and not completed(journal):
                _ship(ctx)
    journal["next"] = None
    ctx.save()


def release_status(args) -> int:
    print(json.dumps(status_view(load_json(args.journal)), indent=2, sort_keys=True))
    return 0


def add_arguments(commands) -> None:
    command = commands.add_parser(
        "release", help="Close out a release through separately authorized stages",
        description="Run in the coordinator's process with WORKCHORD_BASE_URL, WORKCHORD_ADMIN_API_KEY and authenticated gh.",
        epilog="The runner reads back the release, its required tasks, their merges and final CI before the cut, "
               "then runs each configured stage only after a recorded decision authorizes it. "
               "Exit 2 means it stopped at an unauthorized stage or a hold; resume with the same journal.")
    command.add_argument("--journal", type=Path, required=True, help="Coordinator-owned release journal")
    command.add_argument("--plan", type=Path, help="Release plan; required when the journal is new")
    command.add_argument("--decision", type=Path, action="append", help="Recorded stage decision (repeatable)")
    status = commands.add_parser("release-status", help="Show a release journal's stages without network access")
    status.add_argument("--journal", type=Path, required=True)
