# iteration Module

**Path:** `backend/app/schemas/iteration.py`

## Description

Iteration schemas.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.planning_inputs` | `PlanningInputRevisions`, `WorkingZone` |
| `app.schemas.supplier_quota` | `QuotaUtilization`, `SupplierQuotaIssue` |
| `app.schemas.work_metrics` | `WorkMetricSummary` |
| `datetime` | `date`, `datetime` |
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
| Inbound | `backend` (21) |
| Outbound | `backend` (3) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [IterationCreatePolicy](../entities/IterationCreatePolicy.md) | 13 | `BaseModel` | Proposed delivery policy for a read-only preview. |
| [IterationCreate](../entities/schemas_iteration_IterationCreate.md) | 20 | `BaseModel` | Schema for creating an iteration. |
| [IterationUpdate](../entities/schemas_iteration_IterationUpdate.md) | 34 | `PlanningInputRevisions` | Schema for updating an iteration. |
| [IterationSeriesStop](../entities/schemas_iteration_IterationSeriesStop.md) | 58 | `BaseModel` | Stop rule for generating a back-to-back iteration series. |
| [IterationSeriesCreate](../entities/schemas_iteration_IterationSeriesCreate.md) | 74 | `BaseModel` | Schema for creating multiple back-to-back iterations. |
| [IterationProjectSummary](../entities/IterationProjectSummary.md) | 86 | `BaseModel` | Compact project identity embedded in iteration responses. |
| [IterationResponse](../entities/IterationResponse.md) | 97 | `BaseModel` | — |
| [IterationSeriesResponse](../entities/schemas_iteration_IterationSeriesResponse.md) | 125 | `BaseModel` | Response returned after creating an iteration series. |
| [IterationSummary](../entities/schemas_iteration_IterationSummary.md) | 130 | `WorkMetricSummary` | Summary statistics for an iteration. |
| [PlanCheckpoint](../entities/schemas_iteration_PlanCheckpoint.md) | 153 | `BaseModel` | One of the six plan checkpoints, in the order people and the PM work them. |
| [InvertedDependency](../entities/schemas_iteration_InvertedDependency.md) | 161 | `BaseModel` | A saved dependency whose dates start the dependent on or before its prerequisite's last day. |
| [AgentDefinitionCriterion](../entities/AgentDefinitionCriterion.md) | 171 | `BaseModel` | One failed definition criterion, worded as the task's own readiness states it. |
| [AgentDefinitionBlocker](../entities/schemas_iteration_AgentDefinitionBlocker.md) | 178 | `BaseModel` | A planned, agent-assigned task that does not pass the agent definition check. |
| [UndispatchableAgentRow](../entities/schemas_iteration_UndispatchableAgentRow.md) | 185 | `BaseModel` | An agent capacity row carrying open work whose profile has no agent the team's PM can dispatch. |
| [ReleasedHoursRow](../entities/schemas_iteration_ReleasedHoursRow.md) | 204 | `BaseModel` | The hours one capacity row released when its iteration closed. |
| [IterationClosure](../entities/schemas_iteration_IterationClosure.md) | 213 | `BaseModel` | — |
| [QuotaReview](../entities/schemas_iteration_QuotaReview.md) | 225 | `BaseModel` | A weekly drift decision only applies to this exact plan and observation. |
| [QuotaReviewDecision](../entities/QuotaReviewDecision.md) | 235 | `BaseModel` | — |
| [IterationPlanningReadinessSummary](../entities/schemas_iteration_IterationPlanningReadinessSummary.md) | 243 | `BaseModel` | Compact planning inputs used by persistent navigation. |
| [IterationPage](../entities/IterationPage.md) | 286 | `BaseModel` | — |
| [IterationDateMoveRequest](../entities/IterationDateMoveRequest.md) | 294 | `PlanningInputRevisions` | A proposed iteration start, end and calendar to check against shared capacity. |
| [IterationPeriod](../entities/IterationPeriod.md) | 319 | `BaseModel` | An iteration's dates and annual calendars. |
| [DateMoveBooking](../entities/DateMoveBooking.md) | 330 | `BaseModel` | Hours one other iteration books from the same person on one date. |
| [DateMoveShortfall](../entities/DateMoveShortfall.md) | 338 | `BaseModel` | One person and date where the proposed period requests more than the person has. |
| [DateMoveProfile](../entities/DateMoveProfile.md) | 355 | `BaseModel` | How the proposed period fits one person of the iteration team. |
| [IterationDateMovePreview](../entities/IterationDateMovePreview.md) | 367 | `BaseModel` | Shared capacity for a proposed iteration period. Nothing is saved. |
