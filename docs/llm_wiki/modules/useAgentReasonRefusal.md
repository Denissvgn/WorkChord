# useAgentReasonRefusal Module

**Path:** `frontend/src/hooks/useAgentReasonRefusal.ts`

## Description

_Auto-generated from `frontend/src/hooks/useAgentReasonRefusal.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../utils/agentReason` | `AGENT_REASON_MAX_LENGTH`, `agentReasonProblem` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useAgentReasonRefusal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/settings/QualificationKeysPanel.tsx"]
    n1["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n2["frontend/src/components/team/AuditedChangeDialog.tsx"]
    n3["frontend/src/components/team/ModelCardManagement.tsx"]
    n4["frontend/src/hooks/useAgentReasonRefusal.ts"]
    n5["frontend/src/utils/agentReason.ts"]
    n0 --> n4
    n1 --> n4
    n2 --> n4
    n3 --> n4
    n4 --> n5
    click n0 "../modules/QualificationKeysPanel.md"
    click n1 "../modules/AgentManifestWorkflow.md"
    click n2 "../modules/AuditedChangeDialog.md"
    click n3 "../modules/ModelCardManagement.md"
    click n4 "../modules/useAgentReasonRefusal.md"
    click n5 "../modules/agentReason.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QualificationKeysPanel](../modules/QualificationKeysPanel.md) |
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [AuditedChangeDialog](../modules/AuditedChangeDialog.md) |
| Inbound | [ModelCardManagement](../modules/ModelCardManagement.md) |
| Outbound | [agentReason](../modules/agentReason.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useAgentReasonRefusal` | `(text: string) -> string \| undefined` | — | The sentence that refuses a typed reason before it is sent, for a field whose text goes into the request header |
