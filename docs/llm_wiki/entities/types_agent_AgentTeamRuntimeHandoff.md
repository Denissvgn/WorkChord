# AgentTeamRuntimeHandoff

**Location:** `frontend/src/types/agent.ts:1013`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamRuntimeHandoff` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `previous_acknowledgement_digest` | `string \| null` | No | — | — |
| `schema_version` | `'agent-team-runtime-handoff-v1'` | Yes | — | — |
| `topology_key` | `string` | Yes | — | — |
| `topology_revision` | `number` | Yes | — | — |
| `actor_key` | `string` | Yes | — | — |
| `actor_id` | `number` | Yes | — | — |
| `role` | `AgentTeamRole` | Yes | — | — |
| `server_url` | `string` | Yes | — | — |
| `network_access` | `NetworkAccess` | No | — | — |
| `required_server_features` | `string[]` | Yes | — | — |
| `skill_package` | `AgentTeamSkillPackage` | Yes | — | — |
| `profile_key` | `string` | Yes | — | — |
| `profile_revision` | `string` | Yes | — | — |
| `model_binding_revisions` | `Record<string, number>` | Yes | — | — |
| `supported_assignment_modes` | `string[]` | Yes | — | — |
| `runtime_instance_id` | `string` | Yes | — | — |
| `startup_instructions` | `string[]` | Yes | — | — |
| `credential_ref` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRuntimeHandoff (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/ConnectionSteps.test.tsx"]
    n1 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/ConnectionSteps.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `actor_id`, `actor_key`, `credential_ref`, `model_binding_revisions`, `network_access`, `previous_acknowledgement_digest`, `profile_key`, `profile_revision`, `required_server_features`, `role`, `runtime_instance_id`, `schema_version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectionSteps.test` | import | [ConnectionSteps.test](../modules/ConnectionSteps.test.md) | — |
