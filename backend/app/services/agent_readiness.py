"""Deterministic task readiness evaluation for agent handoff."""
import re
from datetime import datetime
from typing import Any, Iterable, Optional, Sequence

from sqlalchemy.orm import attributes

from app.models.task import Task, TaskDependency, TaskStatus
from app.schemas.task import TaskAgentReadiness, TaskAgentReadinessCriterion
from app.services.agent_routing_policy import CAPABILITY_LABEL_SKILL_KEYS
from app.utils.time import as_utc, utc_now
from app.services.work_metrics import effective_work_flags, postponed_work_under


DEFAULT_AGENT_CAPABILITY_SLUGS = frozenset(CAPABILITY_LABEL_SKILL_KEYS)
# The criteria that describe the task itself; the rest (schedule, dependencies, claim) are timing.
DEFINITION_CRITERION_KEYS = frozenset({"status", "leaf", "labels", "description", "effort_priority"})
DESCRIPTION_SIGNAL_PATTERN = re.compile(
    r"\b(acceptance|criteria|checklist|scope|verify|verification|test|tests|expected|output|done)\b",
    re.IGNORECASE,
)
# Stages whose work is already past (or outside) the start step: they are described, not blocked.
DESCRIBED_STAGES = {
    "active": "Work is in progress; start rules apply only to planned tasks.",
    "in_review": "Work is resolved and under review; start rules apply only to planned tasks.",
    "done": "Work is closed; start rules apply only to planned tasks.",
    "canceled": "Task is canceled; start rules apply only to planned tasks.",
}
STAGE_LABELS = {
    TaskStatus.PLANNED.value: "planned",
    TaskStatus.ACTIVE.value: "active",
    TaskStatus.RESOLVED.value: "in_review",
    TaskStatus.CLOSED.value: "done",
    TaskStatus.POSTPONED.value: "postponed",
}
BULLET_PATTERN = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+\S+")


def _dependency_task(dependency: TaskDependency) -> Optional[Task]:
    """Return loaded dependency target without triggering lazy IO."""
    state = attributes.instance_state(dependency)
    return state.dict.get("depends_on")


def _description_is_actionable(description: Optional[str]) -> tuple[bool, str]:
    """Return whether task description gives enough execution/verification context."""
    text = (description or "").strip()
    if len(text) < 80:
        return False, "Description needs at least 80 characters of task context."

    bullet_count = sum(
        1
        for line in text.splitlines()
        if BULLET_PATTERN.match(line)
    )
    if DESCRIPTION_SIGNAL_PATTERN.search(text) or bullet_count >= 2:
        return True, "Description includes actionable scope or verification detail."

    return (
        False,
        "Description needs acceptance, checklist, scope, verification, or at least two bullet points.",
    )


def _add_criterion(
    criteria: list[TaskAgentReadinessCriterion],
    blockers: list[str],
    *,
    key: str,
    label: str,
    passed: bool,
    reason: str,
    blocking: bool = True,
) -> None:
    """Append one criterion and record failed reasons as blockers (unless it only describes the stage)."""
    criteria.append(
        TaskAgentReadinessCriterion(
            key=key,
            label=label,
            passed=passed,
            reason=reason,
        )
    )
    if not passed and blocking:
        blockers.append(reason)


def evaluate_agent_readiness(
    task: Task,
    *,
    tags: Iterable[str],
    children: Sequence[Task],
    dependencies: Sequence[TaskDependency],
    now: Optional[datetime] = None,
    current_actor_id: Optional[int] = None,
    capability_slugs: Optional[set[str]] = None,
    effective_deferred: Optional[bool] = None,
) -> TaskAgentReadiness:
    """Evaluate whether a task is ready for explicit agent execution."""
    now = now or utc_now()
    tag_set = {str(tag).strip() for tag in tags if str(tag).strip()}
    active_capability_slugs = (
        DEFAULT_AGENT_CAPABILITY_SLUGS
        if capability_slugs is None
        else capability_slugs
    )
    criteria: list[TaskAgentReadinessCriterion] = []
    blockers: list[str] = []
    warnings: list[str] = []

    if effective_deferred is not None:
        # The caller already read the inherited work policy from the complete ancestry.
        deferred, ancestry_known = effective_deferred, True
    else:
        try:
            deferred = effective_work_flags(task)["effective_is_deferred"]
            ancestry_known = True
        except ValueError:
            deferred, ancestry_known = True, False
    planned_and_available = task.status == TaskStatus.PLANNED.value and not deferred and not task.canceled_at and not task.blocked_reason
    status_reason = (
        "Task is planned and not deferred."
        if planned_and_available
        else "Task must be planned and not deferred."
    )
    if task.status == TaskStatus.POSTPONED.value:
        # Postponed work is stopped by a recorded decision: it is never ready until it is reactivated.
        status_reason = "Task is postponed. Reactivate it when its reactivation requirements are met before handoff."
    stage = "canceled" if task.canceled_at else STAGE_LABELS.get(task.status)
    stage_described = stage in DESCRIBED_STAGES
    stage_reason = DESCRIBED_STAGES.get(stage) if stage_described else None
    if stage_described:
        status_reason = stage_reason
    elif stage == "planned" and planned_and_available:
        stage_reason = "Task is planned."
    if not ancestry_known and not stage_described:
        status_reason = "Task ancestry is unavailable; repair or reload it before handoff."
    _add_criterion(
        criteria,
        blockers,
        key="status",
        label="Planned and available",
        passed=planned_and_available,
        reason=status_reason,
        blocking=not stage_described,
    )

    is_leaf = len(children) == 0
    _add_criterion(
        criteria,
        blockers,
        key="leaf",
        label="Leaf task",
        passed=is_leaf,
        reason="Task has no subtasks." if is_leaf else "Composite tasks must be split before agent handoff.",
    )

    capability_matches = sorted(tag_set.intersection(active_capability_slugs))
    has_agent_labels = "agent" in tag_set and bool(capability_matches)
    if has_agent_labels:
        label_reason = f"Task has agent label and capability: {', '.join(capability_matches)}."
    elif "agent" not in tag_set:
        label_reason = "Task needs the agent label."
    else:
        label_reason = "Task needs at least one active capability label."
    _add_criterion(
        criteria,
        blockers,
        key="labels",
        label="Agent labels",
        passed=has_agent_labels,
        reason=label_reason,
    )

    has_schedule = task.iteration_id is not None and task.start_date is not None and task.end_date is not None
    # Scheduled dates come only from the scheduler, which places assigned work; say which step is missing.
    if has_schedule:
        schedule_reason = "Task has scheduled start and end dates."
    elif task.iteration_id is None:
        schedule_reason = "Task needs scheduled start and end dates: add it to an iteration, assign it, then run the scheduler."
    elif task.assignee_id is None:
        schedule_reason = (
            "Task needs scheduled start and end dates: the scheduler places only assigned work. "
            "Assign it to a capacity row in this iteration (a person or an agent profile), then run the scheduler."
        )
    else:
        schedule_reason = "Task needs scheduled start and end dates: run the scheduler for this iteration."
    _add_criterion(
        criteria,
        blockers,
        key="schedule",
        label="Scheduled",
        passed=has_schedule,
        reason=schedule_reason,
    )

    unresolved_dependencies: list[str] = []
    postponed_dependencies: list[str] = []
    unknown_dependencies: list[int] = []
    for dependency in dependencies:
        dependency_task = _dependency_task(dependency)
        if dependency_task is None:
            unknown_dependencies.append(dependency.depends_on_id)
            continue
        # A postponed prerequisite, or postponed work below a summary prerequisite, is named as the wait.
        postponed_work = postponed_work_under(dependency_task)
        if postponed_work:
            postponed_dependencies.extend(f"'{item.title}' (ID {item.id})" for item in postponed_work
                                          if f"'{item.title}' (ID {item.id})" not in postponed_dependencies)
        elif dependency_task.status not in {TaskStatus.RESOLVED.value, TaskStatus.CLOSED.value}:
            unresolved_dependencies.append(f"{dependency_task.title} ({dependency_task.status})")

    dependencies_ready = not unresolved_dependencies and not unknown_dependencies and not postponed_dependencies
    if postponed_dependencies or unresolved_dependencies:
        parts = []
        if postponed_dependencies:
            parts.append(f"Waiting on postponed task {', '.join(postponed_dependencies)} until it is reactivated.")
        if unresolved_dependencies:
            parts.append(f"Unresolved dependencies: {', '.join(unresolved_dependencies)}.")
        dependency_reason = " ".join(parts)
    elif unknown_dependencies:
        dependency_reason = f"Dependency status unavailable for: {', '.join(str(dep_id) for dep_id in unknown_dependencies)}."
    elif dependencies:
        dependency_reason = "All dependencies are resolved or closed."
    else:
        dependency_reason = "Task has no dependencies."
    _add_criterion(
        criteria,
        blockers,
        key="dependencies",
        label="Dependencies complete",
        passed=dependencies_ready,
        reason=dependency_reason,
    )

    claim_expires_at = task.claim_expires_at
    active_claim = (
        task.claimed_by is not None
        and claim_expires_at is not None
        and as_utc(claim_expires_at) > as_utc(now)
        and (current_actor_id is None or task.claimed_by != current_actor_id)
    )
    claim_reason = "Task is not actively claimed."
    if active_claim and claim_expires_at is not None:
        claim_reason = f"Task is claimed until {claim_expires_at.isoformat()}."
    _add_criterion(
        criteria,
        blockers,
        key="claim",
        label="Unclaimed",
        passed=not active_claim,
        reason=claim_reason,
    )

    if task.brief is not None:
        from app.services.task_brief_service import brief_definition_blockers
        definition_blockers = brief_definition_blockers(task.brief)
        description_ready = not definition_blockers
        if "brief_unreadable" in definition_blockers:
            description_reason = "The stored brief no longer passes validation: write the brief again (brief_unreadable)."
        else:
            description_reason = "Structured brief contains goal, scope, criteria and verification." if description_ready else "Complete the structured brief: " + ", ".join(definition_blockers)
    else:
        description_ready, description_reason = _description_is_actionable(task.description)
    _add_criterion(
        criteria,
        blockers,
        key="description",
        label="Actionable description",
        passed=description_ready,
        reason=description_reason,
    )

    effort_priority_ready = task.effort_days is not None and task.effort_days > 0 and 1 <= task.priority <= 10
    _add_criterion(
        criteria,
        blockers,
        key="effort_priority",
        label="Effort and priority",
        passed=effort_priority_ready,
        reason=(
            "Effort and priority are set."
            if effort_priority_ready
            else "Task needs positive effort and priority between 1 and 10."
        ),
    )

    failed_keys = [criterion.key for criterion in criteria if not criterion.passed]
    definition_ready = not any(key in DEFINITION_CRITERION_KEYS for key in failed_keys)
    start_ready = not blockers and planned_and_available
    # A stage described as its own state is not a blocker code either.
    blocker_codes = [key for key in failed_keys if not (stage_described and key == "status")]
    return TaskAgentReadiness(
        is_ready=start_ready,
        definition_ready=definition_ready,
        start_ready=start_ready,
        blocker_codes=blocker_codes,
        stage=stage,
        stage_reason=stage_reason,
        blockers=blockers,
        warnings=warnings,
        criteria=criteria,
    )
