# TriagePage.test Module

**Path:** `frontend/src/pages/TriagePage.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/TriagePage.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/tasks/TaskForm` | `TaskForm` | — | compiler-dependent |
| `../components/triage/ConvertTriageDrawer` | `ConvertTriageDrawer` | — | compiler-dependent |
| `../components/triage/TriageActionModal` | `TriageActionModal` | — | compiler-dependent |
| `../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../test/pageChrome` | `expectPageChrome` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../types/iteration` | `Iteration` | Declaration | erased |
| `../types/project` | `Project` | Declaration | erased |
| `../types/triage` | `TriageItem` | Declaration | erased |
| `../utils/safeUrl` | `sourceLinkHref` | — | compiler-dependent |
| `./TriagePage` | `TriagePage` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `node:fs` | `readdirSync`, `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api`, `project`, `iteration`, `item`, `secondItem` |
| Module calls | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/pages/TriagePage.test.tsx"]
    n1 --> n0
    click n1 "../modules/TriagePage.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
