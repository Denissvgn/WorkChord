# iteration Module

**Path:** `backend/app/schemas/iteration.py`

## Description

Iteration schemas.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.planning_inputs` | `PlanningInputRevisions`, `WorkingZone` |
| `app.schemas.work_metrics` | `WorkMetricSummary` |
| `datetime` | `date` |
| `pydantic` | `BaseModel`, `Field`, `model_validator` |
| `typing` | `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/schemas/iteration.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/schemas_iteration.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (18) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [IterationCreatePolicy](../entities/IterationCreatePolicy.md) | 12 | `BaseModel` | Proposed delivery policy for a read-only preview. |
| [IterationCreate](../entities/schemas_iteration_IterationCreate.md) | 19 | `BaseModel` | Schema for creating an iteration. |
| [IterationUpdate](../entities/schemas_iteration_IterationUpdate.md) | 33 | `PlanningInputRevisions` | Schema for updating an iteration. |
| [IterationSeriesStop](../entities/schemas_iteration_IterationSeriesStop.md) | 57 | `BaseModel` | Stop rule for generating a back-to-back iteration series. |
| [IterationSeriesCreate](../entities/schemas_iteration_IterationSeriesCreate.md) | 73 | `BaseModel` | Schema for creating multiple back-to-back iterations. |
| [IterationProjectSummary](../entities/IterationProjectSummary.md) | 85 | `BaseModel` | Compact project identity embedded in iteration responses. |
| [IterationResponse](../entities/IterationResponse.md) | 96 | `BaseModel` | — |
| [IterationSeriesResponse](../entities/schemas_iteration_IterationSeriesResponse.md) | 121 | `BaseModel` | Response returned after creating an iteration series. |
| [IterationSummary](../entities/schemas_iteration_IterationSummary.md) | 126 | `WorkMetricSummary` | Summary statistics for an iteration. |
| [PlanCheckpoint](../entities/schemas_iteration_PlanCheckpoint.md) | 149 | `BaseModel` | One of the six plan checkpoints, in the order people and the PM work them. |
| [InvertedDependency](../entities/schemas_iteration_InvertedDependency.md) | 157 | `BaseModel` | A saved dependency whose dates start the dependent on or before its prerequisite's last day. |
| [AgentDefinitionCriterion](../entities/AgentDefinitionCriterion.md) | 167 | `BaseModel` | One failed definition criterion, worded as the task's own readiness states it. |
| [AgentDefinitionBlocker](../entities/schemas_iteration_AgentDefinitionBlocker.md) | 174 | `BaseModel` | A planned, agent-assigned task that does not pass the agent definition check. |
| [UndispatchableAgentRow](../entities/schemas_iteration_UndispatchableAgentRow.md) | 181 | `BaseModel` | An agent capacity row carrying open work whose profile has no agent the team's PM can dispatch. |
| [IterationClosure](../entities/schemas_iteration_IterationClosure.md) | 200 | `BaseModel` | — |
| [IterationPlanningReadinessSummary](../entities/schemas_iteration_IterationPlanningReadinessSummary.md) | 208 | `BaseModel` | Compact planning inputs used by persistent navigation. |
| [IterationPage](../entities/IterationPage.md) | 246 | `BaseModel` | — |
| [IterationDateMoveRequest](../entities/IterationDateMoveRequest.md) | 254 | `PlanningInputRevisions` | A proposed iteration start, end and calendar to check against shared capacity. |
| [IterationPeriod](../entities/IterationPeriod.md) | 279 | `BaseModel` | An iteration's dates and annual calendars. |
| [DateMoveBooking](../entities/DateMoveBooking.md) | 290 | `BaseModel` | Hours one other iteration books from the same person on one date. |
| [DateMoveShortfall](../entities/DateMoveShortfall.md) | 298 | `BaseModel` | One person and date where the proposed period requests more than the person has. |
| [DateMoveProfile](../entities/DateMoveProfile.md) | 315 | `BaseModel` | How the proposed period fits one person of the iteration team. |
| [IterationDateMovePreview](../entities/IterationDateMovePreview.md) | 327 | `BaseModel` | Shared capacity for a proposed iteration period. Nothing is saved. |
