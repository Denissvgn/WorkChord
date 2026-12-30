"""Resume the saved work of ended attempts, or name its one next step.

WorkChord's recovery list says which tasks lost their attempt. For each of them
one ordered list decides: the first line that fits names the owner, the action
and the earliest retry. Every fact is read again in each pass from WorkChord,
Git and GitHub, so another host reaches the same line. What cannot be read is a
hold for that task alone.

Only a decision that names exactly this attempt lets the pass requeue it. The
pass then carries the named assessment to the new task version and asks for the
execution preview. Each of the three writes is read back from WorkChord, so a
pass that lost an answer does not repeat it.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime
import json
import os
import re
import subprocess

from app.cli import iteration_coordinator as coordination
from app.cli import iteration_release as releases
from app.cli.iteration_ci import Hold, digest, journal_text
from app.cli.iteration_coordinator import Pause, utcnow
from app.cli.iteration_supervisor import READBACK_ERRORS
from app.schemas.agent import MAX_AGENT_TEXT_LENGTH
from app.schemas.agent_routing import TaskRoutingAssessmentCommand


GOOD = "good"
ACTION = "workchord.recovery.requeue"
PM, WORKER, REVIEWER, COORDINATOR, OPERATOR, HOST_OWNER = "pm", "worker", "reviewer", "coordinator", "operator", "host owner"
NOW, NEXT_PASS = "Now", "In the next pass"
# The first version whose `merge-tree` can write a tree. `worktree list -z` is older.
OLDEST_GIT = "2.38"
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
    # What became of a decision whose task is no longer in the list.
    Line("item", "used_unread", "retry_readback", COORDINATOR, NEXT_PASS),
    Line("item", "used_gone", "drop_decision", PM, "Without this decision"),
    Line("item", "used_changed", "release_attempt", PM, NOW),
    Line("item", "used_not_before", "wait_start", WORKER, "At that time"),
    Line("item", "used_prerequisite", "wait_prerequisite", PM, "When the named prerequisites are done"),
    Line("item", "used_quota", None, None, "After a new reading of the quota"),
    Line("item", "used_unassessed", "refresh_assessment", PM, "When the task is assessed"),
    Line("item", "used_preview_refused", None, None, "In the next pass, when the cause is gone"),
    Line("item", "used_waits", "read_work_decision", WORKER, "When the worker's work decision allows it"),
    Line("item", "used_ready", "begin_attempt", WORKER, NOW),
    Line("item", "used_running", "continue_newer_attempt", WORKER, NOW),
    Line("item", "used_submitted", "review", REVIEWER, NOW),
    Line("item", "used_approved", "complete_acceptance", COORDINATOR, "After the merge and the closure"),
    Line("item", "used_accepted", None, None, None),
    # The entries of the list.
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
    Line("conflict", "not_named", "authorize_recovery", PM, "When the decision is given"),
    Line("runtime", "no_adapter", "configure_runtime", OPERATOR, NEXT_PASS),
    Line("right", "no_stage", "authorize_execute", None, NEXT_PASS),
    Line("right", "no_scope", "restore_recovery_access", OPERATOR, NEXT_PASS),
    # What WorkChord answered to the requeue, or to one of the two writes after it.
    Line("answer", "unknown", "retry_readback", COORDINATOR, NEXT_PASS),
    Line("answer", "changed", "retry_readback", COORDINATOR, NEXT_PASS),
    Line("answer", "no_access", "check_access", OPERATOR, "When the PM's access is restored"),
    Line("answer", "refused", "resolve_refusal", PM, "When the cause of the refusal is gone"),
    Line("answer", "other_record", "reconcile", OPERATOR, "When the records agree"),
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
    if WAITING in codes:
        return "other_code"
    if "pending_recovery_signal" in codes:
        # WorkChord gives this signal only when no assignment, run or claim is left, so nothing can be released any more.
        return "not_sealed"
    return "ended" if codes & ENDED else "other_code"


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
        """The worktrees that stand on the commit, each with its branch, or None when it is detached."""
        paths, rows = [], self._ask("worktree", "list", "--porcelain", "-z", answers=(0,)).stdout.split("\0\0")
        for row in rows:
            facts = dict(line.partition(" ")[::2] for line in row.strip("\0").split("\0") if line)
            if facts.get("HEAD") == commit and "prunable" not in facts:
                paths.append((facts["worktree"], facts["branch"].removeprefix("refs/heads/") if "branch" in facts else None))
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
        if not result.stdout:
            # With an answer, Git names the merged tree first. A refusal is not the same as no conflicts.
            raise subprocess.CalledProcessError(result.returncode, ["git", "merge-tree"])
        return sorted(set(filter(None, result.stdout.split("\0")[1:]))) if result.returncode else []


# -- whose branch it is --------------------------------------------------------------------------------


CLEAN, CHANGED = "clean", "changed"
AT, AFTER, BEFORE, APART = "at", "after", "before", "apart"
BY_BRANCH = "by a branch link"
TAKEN, ASK, UNCLEAR = "taken", "ask", "unclear"


@dataclass
class Branch:
    """One branch, seen from the saved commit."""

    name: str
    # How WorkChord links it to the task.
    link: str | None = None
    # Where it ends here, when it holds the commit, and the state of its worktree on the commit.
    end: str | None = None
    tree: str | None = None
    # Its remote head, where that is, and its pull requests in any state.
    head: str | None = None
    place: str | None = None
    pulls: list = field(default_factory=list)

    @property
    def holds(self):
        return self.end is not None or self.place in (AT, AFTER)

    @property
    def published(self):
        return self.head is not None or bool(self.pulls)


class Branches:
    """Tells which branch is the attempt's. What is found at the commit can belong to somebody else.

    The linked branches are asked. Only without any, the local ones that end at the commit are. The target never counts.
    """

    def __init__(self, commit, known, detached, target):
        self.target, self.detached = target, detached
        self.known = sorted(known, key=lambda branch: branch.name)
        self.linked = [branch for branch in self.known if branch.link]
        self.ends = [branch for branch in self.known if branch.end == commit]
        self.asked = self.linked or [branch for branch in self.ends if branch.name != target]

    def changed(self):
        """The branches whose uncommitted changes can be the attempt's; None stands for a detached worktree."""
        covered = any(branch.end for branch in self.linked)
        return [branch for branch in self.known if branch.tree == CHANGED and (branch.link or not covered)] + (
            [None] if CHANGED in self.detached else [])

    def stands(self):
        """Whether a worktree of the attempt's branch is on the commit."""
        return any(branch.tree for branch in self.asked) if self.linked or len(self.asked) == 1 else False

    def newer(self):
        """The branches whose newer commits can be the attempt's."""
        if any(branch.holds for branch in self.linked):
            return [branch for branch in self.linked if branch.place == AFTER or branch.end and branch not in self.ends]
        published = self.ends if self.linked else self.asked if len(self.asked) == 1 else []
        return ([] if self.ends else [branch for branch in self.known if branch.end]) + [
            branch for branch in published if branch.place == AFTER]

    def claim(self):
        """The branch that has something at the remote, what else can be the attempt's, and what follows.

        It is taken without a question when a branch link names it, it holds the commit, and no other linked branch holds the
        commit here or has something at the remote. Else only when it holds the commit or has a branch link, and nothing else can
        be the attempt's: no other linked branch, no other local one that holds the commit, and, which is still to ask, no other
        task that links it.
        """
        branch = next((branch for branch in self.asked if branch.published), None)
        if branch is None:
            return None, [], TAKEN
        linked = [other for other in self.linked if other is not branch]
        if branch.link == BY_BRANCH and branch.holds and not any(other.end or other.published for other in linked):
            return branch, [], TAKEN
        others = linked + [other for other in self.known if other.end and not other.link and other is not branch
                           and other.name != self.target]
        return branch, others, ASK if not others and (branch.holds or branch.link == BY_BRANCH) else UNCLEAR

    def beside(self, taken):
        """What is left alone although it holds the commit, or although WorkChord links it."""
        return [branch for branch in self.known if branch is not taken and branch.name != self.target and (branch.holds or branch.link)]


def _links(task, repository):
    """The branches and the pull request numbers of this repository that WorkChord links to a task."""
    facts = [link.get("metadata_json") or {} for link in task["external_links"]]
    facts = [row for row in facts if str(row.get("repo_full_name", "")).casefold() == repository.casefold()]
    return ({row["branch"] for row in facts if row.get("github_type") == "branch" and row.get("branch")},
            {row["number"] for row in facts if row.get("github_type") == "pull_request"})


def _shown(branch, commit):
    """What is known of a branch, in words."""
    facts = [f"linked {'' if branch.link == BY_BRANCH else 'only '}{branch.link}" if branch.link else "not linked"]
    if branch.end:
        facts.append("here at the commit" if branch.end == commit else "here with newer commits")
        if branch.end != commit and not branch.link:
            facts.append("not looked up at the remote")
    elif branch.link:
        facts.append("not here at the commit")
    if branch.tree == CHANGED:
        facts.append("uncommitted changes")
    if branch.head:
        facts.append(f"at {branch.head} at the remote{REMOTE_PLACES[branch.place]}")
    elif branch.link:
        facts.append("not at the remote")
    facts += [f"pull request {pull['number']} is {_state(pull)}" for pull in branch.pulls]
    return f"{branch.name} ({', '.join(facts)})"


REMOTE_PLACES = {AT: "", BEFORE: ", before the commit", AFTER: ", with newer commits", APART: ", on another line"}


def _state(pull):
    return pull["state"].lower() if pull["state"] != "OPEN" else "a draft" if pull["isDraft"] else "ready for review"


LINK_IT = ("link the attempt's branch to this task. If that branch does not hold the commit here, create or move it there "
           "(`git branch {name} {commit}`)")


# -- the text that ties a requeue to its decision ------------------------------------------------------


_RUNTIME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}")
_FIXED = re.compile(r"Continue from commit ([0-9a-f]{40}) of run (\d+) on (?:branch (\S+)|no remote branch)\. "
                    r"Decision ([0-9a-f]{64}), assessment (\d+), runtime (\S+)\.(?:\n|\Z)")
CHANGED_STATE = {"task_version_conflict", "agent_state_conflict"}


@dataclass(frozen=True)
class Resumption:
    """What the first line of a requeue says, when this command wrote it."""

    commit: str
    run_id: int
    branch: str | None
    decision: str
    assessment_id: int
    runtime: str

    def line(self):
        place = f"branch {self.branch}" if self.branch else "no remote branch"
        return (f"Continue from commit {self.commit} of run {self.run_id} on {place}. Decision {self.decision}, "
                f"assessment {self.assessment_id}, runtime {self.runtime}.")


def resumption(reason) -> Resumption | None:
    found = _FIXED.match(reason) if isinstance(reason, str) else None
    return found and Resumption(found[1], int(found[2]), found[3], found[4], int(found[5]), found[6])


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
        # The second reading, which gets the earlier one, ends with the requeue.
        self.reader, self.setup, self.item, self.earlier = reader, reader.setup, item, earlier
        self.task_id, self.saved = item["task"]["id"], item["task"]["retained_work"]
        # What the row shows, and what a second reading has to find again.
        self.shown, self.seen = {}, {}

    async def read(self, fact):
        try:
            return await getattr(self, "_" + fact)()
        except releases.StaleOwner:
            raise
        except (Hold, Pause, *READBACK_ERRORS) as exc:
            return Finding("unread", f"A read failed ({exc if isinstance(exc, Pause) else journal_text(exc)})", fact="run")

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
        waits = self.reader.prerequisites(self.task)
        return Finding("open", waits[0], owner=waits[1]) if waits else FINE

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
        self.target_unread = self.base = None
        try:
            if not git.has(commit):
                return Finding("missing", f"Commit {commit} is not in this repository. Fetch it from the checkout of the worker, or run "
                                          "the pass on the host that has it")
            self._read_target(git)
            if self.target_unread is None and git.contains(commit, self.target):
                return Finding("on_target", f"The target branch already contains {commit}. The new attempt submits it without `run`, "
                                            "which cannot make a pull request without a difference")
            self._read_branches(git)
            self.conflicts = [] if self.target_unread else git.conflicts(self.target, commit)
        except (Hold, OSError, subprocess.SubprocessError, ValueError) as exc:
            return Finding("git_failed", f"This host's repository cannot be read ({journal_text(exc)}). A pass needs Git {OLDEST_GIT} or newer")
        if self.remote_unread:
            # Nobody can tell yet whose changes and commits these are. The next fact says why.
            return FINE
        known = self.branches
        if changed := known.changed():
            return Finding("dirty", self._whose_changes(changed))
        self.shown["checkout"] = self.seen["checkout"] = "clean" if known.stands() else "not_seen"
        if not known.stands():
            self.shown["checkout_note"] = ("No worktree of the attempt's branch stands on the commit here. Nobody has looked for its "
                                           "uncommitted changes, and those on another host are not seen.")
        if newer := known.newer():
            return Finding("newer", f"{', '.join(branch.name for branch in newer)} has newer commits than {commit}, which the worker sealed. "
                           "If they are the attempt's, move them to another branch to resume the sealed commit; to go on from them, the PM "
                           f"requeues the task by hand. If they are not, unlink that branch and its pull request, or {self._link_it(newer)}")
        return FINE

    def _link_it(self, others):
        """The step that puts the attempt's branch at the commit. It names a branch only when that can be no one else's."""
        linked = [branch for branch in self.branches.linked if branch.link == BY_BRANCH]
        known = [branch.name for branch in linked if branch not in others and (branch.holds or not branch.published)]
        return LINK_IT.format(name=known[0] if known and len(linked) == 1 else "<name>", commit=self.commit)

    def _whose_changes(self, changed):
        places = ", ".join(f"the worktree of {branch.name}" if branch else "a detached worktree" for branch in changed)
        text = f"Uncommitted changes are on {self.commit} in {places}. "
        if all(branch and branch.link for branch in changed):
            return text + "Discard them, or save them on another branch"
        return (f"{text}Nobody can tell whose changes they are. If they are the attempt's, discard them or save them on another branch. If "
                f"they are not, {self._link_it(changed)}. A detached worktree of somebody else gets a branch of its own")

    def _read_target(self, git):
        """Where the target branch ends now, with its commit in this repository."""
        try:
            self.base = self.reader.base()
            self.target = self.reader.provider.current_base(self.setup.repository, self.base)
        except (Hold, *READBACK_ERRORS) as exc:
            self.target_unread = journal_text(exc)
            return
        if not git.has(self.target):
            git.fetch(self.base)
        self.seen["target"] = self.target
        self.shown["target"] = "current" if git.contains(self.target, self.commit) else "moved"

    def _read_branches(self, git):
        """The branches that hold the commit here or that WorkChord links, with their worktrees, remote heads and pull requests."""
        known, detached = {name: Branch(name, end=head) for name, head in git.branches_from(self.commit).items()}, []
        for path, name in git.worktrees_on(self.commit):
            state = CHANGED if git.changed(path) else CLEAN
            if name in known:
                known[name].tree = CHANGED if CHANGED in (state, known[name].tree) else CLEAN
            else:
                detached.append(state)
        self.linked, self.remote_unread = {}, self.target_unread
        if not self.remote_unread:
            try:
                self._read_remote(known)
            except (Hold, *READBACK_ERRORS) as exc:
                self.remote_unread = journal_text(exc)
        self.branches = Branches(self.commit, known.values(), detached, self.base)

    def _read_remote(self, known):
        provider, repository = self.reader.provider, self.setup.repository
        names, numbers = _links(self.task, repository)
        self.linked = {number: provider.pull_request_for_merge(repository, number) for number in sorted(numbers)}
        links = {pull["headRefName"]: f"by pull request {number}" for number, pull in self.linked.items()
                 if pull["state"] == "OPEN" and not pull["isCrossRepository"]} | dict.fromkeys(names, BY_BRANCH)
        links.pop(self.base, None)
        for name, link in links.items():
            known.setdefault(name, Branch(name)).link = link
        for branch in known.values():
            if branch.link or branch.end == self.commit and branch.name != self.base:
                branch.head = provider.remote_head(self.setup.root, {
                    "branch": branch.name, "remote": self.setup.remote, "repository": repository})
                branch.place = branch.head and self._place(branch.head)
                branch.pulls = provider.pull_requests(repository, branch.name)

    def _place(self, head):
        if head == self.commit:
            return AT
        return AFTER if self._contains(self.commit, head) else BEFORE if self._contains(head, self.commit) else APART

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
        commit, known = self.commit, self.branches
        pulls = {pull["number"]: pull for branch in known.known for pull in branch.pulls}
        for number, pull in sorted((self.linked | pulls).items()):
            # Whoever merged it, the commit is in the target then.
            if pull["baseRefName"] == self.base and self._merged(pull):
                linked = number in self.linked or any(pull in branch.pulls for branch in known.linked)
                return Finding("merged", f"{_named(pull)} has delivered {commit}. The new attempt submits it without `run`"
                               + ("" if linked else ". WorkChord does not link it to this task"))
        own = {pull["number"]: pull for branch in known.asked for pull in branch.pulls}
        self.seen["pulls"] = sorted([number, pull["state"], pull["isDraft"], pull["headRefOid"]]
                                    for number, pull in (self.linked | own).items())
        self.seen["heads"] = {branch.name: branch.head for branch in known.asked}
        held = self._unusable(own)
        branch, others, answer = known.claim()
        if held or answer == UNCLEAR:
            return self._unclear([branch, *others] if branch else [], held)
        if answer == ASK:
            try:
                tasks = self.reader.linking(self.task_id, branch)
            except (Hold, *READBACK_ERRORS) as exc:
                text = f"Whether another task links {branch.name} cannot be read ({journal_text(exc)})"
                if branch.link == BY_BRANCH:
                    # It ends before the commit, so its own link did not settle the question.
                    return Finding("unread", text)
                return Finding("unread", f"{text}. This is not asked when the attempt's branch has the commit and a branch link to this task",
                               retry_when="In the next pass, or when the attempt's branch is linked to this task")
            if tasks:
                return self._unclear([branch], [
                    f"WorkChord links it to task {', '.join(map(str, tasks))}{' too' if branch.link else ''}"])
        self.branch = branch and branch.name
        self.pull_request = next((pull["number"] for pull in branch.pulls if pull["state"] == "OPEN"), None) if branch else None
        self.shown["saved"]["branch"], self.shown["branch_note"] = self.branch, self._note(branch)
        if self.pull_request:
            self.shown["pull_request"] = self.pull_request
        return FINE

    def _merged(self, pull):
        """Whether the pull request was merged with the saved commit."""
        return pull["state"] == "MERGED" and (pull["headRefOid"] == self.commit or self._contains(self.commit, pull["headRefOid"]))

    def _unusable(self, own):
        """Why `run` could not go on with the asked branches and the linked pull requests."""
        held, opened = [], [pull for pull in own.values() if pull["state"] == "OPEN"]
        for number, pull in sorted((self.linked | own).items()):
            if self._merged(pull):
                held.append(f"{_named(pull)} is merged into {pull['baseRefName']}, not into the target")
            elif pull["state"] == "MERGED":
                if number in own or not self.reader.git.has(pull["headRefOid"]):
                    held.append(f"{_named(pull)} is merged")
            elif pull["state"] != "OPEN":
                held.append(f"{_named(pull)} is closed")
            else:
                base = pull["baseRefName"]
                held += [f"{_named(pull)} {why}" for wrong, why in (
                    (pull["isCrossRepository"], "comes from another repository"), (not pull["isDraft"], "is not a draft"),
                    (base != self.base, f"goes into {base}, and its base has to be the target {self.base}")) if wrong]
        held += [f"{branch.name} at {branch.head} is of another line than the commit"
                 for branch in self.branches.asked if branch.place == APART]
        return held + ([f"{' and '.join(map(_named, opened))} are open"] if len(opened) > 1 else [])

    def _unclear(self, branches, held):
        facts = "; ".join([*(_shown(branch, self.commit) for branch in branches), *held])
        return Finding("unusable", f"It is not clear which branch `run` may move forward, or it cannot use this one: {facts}. Unlink from this "
                       f"task each branch and pull request that is not the attempt's, and {self._link_it(())}. If its own remote branch or pull "
                       "request cannot be used, rename the branch, link the new name, and let the new attempt publish under it")

    def _note(self, branch):
        """Whose branch the new attempt continues, and what is left alone."""
        if branch is None:
            asked = "No linked branch" if self.branches.linked else "No branch that ends at the commit here"
            text = (f"{asked} is at the remote, so the new attempt publishes a new one. A published branch that shall be continued has to be "
                    "linked to this task before the requeue.")
        elif branch.link:
            text = (f"WorkChord links {branch.name} to this task {'' if branch.link == BY_BRANCH else 'only '}{branch.link}. `run` moves it "
                    "forward.")
        else:
            text = (f"Only Git names {branch.name}: it ends at the commit, and WorkChord links no branch to this task. Decide only if it is the "
                    "attempt's, because `run` moves it forward.")
        if branch and not branch.holds:
            text += " It ends before the commit."
        beside = "; ".join(_shown(other, self.commit) for other in self.branches.beside(branch))
        return f"{text} Left as they are: {beside}." if beside else text

    async def _checks(self):
        """What `coordinate` asks before it gives out work, for the planned worker and reviewer."""
        evidence = coordination._PollEvidence()
        try:
            self.selection = await coordination.select(self.reader.writer, utcnow, evidence, saved=self.item["task"],
                                                       selected=self.earlier and self.earlier.selection)
        except Pause as exc:
            return await self.reader.held(exc, self.task)
        except (KeyError, ValueError, TypeError, ArithmeticError, AttributeError):
            return Finding("unread", "WorkChord's answer to a check has an unexpected form", owner=OPERATOR, action="check_server_data")
        if self.earlier and self.selection != self.earlier.selection:
            return Finding("unread", CORRECTIONS["refresh_selection"], owner=PM, action="refresh_selection")
        return FINE

    async def _decision(self):
        self.proposal = expected = self._propose()
        given = self.setup.recovery_decisions.get(self.task_id, [])
        if not given:
            return Finding("not_current", "No decision for this attempt was given. The proposal names what it has to say")
        if len(given) > 1:
            return Finding("not_current", "Two decisions name this task. Give one")
        self.packet = packet = given[0]
        wrong = [name for name, value in expected.items() if name not in ("instance", "runtime", "conflicts")
                 and (name not in packet or type(packet[name]) is not type(value) or packet[name] != value)]
        wrong += [name for name in ("decided_by", "reason") if not isinstance(packet.get(name), str) or not packet[name].strip()]
        if packet.get("authorized") is not True:
            wrong.append("authorized")
        if not isinstance(packet.get("runtime"), str) or not _RUNTIME.fullmatch(packet["runtime"]):
            wrong.append("runtime")
        if not isinstance(packet.get("conflicts"), list) or not all(isinstance(name, str) for name in packet["conflicts"]):
            wrong.append("conflicts")
        if wrong:
            return Finding("not_current", f"The decision is not current. It differs in {', '.join(wrong)}")
        mark = Resumption(self.commit, self.saved["run_id"], self.branch, digest(packet), packet["assessment_id"], packet["runtime"])
        self.reason = f"{mark.line()}\n{packet['reason']}"
        if len(self.reason) > MAX_AGENT_TEXT_LENGTH:
            return Finding("not_current", f"The decision is not current. Its reason may have {MAX_AGENT_TEXT_LENGTH - len(mark.line()) - 1} "
                                          "characters")
        return FINE

    async def _conflict(self):
        if open_files := sorted(set(self.proposal["conflicts"]) - set(self.packet["conflicts"])):
            return Finding("not_named", f"The commit conflicts with the target in {', '.join(open_files)}. The decision has to name each "
                                        "file, because the new attempt settles them")
        return FINE

    async def _runtime(self):
        kind = self.packet["runtime"]
        adapter = self.setup.runtimes.get(kind)
        if adapter is None:
            return Finding("no_adapter", f"The host profile has no entry [runtime.{kind}]. Add it, or let the PM name another runtime")
        if self.earlier is None and kind == self.reader.runtime_of(self.run):
            resumable = session_resumable(self.setup, adapter, self.run)
            if resumable is not None:
                self.reader.sessions[self.task_id] = "resumable" if resumable else "gone"
        return FINE

    async def _right(self):
        if owner := self.setup.stage_owner("execute"):
            return Finding("no_stage", "The execute stage is not authorized in the instance and host profiles", owner=owner)
        scopes = (await self.reader.writer.session.call("/agent/capabilities"))["scopes"]
        if missing := sorted({"recovery:write", "planning:write"} - set(scopes)):
            return Finding("no_scope", f"The PM lacks {' and '.join(missing)}")
        return FINE

    async def _answer(self):
        """Requeue the attempt, when both readings agree and this process is still the PM's only writer."""
        if self.earlier is None:
            return FINE
        reader, item = self.reader, self.item
        if self.seen != self.earlier.seen:
            return Finding("unread", CORRECTIONS["refresh_selection"], owner=PM, action="refresh_selection", fact="checks")
        if reader.halted:
            return Finding("unknown", "An earlier requeue of this pass got an answer for other work, so nothing more is requeued")
        try:
            await reader.writer.check(utcnow)
        except Pause as exc:
            raise releases.StaleOwner(f"This coordinator is no longer the confirmed writer ({exc}); nothing more is written") from None
        body = {"actor_id": self.packet["actor_id"], "expected_task_version": item["task"]["version"],
                "expected_live_assignment_ids": [row["id"] for row in item["live_assignments"]],
                "expected_running_run_ids": item["running_run_ids"], "expected_claim_generation": item["claim_generation"],
                "reason": self.reason}
        key = f"recover-{self.setup.scope.pm}-{self.task_id}-{item['task']['version']}-{digest(self.packet)[:32]}"
        try:
            receipt = await reader.writer.session.call(f"/agent/recovery/{self.task_id}/requeue", body, key=key)
        except Pause as exc:
            return _refused(exc, "requeue")
        row = receipt.get("assignment") if isinstance(receipt, dict) else None
        if not isinstance(row, dict) or (row.get("task_id"), row.get("actor_id"), row.get("queue_class")) != (
                self.task_id, self.packet["actor_id"], "recovery"):
            reader.halted = True
            return Finding("other_record", "WorkChord answered the requeue with another task, actor or class. Have the operator read the "
                                           "task's timeline")
        return FINE

    def _propose(self):
        """What a decision has to name so that this attempt, and no other, is requeued."""
        runtime = self.reader.runtime_of(self.run)
        command, basis = self.selection.command, self.selection.basis
        return {
            "action": ACTION, "instance": self.setup.origin, "project_id": self.setup.scope.project, "task_id": self.task_id,
            "task_version": self.task["version"], "run_id": self.saved["run_id"], "commit": self.commit, "assessment_id": basis[0],
            "actor_id": command["actor_id"], "model": self.task["brief"]["routing"]["first_rung"]["catalog_key"],
            "reviewer_profile_id": command["reviewer_profile_id"], "runtime": runtime, "checkout": self.shown["checkout"],
            "branch": self.branch, "pull_request": self.pull_request, "conflicts": self.conflicts}


def _refused(exc, what, refused=None):
    """The line for a write that WorkChord refused, or whose answer was lost. The write is not repeated in this pass."""
    if isinstance(exc, coordination._AccessPause):
        return Finding("no_access", f"WorkChord refused the {what} for this PM (HTTP 401 or 403)", fact="answer")
    if exc.refusal is None:
        return Finding("unknown", f"The answer to the {what} was lost. The next pass reads what WorkChord recorded", fact="answer")
    status, code = exc.refusal
    text = f"WorkChord refused the {what} with HTTP {status} ({code or 'no code'})"
    if refused:
        return Finding(refused, text, fact="item")
    if status == 409 and code in CHANGED_STATE:
        return Finding("changed", f"{text}, because its state had changed. The decision stays usable while its values hold", fact="answer")
    return Finding("refused", text, fact="answer")


def session_resumable(setup, adapter, run):
    """Whether the runtime can continue the session of the run; None when it takes work from its queue only."""
    sessions = run.get("harness_sessions")
    if adapter.get("resume", "queue") != "session" or not sessions:
        return None
    query = json.dumps({"kind": sessions[-1]["kind"], "session_id": sessions[-1]["session_id"], "model": run.get("model")})
    private = releases.PRIVATE_ENVIRONMENT | set(setup.environment.values())
    try:
        result = subprocess.run(adapter["argv"], input=query, capture_output=True, text=True, timeout=60,
                                env={key: value for key, value in os.environ.items() if key not in private})
        return result.returncode == 0 and json.loads(result.stdout).get("resumable") is True
    except (OSError, subprocess.SubprocessError, ValueError, AttributeError):
        return False


def _named(pull):
    return f"Pull request {pull['number']} of {pull['headRefName']} at {pull['headRefOid']}"


def _edges(holds):
    return ", ".join(f"{hold['kind']} {hold.get('target_id') or 'that the operator may not see'}" for hold in holds)


# -- one pass ---------------------------------------------------------------------------------------


class Reader:
    """What one pass reads for every task: the PM's session, the operator's reads, Git and GitHub."""

    def __init__(self, setup, writer, clients):
        self.setup, self.writer = setup, writer
        self.provider, _, self.coordinator, self.workchord = clients
        self.git = Checkout(setup.root, setup.remote)
        self._base = None
        # What the runtime of an ended attempt said of its session, by task.
        self.sessions = {}
        # Set after an answer that belongs to other work.
        self.halted = False

    def base(self):
        """The target branch: the one the repository profile names, else the remote's default branch."""
        if self._base is None:
            named = self.setup.repository_profile.get("base_branch")
            self._base = named if isinstance(named, str) and named else self.provider.default_branch(self.setup.root, self.setup.remote)
        return self._base

    def linking(self, task_id, branch):
        """The other tasks of the project that link this branch or one of its pull requests."""
        waiting, found = self.workchord.get(f"projects/{self.setup.scope.project}/tasks"), []
        numbers = {pull["number"] for pull in branch.pulls}
        while waiting:
            task = waiting.pop()
            waiting += task["children"]
            names, pulls = _links(task, self.setup.repository)
            if task["id"] != task_id and (branch.name in names or pulls & numbers):
                found.append(task["id"])
        return sorted(found)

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
            # A canceled task can stay in the list, but nobody has to do anything for it.
            return self.setup.scope.contains(item["task"]) and not item["task"].get("canceled_at")
        except releases.UNEXPECTED:
            # Nobody can tell, so its row says that it cannot be read.
            return True

    async def held(self, exc, task):
        """The line for a check that did not pass, with its own reason and owner."""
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
            retry_at = await self.quota_end(contact.actor_id) if contact is not None else None
            return Finding("quota", text, owner=exc.owner, action=reason, retry_at=retry_at,
                           retry_when="When the limit ends" if retry_at else None)
        if reason == "outside_iteration":
            starts = self.workchord.get(f"iterations/{self.setup.scope.iteration}")["start_date"]
            retry_at = starts if starts > self.today() else None
        elif reason == "resolve_task_blockers":
            starts = max(task["start_date"] or "", task.get("min_start_date") or "")
            if starts > self.today():
                retry_at, text = starts, "The task's start date is still ahead."
        return Finding("held", text, owner=exc.owner, action=reason, retry_at=retry_at)

    def prerequisites(self, task):
        """What the task waits for and who acts, or None."""
        # A single task's own answer never lists its delivery holds.
        holds = [edge for edge in self.workchord.get(f"tasks/{task['id']}/delivery-dependencies") if edge["ready"] is not True]
        if "dependencies" in task["agent_readiness"]["blocker_codes"]:
            waiting = [number for number in task["dependencies"]
                       if self.workchord.get(f"tasks/{number}")["status"] not in ("resolved", "closed")]
            return f"The task waits for task {', '.join(map(str, waiting or task['dependencies']))}", PM
        if holds:
            owner = (holds[0].get("hold") or {}).get("next_owner") or PM
            return f"The task waits for {_edges(holds)} ({holds[0].get('reason') or 'not ready'})", owner
        return None

    def startable(self, task_id):
        """Whether WorkChord would let the worker begin now. It names the cause to nobody but the worker."""
        scope, cursor = self.setup.scope, None
        while True:
            page = self.workchord.get("agent/pipeline/page", params={
                "stage": "start_ready", "project_id": scope.project, "iteration_id": scope.iteration, "limit": 100,
                **({"cursor": cursor} if cursor else {})})
            if any(row["id"] == task_id for row in page["items"]):
                return True
            if page["next_cursor"] in (None, cursor):
                return False
            cursor = page["next_cursor"]

    async def assignment(self, number, task_id):
        """An execution assignment as the PM may read it, with its earliest start."""
        cursor = None
        while True:
            page = await self.writer.session.call(f"/agent/assignments/page?task_id={task_id}&purpose=execution"
                                                  + (f"&cursor={cursor}" if cursor else ""))
            if found := next((row for row in page["items"] if row["id"] == number), None):
                return found
            if not page["has_more"] or page["next_cursor"] in (None, cursor):
                raise ValueError("The assignment is not in the task's list")
            cursor = page["next_cursor"]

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
    "not_sealed": "The task has no live owner and no sealed output, so no saved commit is proven",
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
    held = await first_line(work.read)
    if held is None:
        # Everything is proven and authorized. Read it all once more, and requeue only when nothing differs.
        item = next((row for row in await reader.items() if (row.get("task") or {}).get("id") == task_id), None)
        if item is None or _entry(item).value != GOOD:
            return _row(task_id, TABLE["checks", "unread"], Finding(
                "unread", CORRECTIONS["refresh_selection"], owner=PM, action="refresh_selection"))
        work = SavedWork(reader, item, earlier=work)
        held = await first_line(work.read)
        if held is None:
            row = await _outcome(reader, work.packet)
            return {**row, "target": work.shown["target"], "checkout": work.shown["checkout"],
                    **({"session": reader.sessions[task_id]} if task_id in reader.sessions else {})}
    line, found = held
    row = _row(task_id, line, found, work.shown)
    if line.fact == "decision":
        row["proposal"] = work.proposal
    return row


# -- a requeued attempt ------------------------------------------------------------------------------------


PREVIEWS = 3
OWN_AUTHORIZATION = "Its publication needs its own authorization"


class NewAttempt:
    """What became of a requeue that a decision asked for, read from the task's history."""

    def __init__(self, reader, packet):
        self.reader, self.setup, self.packet, self.task_id = reader, reader.setup, packet, packet["task_id"]
        self.shown = {}

    async def find(self):
        try:
            return await self._find()
        except (Hold, Pause, *READBACK_ERRORS) as exc:
            if self._unknown():
                return Finding("used_gone", f"WorkChord has no task {self.task_id}")
            return Finding("used_unread", f"What became of the decision cannot be read ({exc if isinstance(exc, Pause) else journal_text(exc)})")

    def _unknown(self):
        """Whether WorkChord says that the task of the decision does not exist."""
        try:
            self.reader.workchord.get(f"tasks/{self.task_id}")
        except (Hold, *READBACK_ERRORS) as exc:
            return getattr(exc, "status", None) == 404
        return False

    async def _find(self):
        reader, packet = self.reader, self.packet
        timeline = reader.coordinator.timeline(self.task_id)
        self.task = task = reader.workchord.get(f"tasks/{self.task_id}")
        state = task.get("displayed_state") or task["status"]
        requeues = [place for place, row in enumerate(timeline) if row["title"] == "agent.recovery_requeued"
                    and (row["payload"].get("retained_work") or {}).get("run_id") == packet.get("run_id")]
        if not requeues:
            return Finding("used_gone", f"No requeue of run {packet.get('run_id')} exists, and the attempt waits no longer. The task is {state}")
        self.event, self.later = event, _ = timeline[requeues[-1]]["payload"], timeline[requeues[-1] + 1:]
        self.mark = resumption(event["reason"])
        self.assignment = assignment = await reader.assignment(event["assignment_id"], self.task_id)
        saved = event["retained_work"]
        self.shown = {"assignment_id": assignment["id"], "decision": "this" if self.mark and self.mark.decision == digest(packet) else "changed",
                      "saved": {"run_id": saved["run_id"], "commit": saved["evidence_revision"], "remaining_hours": saved["remaining_hours"],
                                "branch": self.mark and self.mark.branch}}
        name = f"Assignment {assignment['id']}"
        if assignment["state"] == "queued":
            return await self._queued(name)
        if assignment["state"] == "accepted":
            preview = self._preview(any_version=True)
            self.shown["preview"] = preview["routing_preview_digest"] if preview else "missing"
            return Finding("used_running", f"{name} continues the saved work. {OWN_AUTHORIZATION}", actor_id=assignment["actor_id"])
        if assignment["state"] == "fulfilled" and state == "resolved" and task.get("accepted_awaiting_merge") is True:
            return Finding("used_approved", "The work passed its review and waits for its merge and then its closure")
        if assignment["state"] == "fulfilled" and state == "resolved":
            return Finding("used_submitted", f"{name} was submitted and waits for its review")
        if assignment["state"] == "fulfilled" and state == "closed" and task.get("is_accepted") is True:
            return Finding("used_accepted")
        return Finding("used_gone", f"{name} took up the saved work and is {assignment['state']}. The task is {state}")

    async def _queued(self, name):
        reader, worker = self.reader, self.assignment["actor_id"]
        startable = reader.startable(self.task_id)
        if not startable:
            if self.task["version"] != self.event["task_version"]:
                return Finding("used_changed", f"The task changed after the requeue, so {name} cannot begin. After its release the saved "
                                               "work waits again")
            starts = self.assignment.get("not_before")
            if starts and datetime.fromisoformat(starts) > utcnow():
                return Finding("used_not_before", f"{name} may not begin earlier", actor_id=worker, retry_at=starts)
            if waits := reader.prerequisites(self.task):
                return Finding("used_prerequisite", waits[0], owner=waits[1])
            if held := await self._quota():
                return held
        if held := await self._prepare():
            return held
        if not startable:
            return Finding("used_waits", f"{name} waits. Only the worker's own work decision names the cause", actor_id=worker)
        saved = self.event["retained_work"]
        return Finding("used_ready", f"{name} continues commit {saved['evidence_revision']} of run {saved['run_id']}. {OWN_AUTHORIZATION}",
                       actor_id=worker)

    async def _worker(self):
        """The assigned worker as the roster shows it now, with its default model."""
        actors = await self.reader.writer.session.call("/agent/actors")
        actor, = (row for row in actors if row["id"] == self.assignment["actor_id"])
        binding, = (row for row in actor["eligible_model_bindings"] if row["is_default"])
        return actor, binding

    async def _quota(self):
        actor, binding = await self._worker()
        contact = coordination._RoleContact(actor["id"], None)
        try:
            coordination.capacity(await self.reader.writer.session.call(f"/supplier-capacity?actor_id={actor['id']}"), actor, binding,
                                  WORKER, contact, utcnow())
        except Pause as exc:
            found = await self.reader.held(coordination._CapacityPause(str(exc), WORKER, contact), self.task)
            return Finding("used_quota", found.blocker, owner=found.owner, action=found.action, actor_id=actor["id"],
                           retry_at=found.retry_at, retry_when=found.retry_when)
        return None

    def _previews(self):
        return [row["payload"] for row in self.later if row["title"] == "agent.routing.preview_recorded"
                and row["payload"].get("purpose") == "execution"]

    def _preview(self, binding_id=None, any_version=False):
        """The newest good execution preview since the requeue. Before the begin it has to be for the task version of now."""
        return next((event for event in reversed(self._previews()) if (any_version or event["task_version"] == self.task["version"])
                     and _good_preview(event, self.assignment["actor_id"], binding_id)), None)

    def _authorized(self):
        """Whether the decision covers this assignment, so that the pass may prepare it."""
        mark, packet = self.mark, self.packet
        return mark is not None and packet.get("authorized") is True and (
            mark.run_id, mark.commit, mark.branch, mark.assessment_id, self.assignment["actor_id"]) == tuple(
            packet.get(name) for name in ("run_id", "commit", "branch", "assessment_id", "actor_id"))

    async def _prepare(self):
        """Carry the named assessment to the version that the requeue made, and ask for the execution preview."""
        call, authorized = self.reader.writer.session.call, self._authorized()
        route = f"/agent/planning/tasks/{self.task_id}/routing-assessment"
        found = await call(route)
        if found["state"] != "current":
            earlier = await self._carried() if authorized else None
            if earlier is None:
                return Finding("used_unassessed", "The assignment has no assessment for this task version, and the decision covers none")
            body = {name: earlier[name] for name in TaskRoutingAssessmentCommand.model_fields if name in earlier}
            body["expected_task_version"] = self.task["version"]
            try:
                await call(route, body, key=f"carry-assessment-{earlier['id']}-{self.assignment['id']}")
            except Pause as exc:
                return _refused(exc, "assessment", "used_unassessed")
            found = await call(route)
        actor, binding = await self._worker()
        if (known := self._preview(binding["id"])) or not authorized:
            self.shown["preview"] = known["routing_preview_digest"] if known else "missing"
            return None
        if len(asked := self._previews()) < PREVIEWS:
            return await self._ask_preview(found["assessment"], actor, binding)
        self.shown["preview"] = "refused"
        codes = {code for row in asked[-1].get("excluded_candidates", ()) if row["actor_id"] == actor["id"]
                 for code in row["hard_blocker_codes"]} | set(asked[-1].get("hard_blocker_codes") or ())
        return Finding("used_preview_refused", f"{PREVIEWS} execution previews did not name the worker as eligible "
                                               f"({', '.join(sorted(codes)) or 'no blocker recorded'}). The PM reads the blockers and asks "
                                               "for the next preview",
                       owner=PM, action="review_routing_preview", retry_when="After a good preview")

    async def _carried(self):
        """The assessment that the decision names, when nothing but the requeue changed the task since."""
        if self.task["version"] != self.event["task_version"]:
            return None
        history = await self.reader.writer.session.call(f"/agent/planning/tasks/{self.task_id}/routing-assessments?limit=100")
        return next((row for row in history["assessments"] if row["id"] == self.packet["assessment_id"]
                     and row["task_version"] == self.event["task_version"] - 1), None)

    async def _ask_preview(self, assessment, actor, binding):
        call, reviewer = self.reader.writer.session.call, self.packet["reviewer_profile_id"]
        team = await call("/agent/team-setup/status")
        try:
            answer = await call(f"/agent/tasks/{self.task_id}/routing-preview", {
                "expected_task_version": self.task["version"], "assessment_id": assessment["id"], "purpose": "execution",
                "reviewer_profile_id": reviewer, "focus_actor_id": actor["id"], "focus_model_binding_id": binding["id"]})
        except Pause as exc:
            found = _refused(exc, "execution preview", "used_preview_refused")
            return found if found.fact == "answer" else replace(found, owner=PM, action="review_routing_preview")
        try:
            coordination._check_routing_preview(answer, self.task_id, "execution", assessment, team, {"profile_id": reviewer}, WORKER,
                                                (actor, binding, None), utcnow())
        except Pause as exc:
            self.shown["preview"] = "refused"
            found = await self.reader.held(exc, self.task)
            return Finding("used_preview_refused", found.blocker, owner=found.owner, action=found.action)
        self.shown["preview"] = answer["preview_digest"]
        return None


def _good_preview(event, actor_id, binding_id):
    """Whether a recorded preview proves that this worker was eligible with its default model.

    WorkChord records a bounded list of the excluded and counts them all, and it records no count when it excluded
    nobody. A list that is shorter than the count proves nothing for a worker that it does not name.
    """
    excluded = event.get("excluded_candidates") or []
    listed = any(row["actor_id"] == actor_id and binding_id in (None, row.get("model_binding_id")) for row in excluded)
    whole = event.get("excluded_candidate_count", 0) == len(excluded)
    return not event.get("hard_blocker_codes") and (event.get("recommended_actor_id") == actor_id or whole and not listed)


async def _outcome(reader, packet):
    attempt = NewAttempt(reader, packet)
    found = await attempt.find()
    return _row(attempt.task_id, TABLE[found.fact or "item", found.value], found, attempt.shown)


async def survey(setup, writer, clients):
    """One row for each task of the iteration that waits in the recovery list, and one for each used decision.

    The second value has the tasks that the list named. A row of another task only says what became of a decision.
    """
    reader = Reader(setup, writer, clients)
    try:
        if "recovery:read" not in (await writer.session.call("/agent/capabilities"))["scopes"]:
            return {"recovery": {"state": "not_read", "owner": OPERATOR,
                                 "reason": "The PM may not read the recovery list. Restore its recovery:read permission"}}, set()
        items = await reader.items()
    except (Pause, *releases.UNEXPECTED) as exc:
        found = Finding("unread", f"The recovery list cannot be read ({exc if isinstance(exc, Pause) else type(exc).__name__})")
        return {"retained": [_row(None, TABLE["list", "unread"], found)]}, set()
    rows, waiting = [], {_task_id(item) for item in items}
    used = [given[0] for task_id, given in sorted(setup.recovery_decisions.items()) if task_id not in waiting]
    for judge, subject in (*((_judge, item) for item in items), *((_outcome, packet) for packet in used)):
        try:
            row = await judge(reader, subject)
        except releases.StaleOwner as exc:
            step = releases.next_step(exc)
            row = {"task_id": _task_id(subject), "next_owner": {"role": step["owner"], "actor_id": None}, "next_action": step["action"],
                   "blocker": step["blocker"], "retry_at": None, "retry_when": NEXT_PASS}
        except Pause as exc:
            row = _row(_task_id(subject), TABLE["run", "unread"], Finding("unread", f"A read failed ({exc})"))
        except releases.UNEXPECTED as exc:
            row = _row(_task_id(subject), TABLE["item", "other_code"], Finding(
                "other_code", f"WorkChord's answer about this task has an unexpected form ({type(exc).__name__})"))
        if row["next_owner"] and row["next_owner"]["role"] == PM and row["next_owner"]["actor_id"] is None:
            row["next_owner"]["actor_id"] = setup.scope.pm
        rows.append(row)
    return {"retained": rows}, waiting


def _task_id(subject):
    """The task of an entry or of a decision, however damaged it is."""
    if not isinstance(subject, dict):
        return None
    task = subject.get("task", subject)
    return task.get("id", task.get("task_id")) if isinstance(task, dict) else None
