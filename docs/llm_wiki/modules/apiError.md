# apiError Module

**Path:** `frontend/src/utils/apiError.ts`

## Description

_Auto-generated from `frontend/src/utils/apiError.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../types/gantt` | `CapacityIssue` | Declaration | erased |
| `../types/task` | `RefusalNextStep` | Declaration | erased |
| `./refusalSentences` | `reviewOnlyRefusalSentence` | — | compiler-dependent |
| `./sessionMode` | `isAgentAdminSessionMode` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ApiErrorKind`, `ApiFieldError`, `NormalizedApiError`, `getApiCapacityIssues`, `getApiErrorMessage`, `getApiErrorStatus`, `getApiFieldErrors`, `getApiNextStep`, `isEmptyReasonText`, `isGitHubReadsOff`, `normalizeApiError` |
| Constants | `REASON_CODES` |
| Module calls | `REASON_CODES = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/utils/apiError.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/apiError.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (116) |
| Outbound | `frontend` (5) |

> All 121 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ApiFieldError](../entities/ApiFieldError.md) | Interface | 9 | — | — |
| [NormalizedApiError](../entities/NormalizedApiError.md) | Interface | 14 | — | — |
| [ApiErrorShape](../entities/ApiErrorShape.md) | Interface | 25 | — | — |
| [ApiErrorKind](../entities/ApiErrorKind.md) | Type alias | 7 | `'response' \| 'network' \| 'unknown'` | — |
| [UnknownRecord](../entities/UnknownRecord.md) | Type alias | 34 | `Record<string, unknown>` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `isEmptyReasonText` | `(text: string) -> boolean` | — | Whether a server text is the command rules' refusal of an empty reason. It has no code of its own, so it is told by |
| `normalizeApiError` | `(error: unknown, fallback: string) -> NormalizedApiError` | — | — |
| `getApiErrorMessage` | `(error: unknown, fallback: string)` | — | — |
| `getApiNextStep` | `(error: unknown) -> RefusalNextStep \| null` | — | The next step a refusal names, from its structured envelope; null when it names none. |
| `isGitHubReadsOff` | `(error: unknown)` | — | Whether a read was refused before any request because the server is not set up to read GitHub. |
| `getApiCapacityIssues` | `(error: unknown) -> CapacityIssue[]` | — | The capacity issues a refused schedule names, from its structured envelope; empty when it names none. |
| `getApiErrorStatus` | `(error: unknown)` | — | — |
| `getApiFieldErrors` | `(error: unknown, fallback: string)` | — | — |
