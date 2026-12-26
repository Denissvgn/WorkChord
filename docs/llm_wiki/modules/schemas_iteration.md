# iteration Module

**Path:** `backend/app/schemas/iteration.py`

## Description

Iteration schemas.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.planning_inputs` | `PlanningInputRevisions`, `WorkingZone` |
| `app.schemas.supplier_quota` | `QuotaUtilization`, `SupplierQuotaIssue` |
| `app.schemas.task_approval` | `OwnerApprovalWait` |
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
| Inbound | `backend` (22) |
| Outbound | `backend` (4) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 26 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [IterationCreatePolicy](../entities/IterationCreatePolicy.md) | 14 | `BaseModel` | Proposed delivery policy for a read-only preview. |
| [IterationCreate](../entities/schemas_iteration_IterationCreate.md) | 21 | `BaseModel` | Schema for creating an iteration. |
| [IterationUpdate](../entities/schemas_iteration_IterationUpdate.md) | 35 | `PlanningInputRevisions` | Schema for updating an iteration. |
| [IterationSeriesStop](../entities/schemas_iteration_IterationSeriesStop.md) | 59 | `BaseModel` | Stop rule for generating a back-to-back iteration series. |
| [IterationSeriesCreate](../entities/schemas_iteration_IterationSeriesCreate.md) | 75 | `BaseModel` | Schema for creating multiple back-to-back iterations. |
| [IterationProjectSummary](../entities/IterationProjectSummary.md) | 87 | `BaseModel` | Compact project identity embedded in iteration responses. |
| [IterationResponse](../entities/IterationResponse.md) | 98 | `BaseModel` | — |
| [IterationSeriesResponse](../entities/schemas_iteration_IterationSeriesResponse.md) | 126 | `BaseModel` | Response returned after creating an iteration series. |
| [IterationSummary](../entities/schemas_iteration_IterationSummary.md) | 131 | `WorkMetricSummary` | Summary statistics for an iteration. |
| [PlanCheckpoint](../entities/schemas_iteration_PlanCheckpoint.md) | 154 | `BaseModel` | One of the six plan checkpoints, in the order people and the PM work them. |
| [InvertedDependency](../entities/schemas_iteration_InvertedDependency.md) | 162 | `BaseModel` | A saved dependency whose dates start the dependent on or before its prerequisite's last day. |
| [AgentDefinitionCriterion](../entities/AgentDefinitionCriterion.md) | 172 | `BaseModel` | One failed definition criterion, worded as the task's own readiness states it. |
| [AgentDefinitionBlocker](../entities/schemas_iteration_AgentDefinitionBlocker.md) | 179 | `BaseModel` | A planned, agent-assigned task that does not pass the agent definition check. |
| [TaskOwnerApprovalWait](../entities/TaskOwnerApprovalWait.md) | 186 | `BaseModel` | A planned task whose start would be refused until the owner's approval of a prerequisite is recorded. |
| [UndispatchableAgentRow](../entities/schemas_iteration_UndispatchableAgentRow.md) | 193 | `BaseModel` | An agent capacity row carrying open work whose profile has no agent the team's PM can dispatch. |
| [ReleasedHoursRow](../entities/schemas_iteration_ReleasedHoursRow.md) | 212 | `BaseModel` | The hours one capacity row released when its iteration closed. |
| [IterationClosure](../entities/schemas_iteration_IterationClosure.md) | 221 | `BaseModel` | — |
| [QuotaReview](../entities/schemas_iteration_QuotaReview.md) | 233 | `BaseModel` | A weekly drift decision only applies to this exact plan and observation. |
| [QuotaReviewDecision](../entities/QuotaReviewDecision.md) | 243 | `BaseModel` | — |
| [IterationPlanningReadinessSummary](../entities/schemas_iteration_IterationPlanningReadinessSummary.md) | 251 | `BaseModel` | Compact planning inputs used by persistent navigation. |
| [IterationPage](../entities/IterationPage.md) | 299 | `BaseModel` | — |
| [IterationDateMoveRequest](../entities/IterationDateMoveRequest.md) | 307 | `PlanningInputRevisions` | A proposed iteration start, end and calendar to check against shared capacity. |
| [IterationPeriod](../entities/IterationPeriod.md) | 332 | `BaseModel` | An iteration's dates and annual calendars. |
| [DateMoveBooking](../entities/DateMoveBooking.md) | 343 | `BaseModel` | Hours one other iteration books from the same person on one date. |
| [DateMoveShortfall](../entities/DateMoveShortfall.md) | 351 | `BaseModel` | One person and date where the proposed period requests more than the person has. |
| [DateMoveProfile](../entities/DateMoveProfile.md) | 368 | `BaseModel` | How the proposed period fits one person of the iteration team. |
| [IterationDateMovePreview](../entities/IterationDateMovePreview.md) | 380 | `BaseModel` | Shared capacity for a proposed iteration period. Nothing is saved. |
