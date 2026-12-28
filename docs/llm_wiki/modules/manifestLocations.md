# manifestLocations Module

**Path:** `frontend/src/features/agentTeamSetup/manifestLocations.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/manifestLocations.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `i18next` | `TFunction` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `EditorIssue`, `RuleItem`, `addManifestSection`, `fieldIssues`, `lineForExactPath`, `lineForPath`, `lineRange`, `pathIssue`, `ruleItems`, `ruleText`, `syntaxIssue` |
| Constants | `SECTION_DEFAULTS`, `KEY_SHAPE`, `NO_TEXT` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n2["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n3["frontend/src/features/agentTeamSetup/manifestLocations.test.ts"]
    n4["frontend/src/features/agentTeamSetup/manifestLocations.ts"]
    n5["frontend/src/features/agentTeamSetup/requestFailure.ts"]
    n0 --> n2
    n0 --> n4
    n0 --> n5
    n1 --> n0
    n1 --> n2
    n1 --> n4
    n1 --> n5
    n2 --> n4
    n3 --> n4
    n5 --> n2
    n5 --> n4
    click n0 "../modules/AgentManifestWorkflow.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/connectAgent.md"
    click n3 "../modules/manifestLocations.test.md"
    click n4 "../modules/manifestLocations.md"
    click n5 "../modules/requestFailure.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [connectAgent](../modules/connectAgent.md) |
| Inbound | [manifestLocations.test](../modules/manifestLocations.test.md) |
| Inbound | [requestFailure](../modules/requestFailure.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [EditorIssue](../entities/EditorIssue.md) | Interface | 8 | — | Where things are in the manifest editor: the line of each JSON path, so a |
| [RuleItem](../entities/RuleItem.md) | Interface | 157 | — | One broken rule as the server names it: in a 422 `detail`, a 400 `detail.errors` or a refused connection. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `lineForPath` | `(text: string, path: string) -> number \| null` | — | The line of a path, or of its nearest parent that exists in the text. |
| `lineForExactPath` | `(text: string, path: string) -> number \| null` | — | The line of a path only when the path itself is in the text (no parent fallback). |
| `addManifestSection` | `(text: string, path: string) -> string \| null` | — | Adds an empty section (for example `workers` or `controller.model_binding_keys`) |
| `syntaxIssue` | `(text: string, error: unknown) -> EditorIssue \| null` | — | A JSON syntax error with the line it happened on, when the browser reports a position. |
| `pathIssue` | `(text: string, message: string) -> EditorIssue` | — | The secret check names a JSON path such as `$.workers[0].token`. |
| `ruleItems` | `(list: unknown) -> RuleItem[]` | — | The items of a list of broken rules; `loc` such as ["body", "manifest", "workers", 0, "role"] becomes `workers[0].role`. |
| `ruleText` | `(t: TFunction, item: Pick<RuleItem, 'type' \| 'code' \| 'params' \| 'path'>) -> string \| null` | — | The sentence for one broken rule, from its stable code or its Pydantic type; null when this page has no text for it. |
| `fieldIssues` | `(text: string, detail: unknown, t?: TFunction) -> EditorIssue[]` | — | FastAPI field errors, worded in the interface language and placed on the line of their path. A rule the page does not |
| `lineRange` | `(text: string, line: number) -> [number, number]` | — | Character offsets of a 1-based line, to select it in a textarea. |
