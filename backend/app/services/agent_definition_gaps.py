"""Planned agent work that does not yet pass the agent definition check.

One rule with ``Task.agent_readiness``: the same criteria decide, and only the
definition criteria count. Dependencies, schedule dates, claims and runtime
status belong to later stages and never appear here. Human-assigned work is
never evaluated.
"""

from __future__ import annotations

import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task, TaskStatus
from app.models.team_member import TeamMember
from app.schemas.iteration import AgentDefinitionBlocker, AgentDefinitionCriterion
from app.services.agent_readiness import DEFINITION_CRITERION_KEYS, evaluate_agent_readiness

# The list in a readiness response is a bounded sample; the count is always complete.
MAX_AGENT_DEFINITION_BLOCKERS = 20


async def agent_definition_gaps(
    db: AsyncSession, iteration_id: int, included_ids
) -> tuple[int, list[AgentDefinitionBlocker]]:
    """Count the planning leaves assigned to an agent row that fail the definition check, with a bounded list.

    ``included_ids`` selects the iteration's non-deferred leaves with complete ancestry, so inherited
    deferral is already settled. Work with a recorded blocker is its own state and is left out.
    """
    tasks = (await db.execute(
        select(Task)
        .join(TeamMember, TeamMember.id == Task.assignee_id)
        .where(
            Task.iteration_id == iteration_id,
            Task.id.in_(included_ids),
            Task.status == TaskStatus.PLANNED.value,
            Task.is_deferred.is_(False),
            Task.blocked_reason.is_(None),
            TeamMember.assignee_kind == "agent",
        )
        .order_by(Task.id)
    )).scalars().all()
    count, listed = 0, []
    for task in tasks:
        try:
            tags = json.loads(task.tags) if task.tags else []
        except (json.JSONDecodeError, TypeError):
            tags = []
        readiness = evaluate_agent_readiness(
            task, tags=tags if isinstance(tags, list) else [], children=[], dependencies=[], effective_deferred=False,
        )
        failed = [item for item in readiness.criteria if not item.passed and item.key in DEFINITION_CRITERION_KEYS]
        if not failed:
            continue
        count += 1
        if len(listed) < MAX_AGENT_DEFINITION_BLOCKERS:
            listed.append(AgentDefinitionBlocker(
                task_id=task.id,
                task_title=task.title,
                criteria=[AgentDefinitionCriterion(key=item.key, label=item.label, reason=item.reason) for item in failed],
            ))
    return count, listed
