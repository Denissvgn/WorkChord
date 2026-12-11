"""Pipeline board filters applied before counting or slicing a column."""

from app.schemas.agent import AgentPipelinePageQuery
from app.schemas.task import TaskResponse


_CHILD_IGNORED_FILTERS = dict.fromkeys((
    "milestone_id", "needs_attention", "priority", "status", "has_dependency",
    "is_overdue", "agent_ready", "start_date_from", "start_date_to",
    "end_date_from", "end_date_to",
))


def has_task_filters(query: AgentPipelinePageQuery) -> bool:
    return bool(query.model_dump(exclude_defaults=True, exclude={
        "stage", "limit", "cursor", "project_id", "iteration_id", "backlog", "search", "agent",
    }))


def _planning_issue(task: TaskResponse, issue: str) -> bool:
    leaf = not (task.effective_is_deferred or task.canceled_at or task.is_composite or task.children)
    if issue == "at-risk":
        return leaf and task.status not in {"resolved", "closed"} and _delivery_signal(task)
    if not leaf or task.status != "planned":
        return False
    if issue == "agent-definition":
        return bool(task.assignee and task.assignee.kind == "agent"
                    and not task.blocked_reason and not task.agent_readiness.definition_ready)
    if issue == "unscheduled":
        return task.start_date is None or task.end_date is None
    unassigned = task.assignee is None and not task.agent_working
    missing_effort = task.effort_days is None or task.effort_days <= 0
    if issue == "unassigned":
        return unassigned
    if issue == "missing-effort":
        return missing_effort
    return unassigned or missing_effort


def _delivery_signal(task: TaskResponse) -> bool:
    return bool(
        task.is_overdue or task.is_delayed or task.is_outside_constraints
        or (task.start_date and task.min_start_date and task.start_date < task.min_start_date)
        or (task.end_date and task.max_end_date and task.end_date > task.max_end_date)
    )


def task_matches_pipeline_filters(
    task: TaskResponse, query: AgentPipelinePageQuery, group_slugs: set[str],
) -> bool:
    if query.planning_issue and not _planning_issue(task, query.planning_issue):
        return False
    assignee_id = task.assignee.id if task.assignee else -1
    if query.assignee_id is not None and query.assignee_id != assignee_id:
        child_query = query.model_copy(update=_CHILD_IGNORED_FILTERS)
        if not any(task_matches_pipeline_filters(child, child_query, group_slugs) for child in task.children):
            return False
    if query.filter_project_id is not None and query.filter_project_id != task.project_id:
        child_query = query.model_copy(update={**_CHILD_IGNORED_FILTERS, "assignee_id": None})
        if not any(task_matches_pipeline_filters(child, child_query, group_slugs) for child in task.children):
            return False

    finished = task.status in {"resolved", "closed"}
    blocked = not finished and bool((task.blocked_reason or "").strip())
    # Pipeline rows have no iteration overflow projection. The board treated that flag as false.
    needs_attention = not finished and (blocked or _delivery_signal(task) or _planning_issue(task, "any"))
    checks = (
        (query.milestone_id, task.milestone_id),
        (query.priority, task.priority),
        (query.status, task.displayed_state or task.status),
        (query.has_dependency, bool(task.dependencies)),
        (query.is_overdue, task.is_overdue),
        (query.is_iteration_overflow, False),
        (query.is_blocked, blocked),
        (query.agent_ready, task.agent_readiness.is_ready),
        (query.needs_attention, needs_attention),
    )
    if any(wanted is not None and wanted != actual for wanted, actual in checks):
        return False
    for actual, low, high in (
        (task.start_date, query.start_date_from, query.start_date_to),
        (task.end_date, query.end_date_from, query.end_date_to),
    ):
        if actual is not None and ((low is not None and actual < low) or (high is not None and actual > high)):
            return False
    tags = set(task.tags)
    return (not query.label_slugs or bool(tags.intersection(query.label_slugs))) and (
        not query.label_group_keys or bool(tags.intersection(group_slugs))
    )
