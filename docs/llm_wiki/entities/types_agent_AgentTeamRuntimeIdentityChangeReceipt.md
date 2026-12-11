# AgentTeamRuntimeIdentityChangeReceipt

**Location:** `frontend/src/types/agent.ts:1124`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

The receipt of an operator's acknowledgement that settled a member's changed runtime identity.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `schema_version` | `'agent-team-runtime-identity-change-receipt-v1'` | Yes | — | — |
| `topology_key` | `string` | Yes | — | — |
| `actor_key` | `string` | Yes | — | — |
| `actor_id` | `number \| null` | Yes | — | — |
| `previous_instance_id` | `string` | Yes | — | — |
| `acknowledged_instance_id` | `string \| null` | Yes | — | — |
| `changed_at` | `string` | Yes | — | — |
| `settled_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRuntimeIdentityChangeReceipt (frontend/src/types/agent.ts)"]
    n1["frontend/src/services/agentService.ts"]
    n1 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `acknowledged_instance_id`, `actor_id`, `actor_key`, `changed_at`, `previous_instance_id`, `schema_version`, `settled_at`, `topology_key` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agentService` | import | [agentService](../modules/agentService.md) | — |
