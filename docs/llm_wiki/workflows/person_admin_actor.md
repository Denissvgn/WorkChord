# person_admin_actor

**Entry point:** `agent._person_admin_actor`
**Modules involved:** [agent_service](../modules/agent_service.md), [models_agent](../modules/models_agent.md), [routers_agent](../modules/routers_agent.md), [time](../modules/time.md)

> Build a transient actor for a signed-in workspace admin acting in person.

It names the person's principal, so agent-service records keyed by the actor
(team-setup apply runs, for one) are attributed to that person, not the key.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `models_agent.AgentActor`
2. `agent_service.person_operator_name`
3. `time.utc_now`

## Touches

- [agent_service](../modules/agent_service.md)
- [models_agent](../modules/models_agent.md)
- [routers_agent](../modules/routers_agent.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent._person_admin_actor`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
