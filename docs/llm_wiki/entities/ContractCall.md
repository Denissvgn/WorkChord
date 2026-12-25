# ContractCall

**Location:** `frontend/src/test/apiContract.ts:51`
**Kind:** Type alias
**Bases:** —
**Module:** [apiContract](../modules/apiContract.md)
**Target:**

```typescript
{
    method: string;
    /** As the API client receives it: relative to its `/api` base, with path values already encoded. */
    url: string;
    data?: unknown;
    params?: Record<string, unknown>;
    /** Headers the call itself sets; a header the route requires must be among them. */
    headers?: Record<string, unknown>;
}
```

## Description

_Auto-generated from `ContractCall` in `frontend/src/test/apiContract.ts`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ContractCall (frontend/src/test/apiContract.ts)"]
    n1["frontend/src/services/agentService.contract.test.ts"]
    n2["frontend/src/services/supplierQuotaService.contract.test.ts"]
    n3["frontend/src/services/teamService.contract.test.ts"]
    n4["frontend/src/test/apiContract.test.ts"]
    n5["callFromAxiosArgs (frontend/src/test/apiContract.ts)"]
    n6["callFromRequestConfig (frontend/src/test/apiContract.ts)"]
    n7["contractRoute (frontend/src/test/apiContract.ts)"]
    n8["contractViolations (frontend/src/test/apiContract.ts)"]
    n9["expectContractCall (frontend/src/test/apiContract.ts)"]
    n10["revisionContextViolations (frontend/src/test/apiContract.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/apiContract.md"
    click n1 "../modules/agentService.contract.test.md"
    click n2 "../modules/supplierQuotaService.contract.test.md"
    click n3 "../modules/teamService.contract.test.md"
    click n4 "../modules/apiContract.test.md"
    click n5 "../modules/apiContract.md"
    click n6 "../modules/apiContract.md"
    click n7 "../modules/apiContract.md"
    click n8 "../modules/apiContract.md"
    click n9 "../modules/apiContract.md"
    click n10 "../modules/apiContract.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [apiContract](../modules/apiContract.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agentService.contract.test` | import | [agentService.contract.test](../modules/agentService.contract.test.md) | — |
| `supplierQuotaService.contract.test` | import | [supplierQuotaService.contract.test](../modules/supplierQuotaService.contract.test.md) | — |
| `teamService.contract.test` | import | [teamService.contract.test](../modules/teamService.contract.test.md) | — |
| `apiContract.test` | import | [apiContract.test](../modules/apiContract.test.md) | — |
| `callFromAxiosArgs` | type_reference | [apiContract](../modules/apiContract.md) | — |
| `callFromRequestConfig` | type_reference | [apiContract](../modules/apiContract.md) | — |
| `contractRoute` | type_reference | [apiContract](../modules/apiContract.md) | — |
| `contractViolations` | type_reference | [apiContract](../modules/apiContract.md) | — |
| `expectContractCall` | type_reference | [apiContract](../modules/apiContract.md) | — |
| `revisionContextViolations` | type_reference | [apiContract](../modules/apiContract.md) | — |
