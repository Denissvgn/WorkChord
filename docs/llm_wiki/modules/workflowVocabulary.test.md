# workflowVocabulary.test Module

**Path:** `frontend/src/i18n/workflowVocabulary.test.ts`

## Description

_Auto-generated from `frontend/src/i18n/workflowVocabulary.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./resources.en` | `englishResources` | — | compiler-dependent |
| `./resources.ru` | `russianResources` | — | compiler-dependent |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `vocabulary`, `workflowSteps`, `LABEL_KEYS`, `catalogs` |
| Module calls | `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/i18n/resources.en.ts"]
    n1["frontend/src/i18n/resources.ru.ts"]
    n2["frontend/src/i18n/workflowVocabulary.test.ts"]
    n2 --> n0
    n2 --> n1
    click n0 "../modules/resources.en.md"
    click n1 "../modules/resources.ru.md"
    click n2 "../modules/workflowVocabulary.test.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [resources.en](../modules/resources.en.md) |
| Outbound | [resources.ru](../modules/resources.ru.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Localized](../entities/workflowVocabulary.test_Localized.md) | Type alias | 9 | `{ en: string; ru: string }` | — |
| [Entry](../entities/workflowVocabulary.test_Entry.md) | Type alias | 10 | `{ id: string; name: Localized \| string; group?: Localized; description?: Localized }` | — |
| [Vocabulary](../entities/workflowVocabulary.test_Vocabulary.md) | Type alias | 11 | `Record<'destinations' \| 'checkpoints' \| 'terms' \| 'roles' \| 'task_states' \| 'actions' \| 'queues' \| 'triage_dispositions' \| 'pipeline_stages', Entry[]>` | — |
| [WorkflowStep](../entities/workflowVocabulary.test_WorkflowStep.md) | Type alias | 18 | `{ id: string; name: string; name_ru?: string }` | — |
