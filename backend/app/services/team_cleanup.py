"""Observe and remove non-person directory members in one operator transaction."""

import hashlib
import json

from sqlalchemy import select

from app.commands import PlanningConflict, lock_planning
from app.models.iteration import Iteration
from app.models.team_member import TeamMember
from app.schemas.agent import AgentActorUpdate
from app.schemas.team import TeamCleanupPreview
from app.services.agent_work_service import AgentWorkService
from app.services.team_service import TeamService


async def observe_team_cleanup(db, operator):
    profiles = await TeamService(db).list_profiles()
    people = {profile.id for profile in profiles if profile.profile_kind == "human"}
    targets = {profile.id: {} for profile in profiles if profile.id not in people}
    allocations = await db.execute(
        select(TeamMember.profile_id, Iteration.id, Iteration.revision)
        .join(Iteration, Iteration.id == TeamMember.iteration_id)
        .where(TeamMember.profile_id.in_(targets)).distinct()
    )
    for profile_id, iteration_id, revision in allocations:
        targets[profile_id][iteration_id] = revision

    roster = await AgentWorkService(db).list_actor_roster(operator, include_disabled=True, directory_only=True)
    agents = sorted((actor for actor in roster if actor.profile_id not in people and (
        actor.enabled or actor.lifecycle_state != "disabled" or actor.queued_assignments
        or actor.accepted_assignments or actor.running_runs
    )), key=lambda actor: actor.id)
    observation = [
        sorted((p.id, p.profile_kind, p.updated_at.isoformat()) for p in profiles),
        targets,
        [(a.id, a.profile_id, a.actor_revision, a.lifecycle_state, a.queued_assignments,
          a.accepted_assignments, a.running_runs) for a in agents],
    ]
    digest = hashlib.sha256(json.dumps(observation, sort_keys=True).encode()).hexdigest()
    preview = TeamCleanupPreview(
        revision=digest, profiles=len(targets), agents=len(agents), people=len(people),
        assignments=sum(a.queued_assignments + a.accepted_assignments for a in agents),
        runs=sum(a.running_runs for a in agents),
    )
    return preview, targets, agents


async def apply_team_cleanup(db, operator, confirmation):
    # Profile edits take this same reservation before changing kind or planning links.
    await lock_planning(db, observe_only=True)
    preview, profiles, agents = await observe_team_cleanup(db, operator)
    if preview.revision != confirmation.revision:
        raise PlanningConflict("team_cleanup_stale", "The team changed. Review the cleanup again.")
    work = AgentWorkService(db)
    for agent in agents:
        await work.update_actor(
            operator, agent.id, AgentActorUpdate(enabled=False),
            expected_queue_revision=agent.actor_revision, drain_held_work=True,
            reason="Workspace operator cleaned the team directory",
        )
    team = TeamService(db)
    for profile_id, revisions in sorted(profiles.items()):
        await team.delete_profile(profile_id, expected_revisions=revisions)
    return preview
