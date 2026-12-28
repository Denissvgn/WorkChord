# requestFailure.test Module

**Path:** `frontend/src/features/agentTeamSetup/requestFailure.test.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/requestFailure.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n`, `changeAppLanguage`, `ensureLanguageResources` | — | compiler-dependent |
| `./requestFailure` | `describeRequestFailure` | — | compiler-dependent |
| `axios` | `AxiosError` | — | compiler-dependent |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeAll`, `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/features/agentTeamSetup/requestFailure.test.ts"]
    n1["frontend/src/features/agentTeamSetup/requestFailure.ts"]
    n2["frontend/src/i18n/i18n.ts"]
    n0 --> n1
    n0 --> n2
    click n0 "../modules/requestFailure.test.md"
    click n1 "../modules/requestFailure.md"
    click n2 "../modules/i18n.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [requestFailure](../modules/requestFailure.md) |
| Outbound | [i18n](../modules/i18n.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
