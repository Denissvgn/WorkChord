# apiContract.test Module

**Path:** `frontend/src/test/apiContract.test.ts`

## Description

_Auto-generated from `frontend/src/test/apiContract.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./apiContract` | `ApiContract`, `ContractCall`, `ContractName` | Specifier | compiler-dependent |
| `./apiContract` | `contractViolations`, `loadContract`, `revisionContextViolations`, `unsupportedConstructs` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `family`, `limits` |
| Module calls | `describe`, `describe`, `describe`, `describe`, `describe`, `describe.each<ContractName>(['admin-client-contract-v1', 'client-contract-v1'])` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/test/apiContract.test.ts"]
    n1["frontend/src/test/apiContract.ts"]
    n0 --> n1
    click n0 "../modules/apiContract.test.md"
    click n1 "../modules/apiContract.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [apiContract](../modules/apiContract.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Limit](../entities/Limit.md) | Type alias | 24 | `{ rule: string; schema: object; valid: unknown[]; invalid: [unknown, string][] }` | — |
