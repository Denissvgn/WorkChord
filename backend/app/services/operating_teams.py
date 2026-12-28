"""One directory, typed memberships and live project scope resolution."""
from collections import defaultdict
from dataclasses import dataclass

from sqlalchemy import delete, func, literal, or_, select, union_all, update

from app.authority import internal_authority
from app.commands import PlanningConflict, atomic_command, lock_planning
from app.http_authority import require_workspace_admin_authority
from app.models.agent import AgentActor, AgentTaskAssignment
from app.models.iteration import Iteration
from app.models.operating_teams import OperatingTeam, OperatingTeamEvent, OperatingTeamMember
from app.models.project import Initiative, Project
from app.models.system_settings import SystemSetting
from app.models.task import Task
from app.models.team_member import TeamMember, TeamMemberProfile, TeamMemberProfileSkill
from app.query_limits import MAX_BOUNDED_LIST_ITEMS, CollectionLimitExceededError
from app.schemas.operating_teams import (
    ActorDirectory, ActorRef, DirectoryActor, OperatingTeamChange, OperatingTeamCreate,
    OperatingTeamResponse, TeamReviewRecord, TeamTransitionReport,
)
from app.utils.not_found import NotFoundError

Member = OperatingTeamMember
Profile = TeamMemberProfile
TEAM_POLICY_KEY = "workspace.operating_teams_required"


@dataclass(frozen=True)
class EffectiveTeam:
    team_id: int | None
    source: str
    revision: str
    required: bool
    agent_ids: frozenset[int] = frozenset()
    profile_ids: frozenset[int] = frozenset()
    person_ids: frozenset[int] = frozenset()


async def teams_required(db) -> bool:
    """Serialized setup or a usable roster enforces membership permanently."""
    with internal_authority(db):
        return bool(await db.scalar(select(or_(
            select(SystemSetting.id).where(SystemSetting.key == TEAM_POLICY_KEY).exists(),
            select(OperatingTeamEvent.id).where(OperatingTeamEvent.usable).exists(),
            select(Member.id).exists(),
        ))))


async def initialize_team_policy(db):
    """Protect upgraded workspaces too. Never infer membership from existing work."""
    # Serialized repairs own settings. The team audit history must survive a
    # database copy byte-for-byte, including when it was previously empty.
    if not await db.scalar(select(SystemSetting.id).where(SystemSetting.key == TEAM_POLICY_KEY)):
        db.add(SystemSetting(key=TEAM_POLICY_KEY, category="workspace", value_json=True, is_secret=False))
        await db.flush()


def _ref(member) -> ActorRef:
    if member.agent_id is not None:
        return ActorRef(kind="agent", id=member.agent_id)
    return ActorRef(kind="person", id=member.person_id)


async def _visibility(db):
    authority = db.info.get("authority")
    # Keep an agent within its runtime boundary even in a trusted-local workspace.
    if authority is not None and authority.kind == "agent":
        if not authority.scopes.intersection({"admin", "planning:read", "assignments:read", "assignments:write"}):
            return frozenset(), "roster_permission_required"
        from app.services.agent_team_setup_service import AgentTeamSetupService
        boundary = await AgentTeamSetupService(db).membership_boundary(authority.actor_id)
        if boundary is not None:
            return frozenset(boundary.member_actor_ids), "runtime_team_only"
    elif authority is not None and not authority.operator:
        return frozenset(), "roster_permission_required"
    return None, None


def _blocked(profile, actor=None):
    if actor is not None:
        if actor.directory_archived:
            return "archived"
        if not actor.enabled or actor.lifecycle_state != "active":
            return "inactive"
    if profile is None:
        return "profile_required"
    if profile.merged_into_profile_id is not None:
        return "merged"
    if actor is None and profile.profile_kind != "human":
        return "person_mapping_required"
    if actor is not None and profile.profile_kind not in {"agent", "hybrid"}:
        return "agent_profile_required"
    return None


async def _actors(db, refs, *, lock=False, skills=False):
    """Call after checking visibility, or internally for a membership decision."""
    person_ids = {ref.id for ref in refs if ref.kind == "person"}
    agent_ids = {ref.id for ref in refs if ref.kind == "agent"}
    query = select(AgentActor.id, AgentActor.profile_id, AgentActor.display_name, AgentActor.role,
                   AgentActor.enabled, AgentActor.lifecycle_state, AgentActor.directory_archived.label("directory_archived")
                   ).where(AgentActor.id.in_(agent_ids)).order_by(AgentActor.id)
    if lock:
        # Keeps the agents and profiles as they are, but lets a new row, such as an event, name them.
        query = query.with_for_update(read=True)
    agents = {a.id: a for a in await db.execute(query)} if agent_ids else {}
    ids = person_ids | {a.profile_id for a in agents.values() if a.profile_id is not None}
    query = select(Profile.id, Profile.display_name, Profile.profile_kind, Profile.merged_into_profile_id
                   ).where(Profile.id.in_(ids)).order_by(Profile.id)
    if lock:
        query = query.with_for_update(read=True)
    profiles = {p.id: p for p in await db.execute(query)} if ids else {}
    capabilities = defaultdict(list)
    if skills and profiles:
        skill = TeamMemberProfileSkill
        for pid, key in await db.execute(select(skill.profile_id, skill.skill_key)
                .where(skill.profile_id.in_(profiles.keys()), ~skill.is_weakness)
                .order_by(skill.profile_id, skill.skill_key)):
            capabilities[pid].append(key)
    result = []
    for ref in refs:
        actor = agents.get(ref.id) if ref.kind == "agent" else None
        if ref.kind == "agent" and actor is None:
            continue
        profile_id = actor.profile_id if actor else ref.id
        profile = profiles.get(profile_id)
        if profile is None and actor is None:
            continue
        reason = _blocked(profile, actor)
        result.append(DirectoryActor(
            kind=ref.kind, id=ref.id, profile_id=profile_id,
            display_name=actor.display_name if actor else profile.display_name,
            role=actor.role if actor else "person",
            capabilities=capabilities[profile_id],
            available=reason is None, reason=reason,
        ))
    return result


async def actor_directory(db, *, offset=0, limit=100, q=None, team_id=None) -> ActorDirectory:
    if not 1 <= limit <= 100 or offset < 0:
        raise ValueError("Choose a nonnegative offset and a limit from 1 to 100.")
    allowed, reason = await _visibility(db)
    people = select(literal("person").label("kind"), Profile.id.label("id")).where(Profile.profile_kind != "agent")
    # Apply the same archive boundary as the Members roster before paging the union.
    agents = select(literal("agent").label("kind"), AgentActor.id.label("id")).where(
        ~AgentActor.directory_archived)
    if allowed is not None:
        agents = agents.where(AgentActor.id.in_(allowed))
    if q and (term := q.strip()):
        def matches(model):
            condition = model.display_name.icontains(term, autoescape=True)
            return or_(condition, model.id == int(term)) if term.isdecimal() and len(term) <= 9 else condition
        people = people.where(matches(Profile))
        agents = agents.where(matches(AgentActor))
    if team_id is not None:
        people = people.where(Profile.id.in_(select(Member.person_id).where(Member.team_id == team_id)))
        agents = agents.where(AgentActor.id.in_(select(Member.agent_id).where(Member.team_id == team_id)))
    # Compound queries do not propagate ORM loader criteria consistently. Repeat
    # the profile visibility predicate before pagination, including for counts.
    authority = db.info.get("authority")
    if authority and not (authority.operator or authority.is_local_person or authority.workspace_role):
        people = people.where(Profile.id == authority.profile_id)
        reason = reason or "profile_permission_required"
    candidates = union_all(people, agents).subquery()
    rows = (await db.execute(select(candidates).order_by(candidates.c.kind, candidates.c.id)
                            .offset(offset).limit(limit + 1))).all()
    refs = [ActorRef(kind=kind, id=identifier) for kind, identifier in rows[:limit]]
    items = await _actors(db, refs, skills=True)
    return ActorDirectory(required=await teams_required(db), items=items, next_offset=offset + limit if len(rows) > limit else None,
                          roster_complete=reason is None, roster_reason=reason)


async def list_teams(db) -> list[OperatingTeamResponse]:
    allowed, reason = await _visibility(db)
    teams = (await db.scalars(select(OperatingTeam).order_by(OperatingTeam.id)
                             .limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(teams) > MAX_BOUNDED_LIST_ITEMS:
        raise CollectionLimitExceededError("operating teams", MAX_BOUNDED_LIST_ITEMS)
    query = select(Member).where(Member.team_id.in_([t.id for t in teams])).order_by(Member.id)
    authority = db.info.get("authority")
    if authority and not (authority.operator or authority.is_local_person or authority.workspace_role):
        query = query.where(or_(Member.agent_id.is_not(None), Member.person_id == authority.profile_id))
        reason = reason or "profile_permission_required"
    if allowed is not None:
        query = query.where(or_(Member.person_id.is_not(None), Member.agent_id.in_(allowed)))
    grouped = defaultdict(list)
    for member in await db.scalars(query):
        grouped[member.team_id].append(_ref(member))
    return [OperatingTeamResponse(id=t.id, name=t.name, version=t.version, archived=t.archived,
                                  members=grouped[t.id], roster_complete=reason is None) for t in teams]


async def _roster(db, team_id, *, lock=False):
    query = select(OperatingTeam).where(OperatingTeam.id == team_id)
    team = await db.scalar((query.with_for_update() if lock else query).execution_options(populate_existing=True))
    if team is None or team.archived:
        raise ValueError("Choose an existing active operating team.")
    refs = [_ref(m) for m in await db.scalars(select(Member).where(Member.team_id == team_id))]
    return await _actors(db, refs, lock=lock)


def _sets(items):
    return dict(
        agent_ids=frozenset(item.id for item in items if item.kind == "agent" and item.available),
        person_ids=frozenset(item.id for item in items if item.kind == "person" and item.available),
        profile_ids=frozenset(item.profile_id for item in items if item.available),
    )


async def resolve_project_team(db, project_id, *, lock=False) -> EffectiveTeam:
    if project_id is None:
        return EffectiveTeam(None, "unresolved", "", False)
    query = select(Project).where(Project.id == project_id)
    # Planning commands come here after iterations and tasks. FOR UPDATE would also exclude every new row that
    # names the project, and the command that adds one can hold a task that the caller waits for.
    project = await db.scalar((query.with_for_update(key_share=True) if lock else query).execution_options(populate_existing=True))
    if project is None:
        raise NotFoundError("Project not found or inaccessible.")
    team_id = project.effective_team_id
    if team_id is None:
        return EffectiveTeam(None, "unresolved", project.team_revision, await teams_required(db))
    # Project access was checked above. Do not expose hidden directory details.
    with internal_authority(db):
        items = await _roster(db, team_id, lock=lock)
    return EffectiveTeam(team_id, project.effective_team_source, project.team_revision, True, **_sets(items))


async def _protect_work(db, projects, items):
    """Never detach a running, queued or assigned task from its required identity."""
    from app.services.execution_planning_window import LIVE_ASSIGNMENT_STATES

    roster = _sets(items)
    agents, profiles = roster["agent_ids"], roster["profile_ids"]
    outside = select(TeamMember.id).where(or_(TeamMember.profile_id.is_(None), TeamMember.profile_id.not_in(profiles)))
    active = select(Task.id).where(Task.project_id.in_(projects), Task.status != "closed", Task.canceled_at.is_(None))
    incompatible = [
        Task.assignee_id.in_(outside),
        Task.owner_profile_id.is_not(None) & Task.owner_profile_id.not_in(roster["person_ids"]),
        Task.claimed_by.is_not(None) & Task.claimed_by.not_in(agents),
    ]
    incompatible.append(Task.planned_actor_id.is_not(None) & Task.planned_actor_id.not_in(agents))
    pending = active.where(or_(*incompatible))
    live = select(AgentTaskAssignment.id).where(
        AgentTaskAssignment.task_id.in_(select(Task.id).where(Task.project_id.in_(projects))),
        AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES),
        or_(AgentTaskAssignment.actor_id.not_in(agents),
            AgentTaskAssignment.reviewer_profile_id.is_not(None) & AgentTaskAssignment.reviewer_profile_id.not_in(profiles)))
    if await db.scalar(select(or_(pending.exists(), live.exists()))):
        raise PlanningConflict("team_reconciliation_required", "Resolve open tasks and live assignments before changing teams.")


async def require_scope(db, team_id, *, initiative_id=None, projects=None, explicit=False):
    """Validate a proposed initiative team or project override and its affected work."""
    if team_id is None and initiative_id is not None:
        team_id = await db.scalar(select(Initiative.team_id).where(Initiative.id == initiative_id).with_for_update())
    if team_id is None:
        if explicit or await teams_required(db):
            raise ValueError("Choose a nonempty operating team or inherit one from an initiative.")
        return
    with internal_authority(db):
        items = await _roster(db, team_id, lock=True)
        if not any(item.available for item in items):
            raise ValueError("Choose a team with at least one available member.")
        if projects is not None:
            await _protect_work(db, projects, items)


async def protect_roster(db, team_id, items, *, archived=False):
    projects = select(Project.id).where(Project.effective_team_id == team_id)
    initiatives = select(Initiative.id).where(Initiative.team_id == team_id)
    if archived or not any(item.available for item in items):
        if await db.scalar(select(or_(projects.exists(), initiatives.exists()))):
            raise PlanningConflict("team_in_use", "Move attached initiatives and projects to another team first.")
    else:
        await _protect_work(db, projects, items)


class OperatingTeamService:
    def __init__(self, db):
        self.db = db

    @atomic_command
    async def save(self, data: OperatingTeamCreate | OperatingTeamChange, team_id=None):
        db = self.db
        authority = require_workspace_admin_authority(db.info.get("authority"))
        await lock_planning(db)
        previous = {}
        if team_id is None:
            team = OperatingTeam(name=data.name, archived=False, version=1)
        else:
            team = await db.scalar(select(OperatingTeam).where(OperatingTeam.id == team_id)
                                   .with_for_update().execution_options(populate_existing=True))
            if team is None:
                raise NotFoundError("Operating team not found.")
            if team.version != data.expected_version:
                raise PlanningConflict("team_version_conflict", "This team changed. Reload and review its members.")
            previous = {_ref(m): m for m in await db.scalars(select(Member).where(Member.team_id == team_id))}
        refs = data.members if data.members is not None else list(previous)
        unique = set(refs)
        if len(unique) != len(refs):
            raise ValueError("A directory actor can appear only once on a team.")
        allowed, _ = await _visibility(db)
        if allowed is not None and any(r.kind == "agent" and r.id not in allowed for r in unique | set(previous)):
            raise ValueError("The complete roster is required to edit this team.")
        items = await _actors(db, refs, lock=True)
        if len(items) != len(refs) or any(not item.available and ref not in previous for item, ref in zip(items, refs)):
            raise ValueError("Choose available directory actors. Register missing identities separately.")
        if team_id is None:
            db.add(team)
            await db.flush()
        else:
            archived = team.archived if data.archived is None else data.archived
            await protect_roster(db, team_id, items, archived=archived)
            result = await db.execute(update(OperatingTeam).where(OperatingTeam.id == team_id,
                OperatingTeam.version == data.expected_version).values(
                    version=data.expected_version + 1, name=data.name or team.name, archived=archived))
            if result.rowcount != 1:
                raise PlanningConflict("team_version_conflict", "Reload the latest team before applying this change.")
            removed = [m.id for ref, m in previous.items() if ref not in unique]
            if removed:
                await db.execute(delete(Member).where(Member.id.in_(removed)))
        for ref in refs:
            if ref not in previous:
                db.add(Member(team_id=team.id, person_id=ref.id if ref.kind == "person" else None,
                              agent_id=ref.id if ref.kind == "agent" else None))
        response = OperatingTeamResponse(id=team.id, version=team.version, name=team.name, archived=team.archived,
                                         members=refs, roster_complete=True)
        db.add(OperatingTeamEvent(team_id=team.id, version=team.version, principal_id=authority.principal_id,
            actor_id=authority.actor_id, correlation_id=authority.correlation_id, reason=authority.reason,
            snapshot=response.model_dump(), usable=not team.archived and any(item.available for item in items)))
        await db.flush()
        return response


async def transition_report(db) -> TeamTransitionReport:
    require_workspace_admin_authority(db.info.get("authority"), write=False)
    # Keep the mapping API's IDs and its display context on the same bounded rows.
    # Project descriptions are free text, so only send an excerpt for review.
    queries = {
        "unmapped_initiatives": select(
            Initiative.id, Initiative.name, func.substr(Initiative.description, 1, 320).label("description"),
        ).where(Initiative.team_id.is_(None)),
        "unmapped_projects": select(
            Project.id, Project.name, func.substr(Project.description, 1, 320).label("description"),
            Initiative.name.label("initiative_name"),
        ).outerjoin(Initiative, Initiative.id == Project.initiative_id).where(Project.effective_team_id.is_(None)),
        "unlinked_agents": select(
            AgentActor.id, AgentActor.display_name.label("name"), AgentActor.name.label("description"), AgentActor.role,
        ).where(AgentActor.profile_id.is_(None), ~AgentActor.directory_archived),
        "shared_profiles": select(
            Profile.id, Profile.display_name.label("name"), Profile.headline.label("description"),
        ).where(Profile.id.in_(select(AgentActor.profile_id).where(AgentActor.profile_id.is_not(None))
                                .group_by(AgentActor.profile_id).having(func.count() > 1))),
        "unmapped_allocations": select(
            TeamMember.id, TeamMember.name, TeamMember.position.label("description"),
            Iteration.id.label("iteration_id"), Iteration.name.label("iteration_name"),
            Project.id.label("project_id"), Project.name.label("project_name"),
        ).outerjoin(Iteration, Iteration.id == TeamMember.iteration_id).outerjoin(
            Project, Project.id == Iteration.project_id,
        ).where(TeamMember.profile_id.is_(None)),
    }
    records = {}
    truncated = False
    for key, query in queries.items():
        rows = (await db.execute(query.order_by(query.selected_columns.id).limit(501))).mappings().all()
        truncated |= len(rows) > 500
        records[key] = [TeamReviewRecord(**row) for row in rows[:500]]
    ids = {key: [row.id for row in entries] for key, entries in records.items()}
    return TeamTransitionReport(required=await teams_required(db), truncated=truncated, records=records, **ids)


async def profile_referenced(db, profile_id):
    with internal_authority(db):
        actors = select(AgentActor.id).where(AgentActor.profile_id == profile_id)
        return bool(await db.scalar(select(select(Member.id).where(
            or_(Member.person_id == profile_id, Member.agent_id.in_(actors))).exists())))


async def require_capacity_profile(db, iteration_id, profile_id, agent_id=None):
    """A row is capacity for a profile. An optional actor is a checked intent only."""
    if agent_id is None and not await teams_required(db):
        return
    if profile_id is None:
        raise ValueError("Select an existing profile ID. Register missing people or agents separately.")
    project_id = await db.scalar(select(Iteration.project_id).where(Iteration.id == iteration_id))
    scope = await resolve_project_team(db, project_id, lock=True)
    if project_id is not None and profile_id not in scope.profile_ids:
        raise ValueError("This profile is outside the project's effective team.")
    if agent_id is not None:
        allowed, _ = await _visibility(db)
        if allowed is not None and agent_id not in allowed:
            raise ValueError("This agent is unavailable to the caller.")
        if project_id is not None and agent_id not in scope.agent_ids:
            raise ValueError("This agent is outside the project's effective team.")
        items = await _actors(db, [ActorRef(kind="agent", id=agent_id)], lock=True)
        if not items or not items[0].available or items[0].profile_id != profile_id:
            raise ValueError("Select an available agent linked to this profile.")
    elif project_id is None:
        profile = await db.get(Profile, profile_id)
        if profile is None or profile.merged_into_profile_id is not None:
            raise ValueError("Select an existing directory profile.")
        if profile.profile_kind != "human":
            eligible = await db.scalar(select(AgentActor.id).where(AgentActor.profile_id == profile_id,
                AgentActor.enabled, AgentActor.lifecycle_state == "active").limit(1))
            if eligible is None:
                raise ValueError("Select an active agent linked to this profile.")


async def require_assignee(db, project_id, assignee_id):
    if project_id is None or assignee_id is None:
        return
    scope = await resolve_project_team(db, project_id, lock=True)
    if scope.required:
        profile_id = await db.scalar(select(TeamMember.profile_id).where(TeamMember.id == assignee_id))
        if profile_id not in scope.profile_ids:
            raise ValueError("Select a capacity row on the project's effective operating team.")


def clear_planned_choice(task):
    if task.planned_actor_id is not None:
        task.planned_actor_id = task.planned_binding_id = None
        task.planned_binding_revision = task.planned_team_revision = None
