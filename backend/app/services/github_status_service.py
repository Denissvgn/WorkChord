"""GitHub pull request status refresh service."""

from app.authority import require_project
from app.commands import PlanningConflict, command_transaction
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
from app.services.delivery_checks import check_run, summarize
from app.services.external_link_service import (
    ExternalLinkService,
    ExternalLinkValidationError,
    current_link_observation,
)
from app.models.agent import TaskEvent
from app.refusal_next_steps import next_step_for
from app.schemas.system_settings import GitHubReads
from app.services.system_settings_service import RuntimeSettingsService, github_reads_state
from app.services.task_context_revision_service import lock_task_context, reserve_task_context_revision
from app.utils.github_links import pull_request_key
from app.utils.url_policy import normalize_provider_api_url


logger = logging.getLogger(__name__)


@dataclass
class FetchedPullRequest:
    """One pull request link as read from GitHub, before anything is locked or saved."""

    link_id: int
    entity_type: str
    entity_id: int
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

def parse_github_time(value: Any) -> Optional[datetime]:
    """Parse a GitHub ISO timestamp, or None when it is absent or malformed."""
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        parsed = parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
        parsed.astimezone(timezone.utc)  # Every reader needs it in UTC, where it can lie outside the calendar.
    except (ValueError, OverflowError):
        return None
    return parsed


def payload_merged(payload: dict[str, Any]) -> bool:
    """Whether a pull request payload describes a merged pull request."""
    return bool(payload.get("merged") or payload.get("merged_at"))


GITHUB_READS_NOT_CONFIGURED = "github_reads_not_configured"

# What a failed read of GitHub was, so a page can name the remedy that fits it.
GITHUB_ERROR_CODES = ("timeout", "unreachable", "rate_limited", "unauthorized", "forbidden", "not_found",
                      "server_error", "moved", "rejected", "invalid_answer", "failed")
# What a pull request's checks can show; "not_observed" is the view's word for a head whose checks were not read.
GITHUB_CHECK_STATES = ("success", "failure", "pending", "none", "unknown", "not_observed")

_TIMED_OUT = "GitHub request timed out"
_UNREACHABLE = "GitHub request failed"
_UNSPECIFIED = "GitHub refresh failed"
_NOT_AN_OBJECT = "GitHub response was not a JSON object"
_OTHER_PULL_REQUEST = "GitHub returned a different pull request"
_STATUS_CODES = {301: "moved", 308: "moved", 401: "unauthorized", 403: "forbidden", 404: "not_found",
                 429: "rate_limited"}


class GitHubAnswerError(ValueError):
    """GitHub answered, but not with what was asked for. Its message holds nothing from the answer."""


def _status_error_code(status: int) -> str:
    return _STATUS_CODES.get(status) or ("server_error" if status >= 500 else "rejected")


def provider_error_code(error: Exception) -> str:
    """The code of a failed read, from the error itself."""
    if isinstance(error, httpx.TimeoutException):
        return "timeout"
    if isinstance(error, httpx.HTTPStatusError):
        status, headers = error.response.status_code, error.response.headers
        # GitHub answers its request limit with 403 too, and says so only in the headers.
        if status == 403 and (headers.get("x-ratelimit-remaining") == "0" or "retry-after" in headers):
            return "rate_limited"
        return _status_error_code(status)
    if isinstance(error, httpx.RequestError):
        return "unreachable"
    if isinstance(error, (GitHubAnswerError, json.JSONDecodeError, UnicodeDecodeError)):
        return "invalid_answer"
    # Otherwise text that cannot be encoded is a token that cannot be sent, so no request went out.
    return "unreachable" if isinstance(error, UnicodeError) else "failed"


def stored_error_code(message: str) -> str:
    """The code of a stored error sentence, for a read whose error object is gone.

    A request limit answered with 403 reads as forbidden here, because only the headers told them apart.
    """
    if message == _TIMED_OUT:
        return "timeout"
    if message == _UNREACHABLE:
        return "unreachable"
    if status := re.fullmatch(r"GitHub returned (\d{3})", message):
        return _status_error_code(int(status.group(1)))
    if message in (_NOT_AN_OBJECT, _OTHER_PULL_REQUEST) or re.search(r": line \d+ column \d+ \(char \d+\)$", message):
        return "invalid_answer"
    return "failed"


class GitHubReadsDisabled(PlanningConflict):
    """A read was refused before any request, because this server is not set up to read GitHub.

    It is neither an ``httpx`` error nor a ``ValueError``, so no caller can mistake it for an
    outage or for evidence that failed a check.
    """

    def __init__(self, reads: Optional[GitHubReads]):
        self.reads = reads
        super().__init__(
            GITHUB_READS_NOT_CONFIGURED,
            "This is a demo workspace, so GitHub was not contacted and nothing was changed." if reads == "demo"
            else "Reading GitHub is not configured on this server, so GitHub was not contacted and nothing was changed.")

    @property
    def cause(self) -> str:
        """demo, off, or unreadable where the saved settings cannot be read."""
        return self.reads or "unreadable"

    @property
    def explanation(self) -> str:
        """Why a pull request stays as last observed, for a text that cannot recommend a read."""
        if self.reads == "demo":
            return "This is a demo workspace, which never reads GitHub. Only a GitHub webhook can update the pull request here."
        if self.reads is None:
            return ("The GitHub settings saved on this server cannot be read, so it does not read GitHub. A workspace owner or"
                    " operator has to save them again.")
        return ("This server is not configured to read GitHub. A GitHub webhook can still update the pull request. Otherwise"
                " a workspace owner or operator has to save a GitHub token in Settings → GitHub, or allow reading public"
                " repositories without a token there.")

    def detail(self) -> dict[str, Any]:
        return {"code": self.code, "message": str(self),
                "next_step": next_step_for(self.code, variant="demo_reads_no_github" if self.reads == "demo" else None)}


def _refusal(reads: Optional[GitHubReads]) -> Optional[GitHubReadsDisabled]:
    return None if reads in ("token", "anonymous") else GitHubReadsDisabled(reads)


async def github_reads_refusal(db: AsyncSession) -> Optional[GitHubReadsDisabled]:
    """Why a read would not be sent now, or None; for texts that would otherwise recommend a read."""
    return _refusal(await RuntimeSettingsService(db).github_reads())


class GitHubStatusService:
    """Refresh cached GitHub pull request metadata for external links.

    Every request to GitHub leaves through ``_fetch_resource``, which first asks
    ``require_reads``. A new caller needs no check of its own.
    """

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
        self.anonymous_reads = settings.github_anonymous_reads
        self.link_service = ExternalLinkService(db)

    @classmethod
    async def from_runtime(
        cls,
        db: AsyncSession,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> "GitHubStatusService":
        """Construct the service from DB-backed runtime GitHub settings."""
        settings = await RuntimeSettingsService(db).get_github_settings()
        return cls(db, settings_override=settings, transport=transport)

    def require_reads(self) -> None:
        """Refuse unless this server has a token or may read without one; a demo is refused whatever is set."""
        refused = _refusal(github_reads_state(self.token, self.anonymous_reads))
        if refused is not None:
            raise refused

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
            # A header cannot carry these. Refused here, with nothing of the token in the message: the libraries
            # below write a refused header value into their own debug records.
            if not self.token.isascii():
                raise UnicodeError("The GitHub token is not ASCII text")
            if not self.token.isprintable():
                raise httpx.LocalProtocolError("The GitHub token holds a control character")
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
        # A merged or closed pull request can still carry the draft mark, which then says nothing about it.
        if payload.get("merged") is True or payload.get("merged_at"):
            return "merged"
        if payload.get("state") == "closed":
            return "closed"
        if payload.get("draft") is True:
            return "draft"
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
        """Summarize the check runs GitHub reports for one commit, with how many ended which way."""
        runs = runs_payload.get("check_runs") if isinstance(runs_payload, dict) else None
        if not isinstance(runs, list):
            return {"checks_state": "unknown", "checks_total": None}
        usable = [run for item in runs if (run := check_run(item)) is not None]
        listed = runs_payload.get("total_count")
        summary = summarize(usable, complete=len(usable) == len(runs) and (type(listed) is not int or listed <= len(runs)))
        return {"checks_state": summary.state, "checks_total": len(runs), "checks_counts": summary.counts}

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
            raise GitHubAnswerError(_NOT_AN_OBJECT)
        return payload

    async def _fetch_pr_resource(self, owner, repo, number, suffix=""):
        url = f"{self.api_url}/repos/{owner}/{repo}/pulls/{number}{suffix}"
        return await self._fetch_resource(url)

    async def _fetch_resource(self, url):
        self.require_reads()
        client_kwargs: dict[str, Any] = {"timeout": self.timeout_seconds}
        if self.transport is not None:
            client_kwargs["transport"] = self.transport

        async with httpx.AsyncClient(**client_kwargs) as client:
            response = await client.get(url, headers=self._headers())

        # A redirect is not followed, so its body must not be read as the pull request.
        if response.status_code >= 300:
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
            return _TIMED_OUT
        if isinstance(error, httpx.HTTPStatusError):
            return f"GitHub returned {error.response.status_code}"
        if isinstance(error, httpx.RequestError):
            return _UNREACHABLE
        # Any other error's text could quote what was sent or answered.
        if isinstance(error, (GitHubAnswerError, json.JSONDecodeError)):
            return str(error)
        return _UNSPECIFIED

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
        # Refuse before the read is prepared, so nothing is recorded as a failed observation.
        self.require_reads()
        refreshed_at = self._now_iso()
        # The provider request needs only immutable plain values. Release the
        # read transaction before crossing the network boundary.
        fetched = FetchedPullRequest(link_id, link.entity_type, link.entity_id, owner, repo, number, refreshed_at)
        await self.db.rollback()
        try:
            payload = await self._fetch_pull_request(owner, repo, number)
            if not self.matches_pull_request(payload, f"{owner}/{repo}", number):
                raise GitHubAnswerError(_OTHER_PULL_REQUEST)
            fetched.payload = payload
        except Exception as error:
            # GitHub availability must not make linked tasks unreadable. The
            # apply step caches a redacted provider error and retains the prior status.
            logger.warning(
                "GitHub pull-request refresh failed",
                # These errors quote a header or the answer's bytes, so only their class is logged.
                exc_info=not isinstance(error, (httpx.LocalProtocolError, UnicodeError)),
                extra={"link_id": link_id, "owner": owner, "repo": repo, "number": number,
                       "error_class": type(error).__name__},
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
        return await self.apply_fetched_pull_request(fetched)

    async def apply_fetched_pull_request(self, fetched: FetchedPullRequest) -> Optional[ExternalLink]:
        """Apply a single completed fetch under the same locks used for task catch-up."""
        task_id = fetched.entity_id if fetched.entity_type == ExternalLinkEntityType.TASK.value else None
        links = await self._record_fetched(task_id, [fetched], batch=False)
        return links[0] if links else None

    async def record_fetched_pull_requests(
        self, task_id: int, fetched: list[FetchedPullRequest], *, further: Optional[dict[str, Any]] = None,
    ) -> None:
        """Apply a catch-up atomically under one task revision, with what it read further for the elapsed times."""
        await self._record_fetched(task_id, fetched, batch=True, further=further)

    async def _record_fetched(
        self, task_id: Optional[int], fetched: list[FetchedPullRequest], *, batch: bool,
        further: Optional[dict[str, Any]] = None,
    ) -> list[ExternalLink]:
        from app.services.github_reconciliation_service import observations_keep_acceptance

        async with command_transaction(self.db):
            if task_id is not None and not await lock_task_context(self.db, task_id):
                return []
            if task_id is not None and not self.db.info.get("authority_internal"):
                task = await self.db.get(Task, task_id, populate_existing=True)
                if task is None:
                    return []
                require_project(self.db, task.project_id, "edit")
            locked = []
            for item in sorted(fetched, key=lambda entry: entry.link_id):
                link = await self.lock_link_after_task(item.link_id)
                if link is None:
                    continue
                if ((task_id is not None and (item.entity_type, item.entity_id) != ("task", task_id))
                        or (link.entity_type, link.entity_id) != (item.entity_type, item.entity_id)
                        or not item.matches_link(link)):
                    if batch:
                        continue
                    raise ExternalLinkValidationError("GitHub pull request link changed during refresh")
                locked.append((link, item))

            applied = [(link, item) for link, item in locked if item.error is None
                       and not self.is_stale_observation(current_link_observation(link)[1], item.payload)]
            observations = [(link, item.payload) for link, item in applied]
            if task_id is not None and (observations or any(item.error is not None for _, item in locked)):
                details = ({"external_link_ids": [link.id for link, _ in locked]} if batch
                           else {"external_link_id": locked[0][0].id})
                details["outcome"] = "refreshed" if observations else "provider_error"
                # The listed IDs include failed and stale reads. Only these links store what this read answered,
                # and only a link with a commit here had its check runs read.
                details["applied"] = [{
                    "external_link_id": link.id, "read_at": item.refreshed_at,
                    "checks_sha": None if item.checks.get("checks_error") else item.checks.get("checks_sha"),
                    **({"checks_counts": item.checks["checks_counts"]} if "checks_counts" in item.checks else {}),
                } for link, item in applied]
                # A read older than the stored observation is stale and changes nothing. A failed read is not.
                stored = {link.id for link, _ in applied}
                details["reads"] = [{
                    "external_link_id": link.id,
                    "result": "failed" if item.error is not None else "applied" if link.id in stored else "stale",
                } for link, item in locked]
                await reserve_task_context_revision(
                    self.db, task_id, context_kind="external_link", action="github_status_refresh", details=details,
                    preserve_acceptance=(lambda task: observations_keep_acceptance(self.db, task, observations))
                                        if observations else True,
                )
            merged_link = None
            for link, item in locked:
                if await self._apply_locked(link, item):
                    merged_link = link
            if task_id is not None and merged_link is not None:
                await self.db.flush()
                await self._apply_refreshed_merge_rule(merged_link)
            if task_id is not None and further is not None and locked:
                from app.services.delivery_time_service import DeliveryTimeService
                await DeliveryTimeService(self.db).record_github(task_id, further)
            return [link for link, _ in locked]

    async def _apply_locked(self, link: ExternalLink, fetched: FetchedPullRequest) -> bool:
        """Apply the result to its locked row and report a fresh merge observation."""
        previous_status, cached = current_link_observation(link)
        metadata = dict(cached)
        refreshed_at, payload = fetched.refreshed_at, fetched.payload
        metadata["status_refreshed_at"] = refreshed_at
        if fetched.error is not None:
            metadata["status_refresh_error"] = self._provider_error_message(fetched.error)
            metadata["status_refresh_error_code"] = provider_error_code(fetched.error)
            link.status = previous_status
            link.metadata_json = metadata
            return False
        if self.is_stale_observation(metadata, payload):
            link.metadata_json = metadata
            return False
        status = self.status_from_payload(payload)
        title = payload.get("title")
        if isinstance(title, str) and title:
            link.title = title
        link.status = status

        owner, repo, number = fetched.owner, fetched.repo, fetched.number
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
            "observed_at": refreshed_at,
            "observation_source": "refresh",
            **fetched.observation,
            # The counts stay in the refresh event: older clients compare every key of this metadata they do not know.
            **{name: value for name, value in fetched.checks.items() if name != "checks_counts"},
        })
        metadata.pop("status_refresh_error", None)
        metadata.pop("status_refresh_error_code", None)
        link.metadata_json = metadata
        self.record_merge_observation(link, status, fetched.observation)
        if previous_status != status:
            await self._record_observed_closure(link, status, fetched.observation)
        return status == "merged"
