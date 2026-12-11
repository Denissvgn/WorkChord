# PMHarnessHandoff

**Location:** `frontend/src/types/agent.ts:1201`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `PMHarnessHandoff` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `installation_id` | `string` | Yes | — | — |
| `handoff_digest` | `string` | Yes | — | — |
| `credential_ref` | `string` | Yes | — | — |
| `credential_filename` | `string` | Yes | — | — |
| `expires_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessHandoff (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/PMHarnessPanel.tsx"]
    n2["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/PMHarnessPanel.md"
    click n2 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `credential_filename`, `credential_ref`, `expires_at`, `handoff_digest`, `installation_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PMHarnessPanel` | import | [PMHarnessPanel](../modules/PMHarnessPanel.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
