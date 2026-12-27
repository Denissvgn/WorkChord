# modelRouting Module

**Path:** `frontend/src/utils/modelRouting.ts`

## Description

_Auto-generated from `frontend/src/utils/modelRouting.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/agent` | `AgentCommandMetadata`, `TaskDifficultyAxes`, `TaskDifficultyBand`, `TaskReviewMode` | Declaration | erased |
| `./agentReason` | `agentReasonProblem`, `agentReasonText` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ASSESSMENT_REASON_CODES`, `AssessmentReasonCode`, `MODEL_AWARE_ROUTING_FEATURE`, `createAgentCommandMetadata`, `createBodyReasonCommandMetadata`, `deriveDifficultyBand`, `formatRoutingCode`, `minimumReviewMode`, `parseRoutingTags`, `reviewModeMeets`, `toAgentAuditRationale` |
| Constants | `MODEL_AWARE_ROUTING_FEATURE`, `ASSESSMENT_REASON_CODES`, `ADVANCED_REASON_CODES`, `INDEPENDENT_REASON_CODES`, `STANDARD_REVIEW_REASON_CODES`, `REVIEW_ORDER`, `AGENT_AUDIT_RATIONALE_FALLBACK` |
| Module calls | `ADVANCED_REASON_CODES = Set`, `INDEPENDENT_REASON_CODES = Set`, `STANDARD_REVIEW_REASON_CODES = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/utils/modelRouting.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/modelRouting.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (10) |
| Outbound | `frontend` (2) |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AssessmentReasonCode](../entities/modelRouting_AssessmentReasonCode.md) | Type alias | 26 | `typeof ASSESSMENT_REASON_CODES[number]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `deriveDifficultyBand` | `(axes: TaskDifficultyAxes, reasonCodes: readonly string[]) -> TaskDifficultyBand` | — | — |
| `minimumReviewMode` | `(axes: TaskDifficultyAxes, reasonCodes: readonly string[]) -> TaskReviewMode` | — | — |
| `reviewModeMeets` | `(actual: TaskReviewMode, minimum: TaskReviewMode)` | — | — |
| `parseRoutingTags` | `(value: string)` | — | — |
| `formatRoutingCode` | `(value: string)` | — | — |
| `toAgentAuditRationale` | `(rationale: string)` | — | The header text for a typed reason: whole, as typed, on one line; a text with nothing left points to the body. |
| `createAgentCommandMetadata` | `(rationale: string) -> AgentCommandMetadata` | — | — |
| `createBodyReasonCommandMetadata` | `(rationale: string) -> AgentCommandMetadata` | — | For a reason that the request body carries too (routing assessment and dispatch), where the body takes longer texts: |
