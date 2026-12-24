# MemberConnectionState

**Location:** `frontend/src/features/agentTeamSetup/connectAgent.ts:91`
**Kind:** Type alias
**Bases:** —
**Module:** [connectAgent](../modules/connectAgent.md)
**Target:**

```typescript
| 'unknown' | 'not_configured' | 'delivery_unconfirmed' | 'disabled' | 'identity_refused' | 'identity_stale' | 'awaiting_acknowledgement'
    | 'acknowledgement_stale' | 'awaiting_observation' | 'observation_stale' | 'connected'
```

## Description

The one reading of a team member's connection, in the order a person has to act on it:
- `unknown`: the team status does not include this member, so nothing is known.
- `not_configured`: declared in the topology, but the member was never created.
- `delivery_unconfirmed`: the member was created, but the server never confirmed that it wrote the member's key to
  the credential folder (delivery `uncertain` or still `pending`), so it cannot connect. Waiting, checking again
  or retrying cannot change that; only the operator's credential recovery in Advanced does.
- `disabled`: the server disabled the member, or its actor is not enabled after a current acknowledgement
  (a member waiting for its first acknowledgement is not enabled yet, so that alone is not disabled);
  its handoff cannot be resumed as it is.
- `identity_refused`: the server refused a runtime that returned another identity. That runtime holds this
  member's key, so the server does not count contact while the refusal stands; the member is not connected
  until the runtime with the current handoff acknowledges again, which clears the refusal.
- `identity_stale`: a runtime acknowledged with an earlier handoff identity.
- `awaiting_acknowledgement`: created, and no runtime has acknowledged its package.
- `acknowledgement_stale`: an acknowledgement exists but no longer matches the member.
- `awaiting_observation`: the current package is acknowledged, but the runtime was never seen.
- `observation_stale`: the current package is acknowledged, but the runtime was last seen longer
  ago than the topology's freshness limit.
- `connected`: the current package is acknowledged and the runtime was seen within that limit.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MemberConnectionState (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n1["frontend/src/components/team/ConnectionSteps.tsx"]
    n2["frontend/src/features/agentTeamSetup/waitingWork.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/connectAgent.md"
    click n1 "../modules/ConnectionSteps.md"
    click n2 "../modules/agentTeamSetup_waitingWork.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [connectAgent](../modules/connectAgent.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectionSteps` | import | [ConnectionSteps](../modules/ConnectionSteps.md) | — |
| `waitingWork` | import | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) | — |
