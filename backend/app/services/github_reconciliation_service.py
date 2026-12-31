"""Reconcile what a task submitted with what GitHub currently shows for its pull requests.

The read model compares the commit each run submitted with the observed head,
checks, merge or unmerged closure, and the review state, and names who acts
next. Catch-up refreshes the task's own pull request links from GitHub for
events a deployment never received. Observing a merge never accepts or closes a
task: acceptance stays with the independent reviewer's verdict.
"""

import json
from contextlib import aclosing
from typing import Any, Optional

from sqlalchemy import func, select

from app.authority import require_project
from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
from app.models.external_link import ExternalLink
from app.models.identity import Principal
from app.models.task import Task
from app.models.task_brief import TaskProgressRecord, TaskReviewRecord
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.services.delivery_checks import stored_state
from app.services.external_link_service import ExternalLinkService, ExternalLinkValidationError, current_link_observation
from app.services.github_status_service import (
    GitHubStatusService, github_reads_refusal, parse_github_time, stored_error_code,
)
from app.services.task_replacement_service import relation_for
from app.sql_semantics import json_text_field
from app.utils.github_links import (
    GitHubLinkError, commit_url_sha, full_commit_sha, parse_github_url, pull_request_key,
)

MAX_CATCH_UP_LINKS = 25

# The key of each next-action sentence, so a page can say it in its own language.
NEXT_ACTION_CODES = ("replaced", "accepted", "unobserved", "read_failed", "closed_unmerged", "head_differs", "draft",
                     "checks_unobserved", "checks_failing", "merged", "review_pending", "assign_reviewer")
# These advise a read of GitHub; where one would be refused, the cause takes their place.
_NEXT_ACTIONS_THAT_READ = frozenset({"unobserved", "read_failed", "checks_unobserved"})


def _same_repository(commit_url: Optional[str], pull_key: Optional[str]) -> bool:
    """Whether a commit URL is in the repository of a pull request key (``owner/repo#n``, casefolded)."""
    try:
        parsed = parse_github_url(commit_url) if isinstance(commit_url, str) else None
    except GitHubLinkError:
        return False
    return (parsed is not None and parsed.github_type == "commit" and pull_key is not None
            and parsed.repo_full_name.casefold() == pull_key.rsplit("#", 1)[0])


def pull_state(status: Optional[str]) -> str:
    """open, draft, merged, closed_unmerged, or unobserved."""
    if status is None:
        return "unobserved"
    return {"closed": "closed_unmerged"}.get(status, status)


def pull_merge_matches(state: str, base_ref: Optional[str], merge_sha: Optional[str], branch: str) -> bool:
    """A merge needs a recorded merge commit and the exact intended base ref."""
    return state == "merged" and base_ref == branch and bool(merge_sha)


async def _accepted_selection(db, task):
    """Find the fulfilled assignment for the reviewer and resulting verdict revision."""
    assignment = AgentTaskAssignment.__table__
    principal = Principal.__table__
    review = TaskReviewRecord.__table__
    matches = (await db.execute(select(assignment.c.id, assignment.c.actor_id, assignment.c.task_version,
                                       assignment.c.review_selection).select_from(
        review.join(principal, principal.c.id == review.c.principal_id).join(assignment,
            (assignment.c.task_id == review.c.task_id) & (assignment.c.task_version == review.c.task_version) &
            (assignment.c.actor_id == principal.c.agent_actor_id))
    ).where(
        review.c.task_id == task.id, review.c.principal_id == task.accepted_by_principal_id,
        review.c.verdict == "accept", review.c.created_at >= task.accepted_at,
        review.c.brief_revision == task.brief_revision, review.c.artifact_revision == task.artifact_revision,
        review.c.task_version <= task.accepted_version, assignment.c.purpose == "verification",
        assignment.c.state == "fulfilled",
    ).limit(2))).all()
    if len(matches) > 1:
        return {}  # No unique assigned candidate can carry this acceptance.
    if not matches:
        return None
    assigned = matches[0]
    if assigned.review_selection is not None:
        return assigned.review_selection
    # Compatibility binds the candidate at verdict time. Read only the pass
    # for the same assignment, reviewer and resulting task revision.
    event = TaskEvent.__table__
    payload = await db.scalar(select(event.c.payload).where(
        event.c.task_id == task.id, event.c.actor_type == "agent", event.c.actor_id == assigned.actor_id,
        event.c.event_type == "agent.verification_verdict",
        json_text_field(event.c.payload, "assignment_id", integer=True) == assigned.id,
        json_text_field(event.c.payload, "task_version", integer=True) == assigned.task_version,
        json_text_field(event.c.payload, "verdict") == "pass",
    ))
    verdict = json.loads(payload) if payload else {}
    digest = verdict.get("reviewed_candidate_digest")
    submission = verdict.get("reviewed_submission")
    if submission and submission.get("pr_url") and digest and digest == submission.get("candidate_digest"):
        return {"candidate": {**submission, "task_id": task.id}}
    if not digest:
        return None

    # Older passes may contain just the digest. Authenticate the reconstructed
    # candidate against that digest before using its PR or commit.
    from app.services.review_provenance import compatibility_submission_candidate, latest_submitted_run, worker_submission_receipt
    run = await latest_submitted_run(db, task, through=task.accepted_at)
    receipt = await worker_submission_receipt(db, task, run) if run is not None else None
    if receipt is not None:
        candidate = await compatibility_submission_candidate(db, task, *receipt)
        if candidate and candidate["digest"] == digest:
            return {"candidate": candidate} if candidate["pr_url"] else None
    return {}  # A bound candidate whose identity cannot be recovered.


async def observations_keep_acceptance(db, task: Task, observations: list[tuple[ExternalLink, dict]]) -> bool:
    """Compare the verified, locked PR rows to the evidence for the locked task."""
    selection = await _accepted_selection(db, task)
    only_link = selection is None and len(await GitHubReconciliationService(db)._pull_links(task.id, limit=2)) == 1
    for link, payload in observations:
        head = full_commit_sha(GitHubStatusService.observation_from_payload(payload)["head_sha"])
        if head is None:
            return False
        if selection is not None:
            if not await _matches_reviewed_candidate(db, task, selection, link, head):
                return False
            continue
        if not await _matches_submission(db, task, link, only_link, head):
            return False
    return True


async def linked_pull_keeps_acceptance(db, task: Task, url: str) -> bool:
    """Whether linking this pull request to the locked, accepted task records only delivery evidence.

    It does when the accepted evidence names the pull request: the reviewed
    candidate, a submitted run or the accepted progress artifacts. A submission
    that names a commit in the pull request's repository and no pull request
    also qualifies while the task has no other pull request linked; a commit
    whose repository cannot be read never does. The link carries no merge evidence until GitHub
    is read for it, and that observation keeps acceptance only when the head is
    the reviewed commit, so a pull request with other code still makes it stale.
    """
    key = pull_request_key(url)
    if key is None or task.accepted_at is None:
        return False
    selection = await _accepted_selection(db, task)
    secondary = selection is not None
    if secondary:
        candidate = selection.get("candidate") if isinstance(selection, dict) else None
        if (not isinstance(candidate, dict) or candidate.get("task_id") != task.id
                or candidate.get("brief_revision") != task.brief_revision
                or candidate.get("artifact_revision") != task.artifact_revision):
            return False
        if pull_request_key(candidate.get("pr_url")) == key:
            return True
    unlinked = not await GitHubReconciliationService(db)._pull_links(task.id, limit=1)
    runs = (await db.scalars(select(AgentRun).where(
        AgentRun.task_id == task.id, func.coalesce(AgentRun.ended_at, AgentRun.started_at) <= task.accepted_at,
    ).order_by(AgentRun.id).limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(runs) > MAX_BOUNDED_LIST_ITEMS:
        return False
    submitted = [run for run in runs if commit_url_sha(run.commit_url)]
    if any(pull_request_key(run.pr_url) == key for run in submitted):
        return True
    if not secondary and unlinked and any(pull_request_key(run.pr_url) is None and _same_repository(run.commit_url, key)
                                          for run in submitted):
        return True
    progress = await db.scalar(select(TaskProgressRecord.payload).where(
        TaskProgressRecord.task_id == task.id, TaskProgressRecord.brief_revision == task.brief_revision,
        TaskProgressRecord.artifact_revision == task.artifact_revision))
    artifacts = (progress or {}).get("artifacts") or []
    if not any(commit_url_sha(item) for item in artifacts):
        return False
    pulls = {pull for item in artifacts if (pull := pull_request_key(item))}
    if secondary:
        return key in pulls
    return pulls == {key} or (not pulls and unlinked and any(_same_repository(item, key) for item in artifacts))


async def _matches_reviewed_candidate(db, task, selection, link, head):
    candidate = selection.get("candidate") if isinstance(selection, dict) else None
    if (not isinstance(candidate, dict) or candidate.get("task_id") != task.id
            or candidate.get("brief_revision") != task.brief_revision
            or candidate.get("artifact_revision") != task.artifact_revision):
        return False
    reviewed_pr = pull_request_key(candidate.get("pr_url"))
    if reviewed_pr is None:
        return False
    if reviewed_pr == pull_request_key(link.url):
        return commit_url_sha(candidate.get("commit_url")) == head
    return await _matches_submission(db, task, link, only_link=False, head=head, secondary=True)


async def _matches_submission(db, task, link, only_link, head, *, secondary=False):
    runs = (await db.scalars(select(AgentRun).where(
        AgentRun.task_id == task.id, func.coalesce(AgentRun.ended_at, AgentRun.started_at) <= task.accepted_at,
    ).order_by(AgentRun.id).limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(runs) > MAX_BOUNDED_LIST_ITEMS:
        return False
    submissions = GitHubReconciliationService(db)._submissions(link, runs, [], only_link)
    if submissions and submissions[-1]["commit_sha"] != head:
        return False

    # A secondary PR can use progress evidence only when the artifacts name that PR.
    progress = await db.scalar(select(TaskProgressRecord.payload).where(
        TaskProgressRecord.task_id == task.id, TaskProgressRecord.brief_revision == task.brief_revision,
        TaskProgressRecord.artifact_revision == task.artifact_revision))
    artifacts = (progress or {}).get("artifacts") or []
    commits = {parse_github_url(url) for url in artifacts if commit_url_sha(url)}
    pulls = {key for url in artifacts if (key := pull_request_key(url))}
    link_key = pull_request_key(link.url)
    if commits and (not secondary or link_key in pulls):
        if secondary and len(pulls) > 1:
            # Mixed artifacts do not pair a commit with a particular PR. Its explicit run does.
            return bool(submissions)
        if not (pulls == {link_key} or not pulls and only_link):
            return False
        repo = link_key.rsplit("#", 1)[0]
        return (len(commits) == 1 or bool(submissions)) and any(
            commit.repo_full_name.casefold() == repo and commit.sha == head for commit in commits
        )
    return bool(submissions) or full_commit_sha(current_link_observation(link)[1].get("head_sha")) == head


class GitHubReconciliationService:
    """Read and catch up the GitHub reconciliation of one task."""

    def __init__(self, db):
        self.db = db

    async def _task(self, task_id: int, action: str) -> Task:
        # The scoped read hides a task outside the caller's teams; refuse before any provider call.
        task = await self.db.scalar(select(Task).where(Task.id == task_id))
        if task is None:
            raise LookupError("Task not found or inaccessible")
        require_project(self.db, task.project_id, action)
        return task

    async def _pull_links(self, task_id: int, *, limit: int = MAX_BOUNDED_LIST_ITEMS) -> list[ExternalLink]:
        links = []
        async with aclosing(ExternalLinkService(self.db).iter_task_pull_links(task_id=task_id)) as pulls:
            async for link, _ in pulls:
                links.append(link)
                if len(links) == limit:
                    break
        return links

    async def catch_up(self, task_id: int) -> dict[str, Any]:
        """Refresh this task's pull request links from GitHub, then return the reconciliation."""
        from app.services import delivery_time_github
        began = delivery_time_github.monotonic()
        await self._task(task_id, "edit")
        ids = [link.id for link in await self._pull_links(task_id, limit=MAX_CATCH_UP_LINKS)]
        github = await GitHubStatusService.from_runtime(self.db)
        # Read every link from GitHub first, holding no lock and no reservation,
        # then record them all in one transaction under one task revision.
        fetched = []
        for link_id in ids:
            try:
                item = await github.fetch_pull_request(link_id)
            except ExternalLinkValidationError:
                # The link may have changed provider or type since discovery.
                continue
            if item is not None:
                fetched.append(item)
        if fetched:
            # Runs, first commits and containment for the elapsed times, still without a lock.
            # A read that fails is named in the elapsed times and leaves the catch-up as it is.
            further = await delivery_time_github.read_further(self.db, github, task_id, fetched, began=began)
            await github.record_fetched_pull_requests(task_id, fetched, further=further)
        return await self.view(task_id)

    async def view(self, task_id: int) -> dict[str, Any]:
        task = await self._task(task_id, "read")
        from app.services.task_review_projection import has_current_acceptance
        accepted = await has_current_acceptance(self.db, task, independent_only=True)
        selection = await _accepted_selection(self.db, task) if task.accepted_at else None
        candidate = (selection or {}).get("candidate")
        runs = (await self.db.scalars(select(AgentRun).where(AgentRun.task_id == task.id).order_by(AgentRun.id)
                                      .limit(MAX_BOUNDED_LIST_ITEMS))).all()
        reviews = (await self.db.scalars(select(AgentTaskAssignment).where(
            AgentTaskAssignment.task_id == task.id, AgentTaskAssignment.purpose == "verification")
            .order_by(AgentTaskAssignment.id).limit(MAX_BOUNDED_LIST_ITEMS))).all()
        links = await self._pull_links(task.id)
        from app.services.delivery_evidence import counted_links  # It reads this module's pull request states.
        counted = frozenset(await counted_links(self.db, task.id, links))
        reads_off = await github_reads_refusal(self.db)
        relation = await relation_for(self.db, task.id)
        replaced = relation is not None and relation.original_task_id == task.id
        successor = None
        if replaced:
            replacement = await self.db.get(Task, relation.replacement_task_id)
            if replacement is not None:
                successor_links = await self._pull_links(replacement.id)
                successor_counted = frozenset(await counted_links(self.db, replacement.id, successor_links))
                successor = {"task_id": replacement.id, "status": replacement.status,
                             "pull_requests": [self._pull(replacement, link, [], [], False, False, None, reads_off=reads_off,
                                                          counted=successor_counted) for link in successor_links]}
        pulls = [self._pull(task, link, runs, reviews, accepted, replaced, relation, len(links), candidate, reads_off, counted)
                 for link in links]
        from app.services import merge_approval_service as approvals
        from app.services.delivery_merge_gate import merge_hold
        hold = await merge_hold(self.db, task) if task.status == "resolved" else None
        approval = await approvals.latest_for_task(self.db, task.id)
        return {"task_id": task.id, "task_status": task.status, "accepted": accepted,
                "merge_hold": hold,
                "merge_approval": (await approvals.receipt(self.db, task, approval)).model_dump(mode="json")
                if approval is not None else None,
                "replacement": None if relation is None else {
                    "role": "original" if replaced else "replacement",
                    "original_task_id": relation.original_task_id,
                    "replacement_task_id": relation.replacement_task_id},
                "successor": successor, "pull_requests": pulls}

    def _submissions(self, link, runs, reviews, only_link, candidate=None):
        key = pull_request_key(link.url)
        rows = []
        for run in runs:
            commit_url, pr_url = run.commit_url, run.pr_url
            if candidate and candidate.get("run_id") == run.id and candidate.get("pr_url"):
                commit_url, pr_url = candidate["commit_url"], candidate["pr_url"]
            sha = commit_url_sha(commit_url)
            if sha is None:
                continue
            pull = pull_request_key(pr_url)
            # A submission naming no pull request pairs with the only link only in the commit's own repository.
            if pull != key and not (pull is None and only_link and _same_repository(commit_url, key)):
                continue
            rows.append({
                "run_id": run.id, "commit_sha": sha, "commit_url": commit_url, "pr_url": pr_url,
                "submitted_at": run.ended_at or run.started_at,
                "reviews": [{"assignment_id": review.id, "actor_id": review.actor_id, "state": review.state}
                            for review in reviews
                            if commit_url_sha(((review.review_selection or {}).get("candidate") or {}).get("commit_url")) == sha],
            })
        return rows

    def _pull(self, task, link, runs, reviews, accepted, replaced, relation, link_count=1, candidate=None, reads_off=None,
              counted: frozenset[int] = frozenset()):
        status, meta = current_link_observation(link)
        state = pull_state(status)
        submissions = self._submissions(link, runs, reviews, link_count == 1, candidate)
        submitted = submissions[-1] if submissions else None
        head = meta.get("head_sha")
        head_differs = bool(submitted and head and full_commit_sha(head) != submitted["commit_sha"])
        checked = bool(head) and meta.get("checks_sha") == head
        checks_state = stored_state(meta.get("checks_state"), meta.get("checks_total"),
                                    counted=link.id in counted) if checked else None
        differences = []
        if state == "unobserved":
            differences.append("never_observed")
        if meta.get("status_refresh_error"):
            differences.append("observation_failed")
        if head_differs:
            differences.append("head_differs_from_submission")
        if head and not checked:
            differences.append("checks_not_observed_for_head")
        if state == "merged" and not accepted:
            differences.append("merged_without_acceptance")
        if state == "closed_unmerged":
            differences.append("closed_without_merge")
        if replaced:
            differences.append("task_replaced")
        owner, action_code, action = self._next(state, meta, checks_state, submitted, head_differs, accepted, replaced,
                                                relation, reviews)
        action_reads = None
        if reads_off is not None and action_code in _NEXT_ACTIONS_THAT_READ:
            action, action_reads = reads_off.explanation, reads_off.cause
        observed = meta.get("observed_at") or meta.get("status_refreshed_at") or meta.get("webhook_received_at")
        read_error = meta.get("status_refresh_error")
        checks_error = meta.get("checks_error") if checked else None
        # Named only beside an error. The code is worked out from the sentence, because a stored field more would be
        # new to an older runner.
        checks_error_keys = {} if not checks_error else {
            "error_code": stored_error_code(checks_error),
            **({} if reads_off is None else {"error_reads": reads_off.cause})}
        return {
            "link_id": link.id, "url": link.url, "title": link.title, "state": state,
            "submitted_sha": submitted["commit_sha"] if submitted else None,
            "submissions": submissions,
            "observed_head_sha": head,
            "target_branch": meta.get("base_ref"),
            "checks": {"state": checks_state or ("not_observed" if head else None),
                       "total": meta.get("checks_total") if checked else None,
                       "sha": meta.get("checks_sha") if checked else None,
                       "error": checks_error, **checks_error_keys},
            "merged": state == "merged", "merge_commit_sha": meta.get("merge_commit_sha"),
            "merged_at": meta.get("merged_at"), "closed_at": meta.get("closed_at"),
            "observed_at": parse_github_time(observed), "observation_source": meta.get("observation_source"),
            "observation_error": read_error,
            "observation_error_code": meta.get("status_refresh_error_code") if read_error else None,
            "review": {"accepted": accepted, "state": "accepted" if accepted else (reviews[-1].state if reviews else "not_requested")},
            "differences": differences, "next_owner": owner, "next_action": action,
            "next_action_code": action_code, "next_action_reads": action_reads,
        }

    @staticmethod
    def _next(state, meta, checks_state, submitted, head_differs, accepted, replaced, relation, reviews):
        """Who acts next, the key of the sentence that says how, and the sentence."""
        if replaced:
            return ("pm", "replaced",
                    f"Continue on replacement task {relation.replacement_task_id}; this task is withdrawn.")
        if accepted:
            return "none", "accepted", "Accepted by the independent reviewer; nothing further."
        if state == "unobserved":
            return "pm", "unobserved", "Run catch-up to read the pull request from GitHub."
        if meta.get("status_refresh_error"):
            return "pm", "read_failed", "GitHub could not be read; retry catch-up or check the GitHub token."
        if state == "closed_unmerged":
            return "pm", "closed_unmerged", "Closed without merging; reopen the pull request or replace the task."
        if head_differs:
            return ("pm", "head_differs",
                    "The head differs from the submitted commit; have the worker submit the current head, then request review.")
        if state == "draft":
            return "worker", "draft", "Mark the pull request ready for review."
        if state != "merged" and meta.get("head_sha") and checks_state is None:
            return "pm", "checks_unobserved", "Checks are not observed for the current head; run catch-up."
        if state != "merged" and checks_state == "failure":
            return "worker", "checks_failing", "Fix the failing checks on the current head."
        pending = bool(reviews) and reviews[-1].state in {"queued", "accepted"}
        if state == "merged":
            return ("reviewer", "merged",
                    "Merged outside WorkChord; the independent verdict on the submitted commit is still required.")
        if pending:
            return "reviewer", "review_pending", "Review the submitted commit; the head matches it."
        return "pm", "assign_reviewer", "Assign an independent reviewer for the submitted commit."
