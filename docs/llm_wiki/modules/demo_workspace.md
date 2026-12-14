# demo_workspace Module

**Path:** `backend/app/cli/demo_workspace.py`

## Description

Seed a throwaway demo workspace so every admin state can be rendered.

Run it against a freshly migrated, empty database, with ``WORKCHORD_DEMO_MODE=true``
and the published demo admin key (see ``app.demo_mode``)::

    python -m app.cli.demo_workspace seed

It writes projects, an iteration with tasks, people and a hybrid profile, a model
catalog with bindings, and an agent team with one member in each connection
state, then records the demo marker. It refuses a database that already holds
data, or that is already marked as a demo. No agent key it creates is kept: the
members cannot be driven, only looked at.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.database` | `async_session_maker`, `close_database` |
| `app.demo_mode` | `DEMO_ADMIN_API_KEY`, `DEMO_MARKER_CATEGORY`, `DEMO_MARKER_KEY`, `DemoWorkspaceRefusal`, `has_demo_marker` |
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry`, `AgentRun`, `AgentTaskAssignment`, `AgentTeamTopologyMember` |
| `app.models.calendar` | `Calendar` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.iteration` | `Iteration` |
| `app.models.operating_teams` | `OperatingTeam`, `OperatingTeamMember` |
| `app.models.project` | `Project`, `Initiative` |
| `app.models.system_settings` | `SystemSetting` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskBriefRevision`, `TaskProgressRecord` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile`, `TeamMemberProfileSkill` |
| `app.models.triage` | `TriageItem` |
| `app.schemas.agent` | `AgentActorCreate` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.agent_team_setup` | `AgentTeamApplyRequest`, `AgentTeamMaster`, `AgentTeamPlanRequest`, `AgentTeamRuntimeAcknowledgement`, `ROLE_SCOPE_PRESETS` |
| `app.schemas.supplier_quota` | `SupplierAccountCreate` |
| `app.schemas.task_brief` | `TaskBrief` |
| `app.services` | `merge_approval_service` |
| `app.services.agent_profile_catalog_service` | `AgentProfileCatalogService` |
| `app.services.agent_service` | `AgentService` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `app.services.delivery_merge_gate` | `merge_hold` |
| `app.services.identity_service` | `IdentityService`, `initialize_control_plane` |
| `app.services.operating_teams` | `TEAM_POLICY_KEY` |
| `app.services.supplier_quota_service` | `SupplierQuotaService` |
| `app.services.task_brief_service` | `render_brief` |
| `app.utils.github_links` | `parse_github_url` |
| `app.utils.time` | `utc_now` |
| `argparse` | `argparse` |
| `asyncio` | `asyncio` |
| `datetime` | `date`, `timedelta` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `sqlalchemy` | `func`, `select`, `update` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sys` | `sys` |
| `types` | `SimpleNamespace` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/cli/demo_workspace.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/demo_workspace.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (30) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 31 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DemoSink](../entities/DemoSink.md) | 112 | — | Keeps each member's key in memory only, so the seed can acknowledge runtimes and then forgets them. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_operator` | `() -> AgentActor` | — | The system principal the setup service expects; it is never stored. |
| `database_state` | *(async)* `(db: AsyncSession) -> str` | — | ``demo`` for a seeded demo, ``empty`` for a new database, ``foreign`` for anything else. |
| `refuse_unless_empty` | *(async)* `(db: AsyncSession) -> None` | — | — |
| `_seed_models` | *(async)* `(db: AsyncSession) -> None` | — | — |
| `_manifest` | `(template: dict[str, Any]) -> AgentTeamMaster` | — | The team manifest, filled with this server's own role packages from the setup template. |
| `_seed_team` | *(async)* `(db: AsyncSession) -> None` | — | — |
| `_shape_connection_states` | *(async)* `(db: AsyncSession, states: dict[str, str]) -> None` | — | Move acknowledged members to the observation and identity conditions the demo shows. |
| `_seed_planning` | *(async)* `(db: AsyncSession) -> None` | — | — |
| `_seed_delivery` | *(async)* `(db: AsyncSession) -> None` | — | Make the resolved task a delivery that was independently approved while its pull request is still open. |
| `_seed_triage` | *(async)* `(db: AsyncSession) -> None` | — | Two open items that need details: one with no project, one with no priority and no label. |
| `_seed_operating_team` | *(async)* `(db: AsyncSession) -> None` | — | — |
| `_record_marker` | *(async)* `(db: AsyncSession) -> None` | — | — |
| `seed_demo_workspace` | *(async)* `(db: AsyncSession) -> None` | — | Seed the demo workspace, or refuse. The marker goes in first, so a half-seeded database is never mistaken for a real one. |
| `_main` | *(async)* `(argv: list[str]) -> int` | — | — |
| `main` | `() -> None` | — | — |
