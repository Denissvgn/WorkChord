# pm_harness_service Module

**Path:** `backend/app/services/pm_harness_service.py`

## Description

Enroll PM installations and fence the writing session on their shared actor.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentTeamTopology`, `AgentTeamTopologyMember` |
| `app.models.identity` | `CommandAudit` |
| `app.models.pm` | `PMHarnessInstallation`, `PMHarnessSession` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.schemas.pm` | `PMHarnessHandoff`, `PMHarnessRead`, `PMHarnessStatus`, `PMHarnessWriter` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.agent_team_credentials` | `CredentialDeliveryError` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `app.services.pm_ownership_service` | `lock_pm_team` |
| `app.services.quota_coverage` | `require_coverage` |
| `app.utils.not_found` | `NotFoundError` |
| `app.utils.time` | `utc_now` |
| `dataclasses` | `dataclass` |
| `datetime` | `datetime`, `timedelta` |
| `json` | `json` |
| `re` | `re` |
| `secrets` | `secrets` |
| `sqlalchemy` | `delete`, `select`, `update` |
| `sqlalchemy.orm` | `selectinload` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/pm_harness_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/pm_harness_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (13) |
| Outbound | `backend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 24 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PMHarnessCredential](../entities/PMHarnessCredential.md) | 30 | — | — |
| [PMHarnessService](../entities/PMHarnessService.md) | 106 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `is_pm_harness_credential` | `(value: str) -> bool` | — | — |
| `_digest` | `(value: str) -> str` | — | — |
| `_credential_hash` | `(value: str, prefix: str) -> str` | — | — |
| `_key_fingerprint` | `(actor: AgentActor) -> str` | — | — |
| `authenticate_pm_harness` | *(async)* `(db, raw: str) -> AgentActor \| None` | — | Resolve the actor and remember which credential proved this request's identity. |
| `observe_pm_harness` | *(async)* `(db) -> None` | — | Update presence only for the installation that actually authenticated. |
