# TaskOwnerAcceptance Module

**Path:** `frontend/src/components/tasks/TaskOwnerAcceptance.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskOwnerAcceptance.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/mutationFeedback` | `MutationFeedbackMeta` | Declaration | erased |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskActionAvailability` | Declaration | erased |
| `../../utils/apiError` | `getApiNextStep` | — | compiler-dependent |
| `../../utils/describeRefusal` | `describeBlocker`, `describeRefusal` | — | compiler-dependent |
| `../../utils/refusalSentences` | `mergeSentences`, `nextStepText` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/TechnicalDetails` | `TechnicalDetails` | — | compiler-dependent |
| `./RefusalNextStepNote` | `RefusalNextStepNote` | — | compiler-dependent |
| `./closedAcceptance` | `completedProgress` | — | compiler-dependent |
| `./useDraftDismissal` | `useActiveMount` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation` | — | compiler-dependent |
| `react` | `Ref` | Specifier | compiler-dependent |
| `react` | `useId`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `OWN_WORK_STEP`, `TaskOwnerAcceptance`, `VERIFIED_PUBLISHER_CODE` |
| Constants | `VERIFIED_PUBLISHER_CODE`, `OWN_WORK_STEP`, `EVIDENCE_CODES` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/TaskOwnerAcceptance.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/TaskOwnerAcceptance.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (1) |
| Outbound | `frontend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskOwnerAcceptance` | <pre><code>&#40;&#123; task&#44; disabled&#44; disabledReasons &#61; &#91;&#93;&#44; ownWork&#44; sectionRef&#44; onPending&#44; onUpdated&#44; onReload &#125;&#58; &#123;&#10;    task&#58; Task&#59; disabled&#58; boolean&#59; &#47;&#42;&#42; Why the action is disabled for a reason outside this form&#44; such as unsaved progress&#46; &#42;&#47; disabledReasons&#63;&#58; string&#91;&#93;&#59;&#10;    &#47;&#42;&#42; Set for the owner&#39;s own work&#58; whether the server would accept it now&#44; and what is missing&#46; &#42;&#47;&#10;    ownWork&#63;&#58; TaskActionAvailability&#59;&#10;    sectionRef&#63;&#58; Ref&#60;HTMLElement&#62;&#59; onPending&#58; &#40;pending&#58; boolean&#41; &#61;&#62; void&#59; onUpdated&#58; &#40;task&#58; Task&#41; &#61;&#62; void&#59; onReload&#63;&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Accepting resolved work as an owner: while the different-publisher policy stays on, or, with `ownWork`, |
