"""GitHub status automation rule service."""

from collections import defaultdict
from hashlib import sha256
import json
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.commands import atomic_command, commit_or_flush
from app.models.agent import AgentRun, TaskEvent
from app.models.github import GitHubStatusAutomationRule
from app.models.project import Project
from app.models.task import TaskStatus
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.schemas.github import (
    GitHubStatusAutomationResult,
    GitHubStatusAutomationRuleCreate,
    GitHubStatusAutomationRuleUpdate,
)
from app.services.language_service import (
    LanguageCode,
    backend_error_message,
    entity_not_found_message,
    invalid_status_transition_message,
    localized,
    resolve_runtime_ui_language,
)
from app.services.task_service import TaskService
from app.services.task_context_revision_service import lock_task_context
from app.services.work_metrics import effective_work_flags
from app.utils.github_links import pull_request_key


DEFAULT_REASON_TEMPLATE = (
    "GitHub automation: {github_event_type} for {repo} PR #{pr_number}"
)


DEFAULT_GITHUB_STATUS_AUTOMATION_RULES = [
    GitHubStatusAutomationRuleCreate(
        name="PR opened starts work",
        description="When a linked pull request opens, move a planned task to active.",
        enabled=False,
        github_event_type="github_pr_opened",
        from_status="planned",
        target_status="active",
        reason_template=DEFAULT_REASON_TEMPLATE,
        sort_order=10,
    ),
    GitHubStatusAutomationRuleCreate(
        name="PR merged resolves work",
        description="When a linked pull request is merged, move an active task to resolved.",
        enabled=False,
        github_event_type="github_pr_merged",
        from_status="active",
        target_status="resolved",
        reason_template=DEFAULT_REASON_TEMPLATE,
        sort_order=20,
    ),
]

DEFAULT_GITHUB_STATUS_AUTOMATION_RULE_TUPLES = {
    (
        rule.name,
        rule.description,
        rule.github_event_type,
        rule.from_status,
        rule.target_status,
        rule.reason_template,
    )
    for rule in DEFAULT_GITHUB_STATUS_AUTOMATION_RULES
}

RULE_CANNOT_CLOSE_MESSAGE = ("A GitHub rule cannot close work, because closing records acceptance and needs a review. "
                             "Change this rule's target status, and accept the work with POST /api/tasks/{task_id}/review.")


class _SafeFormatDict(defaultdict):
    """Leave unknown reason-template placeholders readable."""

    def __missing__(self, key):
        return "{" + key + "}"


class GitHubStatusAutomationService:
    """Manage and apply GitHub status automation rules."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.task_service = TaskService(db)

    async def list_rules(self) -> list[GitHubStatusAutomationRule]:
        """List all automation rules in execution order."""
        result = await self.db.execute(
            select(GitHubStatusAutomationRule)
            .order_by(GitHubStatusAutomationRule.sort_order, GitHubStatusAutomationRule.id)
        )
        return list(result.scalars().all())

    async def list_enabled_for_event(
        self, github_event_type: str, project_id: Optional[int] = None,
    ) -> list[GitHubStatusAutomationRule]:
        """List enabled rules for one GitHub task event type."""
        result = await self.db.execute(
            select(GitHubStatusAutomationRule)
            .where(
                GitHubStatusAutomationRule.enabled.is_(True),
                GitHubStatusAutomationRule.github_event_type == github_event_type,
                GitHubStatusAutomationRule.project_id == project_id,
            )
            .order_by(GitHubStatusAutomationRule.sort_order, GitHubStatusAutomationRule.id)
        )
        return list(result.scalars().all())

    async def get_rule(self, rule_id: int) -> Optional[GitHubStatusAutomationRule]:
        """Fetch one automation rule by ID."""
        result = await self.db.execute(
            select(GitHubStatusAutomationRule).where(GitHubStatusAutomationRule.id == rule_id)
        )
        return result.scalar_one_or_none()

    async def create_rule(
        self,
        data: GitHubStatusAutomationRuleCreate,
    ) -> GitHubStatusAutomationRule:
        """Create an automation rule."""
        values = data.model_dump()
        await self._validate_scope(values)
        rule = GitHubStatusAutomationRule(**values)
        self.db.add(rule)
        await commit_or_flush(self.db)
        await self.db.refresh(rule)
        return rule

    async def update_rule(
        self,
        rule_id: int,
        data: GitHubStatusAutomationRuleUpdate,
    ) -> Optional[GitHubStatusAutomationRule]:
        """Update an automation rule."""
        rule = await self.get_rule(rule_id)
        if not rule:
            return None

        changes = data.model_dump(exclude_unset=True)
        values = {
            field: changes.get(field, getattr(rule, field))
            for field in GitHubStatusAutomationRuleCreate.model_fields
        }
        await self._validate_scope(values)
        for field, value in changes.items():
            setattr(rule, field, value)

        await commit_or_flush(self.db)
        await self.db.refresh(rule)
        return rule

    async def _validate_scope(self, values: dict[str, Any]) -> None:
        project_id = values["project_id"]
        branch = values["target_branch"]
        if values["github_event_type"] != "github_pr_merged":
            if project_id is not None or branch is not None:
                raise ValueError("Project and target branch are only supported for PR merge rules")
            return
        if values["enabled"] and (
            project_id is None or not branch
            or values["from_status"] != "active" or values["target_status"] != "resolved"
        ):
            raise ValueError("An enabled PR merge rule needs a project, target branch, and Active → Implemented transition")
        if project_id is not None and await self.db.get(Project, project_id) is None:
            raise ValueError("Project not found or inaccessible")

    async def delete_rule(self, rule_id: int) -> bool:
        """Delete an automation rule."""
        rule = await self.get_rule(rule_id)
        if not rule:
            return False

        await self.db.delete(rule)
        await commit_or_flush(self.db)
        return True

    async def seed_default_rules(self) -> None:
        """Seed disabled default automation rules without overwriting user edits."""
        existing_result = await self.db.execute(select(GitHubStatusAutomationRule.name))
        existing_names = set(existing_result.scalars().all())

        changed = False
        for default_rule in DEFAULT_GITHUB_STATUS_AUTOMATION_RULES:
            if default_rule.name in existing_names:
                continue
            self.db.add(GitHubStatusAutomationRule(**default_rule.model_dump()))
            changed = True

        if changed:
            await commit_or_flush(self.db)

    async def _event_exists(self, idempotency_key: Optional[str]) -> bool:
        if not idempotency_key:
            return False
        result = await self.db.execute(
            select(TaskEvent.id).where(TaskEvent.idempotency_key == idempotency_key)
        )
        return result.scalar_one_or_none() is not None

    def _automation_key(self, delivery_id: Optional[str], rule_id: int) -> Optional[str]:
        if not delivery_id:
            return None
        return f"github-status-automation:{delivery_id}:{rule_id}"

    def _render_reason(
        self,
        rule: GitHubStatusAutomationRule,
        context: dict[str, Any],
        ui_language: LanguageCode = "en",
    ) -> str:
        values = _SafeFormatDict(str)
        values.update({
            "rule_id": rule.id,
            "rule_name": rule.name,
            "github_event_type": rule.github_event_type,
            "from_status": rule.from_status or "",
            "target_status": rule.target_status,
            **context,
        })
        template = rule.reason_template or DEFAULT_REASON_TEMPLATE
        default_tuple = (
            rule.name,
            rule.description,
            rule.github_event_type,
            rule.from_status,
            rule.target_status,
            rule.reason_template,
        )
        if default_tuple in DEFAULT_GITHUB_STATUS_AUTOMATION_RULE_TUPLES:
            template = localized(
                ui_language,
                DEFAULT_REASON_TEMPLATE,
                "GitHub automation: {github_event_type} для {repo} PR #{pr_number}",
            )
        return template.format_map(values)

    async def _record_failure_event(
        self,
        *,
        task_id: int,
        rule: GitHubStatusAutomationRule,
        from_status: str,
        reason: str,
        error: str,
        context: dict[str, Any],
        idempotency_key: Optional[str],
        ui_language: LanguageCode,
    ) -> None:
        payload = {
            "summary": localized(
                ui_language,
                f"GitHub status automation failed: {error}",
                f"GitHub status automation не выполнена: {error}",
            ),
            "rule_id": rule.id,
            "rule_name": rule.name,
            "github_event_type": rule.github_event_type,
            "from_status": from_status,
            "target_status": rule.target_status,
            "reason": reason,
            "error": error,
            "delivery_id": context.get("delivery_id"),
            "repo": context.get("repo"),
            "pr_number": context.get("pr_number"),
            "url": context.get("url"),
        }
        if context.get("url"):
            payload["artifact_links"] = [context["url"]]
            payload["artifact_label"] = f"PR #{context.get('pr_number')}"

        await self.task_service.record_task_event(
            task_id,
            "github_status_automation_failed",
            payload,
            actor_type="github",
            idempotency_key=idempotency_key,
        )

    async def apply_rules(
        self,
        *,
        task_id: int,
        github_event_type: str,
        delivery_id: Optional[str],
        context: dict[str, Any],
        commit: bool = True,
    ) -> list[GitHubStatusAutomationResult]:
        """Apply enabled rules for a matched GitHub webhook event."""
        if github_event_type == "github_pr_merged":
            return await self.apply_merge_rules(
                task_id=task_id, link_id=context["external_link_id"],
                context={**context, "delivery_id": delivery_id}, commit=commit,
            )
        rules = await self.list_enabled_for_event(github_event_type)
        if not rules:
            return []
        ui_language = await resolve_runtime_ui_language(self.db)

        task = await self.task_service.get_by_id(task_id)
        if not task:
            return [
                GitHubStatusAutomationResult(
                    rule_id=rule.id,
                    outcome="failed",
                    from_status="missing",
                    target_status=rule.target_status,
                    error=entity_not_found_message("task", task_id, ui_language),
                )
                for rule in rules
            ]

        results: list[GitHubStatusAutomationResult] = []
        needs_commit = False
        context = {**context, "delivery_id": delivery_id, "github_event_type": github_event_type}

        for rule in rules:
            current_status = task.status
            reason = self._render_reason(rule, context, ui_language)
            idempotency_key = self._automation_key(delivery_id, rule.id)

            if await self._event_exists(idempotency_key):
                results.append(GitHubStatusAutomationResult(
                    rule_id=rule.id,
                    outcome="skipped",
                    from_status=current_status,
                    target_status=rule.target_status,
                    reason=backend_error_message("Automation already processed for this delivery", ui_language),
                ))
                continue

            if rule.from_status and current_status != rule.from_status:
                results.append(GitHubStatusAutomationResult(
                    rule_id=rule.id,
                    outcome="skipped",
                    from_status=current_status,
                    target_status=rule.target_status,
                    reason=backend_error_message("Task status does not match rule from_status", ui_language),
                ))
                continue

            if current_status == rule.target_status:
                results.append(GitHubStatusAutomationResult(
                    rule_id=rule.id,
                    outcome="skipped",
                    from_status=current_status,
                    target_status=rule.target_status,
                    reason=backend_error_message("Task is already at target status", ui_language),
                ))
                continue

            try:
                if rule.target_status == TaskStatus.CLOSED.value:
                    raise ValueError(RULE_CANNOT_CLOSE_MESSAGE)
                changed_task, _, _ = await self.task_service.change_status(
                    task_id=task_id,
                    new_status=TaskStatus(rule.target_status),
                    reason=reason,
                    actor_type="github",
                    idempotency_key=idempotency_key,
                    commit=commit,
                )
            except ValueError as exc:
                error = str(exc)
                await self._record_failure_event(
                    task_id=task_id,
                    rule=rule,
                    from_status=current_status,
                    reason=reason,
                    error=error,
                    context=context,
                    idempotency_key=idempotency_key,
                    ui_language=ui_language,
                )
                needs_commit = True
                results.append(GitHubStatusAutomationResult(
                    rule_id=rule.id,
                    outcome="failed",
                    from_status=current_status,
                    target_status=rule.target_status,
                    reason=reason,
                    error=error,
                ))
                continue

            if not changed_task:
                error = (
                    invalid_status_transition_message(current_status, rule.target_status, ui_language)
                )
                await self._record_failure_event(
                    task_id=task_id,
                    rule=rule,
                    from_status=current_status,
                    reason=reason,
                    error=error,
                    context=context,
                    idempotency_key=idempotency_key,
                    ui_language=ui_language,
                )
                needs_commit = True
                results.append(GitHubStatusAutomationResult(
                    rule_id=rule.id,
                    outcome="failed",
                    from_status=current_status,
                    target_status=rule.target_status,
                    reason=reason,
                    error=error,
                ))
                continue

            task = changed_task
            results.append(GitHubStatusAutomationResult(
                rule_id=rule.id,
                outcome="applied",
                from_status=current_status,
                target_status=rule.target_status,
                reason=reason,
            ))

        if needs_commit and commit:
            await commit_or_flush(self.db)
        elif needs_commit:
            await self.db.flush()

        return results

    @atomic_command
    async def apply_merge_rules(
        self, *, task_id: int, link_id: int, context: dict[str, Any], commit: bool = True,
    ) -> list[GitHubStatusAutomationResult]:
        """Apply a matching project rule to the task's complete set of recorded PR merges."""
        from app.services.external_link_service import current_link_observation
        from app.services.github_reconciliation_service import GitHubReconciliationService, pull_merge_matches, pull_state
        from app.services.identity_service import bind_verified_system

        if not await lock_task_context(self.db, task_id):
            return []
        task = await self.task_service.get_by_id(task_id)
        if task is not None and task.status == TaskStatus.RESOLVED.value:
            # A person's or operator's accepted-awaiting-merge closes once this merge verifies its delivery.
            from app.services.merge_approval_service import close_on_verified_merge
            await close_on_verified_merge(self.db, task_id)
            return []
        if task is None or task.project_id is None or task.status != TaskStatus.ACTIVE.value:
            return []
        rules = await self.list_enabled_for_event("github_pr_merged", task.project_id)
        if not rules:
            return []

        links = await GitHubReconciliationService(self.db)._pull_links(task_id, limit=MAX_BOUNDED_LIST_ITEMS + 1)
        if len(links) > MAX_BOUNDED_LIST_ITEMS or not any(link.id == link_id for link in links):
            return []
        evidence = [(pull_request_key(link.url), pull_state(current_link_observation(link)[0]), link.github_merge_observation)
                    for link in links]
        pull_count = len({key for key, _, _ in evidence})
        context = {**context, "github_event_type": "github_pr_merged"}
        ui_language = await resolve_runtime_ui_language(self.db)
        results = []
        for rule in rules:
            if rule.from_status != "active" or rule.target_status != "resolved" or not rule.target_branch:
                continue
            merge_set = set()
            if all(
                isinstance(proof, dict)
                and proof.get("external_key") == key
                and isinstance(proof.get("merge_commit_sha"), str)
                and pull_merge_matches(state, proof.get("base_ref"), proof["merge_commit_sha"], rule.target_branch)
                for key, state, proof in evidence
            ):
                merge_set = {(key, proof["base_ref"], proof["merge_commit_sha"]) for key, _, proof in evidence}
            # Multiple rows for one PR must agree about its merge commit.
            if len(merge_set) != pull_count:
                results.append(GitHubStatusAutomationResult(
                    rule_id=rule.id, outcome="skipped", from_status="active", target_status="resolved",
                    reason="Waiting for every linked pull request to merge into the target branch",
                ))
                continue
            # A replay of the same set of merges must not resolve reopened work.
            digest = sha256(json.dumps(sorted(merge_set)).encode()).hexdigest()
            key = f"github-merge-resolution:{task_id}:{digest}"
            if await self._event_exists(key):
                continue
            if (task.canceled_at or task.blocked_reason or task.is_summary or task.children or task.claim_id or task.claimed_by
                    or effective_work_flags(task)["effective_is_deferred"]
                    or await self.db.scalar(select(AgentRun.id).where(
                        AgentRun.task_id == task_id, AgentRun.status == "running").limit(1))):
                return results

            reason = self._render_reason(rule, context, ui_language)
            # A permitted catch-up may discover the merge on behalf of the same
            # integration as the webhook. Attribute only the rule's transition to it.
            authority = self.db.info.get("authority")
            try:
                if authority is not None and authority.kind != "system":
                    self.db.info.pop("authority")
                    await bind_verified_system(self.db, source="github_merge_rule", reason=reason)
                changed, _, _ = await self.task_service.change_status(
                    task_id, TaskStatus.RESOLVED, reason=reason, actor_type="github",
                    idempotency_key=key, commit=False,
                )
            finally:
                if authority is not None:
                    self.db.info["authority"] = authority
            if changed is None:
                return results
            results.append(GitHubStatusAutomationResult(
                rule_id=rule.id, outcome="applied", from_status="active", target_status="resolved", reason=reason,
            ))
            break
        return results
