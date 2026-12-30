# russianDatePunctuation.test Module

**Path:** `frontend/src/i18n/russianDatePunctuation.test.ts`

## Description

_Auto-generated from `frontend/src/i18n/russianDatePunctuation.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../test/datedText` | `findDoubledStops` | — | compiler-dependent |
| `../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `./i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `./resources.ru` | `russianResources` | — | compiler-dependent |
| `node:fs` | `readdirSync` | — | compiler-dependent |
| `node:path` | `join`, `relative`, `resolve` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `russian`, `root`, `TIMEOUT`, `HEAD` |
| Module calls | `russian = fromEntries`, `root = resolve`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/i18n/i18n.ts"]
    n1["frontend/src/i18n/resources.ru.ts"]
    n2["frontend/src/i18n/russianDatePunctuation.test.ts"]
    n3["frontend/src/test/datedText.ts"]
    n4["frontend/src/utils/formatDate.ts"]
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n4
    click n0 "../modules/i18n.md"
    click n1 "../modules/resources.ru.md"
    click n2 "../modules/russianDatePunctuation.test.md"
    click n3 "../modules/datedText.md"
    click n4 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [resources.ru](../modules/resources.ru.md) |
| Outbound | [datedText](../modules/datedText.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |
