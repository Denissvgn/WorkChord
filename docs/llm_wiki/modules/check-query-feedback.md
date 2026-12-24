# check-query-feedback Module

**Path:** `frontend/scripts/check-query-feedback.mjs`

## Description

_Auto-generated from `frontend/scripts/check-query-feedback.mjs`._

## Imports

| Source | Symbols |
|--------|---------|
| `node:crypto` | `crypto` |
| `node:fs` | `fs` |
| `node:path` | `path` |
| `node:url` | `fileURLToPath`, `pathToFileURL` |
| `typescript` | `ts` |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `baselineEntry`, `checkQueryFeedback`, `findHookCalls`, `formatChanges`, `loadBaseline`, `saveBaseline`, `updateBaseline`, `validateNewHookAnnotations` |
| Constants | `HOOK_KINDS`, `defaultBaselinePath`, `MAX_CALL_TEXT`, `isMain` |
| Module calls | `HOOK_KINDS = Map`, `defaultBaselinePath = join` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/scripts/check-query-feedback.mjs"]
    n1["frontend/scripts/check-query-feedback.test.mjs"]
    n1 --> n0
    click n0 "../modules/check-query-feedback.md"
    click n1 "../modules/check-query-feedback.test.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [check-query-feedback.test](../modules/check-query-feedback.test.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `findHookCalls` | `(source, fileName = 'source.tsx')` | — | Locate React Query hooks through the TypeScript AST so generics, multiline |
| `loadBaseline` | `(baselinePath = defaultBaselinePath)` | — | The reviewed baseline lives in query-feedback-baseline.json. Each file entry |
| `saveBaseline` | `(files, baselinePath = defaultBaselinePath)` | — | — |
| `validateNewHookAnnotations` | `(source)` | — | — |
| `baselineEntry` | `(calls)` | — | — |
| `checkQueryFeedback` | `(root, baseline = loadBaseline())` | — | — |
| `updateBaseline` | `(root, baseline = loadBaseline())` | — | Recompute the baseline entries of reviewed files whose hooks changed and |
| `formatChanges` | `(changes)` | — | — |
