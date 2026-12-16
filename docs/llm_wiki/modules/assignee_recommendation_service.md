# assignee_recommendation_service Module

**Path:** `backend/app/services/assignee_recommendation_service.py`

## Description

Explainable assignee recommendations from team capability profiles.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile`, `TeamMemberProfileSkill` |
| `app.models.triage` | `TriageClassificationSuggestion`, `TriageItem` |
| `app.schemas.team` | `AssigneeRecommendationResponse` |
| `app.services.operating_teams` | `resolve_project_team` |
| `app.services.team_eligibility` | `eligible_worker_profiles` |
| `app.services.team_service` | `TeamService` |
| `dataclasses` | `dataclass` |
| `datetime` | `date` |
| `json` | `json` |
| `re` | `re` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm` | `selectinload` |
| `typing` | `Any`, `Optional`, `Sequence` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/assignee_recommendation_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/assignee_recommendation_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (6) |
| Outbound | `backend` (8) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [RecommendationContext](../entities/RecommendationContext.md) | 23 | — | Normalized work item context for assignee recommendation scoring. |
| [AssigneeRecommendationService](../entities/AssigneeRecommendationService.md) | 38 | — | Rank iteration team members for task and triage assignment. |
