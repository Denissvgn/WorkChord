# datedText Module

**Path:** `frontend/src/test/datedText.ts`

## Description

/**
 * Finds Russian texts that double a full stop after a date. A short date ends in "г.", so a text must not put
 * its own stop straight after one. The source says which placeholders receive dates: every translation call is
 * followed back through variables, helper returns, spreads, parameters and JSX props to a date formatter, and
 * a formatter counts when what it writes in Russian really ends with a stop. Nothing is listed by hand.
 */

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../utils/formatDate` | `formatters` | — | compiler-dependent |
| `date-fns` | `format` | — | compiler-dependent |
| `date-fns/locale` | `ru` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `typescript` | `ts` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DatedTextReport`, `findDoubledStops` |
| Constants | `STOP`, `MONTHS` |
| Module calls | `MONTHS = from` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/i18n/russianDatePunctuation.test.ts"]
    n1["frontend/src/test/datedText.ts"]
    n2["frontend/src/utils/formatDate.ts"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    click n0 "../modules/russianDatePunctuation.test.md"
    click n1 "../modules/datedText.md"
    click n2 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [russianDatePunctuation.test](../modules/russianDatePunctuation.test.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [DatedTextReport](../entities/DatedTextReport.md) | Interface | 56 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `findDoubledStops` | `(roots: string[], texts: Record<string, string>, planted: Record<string, string> = {}) -> DatedTextReport` | — | Reads `roots` (paths below `src`) and their imports; `planted` adds in-memory sources for the check's own tests. |
