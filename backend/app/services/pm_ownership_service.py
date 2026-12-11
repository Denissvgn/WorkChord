"""Project ownership for bound PM actors and the shared REST/MCP write gate."""

import json
import secrets
from sqlite3 import SQLITE_BUSY
from dataclasses import dataclass, replace

from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import selectinload

from app.authority import AuthorityError, internal_authority
from app.commands import lock_planning
from app.models.agent import AgentActor, AgentTaskAssignment, AgentTeamTopology, AgentTeamTopologyMember
from app.models.identity import CommandAudit
from app.models.pm import PMProjectOwner
from app.models.project import Project
from app.models.team_member import TeamMemberProfile
from app.schemas.pm import PMProjectOwnerRead
from app.services.pm_harness_service import PMHarnessService
from app.utils.not_found import NotFoundError


@dataclass(frozen=True)
class PMOwnership:
    topology_id: int
    topology_revision: int
    primary_actor_id: int | None
    # A configured owner without a current actor leaves the project unowned.
    by_project: dict[int, tuple[int | None, int]]

    def owner(self, project_id: int | None) -> tuple[int | None, int]:
        return self.by_project.get(project_id, (self.primary_actor_id, 0))

    def require(self, actor_id: int, project_id: int | None) -> None:
        owner_id, revision = self.owner(project_id)
        if owner_id != actor_id:
            raise AuthorityError(
                "pm_project_owner_required",
                "Only the responsible PM can change this project." if project_id is not None
                else "Only the primary PM can perform this team-wide action.",
                extra={"project_id": project_id, "owner_actor_id": owner_id, "owner_revision": revision},
            )

    def evidence(self, actor_id: int, project_id: int | None) -> dict:
        self.require(actor_id, project_id)
        return {
            "actor_id": actor_id, "project_id": project_id, "topology_id": self.topology_id,
            "topology_revision": self.topology_revision, "owner_revision": self.owner(project_id)[1],
        }


async def lock_pm_team(db, *, actor_id=None, topology_key=None, exclusive=False):
    """Reserve team ownership before taking a PM actor lock or accessing project state."""
    topology = AgentTeamTopology
    where = topology.topology_key == topology_key if actor_id is None else topology.id == (
        select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery()
    )
    if db.get_bind().dialect.name == "sqlite":
        # SQLite serializes writers across the database. Use the same reservation
        # as planning commands before reading the team or changing its writer.
        try:
            await lock_planning(db, observe_only=True)
        except OperationalError as exc:
            if getattr(exc.orig, "sqlite_errorcode", 0) & 0xFF != SQLITE_BUSY:
                raise
            raise AuthorityError("pm_team_busy", "The PM team is busy. Retry the same command.", 409) from exc
    with internal_authority(db):
        return await db.scalar(select(topology).where(where).with_for_update(read=not exclusive)
                               .execution_options(populate_existing=True))


async def project_ownership(db, topology) -> PMOwnership:
    with internal_authority(db):
        rows = (await db.execute(
            select(PMProjectOwner.project_id, PMProjectOwner.revision, PMProjectOwner.member_id,
                   AgentTeamTopologyMember.actor_id)
            .outerjoin(AgentTeamTopologyMember, AgentTeamTopologyMember.id == PMProjectOwner.member_id)
            .where(PMProjectOwner.topology_id == topology.id)
        )).all()
    return PMOwnership(
        topology.id, topology.revision, topology.primary_actor_id,
        {row.project_id: (topology.primary_actor_id if row.member_id is None else row.actor_id, row.revision)
         for row in rows},
    )


async def begin_pm_command(db, authority, raw_key):
    """Authorize the request before it can enter any PM mutation or see its receipts."""
    if authority.actor_role != "pm" or authority.actor_id is None:
        return authority
    from app.services.agent_service import hash_api_key
    from app.services.identity_service import IdentityService

    # PostgreSQL planning commands reserve planning before locking a team or actor.
    if db.get_bind().dialect.name == "postgresql":
        await lock_planning(db, observe_only=True)
    topology = await lock_pm_team(db, actor_id=authority.actor_id)
    with internal_authority(db):
        actor = await db.scalar(select(AgentActor).where(AgentActor.id == authority.actor_id)
            .options(selectinload(AgentActor.profile).selectinload(TeamMemberProfile.skills))
            .with_for_update(read=True).execution_options(populate_existing=True))
        if (actor is None or actor.role != "pm" or not actor.enabled or actor.lifecycle_state != "active"
                or (db.info.get("pm_harness_credential") is None
                    and not secrets.compare_digest(actor.api_key_hash, hash_api_key(raw_key or "")))):
            raise AuthorityError("authentication_required", "The PM credential changed. Connect again.", 401)
        member = await db.scalar(select(AgentTeamTopologyMember).where(
            AgentTeamTopologyMember.actor_id == actor.id
        )) if topology is not None else None
    db.info["pm_write_command"] = True
    if member is None:
        if actor.pm_write_generation is not None:
            raise AuthorityError("pm_member_unavailable", "This PM no longer has a team connection.", 409)
        return authority
    if topology.state == "disabled" or member.role != "pm" or member.lifecycle_state == "disabled":
        raise AuthorityError("pm_member_unavailable", "This PM is disabled for its team.", 409)
    await PMHarnessService(db).require_writer(member, actor)
    if actor.id != topology.primary_actor_id and member.lifecycle_state != "runtime_ready":
        raise AuthorityError("pm_member_unavailable", "Connect this PM before managing projects.", 409)
    current = await IdentityService(db).actor_context(actor, source=authority.source)
    return replace(authority, scopes=current.scopes, projects=current.projects, workspace_role=current.workspace_role,
                   pm_ownership=await project_ownership(db, topology))


async def assignment_pm_at_issue(db, assignment: AgentTaskAssignment, project_id, team):
    """Resolve the authorized PM without making old work depend on a new owner."""
    actor_id = assignment.assigned_by_actor_id
    if actor_id is None:
        return None
    evidence = assignment.pm_authority
    if evidence is not None:
        if (isinstance(evidence, dict) and (evidence.get("actor_id"), evidence.get("project_id"), evidence.get("topology_id")) == (
            actor_id, project_id, team.topology_id
        ) and type(evidence.get("topology_revision")) is int and 1 <= evidence["topology_revision"] <= team.topology_revision):
            return actor_id
        return None
    # Older assignments used the then-primary rule. The first subsequent
    # transfer records the primary that preceded it.
    with internal_authority(db):
        prior = await db.scalar(select(CommandAudit.details).where(
            CommandAudit.action == "pm.primary_transferred",
            CommandAudit.details["topology_id"].as_integer() == team.topology_id,
            CommandAudit.created_at > assignment.created_at,
        ).order_by(CommandAudit.created_at, CommandAudit.id).limit(1))
    expected = prior["previous_actor_id"] if prior else team.primary_actor_id
    return actor_id if actor_id == expected and actor_id in team.member_actor_ids else None


class PMOwnershipService:
    def __init__(self, db):
        self.db = db

    async def list(self, topology_key):
        with internal_authority(self.db):
            topology = await self.db.scalar(select(AgentTeamTopology).where(AgentTeamTopology.topology_key == topology_key))
            if topology is None:
                raise NotFoundError("Agent team not found")
            rows = (await self.db.execute(
                select(PMProjectOwner.project_id, AgentTeamTopologyMember.actor_key, PMProjectOwner.revision)
                .outerjoin(AgentTeamTopologyMember, AgentTeamTopologyMember.id == PMProjectOwner.member_id)
                .where(PMProjectOwner.topology_id == topology.id).order_by(PMProjectOwner.project_id)
            )).all()
        return tuple(PMProjectOwnerRead(project_id=project, actor_key=actor_key, revision=revision)
                     for project, actor_key, revision in rows)

    async def update(self, topology_key, project_id, data, *, require_manager, authority):
        from app.services.identity_service import IdentityService

        topology = await lock_pm_team(self.db, topology_key=topology_key, exclusive=True)
        if topology is None or topology.state == "disabled":
            raise NotFoundError("Agent team not found")
        if topology.revision != data.expected_topology_revision:
            raise AuthorityError("agent_team_topology_revision_conflict", "Reload the team before assigning an owner.", 409,
                                 extra={"current_topology_revision": topology.revision})
        with internal_authority(self.db):
            if await self.db.get(Project, project_id) is None:
                raise NotFoundError("Project not found")
            record = await self.db.get(PMProjectOwner, (topology.id, project_id), populate_existing=True)
            revision = record.revision if record else 0
            if data.expected_revision != revision:
                raise AuthorityError("pm_owner_revision_conflict", "Reload the project owner before changing it.", 409,
                                     extra={"current_revision": revision})
            query = select(AgentTeamTopologyMember).where(
                AgentTeamTopologyMember.topology_id == topology.id, AgentTeamTopologyMember.role == "pm",
                AgentTeamTopologyMember.lifecycle_state != "disabled",
            )
            member = await self.db.scalar(query.where(
                AgentTeamTopologyMember.actor_key == data.actor_key if data.actor_key is not None
                else AgentTeamTopologyMember.actor_id == topology.primary_actor_id
            ))
            if member is None or member.actor_id is None:
                raise AuthorityError("pm_member_unavailable", "Select a configured PM in this team.", 409)
            new_id = member.id if member.actor_id != topology.primary_actor_id else None
            if new_id is not None and require_manager:
                actor = await self.db.get(AgentActor, member.actor_id)
                context = await IdentityService(self.db).actor_context(actor)
                if not context.allows(project_id, "manage"):
                    raise AuthorityError("pm_project_access_required", "Grant this PM the project manager role first.", 409)
            if (record.member_id if record else None) != new_id:
                if record is None:
                    record = PMProjectOwner(topology_id=topology.id, project_id=project_id)
                    self.db.add(record)
                record.member_id = new_id
                record.revision = revision = revision + 1
                self.db.add(CommandAudit(
                    principal_id=authority.principal_id, project_id=project_id, action="pm.project_owner_changed",
                    source=authority.source, correlation_id=authority.correlation_id,
                    details={"topology_id": topology.id, "actor_id": member.actor_id, "revision": revision},
                ))
                await self.db.flush()
        return PMProjectOwnerRead(project_id=project_id, actor_key=member.actor_key if new_id else None, revision=revision)

    async def transfer_primary(self, topology_key, data, *, authority):
        from app.agent_contract import AGENT_TEAM_MULTI_PM_FEATURE
        from app.schemas.agent_team_setup import load_stored_agent_team_master

        topology = await lock_pm_team(self.db, topology_key=topology_key, exclusive=True)
        if topology is None or topology.state == "disabled":
            raise NotFoundError("Agent team not found")
        if topology.revision != data.expected_topology_revision:
            raise AuthorityError("agent_team_topology_revision_conflict", "Reload the team before transferring the primary role.", 409,
                                 extra={"current_topology_revision": topology.revision})
        with internal_authority(self.db):
            manifest = load_stored_agent_team_master(topology.manifest_payload)
            if data.actor_key == manifest.controller.actor_key:
                return {"topology_key": topology_key, "topology_revision": topology.revision}
            target = next((pm for pm in manifest.additional_pms if pm.actor_key == data.actor_key), None)
            member = await self.db.scalar(select(AgentTeamTopologyMember).where(
                AgentTeamTopologyMember.topology_id == topology.id, AgentTeamTopologyMember.actor_key == data.actor_key,
                AgentTeamTopologyMember.role == "pm", AgentTeamTopologyMember.lifecycle_state == "runtime_ready",
            ))
            actor = await self.db.get(AgentActor, member.actor_id) if member and member.actor_id else None
            if target is None or actor is None or not actor.enabled or actor.lifecycle_state != "active":
                raise AuthorityError("pm_member_unavailable", "Connect the proposed primary PM before transferring the role.", 409)
            payload = manifest.model_dump(mode="json")
            payload.update(
                schema_version=AGENT_TEAM_MULTI_PM_FEATURE,
                controller=target.model_dump(mode="json"),
                additional_pms=[pm.model_dump(mode="json") for pm in (manifest.controller, *manifest.additional_pms)
                                if pm.actor_key != target.actor_key],
            )
            updated = load_stored_agent_team_master(json.dumps(payload))
            previous_id = topology.primary_actor_id
            topology.primary_actor_id = actor.id
            topology.revision += 1
            topology.manifest_payload = updated.canonical_bytes().decode("utf-8")
            topology.manifest_digest = updated.digest()
            self.db.add(CommandAudit(
                principal_id=authority.principal_id, action="pm.primary_transferred",
                source=authority.source, correlation_id=authority.correlation_id,
                details={"topology_id": topology.id, "actor_id": actor.id,
                         "previous_actor_id": previous_id, "topology_revision": topology.revision},
            ))
            await self.db.flush()
        return {"topology_key": topology_key, "topology_revision": topology.revision}
