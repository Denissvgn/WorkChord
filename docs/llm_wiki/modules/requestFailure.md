# requestFailure Module

**Path:** `frontend/src/features/agentTeamSetup/requestFailure.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/requestFailure.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./connectAgent` | `applyOutcomeUnknown` | — | compiler-dependent |
| `./manifest` | `ManifestDraftError` | — | compiler-dependent |
| `./manifestLocations` | `RuleItem` | Specifier | compiler-dependent |
| `./manifestLocations` | `ruleItems`, `ruleText` | — | compiler-dependent |
| `axios` | `axios` | — | compiler-dependent |
| `i18next` | `i18n`, `TFunction` | Declaration | erased |
| `react` | `useCallback` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `RequestFailure`, `codeLines`, `describeRequestFailure`, `describeRuleItems`, `useRequestFailure` |
| Constants | `R`, `KEY_SHAPE`, `KIND_ONLY`, `REFUSED_BEFORE_WORK` |
| Module calls | `KIND_ONLY = Set`, `REFUSED_BEFORE_WORK = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n1["frontend/src/components/team/AgentTeams.tsx"]
    n2["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n3["frontend/src/components/team/IdentityChangeRemedy.tsx"]
    n4["frontend/src/components/team/PMProjectOwnership.tsx"]
    n5["frontend/src/components/team/RequestFailureText.tsx"]
    n6["frontend/src/components/team/TeamRequestAdvice.test.tsx"]
    n7["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n8["frontend/src/features/agentTeamSetup/manifest.ts"]
    n9["frontend/src/features/agentTeamSetup/manifestLocations.ts"]
    n10["frontend/src/features/agentTeamSetup/requestFailure.test.ts"]
    n11["frontend/src/features/agentTeamSetup/requestFailure.ts"]
    n0 --> n4
    n0 --> n5
    n0 --> n7
    n0 --> n8
    n0 --> n9
    n0 --> n11
    n1 --> n0
    n1 --> n5
    n1 --> n11
    n2 --> n0
    n2 --> n4
    n2 --> n5
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n2 --> n11
    n3 --> n5
    n3 --> n11
    n4 --> n5
    n4 --> n11
    n5 --> n11
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n6 --> n11
    n7 --> n8
    n7 --> n9
    n10 --> n11
    n11 --> n7
    n11 --> n8
    n11 --> n9
    click n0 "../modules/AgentManifestWorkflow.md"
    click n1 "../modules/AgentTeams.md"
    click n2 "../modules/ConnectAgentSteps.md"
    click n3 "../modules/IdentityChangeRemedy.md"
    click n4 "../modules/PMProjectOwnership.md"
    click n5 "../modules/RequestFailureText.md"
    click n6 "../modules/TeamRequestAdvice.test.md"
    click n7 "../modules/connectAgent.md"
    click n8 "../modules/agentTeamSetup_manifest.md"
    click n9 "../modules/manifestLocations.md"
    click n10 "../modules/requestFailure.test.md"
    click n11 "../modules/requestFailure.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [AgentTeams](../modules/AgentTeams.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [IdentityChangeRemedy](../modules/IdentityChangeRemedy.md) |
| Inbound | [PMProjectOwnership](../modules/PMProjectOwnership.md) |
| Inbound | [RequestFailureText](../modules/RequestFailureText.md) |
| Inbound | [TeamRequestAdvice.test](../modules/TeamRequestAdvice.test.md) |
| Inbound | [requestFailure.test](../modules/requestFailure.test.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [agentTeamSetup_manifest](../modules/agentTeamSetup_manifest.md) |
| Outbound | [manifestLocations](../modules/manifestLocations.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [RequestFailure](../entities/RequestFailure.md) | Interface | 10 | — | What the page shows for a team request that failed. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `codeLines` | `(t: TFunction, i18n: I18n, code: string) -> string[] \| null` | — | The page's words for a server code: a request refusal or a blocker. Null when it has none. |
| `describeRuleItems` | `(t: TFunction, items: RuleItem[]) -> RequestFailure` | — | The sentences for the broken rules a server listed, with their codes. |
| `describeRequestFailure` | `(t: TFunction, i18n: I18n, error: unknown, write = false) -> RequestFailure` | — | `write` marks a request that changes something: when its answer is lost, the page says that the outcome is unknown. |
| `useRequestFailure` | `()` | — | — |
