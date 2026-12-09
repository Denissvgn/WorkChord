# agent_dispatchability Module

**Path:** `backend/app/services/agent_dispatchability.py`

## Description

Which agent capacity rows a PM can dispatch work for: one rule for readiness and planning.

A capacity row is dispatchable when its profile has at least one agent actor that
the dispatcher would accept for execution work, judged on the durable conditions
the assignment command checks (``AgentWorkService.create_assignment``):

* the actor is bound to the row's profile (``AgentActor.profile_id``);
* it is enabled and its lifecycle is ``active``;
* its role and scopes authorize execution (``evaluate_actor_authorization``);
* it is a member of the dispatching team: for a PM bound to a team topology, a
  member of that same topology whose membership is not disabled. A reader bound
  to no team (an operator, a person, or a PM outside any team) judges against any
  team: an actor outside every team counts, and an actor bound to a team counts
  while that team and its membership are not disabled.

* while model-aware routing is enforced (the deployment's configured
  ``model_aware_routing_mode``), it also has an enabled model binding to an
  enabled catalog entry, which ``validate_assignment_selection`` requires.
  Without one the row's reason is ``no_model_binding``. In ``off`` and
  ``shadow`` modes a binding is reported (``has_enabled_model_binding``) but not
  required.

Runtime presence (a recent queue poll, a current acknowledgement, and the team
topology being runtime-ready, which decides whether the configured mode is the
effective one) is checked when work is dispatched and is NOT part of this rule:
a plan is made ahead of time. A dispatch can therefore still be refused for an
agent that is not running at that moment.

Only rows whose profile kind is ``agent`` need an agent. Person rows and hybrid
rows can be worked by a person and are never reported as undispatchable.

The rule reads actors, profiles and team memberships inside the server boundary,
whatever the reader may list itself: a project-scoped PM sees neither. Callers
decide what of the result to expose.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `internal_authority` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentTeamTopology`, `AgentTeamTopologyMember` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.services.agent_routing_policy` | `AssignmentIntent`, `evaluate_actor_authorization` |
| `app.services.agent_service` | `actor_scopes` |
| `dataclasses` | `dataclass` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Iterable` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/config.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/models/team_member.py"]
    n4["backend/app/services/agent_dispatchability.py"]
    n5["backend/app/services/agent_routing_policy.py"]
    n6["backend/app/services/agent_service.py"]
    n7["backend/app/services/capacity_service.py"]
    n8["backend/app/services/iteration_service.py"]
    n9["backend/app/services/quota_planning.py"]
    n10["backend/tests/test_agent_dispatchability.py"]
    n0 --> n1
    n0 --> n2
    n2 --> n3
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n5
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n9
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n7
    n8 --> n9
    n9 --> n0
    n9 --> n2
    n9 --> n3
    n9 --> n4
    n9 --> n7
    n9 --> n8
    n10 --> n0
    n10 --> n1
    n10 --> n2
    n10 --> n3
    n10 --> n4
    n10 --> n6
    n10 --> n8
    click n0 "../modules/app_authority.md"
    click n1 "../modules/config.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/team_member.md"
    click n4 "../modules/agent_dispatchability.md"
    click n5 "../modules/agent_routing_policy.md"
    click n6 "../modules/agent_service.md"
    click n7 "../modules/capacity_service.md"
    click n8 "../modules/iteration_service.md"
    click n9 "../modules/quota_planning.md"
    click n10 "../modules/test_agent_dispatchability.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [capacity_service](../modules/capacity_service.md) |
| Inbound | [iteration_service](../modules/iteration_service.md) |
| Inbound | [quota_planning](../modules/quota_planning.md) |
| Inbound | [test_agent_dispatchability](../modules/test_agent_dispatchability.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [agent_routing_policy](../modules/agent_routing_policy.md) |
| Outbound | [agent_service](../modules/agent_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DispatchTeam](../entities/DispatchTeam.md) | 78 | — | The team whose PM would dispatch: a topology, or any team when ``topology_id`` is None. |
| [ProfileDispatchability](../entities/ProfileDispatchability.md) | 89 | — | Whether work on one profile's rows can be dispatched, and to which actors. |
| [RowDispatchability](../entities/RowDispatchability.md) | 110 | — | One agent capacity row and whether its profile is dispatchable. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `requesting_dispatch_team` | *(async)* `(db: AsyncSession) -> DispatchTeam` | — | The team of the agent making this request, or any team for every other reader. |
| `_actor_reason` | `(actor, member_state: str \| None, topology_id: int \| None, topology_state: str \| None, team: DispatchTeam) -> str \| None` | — | — |
| `model_binding_required` | `() -> bool` | — | Whether dispatch requires a model binding: the configured model-aware routing mode is enforced. |
| `profile_dispatchability` | *(async)* `(db: AsyncSession, profile_ids: Iterable[int], *, team: DispatchTeam = ANY_TEAM, require_model_binding: bool \| None = None) -> dict[int, ProfileDispatchability]` | — | Judge each profile by the actors bound to it; every requested profile gets an entry. |
| `agent_row_dispatchability` | *(async)* `(db: AsyncSession, iteration_id: int, *, team: DispatchTeam = ANY_TEAM, team_member_ids: Iterable[int] \| None = None, require_model_binding: bool \| None = None) -> dict[int, RowDispatchability]` | — | Judge the iteration's agent capacity rows (profile kind ``agent``), keyed by row id. |
