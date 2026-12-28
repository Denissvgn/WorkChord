"""Hold work whose delivery is a GitHub pull request in Implemented until that merge is verified.

A task's delivery requires a pull request when its newest submitted run names
one. A pull request that is only linked to the task, with no submission naming
it, never holds the work. The merge counts only when the linked row carries a
provider-confirmed merge observation for that pull request, the merge went into
the project's target branch when the project names one, and the merged head is
the submitted commit. Anything else (draft, open, closed without merging, never
observed, merged elsewhere, a head that is not the submission, or a submission
whose commit is unknown) is a merge hold.

A submission that names a pull request but not one full commit can never be
confirmed as merged, so it is refused for approval as well (``delivery_unidentified``)
until the work is submitted again with its commit.

The hold blocks every acceptance path: an agent verdict, a person's review or
status close, and an owner override. It never blocks a rejection, and work
whose delivery needs no pull request is unaffected.
"""

from __future__ import annotations

import json
from typing import Any, Optional

from sqlalchemy import func, select

from app.commands import PlanningConflict
from app.models.agent import AgentRun
from app.models.github import GitHubStatusAutomationRule
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.refusal_next_steps import ReviewRefused
from app.utils.github_links import commit_url_sha, full_commit_sha, pull_request_key

MERGE_HOLD_CODE = "delivery_merge_pending"
DELIVERY_UNIDENTIFIED = "delivery_unidentified"

_MESSAGES = {
    "draft": "Pull request {key} is still a draft.",
    "open": "Pull request {key} is open and not merged yet.",
    "closed_unmerged": "Pull request {key} was closed without merging.",
    "unconfirmed": "WorkChord has not observed a provider-confirmed merge of pull request {key}.",
    "commit_unknown": "The submission for pull request {key} names no commit, so no merged head can be confirmed as it.",
    "not_linked": "Pull request {key} named by the submission is not linked to the task.",
    "wrong_target": "Pull request {key} merged into {base}, not the project's target branch {target}.",
    "stale_head": "The merged head of pull request {key} is not the submitted commit {sha}.",
    "too_many_links": "The task links more pull requests than WorkChord can evaluate.",
}
_NEXT = {
    "draft": "The work stays Implemented; mark the pull request ready, merge it, then run GitHub catch-up.",
    "open": "The work stays Implemented until WorkChord observes the merge; merge it, then run GitHub catch-up.",
    "closed_unmerged": "The work stays Implemented; reopen and merge the pull request, or replace the task.",
    "unconfirmed": "The work stays Implemented; run GitHub catch-up once the pull request has merged.",
    "commit_unknown": "The work stays Implemented; submit the work again naming its commit.",
    "not_linked": "The work stays Implemented; link the submitted pull request to the task and run GitHub catch-up.",
    "wrong_target": ("The work stays Implemented; submit the work again with a pull request into the project's target"
                     " branch, and have it reviewed again."),
    "stale_head": "The work stays Implemented; submit the merged revision and have it reviewed again.",
    "too_many_links": "The work stays Implemented; remove pull request links that are not part of this delivery.",
}
# What replaces a sentence where a catch-up would be refused. These holds end with a new observation, so the
# cause is added to them; every other hold keeps its sentence, because reading GitHub would not end it.
_NEXT_WITHOUT_READS = {
    _NEXT["draft"]: "The work stays Implemented; mark the pull request ready and merge it.",
    _NEXT["open"]: "The work stays Implemented until WorkChord observes the merge; merge the pull request.",
    _NEXT["closed_unmerged"]: _NEXT["closed_unmerged"],
    _NEXT["unconfirmed"]: "The work stays Implemented until WorkChord observes the merge.",
    _NEXT["not_linked"]: "The work stays Implemented; link the submitted pull request to the task.",
    _NEXT["wrong_target"]: _NEXT["wrong_target"],
}


# One next-step kind serves every hold, so the step also names its remedy: which of these sentences it is.
MERGE_REMEDIES = tuple(_NEXT)
# Why this server reads no GitHub, named when a sentence says so.
MERGE_READS = ("demo", "off", "unreadable")


class DeliveryMergePending(PlanningConflict):
    """Acceptance refused because the delivery pull request is not verified as merged."""

    def __init__(self, hold: dict[str, Any]):
        self.hold = hold
        super().__init__(MERGE_HOLD_CODE, hold["message"])

    def detail(self):
        return {"code": self.code, "message": str(self), "merge_hold": self.hold, "next_step": self.hold["next_step"]}


async def project_target_branches(db, project_id: Optional[int]) -> set[str]:
    """The target branches named by the project's enabled merge rules; empty when none is named."""
    return (await target_branches_by_project(db, {project_id})).get(project_id, set())


async def target_branches_by_project(db, project_ids) -> dict[int, set[str]]:
    """``project_target_branches`` of several projects in one query; a project naming none is absent."""
    ids = [project_id for project_id in project_ids if project_id is not None]
    if not ids:
        return {}
    query = select(GitHubStatusAutomationRule.project_id, GitHubStatusAutomationRule.target_branch)
    rows = await db.execute(query.where(
        GitHubStatusAutomationRule.project_id.in_(ids),
        GitHubStatusAutomationRule.enabled.is_(True),
        GitHubStatusAutomationRule.github_event_type == "github_pr_merged",
        GitHubStatusAutomationRule.target_branch.is_not(None),
    ))
    branches: dict[int, set[str]] = {}
    for project_id, branch in rows:
        if branch:
            branches.setdefault(project_id, set()).add(branch)
    return branches


async def current_submission(db, task_id: int) -> tuple[Optional[str], Optional[str]]:
    """The pull request key and commit of the task's newest submitted run.

    Only the newest submission counts: when it names no pull request, the delivery needs none,
    whatever an older run named.
    """
    run = await db.scalar(select(AgentRun).where(AgentRun.task_id == task_id, AgentRun.status == "succeeded")
                          .order_by(AgentRun.id.desc()).limit(1))
    return submission_identity(run)


async def current_submissions(db, task_ids) -> dict[int, tuple[Optional[str], Optional[str]]]:
    """``current_submission`` of several tasks in one query; a task without a submitted run is absent."""
    newest = (select(func.max(AgentRun.id)).where(AgentRun.task_id.in_(list(task_ids)), AgentRun.status == "succeeded")
              .group_by(AgentRun.task_id))
    runs = (await db.scalars(select(AgentRun).where(AgentRun.id.in_(newest)))).all()
    return {run.task_id: submission_identity(run) for run in runs}


def submission_identity(run: Optional[AgentRun]) -> tuple[Optional[str], Optional[str]]:
    """The pull request key and commit a submitted run delivers; (None, None) when it names no pull request."""
    key = pull_request_key(run.pr_url) if run is not None and run.pr_url else None
    if key is None:
        return None, None
    sha = submitted_commit(run)
    return key, sha


def submitted_commit(run: AgentRun) -> Optional[str]:
    """The commit a submitted run names, or None when it names none unambiguously."""
    sha = commit_url_sha(run.commit_url)
    if sha is None:
        # A submission may name its commit only among its artifacts; one commit is unambiguous.
        try:
            artifacts = json.loads(run.artifact_links or "[]")
        except (TypeError, ValueError):
            artifacts = []
        commits = {commit for url in artifacts if (commit := commit_url_sha(url))} if isinstance(artifacts, list) else set()
        sha = commits.pop() if len(commits) == 1 else None
    return sha


async def identified_submission(db, task) -> tuple[Optional[str], Optional[str]]:
    """``current_submission`` for recording an approval: refused when it names a pull request but no single commit.

    Such a delivery can never be confirmed as merged, so an approval of it could never close the task.
    A submission without a pull request needs no commit and passes.
    """
    key, sha = await current_submission(db, task.id)
    if key is not None and sha is None:
        raise ReviewRefused(
            DELIVERY_UNIDENTIFIED,
            f"The submission for pull request {key} names no single full commit, so no merge can be confirmed as it"
            " and it cannot be approved. Submit the work again with its commit.", task_id=task.id)
    return key, sha


def _hold(task_id, reason, key, url=None, *, message_key=None, **facts):
    from app.refusal_next_steps import AUTHORITY_ANY, _step
    message_key = message_key or reason
    message = _MESSAGES[message_key].format(key=key, base=facts.get("observed_base_ref"),
                                            target=", ".join(sorted(facts.get("target_branches") or [])),
                                            sha=facts.get("submitted_sha"))
    step = _step("wait_for_delivery_merge", AUTHORITY_ANY, _NEXT[message_key], {
        "rest": f"POST /api/tasks/{task_id}/github-reconciliation/catch-up", "mcp": "agent_run_github_catch_up"})
    step["remedy"] = message_key
    facts["target_branches"] = sorted(facts.get("target_branches") or [])
    return {"code": MERGE_HOLD_CODE, "reason": reason, "pull_request": url, "external_key": key,
            "message": f"{message} {_NEXT[message_key]}", "next_step": step, **facts}


async def merge_hold(db, task) -> Optional[dict[str, Any]]:
    """The reason this task cannot be accepted yet, or None when its delivery merge is verified or not required."""
    from app.services.github_reconciliation_service import GitHubReconciliationService

    key, sha = await current_submission(db, task.id)
    if key is None:
        return None  # The newest submission delivers no pull request; links alone never hold work.
    links = await GitHubReconciliationService(db)._pull_links(task.id, limit=MAX_BOUNDED_LIST_ITEMS + 1)
    if len(links) > MAX_BOUNDED_LIST_ITEMS:
        hold = _hold(task.id, "too_many_links", key)
    else:
        hold = evaluate_delivery(task.id, key, sha, links, await project_target_branches(db, task.project_id))
    return hold if hold is None else await _without_refused_catch_up(db, hold)


async def _without_refused_catch_up(db, hold: dict[str, Any]) -> dict[str, Any]:
    """The same hold, naming the cause instead of a catch-up where this server does not read GitHub."""
    from app.services.github_status_service import github_reads_refusal

    refused = await github_reads_refusal(db)
    if refused is None:
        return hold
    advice = hold["next_step"]["message"]
    named = advice in _NEXT_WITHOUT_READS
    step = f"{_NEXT_WITHOUT_READS[advice]} {refused.explanation}" if named else advice
    return {**hold, "message": hold["message"].removesuffix(advice) + step,
            "next_step": {**hold["next_step"], "message": step, "commands": {},
                          **({"reads": refused.cause} if named else {})}}


def evaluate_delivery(task_id: int, key: str, sha: Optional[str], links, targets: set[str]) -> Optional[dict[str, Any]]:
    """The hold of one submitted pull request against the task's pull request links, without reading anything."""
    from app.services.external_link_service import current_link_observation
    from app.services.github_reconciliation_service import pull_state

    rows = [link for link in links if pull_request_key(link.url) == key]
    facts = {"submitted_sha": sha, "target_branches": targets}
    # Without one submitted commit no merge can count, whatever the pull request shows.
    unnamed = "commit_unknown" if sha is None else None
    if not rows:
        return _hold(task_id, "not_linked", key, message_key=unnamed, **facts)
    url = rows[0].url
    observed = [(link, *current_link_observation(link)) for link in rows]
    states = {pull_state(status) for _, status, _ in observed}
    proofs = []
    for link, status, metadata in observed:
        proof = link.github_merge_observation
        # A merge or head that is not a full commit confirms nothing; an unknown head never equals the submitted one.
        if (pull_state(status) == "merged" and isinstance(proof, dict) and proof.get("external_key") == key
                and full_commit_sha(proof.get("merge_commit_sha"))
                and isinstance(proof.get("base_ref"), str) and proof["base_ref"]):
            proofs.append((proof["base_ref"], proof["merge_commit_sha"], full_commit_sha(metadata.get("head_sha"))))
    observed_state = sorted(states)[0] if len(states) == 1 else "mixed"
    if not proofs or len(set(proofs)) != 1 or len(proofs) != len(rows):
        reason = next((state for state in ("closed_unmerged", "draft", "open") if state in states), "unconfirmed")
        return _hold(task_id, reason, key, url, message_key=unnamed, observed_state=observed_state, **facts)
    base_ref, merge_sha, head = proofs[0]
    facts.update(observed_base_ref=base_ref, merge_commit_sha=merge_sha, observed_head_sha=head)
    if sha is None:
        # Without the submitted commit no merged head can be confirmed as the delivery.
        return _hold(task_id, "unconfirmed", key, url, message_key=unnamed, observed_state=observed_state, **facts)
    if facts["target_branches"] and base_ref not in facts["target_branches"]:
        return _hold(task_id, "wrong_target", key, url, **facts)
    if head != sha:
        return _hold(task_id, "stale_head", key, url, **facts)
    return None


async def require_merged_delivery(db, task) -> None:
    """Refuse acceptance while the task's delivery pull request is not verified as merged."""
    hold = await merge_hold(db, task)
    if hold is not None:
        raise DeliveryMergePending(hold)
