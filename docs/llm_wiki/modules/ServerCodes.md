# ServerCodes Module

**Path:** `frontend/src/components/team/ServerCodes.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ServerCodes.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ServerCodes` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n2["frontend/src/components/team/RequestFailureText.tsx"]
    n3["frontend/src/components/team/ServerCodes.tsx"]
    n0 --> n2
    n0 --> n3
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n2 --> n3
    click n0 "../modules/AgentManifestWorkflow.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/RequestFailureText.md"
    click n3 "../modules/ServerCodes.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [RequestFailureText](../modules/RequestFailureText.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ServerCodes` | `({ codes, messages = [], subject }: { codes: readonly string[]; messages?: readonly string[]; subject?: string })` | — | The codes a server sent, kept out of the guidance that already explains them and still there to quote, with the |
