# operating_teams Module

**Path:** `backend/app/routers/operating_teams.py`

## Description

Workspace actor directory and reusable operating teams.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `get_db` |
| `app.routers.revision_headers` | `TRANSITION_CONTEXT` |
| `app.schemas.operating_teams` | `ActorDirectory`, `OperatingTeamChange`, `OperatingTeamCreate`, `OperatingTeamResponse`, `TeamTransitionReport`, `TeamMapping`, `TeamMappingResult` |
| `app.services.operating_teams` | `OperatingTeamService`, `actor_directory`, `list_teams`, `transition_report` |
| `app.services.team_transition` | `TeamTransition` |
| `app.utils.not_found` | `NotFoundError` |
| `fastapi` | `APIRouter`, `Depends`, `HTTPException`, `Query` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/routers/operating_teams.py"]
    n2["backend/app/routers/revision_headers.py"]
    n3["backend/app/routers/team.py"]
    n4["backend/app/schemas/operating_teams.py"]
    n5["backend/app/services/operating_teams.py"]
    n6["backend/app/services/team_transition.py"]
    n7["backend/app/utils/not_found.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n7
    n5 --> n4
    n5 --> n7
    n6 --> n4
    n6 --> n5
    click n0 "../modules/app_database.md"
    click n1 "../modules/routers_operating_teams.md"
    click n2 "../modules/revision_headers.md"
    click n3 "../modules/routers_team.md"
    click n4 "../modules/schemas_operating_teams.md"
    click n5 "../modules/services_operating_teams.md"
    click n6 "../modules/team_transition.md"
    click n7 "../modules/not_found.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_team](../modules/routers_team.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [revision_headers](../modules/revision_headers.md) |
| Outbound | [schemas_operating_teams](../modules/schemas_operating_teams.md) |
| Outbound | [services_operating_teams](../modules/services_operating_teams.md) |
| Outbound | [team_transition](../modules/team_transition.md) |
| Outbound | [not_found](../modules/not_found.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Session](../entities/Session.md) | Type alias | 17 | `Annotated[AsyncSession, Depends(get_db, scope='function')]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `directory` | *(async)* `(db: Session, offset: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=100), q: str \| None = Query(None, max_length=255), team_id: int \| None = Query(None, gt=0))` | `@router.get('/actor-directory', response_model=ActorDirectory)` | — |
| `teams` | *(async)* `(db: Session)` | `@router.get('/operating-teams', response_model=list[OperatingTeamResponse])` | — |
| `coverage` | *(async)* `(db: Session)` | `@router.get('/operating-teams/transition', response_model=TeamTransitionReport)` | — |
| `map_existing` | *(async)* `(db: Session, data: TeamMapping)` | `@router.post('/operating-teams/transition', response_model=TeamMappingResult, dependencies=[TRANSITION_CONTEXT])` | — |
| `create_team` | *(async)* `(db: Session, data: OperatingTeamCreate)` | `@router.post('/operating-teams', response_model=OperatingTeamResponse, status_code=201)` | — |
| `change_team` | *(async)* `(db: Session, team_id: int, data: OperatingTeamChange)` | `@router.patch('/operating-teams/{team_id}', response_model=OperatingTeamResponse)` | — |
