# nextStepKinds.test Module

**Path:** `frontend/src/i18n/nextStepKinds.test.ts`

## Description

_Auto-generated from `frontend/src/i18n/nextStepKinds.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./resources.en` | `englishResources` | — | compiler-dependent |
| `./resources.ru` | `russianResources` | — | compiler-dependent |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `definitions`, `serverKinds`, `sentences`, `listed` |
| Module calls | `serverKinds = keys`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/i18n/nextStepKinds.test.ts"]
    n1["frontend/src/i18n/resources.en.ts"]
    n2["frontend/src/i18n/resources.ru.ts"]
    n0 --> n1
    n0 --> n2
    click n0 "../modules/nextStepKinds.test.md"
    click n1 "../modules/resources.en.md"
    click n2 "../modules/resources.ru.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [resources.en](../modules/resources.en.md) |
| Outbound | [resources.ru](../modules/resources.ru.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |
