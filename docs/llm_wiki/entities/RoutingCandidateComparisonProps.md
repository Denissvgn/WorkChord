# RoutingCandidateComparisonProps

**Location:** `frontend/src/components/agent/RoutingCandidateComparison.tsx:18`
**Kind:** Interface
**Bases:** —
**Module:** [RoutingCandidateComparison](../modules/RoutingCandidateComparison.md)

## Description

_Auto-generated from `RoutingCandidateComparisonProps` in `frontend/src/components/agent/RoutingCandidateComparison.tsx`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `preview` | `AgentRoutingPreviewResponse` | Yes | — | — |
| `roster` | `AgentActorRosterItem[]` | Yes | — | — |
| `selectedCandidateKey` | `string \| null` | Yes | — | — |
| `onSelectCandidate` | `(candidate: AgentRoutingCandidate) => void` | Yes | — | — |
| `selectionDisabled` | `boolean` | No | — | — |
| `bindings` | `AgentModelBinding[]` | No | — | — |
| `bindingsReceivedAt` | `number` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RoutingCandidateComparisonProps (frontend/src/components/agent/RoutingCandidateComparison.tsx)"]
    n1["RoutingCandidateComparison (frontend/src/components/agent/RoutingCandidateComparison.tsx)"]
    n1 --> n0
    click n0 "../modules/RoutingCandidateComparison.md"
    click n1 "../modules/RoutingCandidateComparison.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [RoutingCandidateComparison](../modules/RoutingCandidateComparison.md) | 0 | `bindings`, `bindingsReceivedAt`, `onSelectCandidate`, `preview`, `roster`, `selectedCandidateKey`, `selectionDisabled` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `RoutingCandidateComparison` | type_reference | [RoutingCandidateComparison](../modules/RoutingCandidateComparison.md) | — |
