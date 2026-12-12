"""Intersect operating membership with project permissions and runtime constraints."""
from sqlalchemy import select

from app.authority import internal_authority
from app.commands import PlanningConflict
from app.config import get_settings
from app.models.agent import AgentActor, AgentModelBinding
from app.models.identity import Principal, ProjectMembership, WorkspaceMembership
from app.models.team_member import TeamMember


async def project_actors(db, project_id, team, *, review=False):
    """None means the workspace has not adopted operating teams for this scope."""
    if not team.required and team.team_id is None:
        return None
    ids = team.agent_ids
    if not ids or get_settings().workchord_auth_mode == "trusted_local":
        return ids
    roles = ("reviewer", "manager") if review else ("executor", "editor", "manager")
    workspace = select(WorkspaceMembership.principal_id).where(WorkspaceMembership.role.in_(("operator", "owner")))
    project = select(ProjectMembership.principal_id).where(
        ProjectMembership.project_id == project_id, ProjectMembership.role.in_(roles))
    with internal_authority(db):
        return frozenset((await db.scalars(select(Principal.agent_actor_id).where(
            Principal.enabled.is_(True), Principal.agent_actor_id.in_(ids),
            Principal.id.in_(workspace) | Principal.id.in_(project)
        ))).all())


async def eligible_worker_profiles(db, project_id, team):
    """Recommend a shared row only if an eligible member can actually carry it."""
    from app.services.agent_dispatchability import profile_dispatchability, requesting_dispatch_team
    from app.services.agent_team_setup_service import AgentTeamSetupService
    from app.services.quota_coverage import coverage_by_actor
    from app.services.supplier_limit_service import SupplierLimitService

    allowed = await project_actors(db, project_id, team)
    if not allowed:
        return frozenset()
    authority = db.info.get("authority")
    if authority and authority.kind == "agent" and authority.actor_role == "pm":
        with internal_authority(db):
            boundary = await AgentTeamSetupService(db).membership_boundary(authority.actor_id, project_id=project_id)
        if boundary is None:
            return frozenset()
        allowed = allowed.intersection(boundary.runtime_ready_actor_ids)
    profiles = await profile_dispatchability(db, team.profile_ids - team.person_ids,
        team=await requesting_dispatch_team(db), require_model_binding=True)
    snapshots = await coverage_by_actor(db, allowed)
    blocked = await SupplierLimitService(db).binding_blockers(snapshots)
    ready = {key for key, snapshot in snapshots.items() if any(
        binding.id not in blocked for binding, _ in snapshot.bindings)}
    return frozenset(key for key, profile in profiles.items() if ready.intersection(profile.actor_ids))


async def require_task_actor(db, task, actor, purpose, binding_id=None, *, reviewer_profile_id=None, initial=True):
    """Revalidate the selected identity when receiving work, never when giving it up."""
    from app.services.operating_teams import resolve_project_team

    # Dispatch commands already hold the planning lock and their target actor.
    # Never lock the rest of the roster after acquiring a target out of order.
    team = await resolve_project_team(db, task.project_id)
    reviewing = purpose == "verification"
    allowed = await project_actors(db, task.project_id, team, review=reviewing)
    if allowed is not None:
        if actor.id not in allowed:
            raise PlanningConflict("actor_outside_operating_team", "Select an authorized member of the project's current team.")
        if not reviewing:
            profile = await db.scalar(select(TeamMember.profile_id).where(
                TeamMember.id == task.assignee_id, TeamMember.iteration_id == task.iteration_id))
            if profile is None or actor.profile_id != profile:
                raise PlanningConflict("actor_capacity_profile_mismatch", "Select the actor that carries the task's capacity.")
            if reviewer_profile_id is not None:
                reviewers = await project_actors(db, task.project_id, team, review=True)
                with internal_authority(db):
                    reviewer = await db.scalar(select(AgentActor.id).where(
                        AgentActor.id.in_(reviewers), AgentActor.profile_id == reviewer_profile_id,
                        AgentActor.role == "verifier", AgentActor.enabled.is_(True)))
                if reviewer is None or reviewer_profile_id == profile:
                    raise PlanningConflict("reviewer_outside_operating_team", "Choose an independent reviewer from the project team.")
    if reviewing or not initial or task.planned_binding_id is None:
        return
    with internal_authority(db):
        binding = await db.get(AgentModelBinding, task.planned_binding_id, populate_existing=True)
    if (actor.id != task.planned_actor_id or team.revision != task.planned_team_revision
            or binding is None or not binding.enabled or binding.actor_id != actor.id
            or binding.revision != task.planned_binding_revision
            or (binding_id is not None and binding.id != binding_id)):
        raise PlanningConflict("planned_model_changed", "The planned team, actor or binding changed. Review the task routing.")
    if binding_id is None and (not binding.is_default or (actor.quota_free_local and actor.supplier_account_id)):
        raise PlanningConflict("planned_model_requires_binding", "Use enforced routing for a non-default binding or mixed quota sources.")
