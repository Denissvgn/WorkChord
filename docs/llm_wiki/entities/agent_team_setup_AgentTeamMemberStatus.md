# AgentTeamMemberStatus

**Location:** `backend/app/schemas/agent_team_setup.py:1293`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

Separates desired/configured identity, package acknowledgement, current or stale handoff acknowledgement, observed API connection freshness and task-independent runtime checks. Availability remains unknown without independent runtime observation; model metadata and worker reports do not establish independently attested execution.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `actor_key` | `str` | `actor_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `actor_id` | `int \| None` | `actor_id` | No | Yes | `None` | ge=1 | — | — |
| `actor_name` | `str` | `actor_name` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `display_name` | `str` | `display_name` | Yes | No | — | — | — | — |
| `role` | `Literal['pm', 'worker', 'verifier']` | `role` | Yes | No | — | — | — | — |
| `desired` | `bool` | `desired` | Yes | No | — | — | — | — |
| `configured` | `bool` | `configured` | Yes | No | — | — | — | — |
| `lifecycle_state` | `AgentTeamMemberLifecycle` | `lifecycle_state` | Yes | No | — | — | — | — |
| `enabled` | `bool` | `enabled` | Yes | No | — | — | — | — |
| `directory_archived` | `bool` | `directory_archived` | No | No | `False` | — | — | — |
| `profile_key` | `str` | `profile_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `profile_revision` | `str \| None` | `profile_revision` | No | Yes | `None` | — | — | — |
| `binding_revisions` | `dict[str, int]` | `binding_revisions` | No | No | factory: `dict` | — | — | — |
| `skill_package` | `AgentTeamSkillPackage` | `skill_package` | Yes | No | — | — | — | — |
| `package_acknowledged` | `bool` | `package_acknowledged` | Yes | No | — | — | — | — |
| `acknowledgement_state` | `Literal['missing', 'current', 'stale']` | `acknowledgement_state` | No | No | `'missing'` | — | — | — |
| `runtime_identity` | `AgentTeamRuntimeIdentityStatus` | `runtime_identity` | No | No | factory: `AgentTeamRuntimeIdentityStatus` | — | — | — |
| `model_attestation` | `Literal['not_independently_attested']` | `model_attestation` | No | No | `'not_independently_attested'` | — | — | — |
| `credential_delivery_state` | `Literal['pending', 'delivered', 'uncertain', 'not_required']` | `credential_delivery_state` | Yes | No | — | — | — | — |
| `connection_state` | `Literal['unobserved', 'observed', 'stale']` | `connection_state` | Yes | No | — | — | — | — |
| `last_seen_at` | `datetime \| None` | `last_seen_at` | No | Yes | `None` | — | — | — |
| `queued_assignments` | `int \| None` | `queued_assignments` | No | Yes | `None` | ge=0 | — | — |
| `accepted_assignments` | `int \| None` | `accepted_assignments` | No | Yes | `None` | ge=0 | — | — |
| `running_runs` | `int \| None` | `running_runs` | No | Yes | `None` | ge=0 | — | — |
| `runtime_ready` | `bool` | `runtime_ready` | Yes | No | — | — | — | — |
| `availability` | `Literal['availability_unknown']` | `availability` | No | No | `'availability_unknown'` | — | — | — |
| `blocker_codes` | `tuple[str, ...]` | `blocker_codes` | No | No | `()` | max_length=32 | — | — |
| `handoff` | `AgentTeamRuntimeHandoff \| None` | `handoff` | No | Yes | `None` | — | — | — |
| `declared_tool_tags` | `dict[str, tuple[str, ...]]` | `declared_tool_tags` | No | No | factory: `dict` | — | — | — |
| `unverified_tool_tags` | `dict[str, tuple[str, ...]]` | `unverified_tool_tags` | No | No | factory: `dict` | — | — | — |
| `tool_capability_next_action` | `str \| None` | `tool_capability_next_action` | No | Yes | `None` | max_length=500 | — | — |
| `primary_pm` | `bool \| None` | `primary_pm` | No | Yes | `None` | — | — | — |
| `pm_harness_sessions_required` | `bool` | `pm_harness_sessions_required` | No | No | `False` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamMemberStatus (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["AgentTeamSetupService._status_for_topology (backend/app/services/agent_team_setup_service.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/agent_team_setup_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `accepted_assignments`, `acknowledgement_state`, `actor_id`, `actor_key`, `actor_name`, `availability`, `binding_revisions`, `blocker_codes`, `configured`, `connection_state`, `credential_delivery_state`, `declared_tool_tags` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentTeamSetupService._status_for_topology` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
