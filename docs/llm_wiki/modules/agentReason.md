# agentReason Module

**Path:** `frontend/src/utils/agentReason.ts`

## Description

/**
 * The reason of an agent command: what its header carries, how it travels, and which typed texts the page refuses.
 *
 * A header value travels as Latin-1. A reason of printable ASCII goes in `X-Agent-Rationale` as it is. Any other reason
 * goes in `X-Agent-Rationale-Base64`, as base64url of its UTF-8 bytes without padding, with an empty
 * `X-Agent-Rationale` beside it, so that a server without the second header refuses instead of storing the encoded text.
 */

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AGENT_REASON_MAX_LENGTH`, `AgentReasonProblem`, `agentReasonHeaders`, `agentReasonProblem`, `agentReasonText`, `generatedAgentReason` |
| Constants | `AGENT_REASON_MAX_LENGTH`, `LINE_BREAKS_AND_CONTROLS`, `BIDI_CONTROLS`, `PRINTABLE_ASCII` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n1["frontend/src/hooks/useAgentReasonRefusal.ts"]
    n2["frontend/src/services/agentService.ts"]
    n3["frontend/src/utils/agentReason.test.ts"]
    n4["frontend/src/utils/agentReason.ts"]
    n5["frontend/src/utils/modelRouting.ts"]
    n0 --> n2
    n0 --> n4
    n0 --> n5
    n1 --> n4
    n2 --> n4
    n3 --> n4
    n5 --> n4
    click n0 "../modules/ConnectAgentSteps.md"
    click n1 "../modules/useAgentReasonRefusal.md"
    click n2 "../modules/agentService.md"
    click n3 "../modules/agentReason.test.md"
    click n4 "../modules/agentReason.md"
    click n5 "../modules/modelRouting.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [useAgentReasonRefusal](../modules/useAgentReasonRefusal.md) |
| Inbound | [agentService](../modules/agentService.md) |
| Inbound | [agentReason.test](../modules/agentReason.test.md) |
| Inbound | [modelRouting](../modules/modelRouting.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AgentReasonProblem](../entities/AgentReasonProblem.md) | Type alias | 22 | `'tooLong' \| 'bidiControl'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `agentReasonText` | `(text: string) -> string` | — | A typed text as the reason header carries it. Spaces, letters and their composition are kept as typed. |
| `agentReasonProblem` | `(text: string) -> AgentReasonProblem \| null` | — | Why the header cannot carry a typed text, or null when it can. |
| `generatedAgentReason` | `(sentence: string) -> string` | — | A sentence the page writes itself: a name in it may hold a bidirectional control that nobody can edit there. |
| `agentReasonHeaders` | `(reason: string) -> Record<string, string>` | — | The headers that carry a reason. |
