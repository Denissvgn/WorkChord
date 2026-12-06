# copyText Module

**Path:** `frontend/src/utils/copyText.ts`

## Description

Copies text to the clipboard: the asynchronous clipboard API first, then a hidden selection-based copy that restores focus. It returns whether the copy succeeded so callers (such as `CopyableBlock`) can report the result.

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `copyText` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/planning/PlanShareSection.tsx"]
    n1["frontend/src/components/team/ConnectionSteps.test.tsx"]
    n2["frontend/src/components/team/CopyableBlock.tsx"]
    n3["frontend/src/pages/PlanSharePage.tsx"]
    n4["frontend/src/utils/copyText.test.ts"]
    n5["frontend/src/utils/copyText.ts"]
    n0 --> n5
    n1 --> n5
    n2 --> n5
    n3 --> n5
    n4 --> n5
    click n0 "../modules/PlanShareSection.md"
    click n1 "../modules/ConnectionSteps.test.md"
    click n2 "../modules/CopyableBlock.md"
    click n3 "../modules/PlanSharePage.md"
    click n4 "../modules/copyText.test.md"
    click n5 "../modules/copyText.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanShareSection](../modules/PlanShareSection.md) |
| Inbound | [ConnectionSteps.test](../modules/ConnectionSteps.test.md) |
| Inbound | [CopyableBlock](../modules/CopyableBlock.md) |
| Inbound | [PlanSharePage](../modules/PlanSharePage.md) |
| Inbound | [copyText.test](../modules/copyText.test.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `copyText` | *(async)* `(value: string) -> Promise<boolean>` | — | — |
