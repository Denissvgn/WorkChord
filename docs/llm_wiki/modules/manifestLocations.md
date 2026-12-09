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
| Exports | `EditorIssue`, `addManifestSection`, `fieldIssues`, `lineForExactPath`, `lineForPath`, `lineRange`, `pathIssue`, `syntaxIssue` |
| Constants | `SECTION_DEFAULTS`, `KEY_SHAPE` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n1["frontend/src/features/agentTeamSetup/manifestLocations.test.ts"]
    n2["frontend/src/features/agentTeamSetup/manifestLocations.ts"]
    n0 --> n2
    n1 --> n2
    click n0 "../modules/AgentManifestWorkflow.md"
    click n1 "../modules/manifestLocations.test.md"
    click n2 "../modules/manifestLocations.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [manifestLocations.test](../modules/manifestLocations.test.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [EditorIssue](../entities/EditorIssue.md) | Interface | 8 | — | Where things are in the manifest editor: the line of each JSON path, so a |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `lineForPath` | `(text: string, path: string) -> number \| null` | — | The line of a path, or of its nearest parent that exists in the text. |
| `lineForExactPath` | `(text: string, path: string) -> number \| null` | — | The line of a path only when the path itself is in the text (no parent fallback). |
| `addManifestSection` | `(text: string, path: string) -> string \| null` | — | Adds an empty section (for example `workers` or `controller.model_binding_keys`) |
| `syntaxIssue` | `(text: string, error: unknown) -> EditorIssue \| null` | — | A JSON syntax error with the line it happened on, when the browser reports a position. |
| `pathIssue` | `(text: string, message: string) -> EditorIssue` | — | The secret check names a JSON path such as `$.workers[0].token`. |
| `fieldIssues` | `(text: string, detail: unknown, t?: TFunction) -> EditorIssue[]` | — | FastAPI field errors: `loc` such as ["body", "manifest", "workers", 0, "role"]. With `t`, an item is worded in the |
| `lineRange` | `(text: string, line: number) -> [number, number]` | — | Character offsets of a 1-based line, to select it in a textarea. |
