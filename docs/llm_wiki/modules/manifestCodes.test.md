# manifestCodes.test Module

**Path:** `frontend/src/features/agentTeamSetup/manifestCodes.test.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/manifestCodes.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/resources.en` | `englishResources` | — | compiler-dependent |
| `../../i18n/resources.ru` | `russianResources` | — | compiler-dependent |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `backendCodes`, `catalogues`, `schemaErrorCodes`, `refusalCodes`, `languages` |
| Module calls | `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/features/agentTeamSetup/manifestCodes.test.ts"]
    n1["frontend/src/i18n/resources.en.ts"]
    n2["frontend/src/i18n/resources.ru.ts"]
    n0 --> n1
    n0 --> n2
    click n0 "../modules/manifestCodes.test.md"
    click n1 "../modules/resources.en.md"
    click n2 "../modules/resources.ru.md"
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
| [CodeText](../entities/CodeText.md) | Type alias | 9 | `{ label?: unknown; recovery?: unknown }` | — |
| [Catalogue](../entities/Catalogue.md) | Type alias | 10 | `Record<string, CodeText>` | — |
| [SetupTexts](../entities/SetupTexts.md) | Type alias | 84 | `{ codes: Catalogue; refusals: Catalogue; requestFailure: Record<string, string>; schemaErrors: { rules: Record<string, string> } }` | — |
