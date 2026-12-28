# apiContract Module

**Path:** `frontend/src/test/apiContract.ts`

## Description

_Auto-generated from `frontend/src/test/apiContract.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `axios` | `InternalAxiosRequestConfig` | Declaration | erased |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ApiContract`, `ContractCall`, `ContractName`, `RevisionContextPlace`, `callFromAxiosArgs`, `callFromRequestConfig`, `contractRoute`, `contractViolations`, `expectContractCall`, `loadContract`, `revisionContextViolations`, `unsupportedConstructs` |
| Constants | `API_BASE`, `BODY_METHODS`, `BOUND_KEYWORDS`, `ENFORCED_KEYWORDS`, `ANNOTATION_KEYWORDS`, `TYPES`, `FORMATS`, `UNSUPPORTED` |
| Module calls | `BODY_METHODS = Set`, `ENFORCED_KEYWORDS = Set`, `ANNOTATION_KEYWORDS = Set`, `TYPES = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n1["frontend/src/services/agentService.contract.test.ts"]
    n2["frontend/src/services/ganttService.test.ts"]
    n3["frontend/src/services/supplierQuotaService.contract.test.ts"]
    n4["frontend/src/services/teamService.contract.test.ts"]
    n5["frontend/src/test/apiContract.test.ts"]
    n6["frontend/src/test/apiContract.ts"]
    n0 --> n6
    n1 --> n6
    n2 --> n6
    n3 --> n6
    n4 --> n6
    n5 --> n6
    click n0 "../modules/QuotaReading.test.md"
    click n1 "../modules/agentService.contract.test.md"
    click n2 "../modules/ganttService.test.md"
    click n3 "../modules/supplierQuotaService.contract.test.md"
    click n4 "../modules/teamService.contract.test.md"
    click n5 "../modules/apiContract.test.md"
    click n6 "../modules/apiContract.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaReading.test](../modules/QuotaReading.test.md) |
| Inbound | [agentService.contract.test](../modules/agentService.contract.test.md) |
| Inbound | [ganttService.test](../modules/ganttService.test.md) |
| Inbound | [supplierQuotaService.contract.test](../modules/supplierQuotaService.contract.test.md) |
| Inbound | [teamService.contract.test](../modules/teamService.contract.test.md) |
| Inbound | [apiContract.test](../modules/apiContract.test.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Schema](../entities/Schema.md) | Type alias | 17 | <pre><code>&#123;&#10;    &#36;ref&#63;&#58; string&#59;&#10;    type&#63;&#58; string&#59;&#10;    enum&#63;&#58; unknown&#91;&#93;&#59;&#10;    const&#63;&#58; unknown&#59;&#10;    anyOf&#63;&#58; Schema&#91;&#93;&#59;&#10;    allOf&#63;&#58; Schema&#91;&#93;&#59;&#10;    properties&#63;&#58; Record&#60;string&#44; Schema&#62;&#59;&#10;    required&#63;&#58; string&#91;&#93;&#59;&#10;    additionalProperties&#63;&#58; boolean &#124; Schema&#59;&#10;    items&#63;&#58; Schema&#59;&#10;    format&#63;&#58; string&#59;&#10;    pattern&#63;&#58; string&#59;&#10;    minLength&#63;&#58; number&#59;&#10;    maxLength&#63;&#58; number&#59;&#10;    minimum&#63;&#58; number&#59;&#10;    maximum&#63;&#58; number&#59;&#10;    exclusiveMinimum&#63;&#58; number&#59;&#10;    exclusiveMaximum&#63;&#58; number&#59;&#10;    minItems&#63;&#58; number&#59;&#10;    maxItems&#63;&#58; number&#59;&#10;    minProperties&#63;&#58; number&#59;&#10;    maxProperties&#63;&#58; number&#59;&#10;&#125;</code></pre> | Checks a request the API client sends against a client contract that the backend exports |
| [Parameter](../entities/Parameter.md) | Type alias | 41 | `{ name: string; in: 'path' \| 'query' \| 'header' \| 'cookie'; required?: boolean; schema?: Schema }` | — |
| [Operation](../entities/Operation.md) | Type alias | 42 | <pre><code>&#123;&#10;    parameters&#63;&#58; Parameter&#91;&#93;&#59;&#10;    requestBody&#63;&#58; &#123; required&#63;&#58; boolean&#59; content&#63;&#58; Record&#60;string&#44; &#123; schema&#63;&#58; Schema &#125;&#62; &#125;&#59;&#10;&#125;</code></pre> | — |
| [ApiContract](../entities/ApiContract.md) | Type alias | 46 | <pre><code>&#123;&#10;    paths&#58; Record&#60;string&#44; Record&#60;string&#44; Operation&#62;&#62;&#59;&#10;    components&#58; &#123; schemas&#58; Record&#60;string&#44; Schema&#62; &#125;&#59;&#10;&#125;</code></pre> | — |
| [ContractName](../entities/ContractName.md) | Type alias | 50 | `'client-contract-v1' \| 'admin-client-contract-v1'` | — |
| [ContractCall](../entities/ContractCall.md) | Type alias | 51 | <pre><code>&#123;&#10;    method&#58; string&#59;&#10;    &#47;&#42;&#42; As the API client receives it&#58; relative to its &#96;&#47;api&#96; base&#44; with path values already encoded&#46; &#42;&#47;&#10;    url&#58; string&#59;&#10;    data&#63;&#58; unknown&#59;&#10;    params&#63;&#58; Record&#60;string&#44; unknown&#62;&#59;&#10;    &#47;&#42;&#42; Headers the call itself sets&#59; a header the route requires must be among them&#46; &#42;&#47;&#10;    headers&#63;&#58; Record&#60;string&#44; unknown&#62;&#59;&#10;&#125;</code></pre> | — |
| [RevisionContextPlace](../entities/RevisionContextPlace.md) | Type alias | 356 | `'header' \| 'header or body' \| 'body' \| 'none'` | Where an operation takes the observed planning revisions of a write, as its description says. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `loadContract` | `(name: ContractName) -> ApiContract` | — | — |
| `callFromAxiosArgs` | `(method: string, args: unknown[]) -> ContractCall` | — | The call a mocked axios instance received: `get`/`delete` take `(url, config)`, `post`/`put`/`patch` |
| `callFromRequestConfig` | `(config: InternalAxiosRequestConfig) -> ContractCall` | — | The request as the transport of the real API client receives it: the headers after every interceptor and |
| `contractRoute` | `(contract: ApiContract, call: ContractCall)` | — | The operation a call reaches, as `method /api/path/{template}`. |
| `unsupportedConstructs` | `(contract: ApiContract) -> string[]` | — | Every construct in the requests of a contract that this check cannot enforce, by operation or schema. |
| `revisionContextViolations` | `(call: ContractCall, place: RevisionContextPlace) -> string[]` | — | A write that has to say which planning revisions it observed, and sends none. The contracts declare the |
| `contractViolations` | `(contract: ApiContract, call: ContractCall) -> string[]` | — | Every way the call departs from the contract; empty when it conforms. |
| `expectContractCall` | `(contract: ApiContract, call: ContractCall)` | — | Throws with every violation, so a test names exactly what the call got wrong. |
