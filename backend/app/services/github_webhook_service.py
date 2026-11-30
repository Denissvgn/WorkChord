"""GitHub webhook intake service."""

from app.commands import atomic_command, commit_or_flush, lock_planning
import hashlib
import hmac
import json
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.agent import TaskEvent
from app.models.external_link import ExternalLink, ExternalLinkEntityType
from app.models.triage import TriageItem
from app.schemas.github import GitHubStatusAutomationResult, GitHubWebhookResponse
from app.services.github_status_automation_service import GitHubStatusAutomationService
from app.schemas.triage import TriageItemCreate
from app.services.github_status_service import GitHubStatusService
from app.services.language_service import LanguageCode, localized, resolve_runtime_ui_language
from app.services.outbound_webhook_service import emit_outbound_webhook_event
from app.services.task_context_revision_service import lock_task_context, reserve_task_context_revision
from app.services.task_service import TaskService
from app.services.triage_service import TriageService
from app.utils.github_links import pull_request_key


SUPPORTED_PULL_REQUEST_ACTIONS = {
    "opened",
    "edited",
    "reopened",
    "synchronize",
    "ready_for_review",
    "converted_to_draft",
    "closed",
}
MERGE_DELIVERY_EVENT = "github_merge_delivery"


class GitHubWebhookConfigurationError(RuntimeError):
    """Raised when webhook processing is not configured."""


class GitHubWebhookSignatureError(ValueError):
    """Raised when a webhook signature is missing or invalid."""


class GitHubWebhookPayloadError(ValueError):
    """Raised when a webhook payload cannot be processed."""


class GitHubWebhookService:
    """Verify and process GitHub webhook deliveries."""

    def __init__(self, db: AsyncSession, settings_override=None):
        settings = settings_override or get_settings()
        self.db = db
        self.webhook_secret = settings.github_webhook_secret
        self.create_triage_for_unmatched = settings.github_webhook_create_triage_for_unmatched
        self.task_service = TaskService(db)
        self.triage_service = TriageService(db)
        self.status_service = GitHubStatusService(db, settings_override=settings)
        self.automation_service = GitHubStatusAutomationService(db)

    @classmethod
    async def from_runtime(cls, db: AsyncSession) -> "GitHubWebhookService":
        """Construct the service from DB-backed runtime GitHub settings."""
        from app.services.system_settings_service import RuntimeSettingsService

        settings = await RuntimeSettingsService(db).get_github_settings()
        return cls(db, settings_override=settings)

    def verify_signature(self, body: bytes, signature_header: Optional[str]) -> None:
        """Verify the GitHub HMAC SHA-256 signature."""
        if not self.webhook_secret:
            raise GitHubWebhookConfigurationError("GitHub webhook secret is not configured")
        if not signature_header or not signature_header.startswith("sha256="):
            raise GitHubWebhookSignatureError("Missing GitHub webhook signature")

        digest = hmac.new(
            self.webhook_secret.encode("utf-8"),
            body,
            hashlib.sha256,
        ).hexdigest()
        expected = f"sha256={digest}"
        if not hmac.compare_digest(expected, signature_header):
            raise GitHubWebhookSignatureError("Invalid GitHub webhook signature")

    def parse_payload(self, body: bytes) -> dict[str, Any]:
        """Parse a JSON webhook body."""
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise GitHubWebhookPayloadError("GitHub webhook payload must be valid JSON") from exc
        if not isinstance(payload, dict):
            raise GitHubWebhookPayloadError("GitHub webhook payload must be a JSON object")
        return payload

    def _now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    def _repository_full_name(self, payload: dict[str, Any]) -> str:
        repo = payload.get("repository")
        if not isinstance(repo, dict):
            raise GitHubWebhookPayloadError("GitHub pull request payload is missing repository")

        full_name = repo.get("full_name")
        if isinstance(full_name, str) and "/" in full_name:
            return full_name

        owner = repo.get("owner")
        owner_login = owner.get("login") if isinstance(owner, dict) else None
        repo_name = repo.get("name")
        if isinstance(owner_login, str) and isinstance(repo_name, str):
            return f"{owner_login}/{repo_name}"

        raise GitHubWebhookPayloadError("GitHub pull request payload is missing repository full_name")

    def _pull_request(self, payload: dict[str, Any]) -> dict[str, Any]:
        pr = payload.get("pull_request")
        if not isinstance(pr, dict):
            raise GitHubWebhookPayloadError("GitHub payload is missing pull_request")
        return pr

    def _pull_request_number(self, pr: dict[str, Any]) -> int:
        number = pr.get("number")
        if not isinstance(number, int):
            raise GitHubWebhookPayloadError("GitHub pull request payload is missing number")
        return number

    def _external_key(self, repo_full_name: str, number: int) -> str:
        return f"{repo_full_name}#{number}"

    def _sender_login(self, payload: dict[str, Any]) -> Optional[str]:
        sender = payload.get("sender")
        login = sender.get("login") if isinstance(sender, dict) else None
        return login if isinstance(login, str) else None

    def _pull_request_url(self, pr: dict[str, Any], repo_full_name: str, number: int) -> str:
        url = pr.get("html_url")
        return url if isinstance(url, str) and url else f"https://github.com/{repo_full_name}/pull/{number}"

    def _event_type(self, action: str, status: str) -> str:
        if action == "closed" and status == "merged":
            return "github_pr_merged"
        return f"github_pr_{action}"

    async def _matching_links(self, repo_full_name: str, number: int, *, merged: bool) -> list[ExternalLink]:
        external_key = self._external_key(repo_full_name, number).casefold()
        url = func.lower(ExternalLink.url)
        matches = [
            func.lower(ExternalLink.external_key) == external_key,
            url == f"https://github.com/{repo_full_name}/pull/{number}".casefold(),
        ]
        if merged:
            # Generic links can retain a PR URL suffix or omit the normalized key.
            matches.append(url.contains(f"/{repo_full_name.casefold()}/pull/", autoescape=True))
        order = (ExternalLink.entity_id, ExternalLink.id) if merged else (ExternalLink.id,)
        result = await self.db.execute(
            select(ExternalLink).where(
                ExternalLink.entity_type == ExternalLinkEntityType.TASK.value,
                ExternalLink.provider == "github",
                or_(*matches),
            ).order_by(*order)
        )
        links = (link for link in result.scalars() if pull_request_key(link.url) == external_key)
        if merged:
            return list(links)
        link = next(links, None)
        return [link] if link is not None else []

    async def _event_exists(self, delivery_id: Optional[str]) -> bool:
        if not delivery_id:
            return False
        result = await self.db.execute(
            select(TaskEvent.id).where(TaskEvent.idempotency_key == delivery_id)
        )
        return result.scalar_one_or_none() is not None

    def _event_payload(
        self,
        *,
        action: str,
        delivery_id: Optional[str],
        repo_full_name: str,
        number: int,
        url: str,
        title: str,
        status: str,
        sender: Optional[str],
        link_id: int,
        pr: dict[str, Any],
        ui_language: LanguageCode,
    ) -> dict[str, Any]:
        action_label = action.replace("_", " ")
        summary = localized(
            ui_language,
            f"GitHub PR #{number} {action_label}: {title}",
            f"GitHub PR #{number}, событие {action_label}: {title}",
        )
        return {
            "summary": summary,
            "provider": "github",
            "github_event": "pull_request",
            "action": action,
            "repo": repo_full_name,
            "pr_number": number,
            "url": url,
            "status": status,
            "delivery_id": delivery_id,
            "sender": sender,
            "external_link_id": link_id,
            "github_updated_at": pr.get("updated_at"),
            "artifact_links": [url],
            "artifact_label": f"PR #{number}",
        }

    async def _reserve_observation(
        self,
        link: ExternalLink,
        *,
        action: str,
        delivery_id: Optional[str],
        head_sha: Optional[str] = None,
    ) -> None:
        """Reserve a new task revision for the locked observation.

        The delivery is an observation: a current acceptance stays current only
        when the delivered head is the commit the acceptance covers.
        """
        from app.services.github_reconciliation_service import observed_head_keeps_acceptance

        await reserve_task_context_revision(
            self.db,
            link.entity_id,
            context_kind="external_link",
            action="github_webhook_update",
            details={
                "external_link_id": link.id,
                "delivery_id": delivery_id,
                "webhook_action": action,
            },
            preserve_acceptance=await observed_head_keeps_acceptance(self.db, link, head_sha),
        )

    async def _update_link_from_pr(
        self,
        link: ExternalLink,
        *,
        action: str,
        status: str,
        delivery_id: Optional[str],
        repo_full_name: str,
        pr: dict[str, Any],
        sender: Optional[str],
        observation: dict[str, Any],
    ) -> None:
        title = pr.get("title")
        if isinstance(title, str) and title:
            link.title = title
        link.status = status

        metadata = dict(link.metadata_json or {})
        metadata.update({
            "github_type": "pull_request",
            "repo_full_name": repo_full_name,
            "owner": repo_full_name.split("/", 1)[0],
            "repo": repo_full_name.split("/", 1)[1],
            "number": pr.get("number"),
            "github_state": pr.get("state"),
            "draft": pr.get("draft"),
            "mergeable": pr.get("mergeable"),
            "mergeable_state": pr.get("mergeable_state"),
            **observation,
            "observed_at": self._now_iso(),
            "observation_source": "webhook",
            "webhook_delivery_id": delivery_id,
            "webhook_action": action,
            "webhook_sender": sender,
            "webhook_received_at": self._now_iso(),
        })
        metadata.pop("status_refresh_error", None)
        if metadata.get("checks_sha") != metadata.get("head_sha"):
            # Checks read for an earlier head say nothing about this one.
            for key in ("checks_state", "checks_total", "checks_sha", "checks_error"):
                metadata.pop(key, None)
        link.metadata_json = metadata
        self.status_service.record_merge_observation(link, status, observation)

    async def _existing_triage_item(self, external_key: str) -> Optional[TriageItem]:
        result = await self.db.execute(
            select(TriageItem).where(
                TriageItem.source == "github-webhook",
                TriageItem.external_key == external_key,
            ).order_by(TriageItem.id)
        )
        return result.scalars().first()

    async def _create_or_get_triage_item(
        self,
        *,
        external_key: str,
        repo_full_name: str,
        number: int,
        title: str,
        url: str,
        action: str,
        status: str,
        sender: Optional[str],
    ) -> TriageItem:
        existing = await self._existing_triage_item(external_key)
        if existing:
            return existing

        ui_language = await resolve_runtime_ui_language(self.db)
        description = localized(
            ui_language,
            (
                f"Unmatched GitHub pull request webhook for {repo_full_name}#{number}.\n\n"
                f"Action: {action}\n"
                f"Status: {status}\n"
                f"Sender: {sender or 'unknown'}\n"
                f"URL: {url}"
            ),
            (
                f"Непривязанный GitHub pull request webhook для {repo_full_name}#{number}.\n\n"
                f"Action: {action}\n"
                f"Status: {status}\n"
                f"Sender: {sender or 'unknown'}\n"
                f"URL: {url}"
            ),
        )
        return await self.triage_service.create(
            TriageItemCreate(
                title=title,
                description=description,
                source="github-webhook",
                source_url=url,
                external_key=external_key,
                labels=["github", "pull-request"],
            ),
            commit=False,
        )

    @atomic_command
    async def process(
        self,
        event: str,
        delivery_id: Optional[str],
        payload: dict[str, Any],
    ) -> GitHubWebhookResponse:
        """Process one verified GitHub webhook payload."""
        if event == "ping":
            return GitHubWebhookResponse(
                accepted=True,
                event=event,
                action="ping",
                matched=False,
                ignored_reason="ping",
            )

        if event != "pull_request":
            return GitHubWebhookResponse(
                accepted=True,
                event=event,
                action=str(payload.get("action")) if payload.get("action") else None,
                matched=False,
                ignored_reason="unsupported_event",
            )

        action = payload.get("action")
        action = action if isinstance(action, str) else ""
        if action not in SUPPORTED_PULL_REQUEST_ACTIONS:
            return GitHubWebhookResponse(
                accepted=True,
                event=event,
                action=action or None,
                matched=False,
                ignored_reason="unsupported_action",
            )

        pr = self._pull_request(payload)
        repo_full_name = self._repository_full_name(payload)
        number = self._pull_request_number(pr)
        external_key = self._external_key(repo_full_name, number)
        raw_title = pr.get("title")
        title: str = (
            raw_title
            if isinstance(raw_title, str) and raw_title.strip()
            else f"{repo_full_name} PR #{number}"
        )
        url = self._pull_request_url(pr, repo_full_name, number)
        sender = self._sender_login(payload)
        status = self.status_service.status_from_payload(pr)
        ui_language = await resolve_runtime_ui_language(self.db)

        merged = self._event_type(action, status) == "github_pr_merged"
        links = await self._matching_links(repo_full_name, number, merged=merged)
        if links and not self.status_service.matches_pull_request(pr, repo_full_name, number):
            raise GitHubWebhookPayloadError("GitHub payload identifies a different pull request")
        if not links:
            if not self.create_triage_for_unmatched:
                return GitHubWebhookResponse(
                    accepted=True,
                    event=event,
                    action=action,
                    matched=False,
                    ignored_reason="no_matching_external_link",
                )

            try:
                item = await self._create_or_get_triage_item(
                    external_key=external_key,
                    repo_full_name=repo_full_name,
                    number=number,
                    title=title,
                    url=url,
                    action=action,
                    status=status,
                    sender=sender,
                )
                await emit_outbound_webhook_event(
                    self.db,
                    commit=False,
                    event_type=f"github.pr_{action}",
                    entity_type="triage_item",
                    entity_id=item.id,
                    data={
                        "triage_item_id": item.id,
                        "repo": repo_full_name,
                        "pr_number": number,
                        "url": url,
                        "action": action,
                        "status": status,
                        "sender": sender,
                        "matched": False,
                    },
                )
                await commit_or_flush(self.db)
                await self.db.refresh(item)
            except Exception:
                await self.db.rollback()
                raise
            return GitHubWebhookResponse(
                accepted=True,
                event=event,
                action=action,
                matched=False,
                triage_item_id=item.id,
            )

        # The planning lock serializes deliveries with each other and with catch-up.
        await lock_planning(self.db)
        delivery = None
        if delivery_id:
            delivery = await self.db.scalar(select(TaskEvent).where(TaskEvent.idempotency_key == delivery_id))
        audited_links = set()
        if merged and delivery is not None:
            if delivery.event_type == MERGE_DELIVERY_EVENT:
                audited_links.update(json.loads(delivery.payload)["external_link_ids"])
            elif delivery.event_type == "github_pr_merged":
                # Old receipts were one link's timeline entry. A retry can
                # still deliver the merge to links that handler never reached.
                audited_links.add(json.loads(delivery.payload).get("external_link_id"))
        matched_links = []
        ignored_reasons = set()
        automation_results = []
        for candidate in links:
            task_id = candidate.entity_id
            if not await lock_task_context(self.db, task_id):
                continue
            link = await self.status_service.lock_link_after_task(candidate.id)
            if (link is None or link.provider != "github" or link.entity_type != ExternalLinkEntityType.TASK.value
                    or link.entity_id != task_id or pull_request_key(link.url) != external_key.casefold()):
                continue
            matched_links.append(link)
            latest_delivery = (link.metadata_json or {}).get("webhook_delivery_id")
            duplicate = link.id in audited_links if merged else delivery is not None
            seen_on_link = latest_delivery == delivery_id and (not merged or link.github_merge_observation is not None)
            if delivery_id and (duplicate or seen_on_link):
                ignored_reasons.add("duplicate_delivery")
                continue
            ignored_reason, results = await self._observe_link(
                link, action=action, status=status, delivery_id=delivery_id, repo_full_name=repo_full_name,
                number=number, url=url, title=title, sender=sender, pr=pr, ui_language=ui_language,
            )
            ignored_reasons.add(ignored_reason)
            automation_results.extend(results)

        if merged and delivery_id and delivery is None and matched_links:
            await self.task_service.record_task_event(
                None, MERGE_DELIVERY_EVENT,
                {"provider": "github", "delivery_id": delivery_id, "repo": repo_full_name,
                 "pr_number": number, "url": url, "external_link_ids": [link.id for link in matched_links]},
                actor_type="github", idempotency_key=delivery_id,
            )

        single_link = matched_links[0] if len(matched_links) == 1 else None
        ignored_reason = next(iter(ignored_reasons)) if len(ignored_reasons) == 1 else None
        return GitHubWebhookResponse(
            accepted=True,
            event=event,
            action=action,
            matched=bool(matched_links),
            external_link_id=single_link.id if single_link else None,
            task_id=single_link.entity_id if single_link else None,
            ignored_reason=ignored_reason if matched_links else "no_matching_external_link",
            automation_results=automation_results,
        )

    async def _observe_link(
        self,
        link: ExternalLink,
        *,
        action: str,
        status: str,
        delivery_id: Optional[str],
        repo_full_name: str,
        number: int,
        url: str,
        title: str,
        sender: Optional[str],
        pr: dict[str, Any],
        ui_language: LanguageCode,
    ) -> tuple[Optional[str], list[GitHubStatusAutomationResult]]:
        """Record a locked link and run automation against that task's evidence."""
        observation = self.status_service.observation_from_payload(pr)
        stale = self.status_service.is_stale_observation(link.metadata_json or {}, pr)
        if not stale:
            await self._reserve_observation(link, action=action, delivery_id=delivery_id, head_sha=observation["head_sha"])
            await self._update_link_from_pr(
                link, action=action, status=status, delivery_id=delivery_id, repo_full_name=repo_full_name,
                pr=pr, sender=sender, observation=observation,
            )

        event_type = self._event_type(action, status)
        closure_key = (
            self.status_service.observed_closure_key(link.id, status, observation)
            if event_type in {"github_pr_merged", "github_pr_closed"} and status in {"merged", "closed"}
            else None
        )
        if not await self._event_exists(closure_key):
            await self.task_service.record_task_event(
                link.entity_id,
                event_type,
                self._event_payload(
                    action=action, delivery_id=delivery_id, repo_full_name=repo_full_name, number=number,
                    url=url, title=title, status=status, sender=sender, link_id=link.id, pr=pr, ui_language=ui_language,
                ),
                actor_type="github",
                idempotency_key=closure_key if event_type == "github_pr_merged" else delivery_id,
            )
        if stale:
            return "stale_delivery", []

        context = {"action": action, "repo": repo_full_name, "pr_number": number,
                   "url": url, "status": status, "sender": sender, "external_link_id": link.id}
        results = await self.automation_service.apply_rules(
            task_id=link.entity_id, github_event_type=event_type, delivery_id=delivery_id,
            context={**context, "pr_title": title}, commit=False,
        )
        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type=event_type.replace("github_pr_", "github.pr_"),
            entity_type="task",
            entity_id=link.entity_id,
            data={
                **context,
                "task_id": link.entity_id,
                "matched": True,
                "automation_results": [result.model_dump(mode="json") for result in results],
            },
        )
        return None, results
