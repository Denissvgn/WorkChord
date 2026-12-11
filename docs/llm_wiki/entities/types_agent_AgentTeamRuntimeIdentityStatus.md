# AgentTeamRuntimeIdentityStatus

**Location:** `frontend/src/types/agent.ts:1113`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

Which runtime instance acknowledged a member's handoff; unknown for an acknowledgement made before the identity existed.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `state` | `'unknown' \| 'current' \| 'changed' \| 'stale'` | Yes | — | — |
| `expected_instance_id` | `string \| null` | Yes | — | — |
| `acknowledged_instance_id` | `string \| null` | Yes | — | — |
| `previous_instance_id` | `string \| null` | Yes | — | — |
| `changed_at` | `string \| null` | Yes | — | — |
| `refused_instance_id` | `string \| null` | Yes | — | — |
| `refused_at` | `string \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRuntimeIdentityStatus (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/ConnectionSteps.test.tsx"]
    n2["RuntimeIdentity (frontend/src/components/team/RuntimeIdentity.tsx)"]
    n3["frontend/src/features/agentTeamSetup/connectAgent.test.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/ConnectionSteps.test.md"
    click n2 "../modules/RuntimeIdentity.md"
    click n3 "../modules/connectAgent.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `acknowledged_instance_id`, `changed_at`, `expected_instance_id`, `previous_instance_id`, `refused_at`, `refused_instance_id`, `state` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectionSteps.test` | import | [ConnectionSteps.test](../modules/ConnectionSteps.test.md) | — |
| `RuntimeIdentity` | type_reference | [RuntimeIdentity](../modules/RuntimeIdentity.md) | — |
| `connectAgent.test` | import | [connectAgent.test](../modules/connectAgent.test.md) | — |
