"""Find the saved work of ended attempts and name its one next step.

WorkChord's recovery list says which tasks lost their attempt. For each of them
one ordered list decides: the first line that fits names the owner, the action
and the earliest retry. Every fact is read again in each pass from WorkChord,
Git and GitHub, so another host reaches the same line. What cannot be read is a
hold for that task alone.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import re
import subprocess

from app.cli import iteration_coordinator as coordination
from app.cli import iteration_publish as publication
from app.cli import iteration_release as releases
from app.cli.iteration_ci import Hold, journal_text
from app.cli.iteration_coordinator import Pause, utcnow
from app.cli.iteration_supervisor import READBACK_ERRORS


GOOD = "good"
PM, WORKER, COORDINATOR, OPERATOR, HOST_OWNER = "pm", "worker", "coordinator", "operator", "host owner"
NOW, NEXT_PASS = "Now", "In the next pass"
COMMIT_URL = re.compile(r"https://github\.com/([^/\s]+/[^/\s]+)/commit/([0-9a-f]{40})/?", re.IGNORECASE)


@dataclass(frozen=True)
class Line:
    fact: str
    value: str
    action: str | None
    owner: str | None
    retry_when: str | None


# The first line that fits decides. A line without an owner or action takes them from the check that held.
LINES = (
    Line("list", "unread", "retry_readback", COORDINATOR, NEXT_PASS),
    Line("item", "verification_live", "finish_verification", PM, "When the verification has ended or was canceled"),
    Line("item", "rework", "follow_rework", None, "When the named reasons are gone"),
    Line("item", "resolved_live", "requeue_by_hand", PM, NOW),
    Line("item", "ended", "release_attempt", PM, NOW),
    Line("item", "not_sealed", "requeue_by_hand", PM, NOW),
    Line("item", "other_code", "reconcile", PM, "When the recovery state is clear"),
    Line("task", "stopped", "resolve_task_blockers", PM, "When the task is no longer blocked"),
    Line("prerequisite", "open", "wait_prerequisite", PM, "When the named prerequisites are done"),
    Line("run", "unread", "retry_readback", COORDINATOR, NEXT_PASS),
    Line("run", "differs", "reconcile", OPERATOR, "When the records agree"),
    Line("output", "not_current", "review_saved_work", PM, "When the estimate is recorded"),
    Line("output", "no_commit", "requeue_by_hand", PM, NOW),
    Line("output", "not_in_seal", "review_saved_work", PM, "When the estimate is recorded"),
    Line("commit", "git_failed", "restore_checkout", HOST_OWNER, NEXT_PASS),
    Line("commit", "missing", "restore_commit", HOST_OWNER, "When the commit is in this repository"),
    Line("commit", "on_target", "requeue_by_hand", PM, NOW),
    Line("commit", "dirty", "settle_changes", PM, "When the worktree is clean"),
    Line("commit", "newer", "settle_branch", PM, "When no branch goes on from the commit"),
    Line("remote", "unread", "retry_readback", COORDINATOR, NEXT_PASS),
    Line("remote", "merged", "requeue_by_hand", PM, NOW),
    Line("remote", "unusable", "reconcile_pull_request", PM, "When the branch and its pull request are settled"),
    Line("checks", "unread", None, None, NEXT_PASS),
    Line("checks", "quota", None, None, "After a new reading of the quota"),
    Line("checks", "held", None, None, "When the check passes"),
    Line("decision", "not_current", "authorize_recovery", PM, "When the decision is given"),
)
FACTS = tuple(dict.fromkeys(line.fact for line in LINES))
TABLE = {(line.fact, line.value): line for line in LINES}


@dataclass(frozen=True)
class Finding:
    """The value of one fact, with what a person has to know when it is not good."""

    value: str = GOOD
    blocker: str | None = None
    owner: str | None = None
    action: str | None = None
    actor_id: int | None = None
    retry_at: str | None = None
    retry_when: str | None = None
    # A reader can meet a state that belongs to another fact.
    fact: str | None = None


FINE = Finding()


async def first_line(read):
    """The first line that fits, with its finding; None when every fact is good."""
    for fact in FACTS:
        found = await read(fact)
        if found.value != GOOD:
            return TABLE[found.fact or fact, found.value], found
    return None


# -- the entries of the recovery list ------------------------------------------------------------


WAITING = "retained_output_pending_delivery"
REVIEWED = "live_verification_assignment_present"
RESOLVED = "resolved_execution_inconsistent"
RELEASED = frozenset({"pending_recovery_signal", "released_without_owner"})
ENDED = frozenset({
    "execution_interrupted", "active_execution_inconsistent", "multiple_live_execution_assignments", "multiple_running_runs",
    "running_run_without_accepted_assignment", "accepted_assignment_without_running_run", "run_task_assignment_mismatch",
    "claim_missing_expired_or_unauthorized", "claim_actor_execution_authority_revoked", "run_claim_generation_mismatch",
    "assignment_task_version_stale"})
KNOWN_CODES = RELEASED | ENDED | {WAITING, REVIEWED, RESOLVED}


def classify(codes, handoff, saved) -> str:
    """What an entry of the recovery list says, in the order in which WorkChord accepts the commands."""
    codes = set(codes)
    if REVIEWED in codes:
        # A release and a requeue are refused while a verification lives.
        return "verification_live"
    if handoff:
        return "rework"
    if not codes or codes - KNOWN_CODES:
        return "other_code"
    if RESOLVED in codes:
        return "resolved_live"
    if codes == {WAITING} and saved:
        return GOOD
    if codes & ENDED and WAITING not in codes:
        return "ended"
    return "not_sealed" if codes <= RELEASED else "other_code"


# -- Git --------------------------------------------------------------------------------------------


class Checkout:
    """Reads of the host's repository. They move no reference and change no worktree."""

    def __init__(self, root, remote):
        self.root, self.remote = root, remote

    def _ask(self, *args, answers=(0, 1)):
        result = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True, timeout=60)
        if result.returncode not in answers:
            raise subprocess.CalledProcessError(result.returncode, ["git", args[0]])
        return result

    def has(self, commit):
        return self._ask("cat-file", "-e", f"{commit}^{{commit}}", answers=(0, 1, 128)).returncode == 0

    def contains(self, older, newer):
        return self._ask("merge-base", "--is-ancestor", older, newer).returncode == 0

    def fetch(self, branch):
        self._ask("fetch", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head", "--refmap=", "--", self.remote,
                  f"refs/heads/{branch}", answers=(0,))

    def worktrees_on(self, commit):
        paths, rows = [], self._ask("worktree", "list", "--porcelain", "-z", answers=(0,)).stdout.split("\0\0")
        for row in rows:
            facts = dict(line.partition(" ")[::2] for line in row.strip("\0").split("\0") if line)
            if facts.get("HEAD") == commit and "prunable" not in facts:
                paths.append(facts["worktree"])
        return paths

    def changed(self, worktree):
        result = subprocess.run(["git", "--no-optional-locks", "status", "--porcelain"], cwd=worktree, capture_output=True,
                                text=True, timeout=60, check=True)
        return bool(result.stdout)

    def branches_from(self, commit):
        """The local branches that contain the commit, each with where it ends."""
        listing = self._ask("for-each-ref", f"--contains={commit}", "--format=%(refname) %(objectname)", "refs/heads",
                            answers=(0,)).stdout
        return {name.removeprefix("refs/heads/"): head for name, head in map(str.split, listing.splitlines())}

    def conflicts(self, target, commit):
        """The files that a merge of the commit with the target cannot settle by itself."""
        result = self._ask("merge-tree", "--write-tree", "--name-only", "--no-messages", "-z", target, commit)
        return sorted(set(filter(None, result.stdout.split("\0")[1:]))) if result.returncode else []


# -- one task ---------------------------------------------------------------------------------------


QUOTA_REASONS = {"wait_quota_hold", "wait_session_limit", "check_capacity_units", "check_capacity_availability", "refresh_capacity",
                 "review_plan_quota"}
READ_REASONS = {"check_access", "retry_read", "reconcile_server_state", "check_server_data"}
CORRECTIONS = {
    "check_project": "The project is not active. The PM decides when its work continues.",
    "check_iteration": "The iteration is closed. The PM moves the task to an open one.",
    "outside_iteration": "Today is outside the iteration.",
    "resolve_task_blockers": "The task has no start date, has subtasks or cannot be worked on. The PM corrects it.",
    "review_plan": "The plan of the iteration has an open checkpoint, a risk or no schedule. The PM reviews it.",
    "await_owner_approval": "The task waits for the owner's approval.",
    "refresh_assessment": "The routing assessment is not current for this task version. The PM records a new one.",
    "refresh_task": "The task changed while it was read.",
    "refresh_selection": "The second read gave another answer than the first.",
    "finish_current_work": "This role still has other work.",
}
ORIGINAL_REVIEWER = ("A recovery keeps the reviewer profile of the first assignment. The PM names it again in the task's route, or "
                     "requeues the task by hand.")


class SavedWork:
    """One reading of a task that waits with saved work, fact by fact."""

    def __init__(self, reader, item, earlier=None):
        self.reader, self.setup, self.item, self.earlier = reader, reader.setup, item, earlier
        self.task_id, self.saved = item["task"]["id"], item["task"]["retained_work"]
        # What the row shows, and what a second reading has to find again.
        self.shown, self.seen = {}, {}

    async def read(self, fact):
        try:
            return await getattr(self, "_" + fact)()
        except (Hold, *READBACK_ERRORS) as exc:
            return Finding("unread", f"A read failed ({_reason(exc)})", fact="run")

    async def _list(self):
        return FINE

    async def _item(self):
        item = self.item
        self.seen["item"] = [item["task"]["version"], item["claim_generation"], self.saved,
                             [row["id"] for row in item["live_assignments"]], item["running_run_ids"]]
        return FINE

    async def _task(self):
        self.task = task = self.reader.workchord.get(f"tasks/{self.task_id}")
        self.seen["version"] = task["version"]
        if task["blocked_reason"] or task["effective_is_deferred"] or task["claimed_by"] or task["status"] != "active":
            return Finding("stopped", "The task is blocked, postponed or claimed")
        return FINE

    async def _prerequisite(self):
        holds = self.task["delivery_holds"]
        if "dependencies" in self.task["agent_readiness"]["blocker_codes"]:
            waiting = [number for number in self.task["dependencies"] if self.reader.workchord.get(
                f"tasks/{number}")["status"] not in ("resolved", "closed")]
            return Finding("open", f"The task waits for task {', '.join(map(str, waiting or self.task['dependencies']))}")
        if holds:
            owner = (holds[0].get("hold") or {}).get("next_owner") or PM
            return Finding("open", f"The task waits for {_edges(holds)} ({holds[0].get('reason') or 'not ready'})", owner=owner)
        return FINE

    async def _run(self):
        self.run = run = self.reader.workchord.get(f"agent/runs/{self.saved['run_id']}")
        seal = (run["execution_provenance"] or {}).get("interruption_checkpoint") or {}
        self.seal_commits = seal.get("commit_urls") or []
        self.shown["saved"] = {"run_id": run["id"], "actor_id": run["actor_id"], "remaining_hours": self.saved["remaining_hours"]}
        named = ("run_id", run["id"]), *((key, run[key]) for key in ("actor_id", "assignment_id", "claim_generation"))
        if (run["status"] != "canceled" or run["task_id"] != self.task_id or run["id"] != self.saved["run_id"]
                or any(seal.get(key) != value for key, value in named)):
            return Finding("differs", f"Run {run['id']} and its sealed output name different work. If they cannot be reconciled, "
                                      "the PM requeues the task by hand")
        return FINE

    async def _output(self):
        saved, commit = self.saved, self.saved["evidence_revision"]
        if saved["estimate_state"] != "current":
            old = f"; {saved['previous_hours']:g} hours were recorded" if saved.get("previous_hours") else ""
            why = saved.get("review_reason") or saved["estimate_state"]
            return Finding("not_current", f"The saved work of run {saved['run_id']} needs a current estimate ({why}{old})")
        if saved["kind"] != "local_commit" or not releases._sha(commit):
            return Finding("no_commit", "The estimate names a draft or no 40-digit commit, so nothing can be compared with the new "
                                        "attempt. The PM requeues the task by hand")
        listed = [COMMIT_URL.fullmatch(url) for url in self.seal_commits]
        if listed and not any(match and (match[1].casefold(), match[2].lower()) == (self.setup.repository.casefold(), commit)
                              for match in listed):
            return Finding("not_in_seal", f"The worker sealed other commits than {commit}. The PM records the estimate for a sealed "
                                          "commit, or requeues the task by hand to go on from another one")
        self.commit = commit
        self.shown["saved"].update(commit=commit, commit_from="seal" if listed else "estimate")
        return FINE

    async def _commit(self):
        git, commit = self.reader.git, self.commit
        self.target_unread = None
        try:
            if not git.has(commit):
                return Finding("missing", f"Commit {commit} is not in this repository. Fetch it from the checkout of the worker, or run "
                                          "the pass on the host that has it")
            self._read_target(git)
            if self.target_unread is None and git.contains(commit, self.target):
                return Finding("on_target", f"The target branch already contains {commit}. The new attempt submits it without `run`, "
                                            "which cannot make a pull request without a difference")
            standing = git.worktrees_on(commit)
            if any(map(git.changed, standing)):
                return Finding("dirty", f"A worktree on {commit} has uncommitted changes. Discard them, or save them on another branch")
            self.shown["checkout"] = self.seen["checkout"] = "clean" if standing else "not_seen"
            if not standing:
                self.shown["checkout_note"] = "No worktree of this host stands on the commit. Changes on another host are not seen."
            branches = git.branches_from(commit)
            self.ends = sorted(name for name, head in branches.items() if head == commit)
            if branches and not self.ends:
                return self._newer(", ".join(sorted(branches)))
        except (Hold, OSError, subprocess.SubprocessError, ValueError) as exc:
            return Finding("git_failed", f"This host's repository cannot be read ({_reason(exc)})")
        self._read_branches(git)
        if ahead := [name for name, head in self.heads.items() if head != commit and self._contains(commit, head)]:
            return self._newer(", ".join(ahead))
        return FINE

    def _newer(self, names):
        return Finding("newer", f"{names} has newer commits than {self.commit}, which the worker sealed. Move them to another branch to "
                                "resume the sealed commit. To go on from them, the PM requeues the task by hand")

    def _read_target(self, git):
        """Where the target branch ends now, with its commit in this repository."""
        try:
            self.base = self.reader.base()
            self.target = self.reader.provider.current_base(self.setup.repository, self.base)
        except (Hold, *READBACK_ERRORS) as exc:
            self.target_unread = _reason(exc)
            return
        if not git.has(self.target):
            git.fetch(self.base)
        self.seen["target"] = self.target
        self.shown["target"] = "current" if git.contains(self.target, self.commit) else "moved"

    def _read_branches(self, git):
        """The remote heads of the branches that WorkChord, Git and open pull requests name for this work."""
        self.heads, self.pulls, self.remote_unread = {}, {}, self.target_unread
        if self.remote_unread:
            return
        provider, repository = self.reader.provider, self.setup.repository
        names, linked = set(self.ends), []
        try:
            for link in self.task["external_links"]:
                facts = link.get("metadata_json") or {}
                if str(facts.get("repo_full_name", "")).casefold() != repository.casefold():
                    continue
                if facts.get("github_type") == "branch" and facts.get("branch"):
                    names.add(facts["branch"])
                elif facts.get("github_type") == "pull_request":
                    linked.append(provider.pull_request_for_merge(repository, facts["number"]))
            names.update(pull["headRefName"] for pull in linked if pull["state"] == "OPEN")
            for name in sorted(names - {self.base}):
                head = provider.remote_head(self.setup.root, {"branch": name, "remote": self.setup.remote, "repository": repository})
                if head is not None:
                    self.heads[name] = head
                self.pulls.update({pull["number"]: (pull, True) for pull in provider.pull_requests(repository, name)})
            for pull in linked:
                self.pulls.setdefault(pull["number"], (pull, False))
        except (Hold, *READBACK_ERRORS) as exc:
            self.remote_unread = _reason(exc)

    def _contains(self, older, newer):
        """Whether one commit is in the history of another; None when nobody here or at GitHub can tell."""
        git = self.reader.git
        try:
            if git.has(newer):
                return git.contains(older, newer)
            return self.reader.provider.target_contains(self.setup.repository, older, newer)
        except (Hold, *READBACK_ERRORS):
            return None

    async def _remote(self):
        if self.remote_unread:
            return Finding("unread", f"The remote branches or pull requests cannot be read ({self.remote_unread})")
        commit, held = self.commit, []
        opened = [pull for pull, _ in self.pulls.values() if pull["state"] == "OPEN"]
        self.seen["pulls"] = sorted([number, pull["state"], pull["isDraft"], pull["headRefOid"]]
                                    for number, (pull, _) in self.pulls.items())
        self.seen["heads"] = self.heads
        for number, (pull, own) in sorted(self.pulls.items()):
            head, name = pull["headRefOid"], _named(pull)
            if pull["state"] == "MERGED":
                if head == commit or self._contains(commit, head):
                    return Finding("merged", f"{name} has delivered {commit}. The new attempt submits it without `run`")
                if own or not self.reader.git.has(head):
                    held.append(f"{name} is merged")
            elif pull["state"] != "OPEN":
                held.append(f"{name} is closed")
            elif not pull["isDraft"]:
                held.append(f"{name} is not a draft")
        for name, head in self.heads.items():
            if not self._contains(head, commit):
                pulls = [_named(pull) for pull in opened if pull["headRefName"] == name]
                held.append(f"{pulls[0] if pulls else f'Branch {name} at {head}'} is of another line than the commit")
        if len(self.heads) > 1:
            held.append(f"Branches {' and '.join(f'{name} at {head}' for name, head in self.heads.items())} both exist at the remote")
        if len(opened) > 1:
            held.append(f"{' and '.join(map(_named, opened))} are open")
        if held:
            return Finding("unusable", "; ".join(held) + ". Leave one open draft at the commit or before it. Or unlink the pull request "
                           "and the branch from the task, rename the local branch and let the new attempt publish under the new name")
        self.branch = next(iter(self.heads), None)
        self.shown["saved"]["branch"] = self.branch or (self.ends[0] if self.ends else None)
        if opened:
            self.shown["pull_request"] = opened[0]["number"]
        return FINE

    async def _checks(self):
        """What `coordinate` asks before it gives out work, for the planned worker and reviewer."""
        evidence = coordination._PollEvidence()
        try:
            self.selection = await coordination.select(self.reader.writer, utcnow, evidence, saved=self.item["task"],
                                                       selected=self.earlier and self.earlier.selection)
        except Pause as exc:
            return await self._held(exc)
        except (KeyError, ValueError, TypeError, ArithmeticError, AttributeError):
            return Finding("unread", "WorkChord's answer to a check has an unexpected form", owner=OPERATOR, action="check_server_data")
        if self.earlier and self.selection != self.earlier.selection:
            return Finding("unread", CORRECTIONS["refresh_selection"], owner=PM, action="refresh_selection")
        return FINE

    async def _held(self, exc):
        reason, retry_at = str(exc), None
        text = exc.corrective_action or CORRECTIONS.get(reason) or f"WorkChord's check says {reason}"
        if "reviewer_profile_mismatch" in exc.codes:
            text = f"{text} {ORIGINAL_REVIEWER}"
        if codes := ", ".join(exc.codes):
            text = f"{text} ({codes})"
        if isinstance(exc, coordination._ReadPause) or isinstance(exc, coordination._CapacityPause) and reason in READ_REASONS:
            return Finding("unread", text, owner=exc.owner, action=reason)
        if reason in QUOTA_REASONS:
            contact = exc._contact
            retry_at = await self.reader.quota_end(contact.actor_id) if contact is not None else None
            return Finding("quota", text, owner=exc.owner, action=reason, retry_at=retry_at,
                           retry_when="When the limit ends" if retry_at else None)
        if reason == "outside_iteration":
            starts = self.reader.workchord.get(f"iterations/{self.setup.scope.iteration}")["start_date"]
            retry_at = starts if starts > self.reader.today() else None
        elif reason == "resolve_task_blockers":
            starts = max(self.task["start_date"] or "", self.task.get("min_start_date") or "")
            if starts > self.reader.today():
                retry_at, text = starts, "The task's start date is still ahead."
        return Finding("held", text, owner=exc.owner, action=reason, retry_at=retry_at)

    async def _decision(self):
        self.proposal = self._propose()
        return Finding("not_current", "No decision for this attempt was given. The proposal names what it has to say")

    def _propose(self):
        """What a decision has to name so that this attempt, and no other, is requeued."""
        runtime = self.reader.runtime_of(self.run)
        command, basis = self.selection.command, self.selection.basis
        return {
            "action": ACTION, "instance": self.setup.origin, "project_id": self.setup.scope.project, "task_id": self.task_id,
            "task_version": self.task["version"], "run_id": self.saved["run_id"], "commit": self.commit, "assessment_id": basis[0],
            "actor_id": command["actor_id"], "model": self.task["brief"]["routing"]["first_rung"]["catalog_key"],
            "reviewer_profile_id": command["reviewer_profile_id"], "runtime": runtime, "checkout": self.shown["checkout"],
            "conflicts": self.reader.git.conflicts(self.target, self.commit)}


ACTION = "workchord.recovery.requeue"


def _reason(exc):
    return journal_text(exc)


def _named(pull):
    return f"Pull request {pull['number']} of {pull['headRefName']} at {pull['headRefOid']}"


def _edges(holds):
    return ", ".join(f"{hold.get('kind') or 'task'} {hold.get('target_id')}" for hold in holds)


# -- one pass ---------------------------------------------------------------------------------------


class Reader:
    """What one pass reads for every task: the PM's session, the operator's reads, Git and GitHub."""

    def __init__(self, setup, writer, clients):
        self.setup, self.writer = setup, writer
        self.provider, _, self.coordinator, self.workchord = clients
        self.git = Checkout(setup.root, setup.remote)
        self._base = None

    def base(self):
        """The target branch: the one the repository profile names, else the remote's default branch."""
        if self._base is None:
            named = self.setup.repository_profile.get("base_branch")
            self._base = named if isinstance(named, str) and named else self.provider.default_branch(self.setup.root, self.setup.remote)
        return self._base

    @staticmethod
    def today():
        return utcnow().date().isoformat()

    @staticmethod
    def runtime_of(run):
        sessions = run.get("harness_sessions")
        return sessions[-1]["kind"] if sessions else run.get("tool_name")

    async def items(self):
        """Every entry of the recovery list that belongs to this project and iteration."""
        found, cursor = [], None
        while True:
            page = await self.writer.session.call("/agent/recovery" + (f"?cursor={cursor}" if cursor else ""))
            found += page["items"]
            following = page["pagination"]
            if not following["has_more"]:
                break
            if not following["next_cursor"] or following["next_cursor"] == cursor:
                raise ValueError("The recovery list did not advance")
            cursor = following["next_cursor"]
        return [item for item in found if self._ours(item)]

    def _ours(self, item):
        try:
            return self.setup.scope.contains(item["task"])
        except releases.UNEXPECTED:
            # Nobody can tell, so its row says that it cannot be read.
            return True

    async def quota_end(self, actor_id):
        """When WorkChord expects the limit of this actor to end, if it says so."""
        try:
            row, = (await self.writer.session.call(f"/supplier-capacity?actor_id={actor_id}"))["agents"]
            ends = [window.get("resets_at") for window in row.get("windows") or [] if float(window.get("remaining") or 0) <= 0]
            observed = row["observation"]
            return observed.get("expires_at") if observed.get("state") in ("exhausted", "paused") else max(filter(None, ends), default=None)
        except (Pause, KeyError, TypeError, ValueError):
            return None


def _row(task_id, line, found, shown=None):
    owner = found.owner or line.owner
    return {"task_id": task_id, "next_owner": owner and {"role": owner, "actor_id": found.actor_id},
            "next_action": found.action or line.action, "blocker": found.blocker, "retry_at": found.retry_at,
            "retry_when": found.retry_when or line.retry_when, **(shown or {})}


ENTRY_TEXTS = {
    "verification_live": "A verification of this task lives. It has to end or be canceled before the attempt can be recovered",
    "resolved_live": "The task is implemented, but a run or an assignment of it lives",
    "ended": "The attempt has ended or was sealed, and nobody released it. No saved work is proven before the release",
    "not_sealed": "The attempt was released or ended without a sealed output, so no saved commit is proven",
    "other_code": "The recovery list names a state that this command does not know",
}


def _entry(item):
    """The finding for an entry that holds no saved work ready to be resumed."""
    handoff, codes = item.get("rework_handoff"), item["recovery_codes"]
    value = classify(codes, handoff, item["task"].get("retained_work"))
    if value == GOOD:
        return FINE
    if value == "rework":
        return Finding(value, f"Rejected work is held ({', '.join(handoff['reason_codes'])})", owner=handoff["owner_role"],
                       actor_id=handoff.get("owner_actor_id"))
    return Finding(value, f"{ENTRY_TEXTS[value]} ({', '.join(codes)})", fact="item")


async def _judge(reader, item):
    task_id = item["task"]["id"]
    found = _entry(item)
    if found.value != GOOD:
        return _row(task_id, TABLE["item", found.value], found)
    work = SavedWork(reader, item)
    line, found = await first_line(work.read)
    row = _row(task_id, line, found, work.shown)
    if line.fact == "decision":
        row["proposal"] = work.proposal
    return row


async def survey(setup, writer, clients):
    """One row for each task of the iteration that waits in the recovery list."""
    reader = Reader(setup, writer, clients)
    try:
        if "recovery:read" not in (await writer.session.call("/agent/capabilities"))["scopes"]:
            return {"recovery": {"state": "not_read", "owner": OPERATOR,
                                 "reason": "The PM may not read the recovery list. Restore its recovery:read permission"}}
        items = await reader.items()
    except (Pause, *releases.UNEXPECTED) as exc:
        found = Finding("unread", f"The recovery list cannot be read ({exc if isinstance(exc, Pause) else type(exc).__name__})")
        return {"retained": [_row(None, TABLE["list", "unread"], found)]}
    rows = []
    for item in items:
        try:
            row = await _judge(reader, item)
        except releases.UNEXPECTED as exc:
            row = _row((item.get("task") or {}).get("id"), TABLE["item", "other_code"], Finding(
                "other_code", f"WorkChord's answer about this task has an unexpected form ({type(exc).__name__})"))
        if row["next_owner"] and row["next_owner"]["role"] == PM and row["next_owner"]["actor_id"] is None:
            row["next_owner"]["actor_id"] = setup.scope.pm
        rows.append(row)
    return {"retained": rows}
