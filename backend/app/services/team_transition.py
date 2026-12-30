"""Reviewed, restartable backfill of missing team and capacity references."""
from hashlib import sha256
import json

from sqlalchemy import select

from app.commands import PlanningConflict, atomic_command, lock_iterations, lock_planning
from app.http_authority import require_workspace_admin_authority
from app.models.operating_teams import OperatingTeam, OperatingTeamEvent
from app.models.project import Initiative, Project
from app.models.task import Task
from app.models.team_member import TeamMember
from app.schemas.operating_teams import TeamMapping, TeamMappingResult
from app.schemas.project import InitiativeUpdate, ProjectUpdate
from app.services.operating_teams import (
    _actors, require_capacity_profile, resolve_project_team, transition_report,
)
from app.services.project_service import ProjectService
from app.services.team_service import TeamService


class TeamTransition:
    def __init__(self, db):
        self.db = db

    @atomic_command
    async def map_existing(self, data: TeamMapping):
        db = self.db
        authority = require_workspace_admin_authority(db.info.get("authority"))
        if not (data.projects or data.initiatives or data.allocations):
            raise ValueError("Provide at least one reviewed mapping.")
        revision = await lock_planning(db, observe_only=True)
        changed = []
        evidence = [revision, data.model_dump(mode="json", exclude={"dry_run", "expected_digest"})]
        allocations = {}
        # Stage previously unlinked rows before checking the proposed teams against
        # open work. All changes roll back together on refusal or preview.
        for key, ref in sorted(data.allocations.items()):
            row = await db.get(TeamMember, key, with_for_update=True, populate_existing=True)
            actors = await _actors(db, [ref], lock=True)
            if row is None or row.iteration_id is None or not actors or not actors[0].available:
                raise ValueError("Choose an existing allocation and an available actor.")
            actor = actors[0]
            evidence.append([key, row.allocation_token, row.iteration_id, row.profile_id, actor.profile_id])
            if row.profile_id == actor.profile_id:
                continue
            if row.profile_id is not None:
                raise ValueError("An existing allocation identity cannot be replaced by a mapping.")
            await TeamService(db)._require_profile_not_assigned_to_iteration(actor.profile_id, row.iteration_id)
            row.profile_id = actor.profile_id
            await db.flush()
            allocations[key] = (row, actor)
            changed.append(f"allocation/{key}")
        if allocations:
            prior = await lock_iterations(db, [row.iteration_id for row, _ in allocations.values()])
            evidence.append(sorted(prior.items()))
        service = ProjectService(db)
        # Apply explicit overrides first so only inheritors are checked against the parent.
        for model, mappings, attr in ((Project, data.projects, "team_override_id"),
                                      (Initiative, data.initiatives, "team_id")):
            for key, target in sorted(mappings.items()):
                # The update below goes on to iterations and tasks; see resolve_project_team for the strength.
                scope = await db.get(model, key, populate_existing=True, with_for_update={"key_share": True})
                team = await db.get(OperatingTeam, target, populate_existing=True, with_for_update=True)
                if scope is None or team is None or team.archived:
                    raise ValueError("Choose an existing scope and active team.")
                evidence.append([attr, key, scope.team_revision, target, team.version])
                if getattr(scope, attr) == target:
                    continue
                if getattr(scope, attr) is not None:
                    raise ValueError("An existing team cannot be replaced by a mapping.")
                if model is Project:
                    await service.update(key, ProjectUpdate(team_override_id=target, expected_team_revision=scope.team_revision))
                else:
                    await service.update_initiative(key, InitiativeUpdate(team_id=target, expected_team_revision=scope.team_revision))
                changed.append(f"{model.__tablename__}/{key}")
        for key, (row, actor) in allocations.items():
            await require_capacity_profile(db, row.iteration_id, actor.profile_id, actor.id if actor.kind == "agent" else None)
            projects = await db.scalars(select(Task.project_id).where(
                Task.assignee_id == key, Task.status != "closed", Task.canceled_at.is_(None)).distinct())
            for project_id in projects:
                if project_id is None:
                    continue
                scope = await resolve_project_team(db, project_id)
                if actor.id not in (scope.agent_ids if actor.kind == "agent" else scope.person_ids):
                    raise ValueError("The mapped actor must belong to every project using this allocation.")
        digest = sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest()
        if not data.dry_run and changed:
            if digest != data.expected_digest:
                raise PlanningConflict("mapping_changed", "Preview this mapping again before applying it.")
            db.add(OperatingTeamEvent(team_id=None, version=1, principal_id=authority.principal_id,
                actor_id=authority.actor_id, correlation_id=authority.correlation_id, reason=authority.reason,
                usable=True, snapshot={"digest": digest, "mapping": evidence[1], "previously_unlinked": changed}))
            await db.flush()
        return TeamMappingResult(dry_run=data.dry_run, digest=digest, changed=changed,
                                 remaining=await transition_report(db))
