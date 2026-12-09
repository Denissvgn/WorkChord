# apiContract Module

**Path:** `frontend/src/test/apiContract.ts`

## Description

_Auto-generated from `frontend/src/test/apiContract.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ApiContract`, `ContractCall`, `ContractName`, `callFromAxiosArgs`, `contractViolations`, `expectContractCall`, `loadContract` |
| Constants | `API_BASE`, `BODY_METHODS` |
| Module calls | `BODY_METHODS = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/services/agentService.contract.test.ts"]
    n1["frontend/src/services/supplierQuotaService.contract.test.ts"]
    n2["frontend/src/services/teamService.contract.test.ts"]
    n3["frontend/src/test/apiContract.ts"]
    n0 --> n3
    n1 --> n3
    n2 --> n3
    click n0 "../modules/agentService.contract.test.md"
    click n1 "../modules/supplierQuotaService.contract.test.md"
    click n2 "../modules/teamService.contract.test.md"
    click n3 "../modules/apiContract.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [agentService.contract.test](../modules/agentService.contract.test.md) |
| Inbound | [supplierQuotaService.contract.test](../modules/supplierQuotaService.contract.test.md) |
| Inbound | [teamService.contract.test](../modules/teamService.contract.test.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Schema](../entities/Schema.md) | Type alias | 12 | <pre><code>&#123;&#10;    &#36;ref&#63;&#58; string&#59;&#10;    type&#63;&#58; string&#59;&#10;    enum&#63;&#58; unknown&#91;&#93;&#59;&#10;    anyOf&#63;&#58; Schema&#91;&#93;&#59;&#10;    oneOf&#63;&#58; Schema&#91;&#93;&#59;&#10;    allOf&#63;&#58; Schema&#91;&#93;&#59;&#10;    properties&#63;&#58; Record&#60;string&#44; Schema&#62;&#59;&#10;    required&#63;&#58; string&#91;&#93;&#59;&#10;    additionalProperties&#63;&#58; boolean &#124; Schema&#59;&#10;    items&#63;&#58; Schema&#59;&#10;&#125;</code></pre> | Checks a request the API client sends against a client contract that the backend exports |
| [Parameter](../entities/Parameter.md) | Type alias | 24 | `{ name: string; in: 'path' \| 'query' \| 'header' \| 'cookie'; required?: boolean; schema?: Schema }` | — |
| [Operation](../entities/Operation.md) | Type alias | 25 | <pre><code>&#123;&#10;    parameters&#63;&#58; Parameter&#91;&#93;&#59;&#10;    requestBody&#63;&#58; &#123; required&#63;&#58; boolean&#59; content&#63;&#58; Record&#60;string&#44; &#123; schema&#63;&#58; Schema &#125;&#62; &#125;&#59;&#10;&#125;</code></pre> | — |
| [ApiContract](../entities/ApiContract.md) | Type alias | 29 | <pre><code>&#123;&#10;    paths&#58; Record&#60;string&#44; Record&#60;string&#44; Operation&#62;&#62;&#59;&#10;    components&#58; &#123; schemas&#58; Record&#60;string&#44; Schema&#62; &#125;&#59;&#10;&#125;</code></pre> | — |
| [ContractName](../entities/ContractName.md) | Type alias | 33 | `'client-contract-v1' \| 'admin-client-contract-v1'` | — |
| [ContractCall](../entities/ContractCall.md) | Type alias | 34 | <pre><code>&#123;&#10;    method&#58; string&#59;&#10;    &#47;&#42;&#42; As the API client receives it&#58; relative to its &#96;&#47;api&#96; base&#44; with path values already encoded&#46; &#42;&#47;&#10;    url&#58; string&#59;&#10;    data&#63;&#58; unknown&#59;&#10;    params&#63;&#58; Record&#60;string&#44; unknown&#62;&#59;&#10;    &#47;&#42;&#42; Headers the call itself sets&#59; a header the route requires must be among them&#46; &#42;&#47;&#10;    headers&#63;&#58; Record&#60;string&#44; unknown&#62;&#59;&#10;&#125;</code></pre> | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `loadContract` | `(name: ContractName) -> ApiContract` | — | — |
| `callFromAxiosArgs` | `(method: string, args: unknown[]) -> ContractCall` | — | The call a mocked axios instance received: `get`/`delete` take `(url, config)`, `post`/`put`/`patch` |
| `contractViolations` | `(contract: ApiContract, call: ContractCall) -> string[]` | — | Every way the call departs from the contract; empty when it conforms. |
| `expectContractCall` | `(contract: ApiContract, call: ContractCall)` | — | Throws with every violation, so a test names exactly what the call got wrong. |
