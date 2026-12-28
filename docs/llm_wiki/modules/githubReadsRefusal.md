# githubReadsRefusal Module

**Path:** `frontend/src/test/githubReadsRefusal.ts`

## Description

_Auto-generated from `frontend/src/test/githubReadsRefusal.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `githubReadsRefusal` |
| Constants | `kinds` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/GitHubReconciliationPanel.test.tsx"]
    n1["frontend/src/components/tasks/TaskTimelinePanel.test.tsx"]
    n2["frontend/src/test/githubReadsRefusal.ts"]
    n0 --> n2
    n1 --> n2
    click n0 "../modules/GitHubReconciliationPanel.test.md"
    click n1 "../modules/TaskTimelinePanel.test.md"
    click n2 "../modules/githubReadsRefusal.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [GitHubReconciliationPanel.test](../modules/GitHubReconciliationPanel.test.md) |
| Inbound | [TaskTimelinePanel.test](../modules/TaskTimelinePanel.test.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `githubReadsRefusal` | `(cause: 'not_configured' \| 'demo')` | — | The error a read of GitHub gets where the server is not set up for it, with the server's own next step. |
