"""The six plan checkpoints people and the PM read, derived once on the server.

The plan page and the PM role skill use these ids, in this order. Each
checkpoint is ``done``, ``warn`` (usable but needs attention), ``todo`` (the
next thing to do), or ``blocked`` (an earlier checkpoint must be done first).
"""

from __future__ import annotations

from typing import Any

AGENT_DEFINITION_CODE = "agent_definition_incomplete"
# Agent rows with open work that no agent can be dispatched for: reported on Capacity, never a reason to wait.
UNDISPATCHABLE_ROWS_CODE = "agent_rows_not_dispatchable"
# Supplier quota findings of agent rows that plan by quota, in this order: reported on Capacity, never a
# reason to wait here (an over-commitment still refuses a schedule commitment on its own).
SUPPLIER_QUOTA_CODES = ("supplier_quota_overcommitted", "supplier_quota_shared_overcommit", "supplier_quota_drift",
                        "supplier_quota_unknown")
REPORTED_TEAM_CODES = frozenset({UNDISPATCHABLE_ROWS_CODE, *SUPPLIER_QUOTA_CODES})
# Tasks whose start waits for an owner's approval of a prerequisite, under the code the start refusal uses.
# Reported on Blockers in any state and never changes one: the plan can be complete while a start waits.
OWNER_APPROVAL_CODE = "owner_approval_required"
PLAN_CHECKPOINT_IDS = ("iteration", "team", "work", "blockers", "schedule", "review")


def plan_checkpoints(
    *,
    team_member_count: int,
    team_members_no_capacity: int,
    task_count: int,
    tasks_without_assignee: int,
    tasks_without_effort: int,
    has_schedule: bool,
    tasks_agent_without_capacity: int = 0,
    tasks_agent_definition_gaps: int = 0,
    risk_count: int,
    calendar_covers_iteration: bool = True,
    inverted_dependency_count: int = 0,
    agent_rows_undispatchable: int = 0,
    supplier_quota_counts: dict[str, int] | None = None,
    tasks_waiting_on_owner_approval: int = 0,
) -> list[dict[str, Any]]:
    """Return the ordered checkpoints for one existing planning period."""

    def checkpoint(identifier: str, state: str, *codes: str, **counts: int) -> dict[str, Any]:
        return {
            "id": identifier,
            "state": state,
            "reason_codes": list(codes),
            "counts": {key: value for key, value in counts.items() if value},
        }

    quota = {code: (supplier_quota_counts or {}).get(code, 0) for code in SUPPLIER_QUOTA_CODES}
    items = [checkpoint("iteration", "done") if calendar_covers_iteration
             else checkpoint("iteration", "warn", "calendar_outside_year")]
    if team_member_count == 0:
        items.append(checkpoint("team", "todo", "no_people"))
    elif team_members_no_capacity > 0 or agent_rows_undispatchable > 0 or any(quota.values()):
        codes = [code for code, count in (
            ("people_without_capacity", team_members_no_capacity),
            (UNDISPATCHABLE_ROWS_CODE, agent_rows_undispatchable),
            *quota.items(),
        ) if count]
        items.append(checkpoint("team", "warn", *codes, people_without_capacity=team_members_no_capacity,
                                agent_rows_not_dispatchable=agent_rows_undispatchable, **quota))
    else:
        items.append(checkpoint("team", "done", people=team_member_count))
    items.append(checkpoint("work", "todo", "no_tasks") if task_count == 0 else checkpoint("work", "done", tasks=task_count))
    if task_count == 0:
        items.append(checkpoint("blockers", "blocked", "add_work_first"))
    elif tasks_without_assignee or tasks_without_effort or tasks_agent_without_capacity or tasks_agent_definition_gaps:
        codes = [code for code, count in (
            ("unassigned_tasks", tasks_without_assignee),
            ("tasks_without_effort", tasks_without_effort),
            ("agent_working_no_capacity", tasks_agent_without_capacity),
            (AGENT_DEFINITION_CODE, tasks_agent_definition_gaps),
        ) if count]
        items.append(checkpoint("blockers", "warn", *codes, unassigned_tasks=tasks_without_assignee,
                                tasks_without_effort=tasks_without_effort, agent_working_no_capacity=tasks_agent_without_capacity,
                                agent_definition_incomplete=tasks_agent_definition_gaps))
    else:
        items.append(checkpoint("blockers", "done"))
    # Unfinished agent definitions are work for the task editor, not a reason to hide a saved schedule.
    definition_only = items[-1]["reason_codes"] == [AGENT_DEFINITION_CODE]
    # The same for agent rows that cannot be dispatched yet: the finding is reported, not enforced.
    # Supplier quota findings are reported the same way.
    dispatch_only = bool(items[1]["reason_codes"]) and set(items[1]["reason_codes"]) <= REPORTED_TEAM_CODES
    waiting_on = [item for index, item in enumerate(items)
                  if not (index == 1 and dispatch_only) and not (index == len(items) - 1 and definition_only)]
    if not all(item["state"] == "done" for item in waiting_on):
        items.append(checkpoint("schedule", "blocked", "complete_earlier_checkpoints"))
    elif not has_schedule:
        items.append(checkpoint("schedule", "todo", "schedule_not_built"))
    elif inverted_dependency_count > 0:
        # Saved dates stay as they are; a schedule preview shows the corrected order.
        items.append(checkpoint("schedule", "todo", "saved_dependencies_inverted",
                                inverted_dependencies=inverted_dependency_count))
    else:
        items.append(checkpoint("schedule", "done"))
    if items[-1]["state"] != "done":
        items.append(checkpoint("review", "blocked", "build_schedule_first"))
    elif risk_count > 0:
        items.append(checkpoint("review", "warn", "risks_to_acknowledge", risks=risk_count))
    else:
        items.append(checkpoint("review", "done"))
    if tasks_waiting_on_owner_approval:
        blockers = items[PLAN_CHECKPOINT_IDS.index("blockers")]
        blockers["reason_codes"].append(OWNER_APPROVAL_CODE)
        blockers["counts"][OWNER_APPROVAL_CODE] = tasks_waiting_on_owner_approval
    return items
