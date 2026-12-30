"""Resume deliveries from publication to a verified deployment, on whichever host is configured.

One pass finds every delivery and release journal of the project under the
host's state root, takes the coordinator steps that recorded decisions already
authorize, and names who owns each remaining step. It adds no authority and no
second deployment path: the supervisor and the release runner do the work.
"""

from __future__ import annotations

import asyncio
from contextlib import ExitStack
from dataclasses import replace
from importlib.metadata import PackageNotFoundError, version as package_version
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

import httpx

from app.cli import iteration_publish as publication
from app.cli import iteration_recovery as recovery
from app.cli import iteration_release as releases
from app.cli.iteration_ci import Hold, load_json, naming_files_beside
from app.cli.iteration_coordinator import (
    Connection, Pause, Scope, _read_pm_capabilities, _validate_pm_capabilities, activate, utcnow,
)
from app.cli.iteration_profiles import ProfileError, _check, _path, _service_origin, load_profiles
from app.cli.iteration_supervisor import READBACK_ERRORS, acceptance_receipt, coordinate_delivery


FINISHED_RUNS = {"succeeded", "completed"}
OPERATOR, HOST_OWNER, PROFILE_OWNER, APPROVER = "operator", "host owner", "instance profile owner", "release approver"
RESUME_MODES = {"session", "queue"}
FOREIGN_JOURNAL = ("This journal belongs to another project, repository or WorkChord instance and counts for nothing here. "
                   "Move it out of the deliveries directory")
ARGV_PLAN = "deliver needs a plan whose deployment names its target, maintenance, deploy and acceptance hooks by reference."
# One damaged delivery or unexpected answer must not hide the others.
SHAPE_ERRORS = releases.UNEXPECTED


class Blocked(Hold):
    """A prerequisite is missing; the checks name each one and who can supply it."""

    def __init__(self, checks):
        super().__init__("Delivery prerequisites are missing")
        self.checks = checks


def runner_version() -> str | None:
    try:
        return package_version("workchord-backend")
    except PackageNotFoundError:
        return None


# -- configuration ---------------------------------------------------------------------------


class Setup:
    """One host's view of the delivery, read from operator-owned profiles and the environment."""

    def __init__(self, args):
        self.args, self.checks = args, []
        self.root = args.repository_root.resolve()
        self.environment: dict[str, str] = {}
        self.journals: list[Path] = []
        self.release_journals: dict[Path, dict] = {}
        # The releases of this instance, project and repository, each with its journal.
        self.releases: dict[int, Path] = {}
        self.decisions: dict[int, list[Path]] = {}
        # The decisions to resume saved work, by task.
        self.recovery_decisions: dict[int, list[dict]] = {}
        self.instance, self.host, self.plan = {}, {}, None
        self.repository_profile: dict = {}
        self.hooks: dict[str, Path] = {}
        self.scope = self.repository = self.directory = self.remote = None

    def check(self, name, owner, ok, missing, ready="ready"):
        _check(name, owner, bool(ok), ready if ok else missing, self.checks)
        return bool(ok)

    def secret(self, name):
        return os.environ.get(self.environment.get(name, ""), "")

    def secrets(self):
        names = self._table(self.instance, "secret_refs").values()
        values = (os.environ.get(name, "") for name in names if isinstance(name, str))
        # A shorter value is no credential, and removing it would garble the output.
        return tuple(value for value in values if len(value) >= 8)

    def read(self):
        """Check everything this host can know without the network, and report all of it at once."""
        paths = (self.args.instance_profile.resolve(), self.args.host_profile.resolve())
        self.check("profile location", HOST_OWNER, not any(path.is_relative_to(self.root) for path in paths),
                   "keep the instance and host profiles outside the checkout")
        try:
            profiles = load_profiles(self.root, *paths)
        except ProfileError:
            self.check("profiles", HOST_OWNER, False, "supply a readable instance profile and host profile")
            return
        self.instance, self.host, self.repository_profile = (profiles[name] for name in ("instance", "host", "repository"))
        text = b"".join(path.read_bytes() for path in paths)
        self.check("profile secrets", PROFILE_OWNER, not releases.PROTECTED_TEXT.search(text),
                   "remove the credential from the profile and name its environment variable in secret_refs")
        self._read_instance()
        self._read_host(paths[1].parent)
        self._read_checkout()
        if self.directory is not None and self.scope is not None:
            self._read_journals()

    def _read_instance(self):
        dispatch, coordinator, delivery = (self._table(self.instance, name) for name in ("dispatch", "coordinator", "delivery"))
        self.origin = self.instance.get("base_url")
        self.check("instance", PROFILE_OWNER, _service_origin(self.origin), "set base_url to the HTTPS or loopback origin")
        try:
            self.scope = Scope(dispatch["project_id"], dispatch["iteration_id"], coordinator["actor_id"],
                               coordinator["installation_id"])
        except (KeyError, TypeError, Pause):
            pass
        self.check("delivery scope", PROFILE_OWNER, self.scope,
                   "set dispatch.project_id, dispatch.iteration_id, coordinator.actor_id and coordinator.installation_id")
        repository = dispatch.get("repository")
        if isinstance(repository, str) and re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", repository):
            self.repository = repository
        self.check("repository", PROFILE_OWNER, self.repository, "set dispatch.repository to the authorized owner/name")
        references = self._table(self.instance, "secret_refs")
        for purpose, name in (("PM installation", coordinator.get("secret_ref")),
                              ("operator reader", delivery.get("operator_secret_ref"))):
            variable = references.get(name) if isinstance(name, str) else None
            known = isinstance(variable, str) and releases.ENVIRONMENT_NAME.fullmatch(variable) is not None
            self.environment[purpose] = variable if known else ""
            self.check(f"credential: {purpose}", OPERATOR, self.secret(purpose),
                       f"name the {purpose} secret_ref and set its environment variable")
        wanted, installed = delivery.get("runner_version"), runner_version()
        self.check("runner", HOST_OWNER, wanted and wanted == installed,
                   f"delivery.runner_version is {wanted}, but the installed version is {installed}",
                   f"version {installed}")

    def _read_host(self, base):
        root = self.host.get("state_root")
        root = _path(root, self.root) if isinstance(root, str) and root else self.root
        outside = not (root.is_relative_to(self.root) or self.root.is_relative_to(root))
        existing = next(path for path in (root, *root.parents) if path.exists())
        if self.check("state root", HOST_OWNER, outside and os.access(existing, os.W_OK | os.X_OK),
                      "set state_root to a writable directory outside the checkout"):
            self.directory = root / "deliveries"
        owner = self.stage_owner("deploy")
        self.check("stage: deploy", owner or PROFILE_OWNER, owner is None,
                   "authorize and request the deploy stage in the instance profile and authorize it in the host profile")
        delivery = self._table(self.host, "delivery")
        self.remote = delivery.get("remote", "origin")
        self.hooks = {name: _path(value, base) for name, value in self._table(delivery, "hooks").items()
                      if isinstance(value, str)}
        self.runtimes = self._table(self.host, "runtime")
        for name, runtime in self.runtimes.items():
            argv = runtime.get("argv") if isinstance(runtime, dict) else None
            ok = (isinstance(runtime, dict) and runtime.get("resume", "queue") in RESUME_MODES
                  and (runtime.get("resume", "queue") == "queue" or releases._strings(argv) and shutil.which(argv[0])))
            self.check(f"runtime: {name}", HOST_OWNER, ok,
                       'set resume to "queue", or to "session" with the argv of an installed adapter')

    def stage_owner(self, stage):
        """Who has to add a stage that a profile leaves out; None when every list of both profiles names it."""
        for owner, profile, key in ((PROFILE_OWNER, self.instance, "authorized_stages"),
                                    (PROFILE_OWNER, self.instance, "requested_stages"), (HOST_OWNER, self.host, "authorized_stages")):
            if not releases._strings(profile.get(key)) or stage not in profile[key]:
                return owner
        return None

    def owns(self, journal):
        """Whether a delivery or release journal belongs to this instance, project and repository."""
        return releases.scope(journal) == (_service_origin(self.origin) and publication._endpoint(self.origin),
                                           self.scope.project, self.repository)

    def _read_checkout(self):
        for tool in ("git", "gh"):
            self.check(f"tool: {tool}", HOST_OWNER, shutil.which(tool), f"install {tool} on the runner's PATH")
        try:
            signed_in = subprocess.run(["gh", "auth", "status", "--hostname", "github.com"], capture_output=True,
                                       stdin=subprocess.DEVNULL, timeout=30).returncode == 0
        except (OSError, subprocess.SubprocessError):
            signed_in = False
        self.check("GitHub access", HOST_OWNER, signed_in, "sign gh in to github.com for this host")
        try:
            publication._check_remote(self.root, self.remote, self.repository)
            ok = True
        except (Hold, TypeError):
            ok = False
        self.check("checkout", HOST_OWNER, ok,
                   f"run from a checkout whose {self.remote} remote is https://github.com/{self.repository}")

    def _read_journals(self):
        plans = []
        for path in sorted(self.directory.glob("*.json")):
            try:
                record = load_json(path)
                if record.get("kind") == "release-closeout":
                    if not releases.portable(releases.validate_plan(record["plan"])):
                        self.check(f"journal: {path.name}", OPERATOR, False, f"{ARGV_PLAN} Move this file out of the deliveries "
                                   "directory and continue it with `workchord-iteration release`")
                        continue
                    self.release_journals[path] = record
                    release_id = record["plan"]["release_id"]
                    twin = self.releases.setdefault(release_id, path) if self.owns(record) else path
                    if twin != path:
                        self.check(f"journal: {path.name}", OPERATOR, False, f"{twin.name} is also a journal of release "
                                   f"{release_id}; move the one that no longer counts out of the deliveries directory")
                    # A finished deployment no longer needs its hooks on this host.
                    if record["stages"].get("deployment", {}).get("state") != "complete":
                        plans.append((path.name, record["plan"], OPERATOR))
                elif "supervisor" in record:
                    if record["schema_version"] != 2:
                        raise ValueError
                    self.journals.append(path)
            except (Hold, *SHAPE_ERRORS):
                self.check(f"journal: {path.name}", OPERATOR, False,
                           "restore this unreadable journal; nothing is inferred from it")
        if self.args.plan is not None:
            try:
                plan = releases.validate_plan(load_json(self.args.plan))
                if self.check("release plan: portable", APPROVER, releases.portable(plan),
                              f"{ARGV_PLAN} Name them by reference, or use the plan with `workchord-iteration release`"):
                    self.plan = plan
                    self.releases.setdefault(plan["release_id"], self.directory / f"release-{plan['release_id']}.json")
                    plans.append(("release plan", plan, APPROVER))
            except Hold as exc:
                self.check("release plan", APPROVER, False, str(exc))
        for name, plan, owner in plans:
            self._read_plan(name, plan, owner)
        for path in self.args.decision or []:
            try:
                packet = load_json(path)
            except Hold:
                packet = {}
            release_id = packet.get("release_id")
            if release_id is None and type(packet.get("task_id")) is int:
                self._read_recovery_decision(path, packet)
                continue
            if self.check(f"decision: {path.name}", APPROVER, type(release_id) is int and release_id in self.releases,
                          "supply a readable decision for a release this host has a plan or journal for"):
                self.decisions.setdefault(release_id, []).append(path)

    def _read_recovery_decision(self, path, packet):
        try:
            same = (publication._endpoint(packet["instance"]) == publication._endpoint(self.origin)
                    and packet["project_id"] == self.scope.project)
        except (Hold, *SHAPE_ERRORS):
            same = False
        if self.check(f"decision: {path.name}", "pm", same, "the decision names another WorkChord instance or project"):
            self.recovery_decisions.setdefault(packet["task_id"], []).append(packet)

    def _read_plan(self, name, plan, owner):
        self.check(f"{name}: scope", owner, self.owns({"plan": plan}), FOREIGN_JOURNAL if owner == OPERATOR else
                   "the plan names another project, repository or WorkChord instance than the profile")
        for entry in plan["tasks"]:
            if "journal" in entry:
                self.check(f"{name}: task {entry['task_id']} journal", HOST_OWNER, (self.directory / entry["journal"]).is_file(),
                           f"copy {entry['journal']} into the deliveries directory of this host")
        deployment = plan["deployment"]
        host = self.release_host(0, lambda: None)
        for hook, spec in deployment["hooks"].items():
            try:
                host.command(hook, spec)
                reason = None
            except Hold as exc:
                reason = f"{exc}. Restore the approved file, or withdraw the release and cut it again with a new plan"
            self.check(f"{name}: {hook} hook", HOST_OWNER, reason is None, reason)
        names = deployment.get("pass_environment", [])
        private = sorted(set(names) & set(self.environment.values()))
        self.check(f"{name}: hook environment", HOST_OWNER, not private and all(os.environ.get(key) for key in names),
                   "WorkChord credentials cannot be passed to a hook" if private else
                   f"set {', '.join(key for key in names if not os.environ.get(key))}")

    @staticmethod
    def _table(value, key):
        table = value.get(key)
        return table if isinstance(table, dict) else {}

    def release_host(self, generation, confirm):
        return releases.Host(actor_id=self.scope.pm, installation_id=self.scope.installation, generation=generation,
                             confirm=confirm, hooks=self.hooks, secrets=self.secrets(), repository_root=self.root)


# -- WorkChord session --------------------------------------------------------------------------


async def _check_server(setup):
    """Read the live contract, both identities and the current writer without changing anything."""
    args, scope = setup.args, setup.scope
    async with httpx.AsyncClient(base_url=setup.origin, trust_env=False, timeout=20) as client:
        installation = Connection(client, setup.secret("PM installation"))
        try:
            capabilities = await _read_pm_capabilities(installation)
            _validate_pm_capabilities(capabilities, scope.pm)
            iteration = await installation.call(f"/iterations/{scope.iteration}")
            status = await installation.call("/agent/me/pm-harnesses")
            enrolled = any(row["id"] == scope.installation and row["current"] for row in status["installations"])
            free = args.handover or not status["active_installation_id"]
            project, generation = iteration["project_id"], status["generation"]
        except (Pause, *SHAPE_ERRORS) as exc:
            known = isinstance(exc, Pause)
            setup.check("WorkChord contract", exc.owner if known else OPERATOR, False,
                        known and exc.corrective_action or
                        f"the live contract cannot be confirmed ({exc if known else 'unknown shape'})")
            return
        setup.check("WorkChord contract", OPERATOR, True, "", f"server {capabilities.get('server_version')}")
        setup.check("iteration", "pm", project == scope.project, "the iteration belongs to another project")
        setup.check("PM installation", OPERATOR, enrolled, "enroll this PM installation")
        setup.check("writer", OPERATOR, generation == args.expected_generation and free,
                    f"check_existing_writer: the current generation is {generation}; confirm that no other "
                    "coordinator is working, then pass that generation with --handover")


async def _activate(setup):
    async with httpx.AsyncClient(base_url=setup.origin, trust_env=False, timeout=20) as client:
        return await activate(setup.scope, Connection(client, setup.secret("PM installation")),
                              setup.args.expected_generation, handover=setup.args.handover, require_open=False)


def _confirmation(setup, writer):
    """Read from WorkChord that this process is still the PM's only writer."""
    async def check():
        async with httpx.AsyncClient(base_url=setup.origin, trust_env=False, timeout=20) as client:
            await replace(writer, session=Connection(client, writer.session.credential)).check(utcnow)

    def confirm():
        try:
            asyncio.run(check())
        except Pause as exc:
            raise releases.StaleOwner(f"This coordinator is no longer the confirmed writer ({exc}); nothing more is written") from None
    return confirm


# -- one pass -------------------------------------------------------------------------------------


def _worker_run(record, workchord):
    run = workchord.get(f"agent/runs/{record['run_id']}")
    if any(run.get(key) != record[key] for key in ("task_id", "actor_id", "assignment_id")):
        raise Hold("WorkChord's run belongs to another actor or assignment; the claim cannot be adopted")
    return run


def _task_route(setup, record, run, coordinator, workchord):
    """Let the task's state on the server decide before this journal does.

    The journal may belong to an attempt that was given up or returned. Work
    that is accepted or waits for its review is never sent to a new attempt.
    A recorded acceptance counts only while the server still confirms it.
    None means that the journal's own next step still applies.
    """
    # The run was read first: a submission that commits in between then shows as finished work, not as rework.
    task = workchord.get(f"tasks/{record['task_id']}")
    newer = max((row for row in coordinator.assignments(record["task_id"], "execution")
                 if row["id"] > record["assignment_id"] and row["state"] != "cancelled"),
                key=lambda row: row["id"], default=None)
    submitted = run is None or run["status"] in FINISHED_RUNS
    state = task.get("displayed_state") or task["status"]

    def route(role, action, blocker, *, stage=record["stage"], actor=None, **extra):
        return {"stage": stage, "next_owner": role and {"role": role, "actor_id": actor}, "next_action": action,
                "blocker": blocker, **extra}

    live = newer is not None and newer["state"] in {"queued", "accepted"}
    if acceptance_receipt(record["supervisor"]) and not (state == "closed" and task.get("is_accepted") is True):
        # Why it was reopened is not known here, so only the PM or an attempt that already exists can continue.
        if not (state == "resolved" and newer or live and state not in {*releases.WITHDRAWN, "postponed"}):
            return route("pm", "reconcile", f"The task was reopened after its acceptance; it is now {state} and not "
                         "accepted. The PM must reconcile it", stage="reopened", actor=setup.scope.pm)
    if state in releases.WITHDRAWN:
        return route(None, None, None, stage="withdrawn")
    if state == "postponed":
        return route("pm", "hold", "The task is postponed; the PM decides when it continues", actor=setup.scope.pm)
    if state == "closed" and task.get("is_accepted") is not True:
        return route("pm", "reconcile", "The task was closed without an acceptance; the PM must reconcile it",
                     actor=setup.scope.pm)
    if state in {"closed", "resolved"}:
        if submitted and newer is None:
            if state == "resolved" or run is None:
                return None
            return route("worker", "confirm_submit", "WorkChord already accepted this run's submission; the same worker "
                         "resumes the journal to confirm it", actor=record["actor_id"], acceptance=True)
        if state == "closed":
            return route("coordinator", "deliver_release", "Another attempt of this task was accepted; its release and "
                         "deployment are not finished", stage="superseded", acceptance=True)
        return route("reviewer", "review", "Another attempt of this task is implemented and waits for its review and merge",
                     stage="superseded")
    if live:
        return route("worker", "continue_newer_attempt", f"Assignment {newer['id']} carries this task now",
                     stage="superseded", actor=newer["actor_id"])
    # The acceptance may have passed while no coordinator ran, but the merge it needed is on record.
    merged = [link["url"] for link in task.get("external_links", []) if (link.get("metadata_json") or {}).get("merged") is True]
    if submitted and record.get("pr") and record["pr"]["url"] in merged:
        return route("pm", "reconcile", f"The task is {state}, but this attempt's pull request is already merged. The PM must "
                     "reconcile it", stage="reopened", actor=setup.scope.pm)
    if submitted or newer:
        return route("pm", "requeue_for_new_attempt", "The submitted work was returned; the PM must authorize a new attempt",
                     actor=setup.scope.pm)
    return None


def _worker_route(setup, record, run):
    """Say how the worker's unfinished step can continue without the session that started it.

    The runtime's own adapter decides whether its session can continue. The
    original claim stays with its actor: nothing here can hand it to another.
    """
    sessions = run.get("harness_sessions")
    kind = sessions[-1]["kind"] if sessions else run.get("tool_name")
    route = {"runtime": {"kind": kind, "model": run.get("model")}}
    requeue = {"next_owner": {"role": "pm", "actor_id": setup.scope.pm}, "next_action": "requeue_for_new_attempt"}
    if run["status"] in FINISHED_RUNS:
        # Its reply was lost, not its work: a new attempt here would implement the task twice.
        return {**route, "next_owner": {"role": "worker", "actor_id": record["actor_id"]}, "next_action": "confirm_submit",
                "blocker": "WorkChord already holds this run's submission; the same worker resumes the journal to confirm it"}
    if run["status"] != "running":
        return {**route, **requeue, "blocker": f"The original run is {run['status']}; the PM must authorize a new attempt"}
    adapter = setup.runtimes.get(kind)
    if adapter is None:
        return {**route, "next_owner": {"role": "operator", "actor_id": None}, "next_action": "hold",
                "blocker": f"This host has no adapter for the runtime {kind}; configure one, or have the PM "
                           "requeue the task for a new attempt"}
    if recovery.session_resumable(setup, adapter, run):
        return {**route, "next_owner": {"role": "worker", "actor_id": record["actor_id"]}, "next_action": "resume_session",
                "blocker": None}
    return {**route, **requeue, "blocker": f"The {kind} runtime cannot continue the original session; the PM must authorize a "
                                          "new attempt. While the claim is live, the same worker can still resume the journal"}


def _delivery(setup, path, host, clients):
    provider, _, coordinator, workchord = clients
    entry = {"journal": path.name}

    def claim(record):
        if not setup.owns(record):
            raise releases.Stop(FOREIGN_JOURNAL, OPERATOR)
        releases.check_owner(record, host)
        record["owner"] = host.identity

    def confirm_merge():
        if owner := setup.stage_owner("merge"):
            raise releases.Stop("The merge stage is not authorized in the instance and host profiles", owner, "authorize_merge")
        host.confirm()

    try:
        record = load_json(path)
        claim(dict(record))
        entry.update(task_id=record["task_id"], revision=record["head"], base_revision=record["base_head"])
        run = None if record["stage"] in publication.SUBMITTED else _worker_run(record, workchord)
        if settled := _task_route(setup, record, run, coordinator, workchord):
            return {**entry, **settled}
        view = coordinate_delivery(path, setup.root, provider=provider, coordinator=coordinator, claim=claim,
                                   confirm_merge=confirm_merge)
        entry.update({key: view[key] for key in ("stage", "next_owner", "next_action", "blocker")})
        if view["stage"] == "accepted":
            entry["acceptance"] = view["operations"]["acceptance"]["verified"]
        if view["next_owner"]["role"] in {"worker", "pm"} and run is not None:
            entry.update(journal_action=view["next_action"])
            entry.update(_worker_route(setup, record, run))
            if entry["next_action"] == "requeue_for_new_attempt" and run["status"] == "running":
                # WorkChord refuses to recover an attempt whose claim still lives.
                entry["retry_at"] = workchord.get(f"tasks/{record['task_id']}").get("claim_expires_at")
    except (Hold, *READBACK_ERRORS) as exc:
        entry.update(_held(setup, exc), next_action="reconcile")
    except SHAPE_ERRORS as exc:
        entry.update(_unexpected(path, exc))
    return entry


def _held(setup, exc):
    """The owner and action for what stopped this step now, whatever an earlier pass recorded."""
    step = releases.next_step(exc)
    return {"next_owner": {"role": step["owner"], "actor_id": setup.scope.pm if step["owner"] == "pm" else None},
            "next_action": step["action"], "blocker": step["blocker"]}


def _unexpected(path, exc):
    return {"next_owner": {"role": OPERATOR, "actor_id": None}, "next_action": "reconcile",
            "blocker": f"{path.name} or a WorkChord answer about it has an unexpected form ({type(exc).__name__}); "
                       "have the operator inspect it"}


def _run_release(setup, path, plan, decisions, host, clients):
    _, provider, _, workchord = clients
    with publication._journal_lock(path):
        journal = load_json(path) if path.exists() else releases.new_journal(plan)
        releases.interrupted(journal)
        entry = {"journal": path.name, "release_id": journal["plan"]["release_id"]}
        try:
            if not setup.owns(journal):
                raise releases.Stop(FOREIGN_JOURNAL, OPERATOR)
            releases.continue_release(releases.Context(
                path, journal, workchord, provider, releases.LocalGit(setup.root), host), decisions, plan)
        except (Hold, *READBACK_ERRORS) as exc:
            entry.update(_held(setup, exc))
        except SHAPE_ERRORS as exc:
            entry.update(_unexpected(path, exc))
        view = releases.status_view(journal)
        return {**entry, **{key: view[key] for key in ("version", "release_commit", "stages", "shipped", "deployment")}}


class History:
    """What the journals of this host prove about deployed work; derived on every pass and never stored."""

    def __init__(self, setup, provider):
        self.setup, self.provider, self.plans, self.merges = setup, provider, [], {}
        for journal in releases.recorded(setup.directory):
            try:
                if not setup.owns(journal):
                    continue
                if "supervisor" in journal:
                    self._task_journal(journal)
                elif journal.get("kind") == "release-closeout":
                    self._release_journal(journal)
            except SHAPE_ERRORS:
                # A delivery that is not merged, or a damaged journal that the pass names on its own. It proves nothing.
                continue

    def _task_journal(self, journal):
        merge = journal["supervisor"]["operations"]["merge"]["receipt"]["merge_head"]
        self._merge(journal["task_id"], journal["base"], journal["pr"]["url"], merge)

    def _release_journal(self, journal):
        plan = journal["plan"]
        done = releases.completed(journal)
        release = {"version": plan["version"], "target": plan["target"], "done": done, "merges": set(), "tasks": {
            *(entry["task_id"] for entry in plan["tasks"]), *plan.get("closeout_tasks", [])}}
        for task in journal["stages"]["cut"]["receipt"]["tasks"] if "cut" in journal["stages"] else ():
            for pull in task["pulls"]:
                release["merges"].add(pull["merge_commit"])
                self._merge(task["task_id"], plan["target"], pull["url"], pull["merge_commit"])
        if done:
            release.update(commit=releases._release_commit(journal),
                           shipped_at=releases._time(journal["operations"]["ship"]["receipt"]["shipped_at"]))
        self.plans.append(release)

    def _merge(self, task_id, target, url, commit):
        self.merges.setdefault(task_id, {})[url, commit] = target

    def _accepted_merges(self, task, targets):
        """The merges into a release target that WorkChord links or a journal recorded, and the pull requests left out."""
        merges = {commit: url for (url, commit), target in self.merges.get(task["id"], {}).items() if target in targets}
        known, unnamed, others = set(merges.values()), [], []
        for link, facts in releases.merged_links(task):
            if (str(facts.get("repo_full_name", "")).casefold() != self.setup.repository.casefold()
                    or facts.get("base_ref") not in targets):
                others.append(link["url"])
            elif releases._sha(facts.get("merge_commit_sha")):
                merges[facts["merge_commit_sha"]] = link["url"]
            elif link["url"] not in known:
                unnamed.append(link["url"])
        return merges, unnamed, others

    def _holds(self, release, commit):
        # The cut already proved that the release commit contains these.
        return commit in release["merges"] or self.provider.target_contains(self.setup.repository, commit, release["commit"])

    def settle(self, task, *, accepted=True):
        """Why this accepted task is not deployed yet, or None when it is; and its pull requests that do not count."""
        listing = [release for release in self.plans if task["id"] in release["tasks"]]
        if not listing:
            return "No release plan on this host lists this task. Add it to the plan of a release that delivers it", []
        merges, unnamed, others = self._accepted_merges(task, {release["target"] for release in listing})
        if unnamed:
            return f"WorkChord names no merge commit for {', '.join(unnamed)}", others
        if not merges:
            return "No merged pull request into the release target is known for this task, so nothing proves its deployment", others
        candidates = [release for release in self.plans if release["done"]]
        waiting = ", ".join(sorted(release["version"] for release in listing if not release["done"]))
        waiting = f"Release {waiting} lists the task and is not finished" if waiting else (
            "Deliver it with a later release that lists the task")
        if accepted:
            accepted_at = releases._time(task["accepted_at"])
            earlier = [release for release in candidates if release["shipped_at"] < accepted_at]
            again = [release for release in earlier if release in listing]
            candidates = [release for release in candidates if release["shipped_at"] >= accepted_at
                          and (release in listing or not again)]
            if again and not candidates:
                versions = ", ".join(release["version"] for release in again)
                missing = [commit for commit in merges if not any(commit in release["merges"] for release in again)]
                with_merge = f" with merge {', '.join(sorted(missing))}" if missing else ""
                return f"The task was accepted again{with_merge} after release {versions} was shipped. {waiting}", others
        if not candidates:
            return f"Accepted; no finished release holds it yet. {waiting}", others
        lacking, unread = set(), False
        for release in sorted(candidates, key=lambda row: row["shipped_at"], reverse=True):
            try:
                absent = [commit for commit in merges if not self._holds(release, commit)]
            except (Hold, *READBACK_ERRORS):
                unread, absent = True, list(merges)
            if not absent:
                return None, others
            lacking.update(absent)
        found = "GitHub could not confirm that a finished release holds" if unread else "No finished release holds"
        return f"{found} merge {', '.join(sorted(lacking))}. {waiting}", others


def _settle(setup, entry, history, workchord):
    """Show an accepted task as deployed only while the journals and the task itself, read again now, prove it."""
    reopened = entry.get("stage") == "reopened"
    if not (reopened or entry.get("acceptance") and entry["next_action"] in {"deliver_release", "confirm_submit"}):
        return
    try:
        task = workchord.get(f"tasks/{entry['task_id']}")
        state = task.get("displayed_state") or task["status"]
        accepted = state == "closed" and task.get("is_accepted") is True
        if reopened:
            # A task that was canceled after its deployment leaves nothing to deliver.
            if state in releases.WITHDRAWN and history.settle(task, accepted=False)[0] is None:
                entry.update(stage="withdrawn", next_owner=None, next_action=None, blocker=None)
            return
        if not accepted:
            entry.update(stage="reopened", next_owner={"role": "pm", "actor_id": setup.scope.pm}, next_action="reconcile",
                         blocker=f"The task was reopened during this pass; it is now {state}. The PM must reconcile it")
            return
        reason, others = history.settle(task)
    except (Hold, *READBACK_ERRORS) as exc:
        entry.update(_held(setup, exc), next_action="reconcile")
        return
    except SHAPE_ERRORS as exc:
        entry.update(_unexpected(setup.directory / entry["journal"], exc))
        return
    if others:
        entry["pull_requests_not_counted"] = others
    if reason is None:
        entry.update(stage="deployed" if entry["stage"] == "accepted" else entry["stage"], next_owner=None,
                     next_action=None, blocker=None)
    elif entry["next_action"] == "deliver_release":
        entry["blocker"] = reason


def _speaks_for(row, entry, waiting):
    """Whether a row under `retained` says the next step of this delivery too.

    A task in the recovery list has one next step, whatever its journals say. The row of a used decision speaks only for
    an attempt that a newer one replaced, and never to say that the decision has to go. A journal that was not judged has
    no stage, and its own step stays.
    """
    if not (entry.get("next_action") and row["next_action"] and entry.get("stage")):
        return False
    return entry["task_id"] in waiting or entry["stage"] == "superseded" and row["next_action"] != "drop_decision"


def _recover(setup, writer, clients, deliveries):
    """What waits in the recovery list and what became of a used decision, one row for each task."""
    async def survey():
        async with httpx.AsyncClient(base_url=setup.origin, trust_env=False, timeout=20) as client:
            session = Connection(client, writer.session.credential)
            return await recovery.survey(setup, replace(writer, session=session), clients)

    found, waiting = asyncio.run(survey())
    rows = {row["task_id"]: row for row in found.get("retained", ())}
    for entry in deliveries:
        if (row := rows.get(entry.get("task_id"))) and _speaks_for(row, entry, waiting):
            entry.update({key: row[key] for key in ("next_owner", "next_action", "blocker", "retry_at", "retry_when")})
    return found


def _pass(setup, host, clients):
    deliveries = [_delivery(setup, path, host, clients) for path in setup.journals]
    results = []
    known = {path: journal["plan"]["release_id"] for path, journal in setup.release_journals.items()}
    known.update({path: release_id for release_id, path in setup.releases.items()})
    for path, release_id in sorted(known.items(), key=lambda row: (row[1], row[0])):
        plan = setup.plan if setup.plan is not None and setup.plan["release_id"] == release_id else None
        try:
            results.append(_run_release(setup, path, plan, setup.decisions.get(release_id), host, clients))
        except (Hold, *READBACK_ERRORS) as exc:
            results.append({"journal": path.name, "release_id": release_id, **_held(setup, exc)})
        except SHAPE_ERRORS as exc:
            results.append({"journal": path.name, "release_id": release_id, **_unexpected(path, exc)})
    _, provider, _, workchord = clients
    history = History(setup, provider)
    for entry in deliveries:
        _settle(setup, entry, history, workchord)
    return deliveries, results


def _emit(setup, result):
    text = json.dumps(result, sort_keys=True)
    for secret in setup.secrets():
        text = text.replace(secret, releases.REDACTED.decode())
    print(text, flush=True)


def deliver(args, *, provider=None):
    setup = Setup(args)
    setup.read()
    try:
        if all(row["status"] == "ready" for row in setup.checks):
            asyncio.run(_check_server(setup))
            _check_operator(setup)
        if any(row["status"] != "ready" for row in setup.checks):
            raise Blocked(setup.checks)
        if args.check:
            _emit(setup, {"action": "ready", "checks": setup.checks})
            return 0
        # Everything above only read. Taking the writer session is the first write.
        writer = asyncio.run(_activate(setup))
    except Blocked as exc:
        _emit(setup, {"action": "hold", "reason": "missing_prerequisites", "checks": exc.checks})
        return 2
    except Pause as exc:
        _emit(setup, {"action": "hold", "reason": str(exc), "owner": exc.owner, "corrective_action": exc.corrective_action})
        return 2
    except SHAPE_ERRORS as exc:
        _emit(setup, {"action": "hold", "reason": "check_writer_receipt", "owner": OPERATOR, "corrective_action":
                      f"WorkChord's answer to the writer activation has an unexpected form ({type(exc).__name__}). Read the "
                      "current generation before another pass"})
        return 2
    host = setup.release_host(writer.generation, _confirmation(setup, writer))
    setup.directory.mkdir(parents=True, exist_ok=True)
    with ExitStack() as resources:
        workchord = releases.ReleaseWorkChord(setup.origin, setup.secret("operator reader"))
        resources.callback(workchord.close)
        coordinator = publication.CoordinatorReadbackClient(setup.origin, setup.secret("operator reader"))
        resources.callback(coordinator.client.close)
        clients = (provider or publication.GitHubCli(repository_root=setup.root), provider or releases.ReleaseGitHub(),
                   coordinator, workchord)
        with naming_files_beside(setup.directory, setup.releases.values()):
            deliveries, results = _pass(setup, host, clients)
            found = _recover(setup, writer, clients, deliveries)
    waiting = any(entry.get("next_action") for entry in (*deliveries, *results, *found.get("retained", ())))
    _emit(setup, {"action": "waiting" if waiting else "complete", "deliveries": deliveries, "releases": results, **found,
                  "project": setup.scope.project, "iteration": setup.scope.iteration, "pm": setup.scope.pm,
                  "host": setup.scope.installation, "generation": writer.generation, "at": utcnow().isoformat()})
    return 2 if waiting else 0


def _check_operator(setup):
    client = releases.ReleaseWorkChord(setup.origin, setup.secret("operator reader"))
    try:
        me = client.get("auth/me")
        ok = isinstance(me, dict) and bool(me.get("principal")) and me.get("workspace_role") == "operator"
    except Hold:
        ok = False
    finally:
        client.close()
    setup.check("operator reader", OPERATOR, ok, "supply a WorkChord operator credential for the reads and the release record")


def add_arguments(commands):
    parser = commands.add_parser(
        "deliver", help="Resume every recorded delivery through its verified deployment",
        description="Run on a supervised host with profiles outside the checkout. One pass reconciles WorkChord, Git and "
                    "the deployment target, then takes only the steps that recorded decisions already authorize.",
        epilog="Exit 2 means a prerequisite is missing or someone else owns the next step; the JSON output names both. "
               "Use --check to test the prerequisites without any write.")
    parser.add_argument("--instance-profile", type=Path, required=True)
    parser.add_argument("--host-profile", type=Path, required=True)
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument("--expected-generation", type=int, required=True, help="PM writer generation observed before this pass")
    parser.add_argument("--handover", action="store_true", help="Explicitly replace the current writer")
    parser.add_argument("--plan", type=Path, help="Portable release plan that starts a release journal")
    parser.add_argument("--decision", type=Path, action="append", help="Recorded stage decision (repeatable)")
    parser.add_argument("--check", action="store_true", help="Report the prerequisites and stop before any write")
