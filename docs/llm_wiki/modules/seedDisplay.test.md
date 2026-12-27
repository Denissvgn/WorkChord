# seedDisplay.test Module

**Path:** `frontend/src/i18n/seedDisplay.test.ts`

## Description

_Auto-generated from `frontend/src/i18n/seedDisplay.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/label` | `LabelGroupBrief` | Declaration | erased |
| `../types/savedView` | `SavedView` | Declaration | erased |
| `../types/template` | `WorkTemplate` | Declaration | erased |
| `./i18n` | `changeAppLanguage` | — | compiler-dependent |
| `./resources.en` | `englishResources` | — | compiler-dependent |
| `./resources.ru` | `russianResources` | — | compiler-dependent |
| `./seedDisplay` | `githubRuleBaselines`, `labelBaselines`, `labelDescriptionBaselines`, `labelDisplay`, `labelGroupBaselines`, `labelGroupDisplay`, `retiredSavedViewDescriptions`, `savedViewBaselines`, `savedViewDisplay`, `templateBaselines`, `templateDisplay` | — | compiler-dependent |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `vitest` | `afterEach`, `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `LATIN_WORD_ALLOW_LIST`, `english`, `russian` |
| Module calls | `LATIN_WORD_ALLOW_LIST = Set`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/i18n/i18n.ts"]
    n1["frontend/src/i18n/resources.en.ts"]
    n2["frontend/src/i18n/resources.ru.ts"]
    n3["frontend/src/i18n/seedDisplay.test.ts"]
    n4["frontend/src/i18n/seedDisplay.ts"]
    n5["frontend/src/types/label.ts"]
    n6["frontend/src/types/savedView.ts"]
    n7["frontend/src/types/template.ts"]
    n0 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n4 --> n0
    n4 --> n5
    n4 --> n6
    n4 --> n7
    click n0 "../modules/i18n.md"
    click n1 "../modules/resources.en.md"
    click n2 "../modules/resources.ru.md"
    click n3 "../modules/seedDisplay.test.md"
    click n4 "../modules/seedDisplay.md"
    click n5 "../modules/types_label.md"
    click n6 "../modules/savedView.md"
    click n7 "../modules/types_template.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [resources.en](../modules/resources.en.md) |
| Outbound | [resources.ru](../modules/resources.ru.md) |
| Outbound | [seedDisplay](../modules/seedDisplay.md) |
| Outbound | [types_label](../modules/types_label.md) |
| Outbound | [savedView](../modules/savedView.md) |
| Outbound | [types_template](../modules/types_template.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [SeedTemplateText](../entities/SeedTemplateText.md) | Type alias | 23 | `Pick<WorkTemplate, 'name' \| 'description' \| 'default_title' \| 'default_description' \| 'default_checklist'>` | — |
