# safeUrl Module

**Path:** `frontend/src/utils/safeUrl.ts`

## Description

_Auto-generated from `frontend/src/utils/safeUrl.ts`._

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `safeExternalHref`, `sourceLinkHref` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/requestSources/RequestSourceLinksPanel.tsx"]
    n1["frontend/src/components/tasks/TaskEvidenceHistory.tsx"]
    n2["frontend/src/components/tasks/TaskTimelinePanel.tsx"]
    n3["frontend/src/components/triage/TriageConvertSource.tsx"]
    n4["frontend/src/components/triage/TriageDetailPanel.tsx"]
    n5["frontend/src/pages/TriagePage.test.tsx"]
    n6["frontend/src/utils/safeUrl.ts"]
    n0 --> n6
    n1 --> n6
    n2 --> n0
    n2 --> n6
    n3 --> n4
    n3 --> n6
    n4 --> n0
    n4 --> n6
    n5 --> n6
    click n0 "../modules/RequestSourceLinksPanel.md"
    click n1 "../modules/TaskEvidenceHistory.md"
    click n2 "../modules/TaskTimelinePanel.md"
    click n3 "../modules/TriageConvertSource.md"
    click n4 "../modules/TriageDetailPanel.md"
    click n5 "../modules/TriagePage.test.md"
    click n6 "../modules/safeUrl.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [RequestSourceLinksPanel](../modules/RequestSourceLinksPanel.md) |
| Inbound | [TaskEvidenceHistory](../modules/TaskEvidenceHistory.md) |
| Inbound | [TaskTimelinePanel](../modules/TaskTimelinePanel.md) |
| Inbound | [TriageConvertSource](../modules/TriageConvertSource.md) |
| Inbound | [TriageDetailPanel](../modules/TriageDetailPanel.md) |
| Inbound | [TriagePage.test](../modules/TriagePage.test.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `safeExternalHref` | `(value?: string \| null) -> string \| undefined` | — | — |
| `sourceLinkHref` | `(value?: string \| null) -> string \| undefined` | — | An intake or task source link: a path inside this instance, or a safe http(s) address. |
