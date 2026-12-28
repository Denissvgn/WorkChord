# RefusalDetails

**Location:** `frontend/src/utils/describeRefusal.ts:7`
**Kind:** Interface
**Bases:** —
**Module:** [describeRefusal](../modules/describeRefusal.md)

## Description

The server's own words, kept where support can read them when the page says something else.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `code` | `string \| null` | No | — | — |
| `message` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RefusalDetails (frontend/src/utils/describeRefusal.ts)"]
    n1["TechnicalDetails (frontend/src/components/common/TechnicalDetails.tsx)"]
    n2["frontend/src/components/tasks/GitHubReconciliationPanel.tsx"]
    n3["frontend/src/components/tasks/TaskTimelinePanel.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/describeRefusal.md"
    click n1 "../modules/TechnicalDetails.md"
    click n2 "../modules/GitHubReconciliationPanel.md"
    click n3 "../modules/TaskTimelinePanel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [describeRefusal](../modules/describeRefusal.md) | 0 | `code`, `message` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TechnicalDetails` | type_reference | [TechnicalDetails](../modules/TechnicalDetails.md) | — |
| `GitHubReconciliationPanel` | import | [GitHubReconciliationPanel](../modules/GitHubReconciliationPanel.md) | — |
| `TaskTimelinePanel` | import | [TaskTimelinePanel](../modules/TaskTimelinePanel.md) | — |
