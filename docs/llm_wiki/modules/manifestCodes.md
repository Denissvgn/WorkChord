# manifestCodes Module

**Path:** `frontend/src/features/agentTeamSetup/manifestCodes.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/manifestCodes.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `react` | `useCallback` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ManifestCodeText`, `useManifestCodeText` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n1["frontend/src/features/agentTeamSetup/manifestCodes.ts"]
    n0 --> n1
    click n0 "../modules/AgentManifestWorkflow.md"
    click n1 "../modules/manifestCodes.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ManifestCodeText](../entities/ManifestCodeText.md) | Interface | 4 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useManifestCodeText` | `() -> (code: string) => ManifestCodeText` | — | Plain-language text for a code the team-setup validation, plan, apply or status can return: |
