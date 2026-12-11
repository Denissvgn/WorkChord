# supplierQuotaService.contract.test Module

**Path:** `frontend/src/services/supplierQuotaService.contract.test.ts`

## Description

_Auto-generated from `frontend/src/services/supplierQuotaService.contract.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../test/apiContract` | `ContractCall` | Specifier | compiler-dependent |
| `../test/apiContract` | `callFromAxiosArgs`, `contractViolations`, `expectContractCall`, `loadContract` | — | compiler-dependent |
| `./iterationService` | `iterationService` | — | compiler-dependent |
| `./supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api`, `contract`, `supplierCases`, `modelTargetCases` |
| Module calls | `api = hoisted`, `mock`, `contract = loadContract`, `beforeEach`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/services/iterationService.ts"]
    n1["frontend/src/services/supplierQuotaService.contract.test.ts"]
    n2["frontend/src/services/supplierQuotaService.ts"]
    n3["frontend/src/test/apiContract.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    click n0 "../modules/iterationService.md"
    click n1 "../modules/supplierQuotaService.contract.test.md"
    click n2 "../modules/supplierQuotaService.md"
    click n3 "../modules/apiContract.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iterationService](../modules/iterationService.md) |
| Outbound | [supplierQuotaService](../modules/supplierQuotaService.md) |
| Outbound | [apiContract](../modules/apiContract.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Method](../entities/supplierQuotaService.contract.test_Method.md) | Type alias | 10 | `keyof typeof api` | — |
| [Case](../entities/supplierQuotaService.contract.test_Case.md) | Type alias | 25 | `{ name: string; send: () => Promise<unknown>; method: string; url: string }` | — |
