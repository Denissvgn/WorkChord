"""Record a provider-confirmed merge of a task's pull requests, so its review can accept it."""

from sqlalchemy import select

from app.authority import internal_authority
from app.models.agent import AgentRun
from app.utils.github_links import commit_url_sha, pull_request_key

MERGE_COMMIT = "f" * 40


async def record_verified_merge(db, task_id, *, base="main", head=None):
    """Mark each linked pull request merged into ``base`` at its latest submitted commit, as an observation would.

    Work delivered through a pull request is accepted only after such a merge. ``head`` overrides the
    observed head of every link. The link's merge flag in metadata stays unset, so a later observation
    still replaces this state.
    """
    from app.services.github_reconciliation_service import GitHubReconciliationService

    with internal_authority(db):
        runs = (await db.scalars(select(AgentRun).where(
            AgentRun.task_id == task_id, AgentRun.pr_url.is_not(None)).order_by(AgentRun.id))).all()
        submitted = {pull_request_key(run.pr_url): commit_url_sha(run.commit_url) for run in runs}
        for link in await GitHubReconciliationService(db)._pull_links(task_id):
            key = pull_request_key(link.url)
            link.status = "merged"
            link.metadata_json = {**(link.metadata_json or {}), "head_sha": head or submitted.get(key), "base_ref": base}
            link.github_merge_observation = {"external_key": key, "base_ref": base, "merge_commit_sha": MERGE_COMMIT}
        await db.flush()
