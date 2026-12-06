"""Which agent capacity rows a PM can dispatch work for: one rule for readiness and planning.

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
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.authority import internal_authority
from app.models.agent import (
    AgentActor,
    AgentModelBinding,
    AgentModelCatalogEntry,
    AgentTeamTopology,
    AgentTeamTopologyMember,
)
from app.models.team_member import TeamMember, TeamMemberProfile
from app.services.agent_routing_policy import AssignmentIntent, evaluate_actor_authorization
from app.services.agent_service import actor_scopes

NO_AGENT = "no_agent"
AGENT_DISABLED = "agent_disabled"
AGENT_NOT_ACTIVE = "agent_not_active"
AGENT_NOT_AUTHORIZED = "agent_not_authorized"
AGENT_TEAM_DISABLED = "agent_team_disabled"
AGENT_OUTSIDE_TEAM = "agent_outside_team"
NO_MODEL_BINDING = "no_model_binding"

# When no actor qualifies, the row names the reason of the actor closest to qualifying.
_REASON_RANK = {
    AGENT_DISABLED: 1,
    AGENT_NOT_ACTIVE: 2,
    AGENT_NOT_AUTHORIZED: 3,
    AGENT_TEAM_DISABLED: 4,
    AGENT_OUTSIDE_TEAM: 5,
    NO_MODEL_BINDING: 6,
}
UNDISPATCHABLE_REASONS = (NO_AGENT, *_REASON_RANK)


@dataclass(frozen=True)
class DispatchTeam:
    """The team whose PM would dispatch: a topology, or any team when ``topology_id`` is None."""

    topology_id: int | None = None
    topology_key: str | None = None


ANY_TEAM = DispatchTeam()


@dataclass(frozen=True)
class ProfileDispatchability:
    """Whether work on one profile's rows can be dispatched, and to which actors."""

    profile_id: int
    # Actors the PM can dispatch to under the rule, the model requirement included when enforced.
    actor_ids: tuple[int, ...]
    reason: str | None
    # Actors that pass every other condition and hold an enabled model binding, in any routing mode.
    model_bound_actor_ids: tuple[int, ...] = ()
    model_binding_required: bool = False

    @property
    def dispatchable(self) -> bool:
        return bool(self.actor_ids)

    @property
    def has_enabled_model_binding(self) -> bool:
        return bool(self.model_bound_actor_ids)


@dataclass(frozen=True)
class RowDispatchability:
    """One agent capacity row and whether its profile is dispatchable."""

    team_member_id: int
    row_name: str
    profile_id: int
    profile_name: str
    profile: ProfileDispatchability

    @property
    def dispatchable(self) -> bool:
        return self.profile.dispatchable


async def requesting_dispatch_team(db: AsyncSession) -> DispatchTeam:
    """The team of the agent making this request, or any team for every other reader."""

    authority = db.info.get("authority")
    actor_id = getattr(authority, "actor_id", None) if getattr(authority, "kind", None) == "agent" else None
    if actor_id is None:
        return ANY_TEAM
    with internal_authority(db):
        row = (await db.execute(
            select(AgentTeamTopology.id, AgentTeamTopology.topology_key)
            .join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id)
            .where(AgentTeamTopologyMember.actor_id == actor_id, AgentTeamTopology.state != "disabled")
        )).first()
    return DispatchTeam(topology_id=row.id, topology_key=row.topology_key) if row is not None else ANY_TEAM


def _actor_reason(actor, member_state: str | None, topology_id: int | None, topology_state: str | None,
                  team: DispatchTeam) -> str | None:
    if not actor.enabled or actor.lifecycle_state == "disabled":
        return AGENT_DISABLED
    if (actor.lifecycle_state or "active") != "active":
        return AGENT_NOT_ACTIVE
    decision = evaluate_actor_authorization(
        intent=AssignmentIntent.EXECUTION.value, enabled=actor.enabled, role=actor.role, scopes=actor_scopes(actor),
    )
    if decision.authority_blocker_codes:
        return AGENT_NOT_AUTHORIZED
    if team.topology_id is not None:
        if topology_id != team.topology_id:
            return AGENT_OUTSIDE_TEAM
        return AGENT_TEAM_DISABLED if member_state == "disabled" else None
    if topology_id is not None and (member_state == "disabled" or topology_state == "disabled"):
        return AGENT_TEAM_DISABLED
    return None


def model_binding_required() -> bool:
    """Whether dispatch requires a model binding: the configured model-aware routing mode is enforced."""
    from app.config import get_settings
    return get_settings().model_aware_routing_mode == "enforced"


async def profile_dispatchability(
    db: AsyncSession, profile_ids: Iterable[int], *, team: DispatchTeam = ANY_TEAM,
    require_model_binding: bool | None = None,
) -> dict[int, ProfileDispatchability]:
    """Judge each profile by the actors bound to it; every requested profile gets an entry.

    ``require_model_binding`` defaults to ``model_binding_required()``. Runtime presence is never judged.
    """

    wanted = sorted({int(value) for value in profile_ids})
    if not wanted:
        return {}
    if require_model_binding is None:
        require_model_binding = model_binding_required()
    with internal_authority(db):
        rows = (await db.execute(
            select(
                AgentActor,
                AgentTeamTopologyMember.lifecycle_state,
                AgentTeamTopologyMember.topology_id,
                AgentTeamTopology.state,
            )
            .outerjoin(AgentTeamTopologyMember, AgentTeamTopologyMember.actor_id == AgentActor.id)
            .outerjoin(AgentTeamTopology, AgentTeamTopology.id == AgentTeamTopologyMember.topology_id)
            .where(AgentActor.profile_id.in_(wanted))
            .order_by(AgentActor.id)
        )).all()
        actor_ids = [row[0].id for row in rows]
        bound = set((await db.scalars(
            select(AgentModelBinding.actor_id)
            .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
            .where(AgentModelBinding.actor_id.in_(actor_ids), AgentModelBinding.enabled.is_(True),
                   AgentModelCatalogEntry.enabled.is_(True))
        )).all()) if actor_ids else set()
    actors: dict[int, list[int]] = {profile_id: [] for profile_id in wanted}
    model_bound: dict[int, list[int]] = {profile_id: [] for profile_id in wanted}
    reasons: dict[int, str | None] = {profile_id: None for profile_id in wanted}
    for actor, member_state, topology_id, topology_state in rows:
        reason = _actor_reason(actor, member_state, topology_id, topology_state, team)
        if reason is None and actor.id in bound:
            model_bound[actor.profile_id].append(actor.id)
        elif reason is None and require_model_binding:
            reason = NO_MODEL_BINDING
        if reason is None:
            actors[actor.profile_id].append(actor.id)
        elif _REASON_RANK[reason] > _REASON_RANK.get(reasons[actor.profile_id] or "", 0):
            reasons[actor.profile_id] = reason
    return {
        profile_id: ProfileDispatchability(
            profile_id=profile_id,
            actor_ids=tuple(actors[profile_id]),
            reason=None if actors[profile_id] else (reasons[profile_id] or NO_AGENT),
            model_bound_actor_ids=tuple(model_bound[profile_id]),
            model_binding_required=require_model_binding,
        )
        for profile_id in wanted
    }


async def agent_row_dispatchability(
    db: AsyncSession, iteration_id: int, *, team: DispatchTeam = ANY_TEAM, team_member_ids: Iterable[int] | None = None,
    require_model_binding: bool | None = None,
) -> dict[int, RowDispatchability]:
    """Judge the iteration's agent capacity rows (profile kind ``agent``), keyed by row id.

    Person and hybrid rows are left out: a person can work them.
    """

    query = (
        select(TeamMember.id, TeamMember.name, TeamMemberProfile.id, TeamMemberProfile.display_name)
        .join(TeamMemberProfile, TeamMemberProfile.id == TeamMember.profile_id)
        .where(TeamMember.iteration_id == iteration_id, TeamMemberProfile.profile_kind == "agent")
        .order_by(TeamMember.id)
    )
    if team_member_ids is not None:
        query = query.where(TeamMember.id.in_(list(team_member_ids)))
    with internal_authority(db):
        rows = (await db.execute(query)).all()
    profiles = await profile_dispatchability(db, (row[2] for row in rows), team=team,
                                             require_model_binding=require_model_binding)
    return {
        member_id: RowDispatchability(
            team_member_id=member_id, row_name=name, profile_id=profile_id, profile_name=profile_name,
            profile=profiles[profile_id],
        )
        for member_id, name, profile_id, profile_name in rows
    }
