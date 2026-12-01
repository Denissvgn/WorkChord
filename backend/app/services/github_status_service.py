"""GitHub pull request status refresh service."""

from app.authority import require_project
from app.commands import atomic_command, commit_or_flush
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import logging
import re
from typing import Any, Optional

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.external_link import ExternalLink, ExternalLinkEntityType
from app.models.task import Task
from app.services.external_link_service import (
    ExternalLinkService,
    ExternalLinkValidationError,
    current_link_observation,
)
from app.models.agent import TaskEvent
from app.services.task_context_revision_service import lock_task_context, reserve_task_context_revision
from app.utils.github_links import pull_request_key
from app.utils.url_policy import normalize_provider_api_url


logger = logging.getLogger(__name__)


@dataclass
class FetchedPullRequest:
    """One pull request link as read from GitHub, before anything is locked or saved."""

    link_id: int
    owner: str
    repo: str
    number: int
    refreshed_at: str
    payload: Optional[dict[str, Any]] = None
    observation: Optional[dict[str, Any]] = None
    checks: Optional[dict[str, Any]] = None
    error: Optional[Exception] = None

    def matches_link(self, link: ExternalLink) -> bool:
        return (link.provider == "github"
                and pull_request_key(link.url) == f"{self.owner}/{self.repo}#{self.number}".casefold())

_FAILED_CONCLUSIONS = {"failure", "timed_out", "cancelled", "action_required", "startup_failure", "stale"}


def parse_github_time(value: Any) -> Optional[datetime]:
    """Parse a GitHub ISO timestamp, or None when it is absent or malformed."""
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def payload_merged(payload: dict[str, Any]) -> bool:
    """Whether a pull request payload describes a merged pull request."""
    return bool(payload.get("merged") or payload.get("merged_at"))


class GitHubStatusService:
    """Refresh cached GitHub pull request metadata for external links."""

    def __init__(
        self,
        db: AsyncSession,
        settings_override=None,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ):
        settings = settings_override or get_settings()
        self.db = db
        self.api_url = normalize_provider_api_url(settings.github_api_url).rstrip("/")
        self.token = settings.github_token
        self.timeout_seconds = settings.github_request_timeout_seconds
        self.transport = transport
        self.link_service = ExternalLinkService(db)

    @classmethod
    async def from_runtime(
        cls,
        db: AsyncSession,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> "GitHubStatusService":
        """Construct the service from DB-backed runtime GitHub settings."""
        from app.services.system_settings_service import RuntimeSettingsService

        settings = await RuntimeSettingsService(db).get_github_settings()
        return cls(db, settings_override=settings, transport=transport)

    def _now_iso(self) -> str:
        """Return an API-friendly UTC timestamp."""
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    def _headers(self) -> dict[str, str]:
        """Build GitHub request headers."""
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "workchord",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _pr_metadata(self, link: ExternalLink) -> tuple[str, str, int]:
        """Extract GitHub PR identity from the linked URL."""
        if link.provider != "github":
            raise ExternalLinkValidationError(
                "Only GitHub pull request links can be refreshed"
            )

        parsed = self.link_service.parse_github_url(link.url or "")
        if parsed.github_type != "pull_request" or parsed.number is None:
            raise ExternalLinkValidationError(
                "Only GitHub pull request links can be refreshed"
            )

        return parsed.owner, parsed.repo, parsed.number

    def status_from_payload(self, payload: dict[str, Any]) -> str:
        """Normalize GitHub PR state into the external link status field."""
        if payload.get("draft") is True:
            return "draft"
        if payload.get("merged") is True or payload.get("merged_at"):
            return "merged"
        if payload.get("state") == "closed":
            return "closed"
        return "open"

    @staticmethod
    def observation_from_payload(payload: dict[str, Any]) -> dict[str, Any]:
        """The head, target and closure facts a pull request payload states.

        GitHub fills ``merge_commit_sha`` with a provisional test merge for an
        open pull request, so it counts only once the pull request is merged.
        """
        head = payload.get("head") if isinstance(payload.get("head"), dict) else {}
        base = payload.get("base") if isinstance(payload.get("base"), dict) else {}
        merged = payload_merged(payload)
        return {
            "head_sha": head.get("sha"),
            "head_ref": head.get("ref"),
            "base_ref": base.get("ref"),
            "merged": merged,
            "merge_commit_sha": payload.get("merge_commit_sha") if merged else None,
            "merged_at": payload.get("merged_at"),
            "closed_at": payload.get("closed_at"),
            "github_updated_at": payload.get("updated_at"),
        }

    @staticmethod
    def is_stale_observation(metadata: dict[str, Any], payload: dict[str, Any]) -> bool:
        """Whether a payload is older than what the link already records.

        Deliveries can repeat or arrive out of order. A merge never reverts, and
        a payload last updated before the recorded state must not replace it.
        """
        if metadata.get("merged") and not payload_merged(payload):
            return True
        recorded = parse_github_time(metadata.get("github_updated_at"))
        incoming = parse_github_time(payload.get("updated_at"))
        return bool(recorded and incoming and incoming < recorded)

    @staticmethod
    def matches_pull_request(payload: dict[str, Any], repository: str, number: int) -> bool:
        """Reject provider identity fields that contradict the requested pull request."""
        if payload.get("number", number) != number:
            return False
        if url := payload.get("html_url"):
            if not isinstance(url, str) or pull_request_key(url) != f"{repository}#{number}".casefold():
                return False
        base = payload.get("base")
        repo = base.get("repo") if isinstance(base, dict) else None
        if isinstance(repo, dict) and (name := repo.get("full_name")):
            return isinstance(name, str) and name.casefold() == repository.casefold()
        return True

    def record_merge_observation(self, link: ExternalLink, status: str, observation: dict[str, Any]) -> None:
        """Record a provider-confirmed merge for this PR identity."""
        if link.entity_type != ExternalLinkEntityType.TASK.value:
            return
        key = pull_request_key(link.url)
        branch, sha = observation.get("base_ref"), observation.get("merge_commit_sha")
        if status == "merged" and key and isinstance(branch, str) and branch and isinstance(sha, str) and sha:
            link.github_merge_observation = {
                "external_key": key,
                "base_ref": branch,
                "merge_commit_sha": sha,
            }
        else:
            link.github_merge_observation = None

    async def _apply_refreshed_merge_rule(self, link: ExternalLink) -> None:
        from app.services.github_status_automation_service import GitHubStatusAutomationService

        owner, repo, number = self._pr_metadata(link)
        await GitHubStatusAutomationService(self.db).apply_merge_rules(
            task_id=link.entity_id, link_id=link.id, commit=False,
            context={"action": "closed", "repo": f"{owner}/{repo}", "pr_number": number,
                     "pr_title": link.title, "url": link.url, "status": link.status, "external_link_id": link.id},
        )

    @staticmethod
    def checks_from_runs(runs_payload: Any) -> dict[str, Any]:
        """Summarize the check runs GitHub reports for one commit."""
        runs = runs_payload.get("check_runs") if isinstance(runs_payload, dict) else None
        if not isinstance(runs, list):
            return {"checks_state": "unknown", "checks_total": None}
        if not runs:
            return {"checks_state": "none", "checks_total": 0}
        if any(run.get("status") != "completed" for run in runs):
            state = "pending"
        elif any(run.get("conclusion") in _FAILED_CONCLUSIONS for run in runs):
            state = "failure"
        else:
            state = "success"
        return {"checks_state": state, "checks_total": len(runs)}

    async def observe_checks(self, owner: str, repo: str, head_sha: Any) -> dict[str, Any]:
        """Read the checks of the observed head; a read failure is recorded, not raised."""
        if not isinstance(head_sha, str) or not head_sha:
            return {"checks_state": "unknown", "checks_total": None, "checks_sha": None}
        try:
            runs = await self._fetch_resource(
                f"{self.api_url}/repos/{owner}/{repo}/commits/{head_sha}/check-runs?per_page=100"
            )
        except Exception as error:
            return {
                "checks_state": "unknown",
                "checks_total": None,
                "checks_sha": head_sha,
                "checks_error": self._provider_error_message(error),
            }
        return {**self.checks_from_runs(runs), "checks_sha": head_sha, "checks_error": None}

    async def observed_closure_key(self, link: ExternalLink, status: str, observation: dict[str, Any]) -> str:
        """The identity of one merge or unmerged closure of a linked pull request."""
        marker = observation.get("merge_commit_sha") or observation.get("closed_at") or status
        key = f"github-observed:{link.id}:{status}:{marker}"
        existing = await self.db.scalar(select(TaskEvent.payload).where(TaskEvent.idempotency_key == key))
        if existing is not None:
            original = pull_request_key(json.loads(existing).get("url"))
            current = pull_request_key(link.url)
            if original and current and original != current:
                # The same commit can be merged by more than one PR, even through one edited link.
                identity = hashlib.sha256(current.encode()).hexdigest()
                return f"{key}:{identity}"
        return key

    async def lock_link_after_task(self, link_id: int) -> Optional[ExternalLink]:
        """Re-read a link under a row lock, discarding any cached copy.

        Callers take the task context lock first (iteration, task, then link,
        the order link edits use), so concurrent catch-ups and webhooks for one
        link see each other's committed status and closure events.
        """
        return await self.link_service.get_by_id(link_id, for_update=True)

    async def _record_observed_closure(self, link: ExternalLink, status: str, observation: dict[str, Any]) -> None:
        """Record a merge or unmerged closure seen by catch-up as a GitHub task event, once."""
        if link.entity_type != ExternalLinkEntityType.TASK.value or status not in {"merged", "closed"}:
            return
        key = await self.observed_closure_key(link, status, observation)
        if await self.db.scalar(select(TaskEvent.id).where(TaskEvent.idempotency_key == key)):
            return
        from app.services.task_service import TaskService

        _, _, number = self._pr_metadata(link)
        await TaskService(self.db).record_task_event(
            link.entity_id,
            "github_pr_merged" if status == "merged" else "github_pr_closed",
            {
                "summary": f"GitHub PR #{number} {'merged' if status == 'merged' else 'closed without merging'} (observed by refresh)",
                "provider": "github",
                "github_event": "pull_request",
                "observed_by": "refresh",
                "status": status,
                "pr_number": number,
                "url": link.url,
                "head_sha": observation.get("head_sha"),
                "merge_commit_sha": observation.get("merge_commit_sha"),
                "external_link_id": link.id,
                "artifact_links": [link.url] if link.url else [],
            },
            actor_type="github",
            idempotency_key=key,
        )

    async def _fetch_pull_request(
        self,
        owner: str,
        repo: str,
        number: int,
    ) -> dict[str, Any]:
        """Fetch one pull request payload from GitHub."""
        payload = await self._fetch_pr_resource(owner, repo, number)
        if not isinstance(payload, dict):
            raise ValueError("GitHub response was not a JSON object")
        return payload

    async def _fetch_pr_resource(self, owner, repo, number, suffix=""):
        url = f"{self.api_url}/repos/{owner}/{repo}/pulls/{number}{suffix}"
        return await self._fetch_resource(url)

    async def _fetch_resource(self, url):
        client_kwargs: dict[str, Any] = {"timeout": self.timeout_seconds}
        if self.transport is not None:
            client_kwargs["transport"] = self.transport

        async with httpx.AsyncClient(**client_kwargs) as client:
            response = await client.get(url, headers=self._headers())

        if response.status_code >= 400:
            raise httpx.HTTPStatusError(
                f"GitHub returned {response.status_code}",
                request=response.request,
                response=response,
            )

        return response.json()

    @staticmethod
    def _check_review_commits(commits, count, expected_sha, attributed_commits, failure_context=None):
        if len(commits) != count or not commits or commits[-1].get("sha") != expected_sha:
            return "verification_candidate_stale"
        seen = set()
        for item in commits:
            sha = item.get("sha")
            if not isinstance(sha, str) or re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", sha) is None:
                return "verification_candidate_unverifiable"
            if sha in seen or not attributed_commits.get(sha):
                if failure_context is not None:
                    failure_context.update(offending_sha=sha, attribution_gap="commit_attribution")
                return "verification_contributors_unverifiable"
            seen.add(sha)
            message = item.get("commit", {}).get("message")
            if not isinstance(message, str) or any(line.strip().casefold().startswith("co-authored-by:") for line in message.splitlines()):
                if failure_context is not None:
                    failure_context.update(offending_sha=sha, attribution_gap="coauthor_trailer" if isinstance(message, str) else "commit_metadata")
                return "verification_contributors_unverifiable"
        return None

    async def verify_review_range(self, base, head, attributed_commits, *, failure_context=None):
        """Verify every commit after the submitted immutable base."""
        endpoint = f"{self.api_url}/repos/{head.owner}/{head.repo}/compare/{base.sha}...{head.sha}"
        commits = []
        expected_count = None
        for page in range(1, 4):
            comparison = await self._fetch_resource(f"{endpoint}?per_page=100&page={page}")
            count = comparison.get("total_commits")
            if (comparison.get("status") != "ahead" or comparison.get("base_commit", {}).get("sha") != base.sha
                    or comparison.get("merge_base_commit", {}).get("sha") != base.sha
                    or type(count) is not int or not 0 < count <= 250
                    or expected_count is not None and expected_count != count):
                return "verification_candidate_unverifiable"
            expected_count = count
            batch = comparison.get("commits")
            if not isinstance(batch, list):
                return "verification_candidate_unverifiable"
            commits.extend(batch)
            if len(commits) >= count:
                return self._check_review_commits(commits, count, head.sha, attributed_commits, failure_context)
        return "verification_candidate_unverifiable"

    async def verify_review_head(self, pr, expected_sha, attributed_commits, *, expected_repository=None, failure_context=None):
        """Observe the exact PR candidate and flag additional, unbound authors."""
        pull = await self._fetch_pull_request(pr.owner, pr.repo, pr.number)
        if pull.get("head", {}).get("sha") != expected_sha:
            return "verification_candidate_stale"
        if expected_repository and expected_repository.casefold() != pr.repo_full_name.casefold():
            if (pull.get("head", {}).get("repo") or {}).get("full_name", "").casefold() != expected_repository.casefold():
                return "verification_candidate_stale"
        count = pull.get("commits")
        if type(count) is not int or not 0 < count <= 250:
            return "verification_contributors_unverifiable"
        commits = []
        for page in range(1, (count + 99) // 100 + 1):
            batch = await self._fetch_pr_resource(pr.owner, pr.repo, pr.number, f"/commits?per_page=100&page={page}")
            if not isinstance(batch, list):
                return "verification_candidate_unverifiable"
            commits.extend(batch)
        blocker = self._check_review_commits(commits, count, expected_sha, attributed_commits, failure_context)
        if blocker:
            return blocker
        current = await self._fetch_pull_request(pr.owner, pr.repo, pr.number)
        return None if current.get("head", {}).get("sha") == expected_sha else "verification_candidate_stale"

    def _provider_error_message(self, error: Exception) -> str:
        """Convert provider exceptions into a safe cached message."""
        if isinstance(error, httpx.TimeoutException):
            return "GitHub request timed out"
        if isinstance(error, httpx.HTTPStatusError):
            return f"GitHub returned {error.response.status_code}"
        if isinstance(error, httpx.RequestError):
            return "GitHub request failed"
        return str(error) or "GitHub refresh failed"

    async def _save_link(self, link: ExternalLink) -> ExternalLink:
        """Persist changed link fields."""
        await commit_or_flush(self.db)
        await self.db.refresh(link)
        return link

    async def _reserve_task_context_revision(
        self,
        link: ExternalLink,
        *,
        outcome: str,
        head_sha: Optional[str] = None,
    ) -> None:
        """Fence a task assignment before provider data dirties its linked context.

        Recording an observation keeps a current acceptance only when the observed
        head is the commit the acceptance covers. A recorded provider error observes
        no pull request state, so it keeps acceptance.
        """
        if link.entity_type != ExternalLinkEntityType.TASK.value:
            return
        from app.services.github_reconciliation_service import observed_head_keeps_acceptance

        await reserve_task_context_revision(
            self.db,
            link.entity_id,
            context_kind="external_link",
            action="github_status_refresh",
            details={"external_link_id": link.id, "outcome": outcome},
            preserve_acceptance=(outcome == "provider_error"
                                 or await observed_head_keeps_acceptance(self.db, link, head_sha)),
        )

    async def fetch_pull_request(self, link_id: int) -> Optional[FetchedPullRequest]:
        """Read one linked pull request from GitHub while holding no lock.

        Nothing is reserved yet, so releasing the read transaction here cannot
        discard anything a command owner has claimed.
        """
        link = await self.link_service.get_by_id(link_id)
        if not link:
            return None

        owner, repo, number = self._pr_metadata(link)
        if link.entity_type == ExternalLinkEntityType.TASK.value:
            task = await self.db.get(Task, link.entity_id)
            if task is None:
                return None
            if not self.db.info.get("authority_internal"):
                require_project(self.db, task.project_id, "edit")
        refreshed_at = self._now_iso()
        # The provider request needs only immutable plain values. Release the
        # read transaction before crossing the network boundary.
        await self.db.rollback()
        fetched = FetchedPullRequest(link_id, owner, repo, number, refreshed_at)
        try:
            payload = await self._fetch_pull_request(owner, repo, number)
            if not self.matches_pull_request(payload, f"{owner}/{repo}", number):
                raise ValueError("GitHub returned a different pull request")
            fetched.payload = payload
        except Exception as error:
            # GitHub availability must not make linked tasks unreadable. The
            # apply step caches a redacted provider error and retains the prior status.
            logger.warning(
                "GitHub pull-request refresh failed",
                exc_info=True,
                extra={"link_id": link_id, "owner": owner, "repo": repo, "number": number},
            )
            fetched.error = error
            return fetched
        fetched.observation = self.observation_from_payload(fetched.payload)
        fetched.checks = await self.observe_checks(owner, repo, fetched.observation["head_sha"])
        return fetched

    async def refresh_pull_request_status(self, link_id: int) -> Optional[ExternalLink]:
        """Refresh a GitHub PR link and cache status metadata.

        Provider failures are cached on the link and returned as a successful
        response so task loading and link display remain resilient.
        """
        fetched = await self.fetch_pull_request(link_id)
        if fetched is None:
            return None
        return await self._record_refreshed_pull_request(fetched)

    @atomic_command
    async def _record_refreshed_pull_request(self, fetched: FetchedPullRequest) -> Optional[ExternalLink]:
        link, merged = await self._apply_fetched_pull_request(fetched)
        if link is not None and merged and link.entity_type == ExternalLinkEntityType.TASK.value:
            await self._apply_refreshed_merge_rule(link)
        return link

    async def record_fetched_pull_requests(self, task_id: int, fetched: list[FetchedPullRequest]) -> None:
        """Record several already fetched links of one task under one task revision.

        Runs inside one command: the task context (planning, iteration, task) is
        reserved once, then each link is locked and saved in order. A raised
        error rolls back every link together; a provider error is cached on its
        link like any other observation.
        """
        from app.commands import command_transaction

        from app.services.github_reconciliation_service import observed_head_keeps_acceptance

        async with command_transaction(self.db):
            if not await lock_task_context(self.db, task_id):
                return
            current = []
            needs_revision = False
            keeps_acceptance = True
            only_errors = True
            for item in fetched:
                link = await self.lock_link_after_task(item.link_id)
                if (link is None or link.entity_type != ExternalLinkEntityType.TASK.value
                        or link.entity_id != task_id or not item.matches_link(link)):
                    continue
                current.append(item)
                if item.error is None and self.is_stale_observation(current_link_observation(link)[1], item.payload):
                    continue
                needs_revision = True
                only_errors = only_errors and item.error is not None
                # A provider error observes no pull request state; every recorded
                # head must be the commit the acceptance covers.
                if item.error is None and not await observed_head_keeps_acceptance(
                        self.db, link, item.observation["head_sha"]):
                    keeps_acceptance = False
            if needs_revision:
                await reserve_task_context_revision(
                    self.db,
                    task_id,
                    context_kind="external_link",
                    action="github_status_refresh",
                    details={"external_link_ids": [item.link_id for item in current], "outcome": "provider_error" if only_errors else "refreshed"},
                    preserve_acceptance=keeps_acceptance,
                )
            merged_link = None
            for item in current:
                link, merged = await self._apply_fetched_pull_request(item, reserved_task_id=task_id)
                if merged:
                    merged_link = link
            if merged_link is not None:
                await self._apply_refreshed_merge_rule(merged_link)

    async def _apply_fetched_pull_request(
        self, fetched: FetchedPullRequest, *, reserved_task_id: Optional[int] = None,
    ) -> tuple[Optional[ExternalLink], bool]:
        """Save a fetched observation: reserve the task context, lock the link, then write.

        A batch supplies the task whose context it already reserved.
        """
        link_id, owner, repo, number = fetched.link_id, fetched.owner, fetched.repo, fetched.number
        refreshed_at, payload, observation, checks = fetched.refreshed_at, fetched.payload, fetched.observation, fetched.checks
        link = await self.link_service.get_by_id(link_id)
        if link is None:
            return None, False
        entity = link.entity_type, link.entity_id
        if reserved_task_id is not None:
            if entity != (ExternalLinkEntityType.TASK.value, reserved_task_id):
                return None, False
        elif entity[0] == ExternalLinkEntityType.TASK.value and not await lock_task_context(self.db, entity[1]):
            return None, False
        # Decide from the committed link, including when the provider returned
        # an error or a different delivery got there first.
        link = await self.lock_link_after_task(link_id)
        if link is None or (link.entity_type, link.entity_id) != entity:
            return None, False
        if entity[0] == ExternalLinkEntityType.TASK.value and not self.db.info.get("authority_internal"):
            task = await self.db.get(Task, entity[1], populate_existing=True)
            if task is None:
                return None, False
            require_project(self.db, task.project_id, "edit")
        # Revalidate the target after the external wait so a concurrent edit
        # cannot redirect the fetched payload onto a different link.
        if not fetched.matches_link(link):
            raise ExternalLinkValidationError(
                "GitHub pull request link changed during refresh"
            )
        previous_status, cached = current_link_observation(link)
        metadata = dict(cached)
        if fetched.error is not None:
            if reserved_task_id is None:
                await self._reserve_task_context_revision(link, outcome="provider_error")
            metadata["status_refreshed_at"] = refreshed_at
            metadata["status_refresh_error"] = self._provider_error_message(fetched.error)
            link.status = previous_status
            link.metadata_json = metadata
            return await self._save_link(link), False
        if self.is_stale_observation(metadata, payload):
            metadata["status_refreshed_at"] = refreshed_at
            link.metadata_json = metadata
            return await self._save_link(link), False
        if reserved_task_id is None:
            await self._reserve_task_context_revision(link, outcome="refreshed", head_sha=observation["head_sha"])
        status = self.status_from_payload(payload)
        title = payload.get("title")
        if isinstance(title, str) and title:
            link.title = title
        link.status = status

        metadata.update({
            "github_type": "pull_request",
            "owner": owner,
            "repo": repo,
            "repo_full_name": f"{owner}/{repo}",
            "number": number,
            "github_state": payload.get("state"),
            "draft": payload.get("draft"),
            "mergeable": payload.get("mergeable"),
            "mergeable_state": payload.get("mergeable_state"),
            "status_refreshed_at": refreshed_at,
            "observed_at": refreshed_at,
            "observation_source": "refresh",
            **observation,
            **checks,
        })
        metadata.pop("status_refresh_error", None)
        link.metadata_json = metadata
        self.record_merge_observation(link, status, observation)
        if previous_status != status:
            await self._record_observed_closure(link, status, observation)

        return await self._save_link(link), status == "merged"
