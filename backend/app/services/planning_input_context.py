"""Complete permission-safe observations for shared planning input mutations."""

from sqlalchemy import select

from app.authority import AuthorityError, internal_authority, require_operator, require_project
from app.commands import PlanningConflict
from app.config import get_settings


class PlanningInputUnavailable(LookupError):
    """A shared planning input is absent or outside the authorized graph."""


async def prospective_member_profiles(db, values):
    """Resolve import and allocation intent without creating profiles or changing data."""
    import csv
    from io import StringIO
    from itertools import islice
    from app.models.team_member import TeamMember
    from app.services.team_service import TeamService
    from app.utils.import_parser import parse_team_members_text

    data = values.get('data')
    data = data.model_dump(exclude_unset=True) if hasattr(data, 'model_dump') else dict(data or {})
    candidates = [data] if data.get('profile_id') or data.get('name') or data.get('email') else []
    text = values.get('text', data.get('text'))
    if text:
        if len(text.encode()) > 2 * 1024 * 1024 or len(text.splitlines()) > 500:
            raise PlanningConflict('planning_scope_oversized', 'Preview at most 500 member rows at a time.')
        parsed = parse_team_members_text(text)
        mapped = values.get('profile_ids', data.get('profile_ids'))
        if mapped is not None and len(parsed) != len(mapped):
            raise ValueError("Map each imported row to exactly one existing profile ID.")
        agents = values.get('agent_ids', data.get('agent_ids'))
        if agents is not None and len(agents) != len(parsed):
            raise ValueError("Provide one agent ID or null per imported row.")
        candidates += [{'name': member.name, 'profile_id': mapped[i] if mapped else None,
                        'agent_id': agents[i] if agents else None}
                       for i, member in enumerate(parsed)]
    imported = values.get('import_data')
    if imported is not None:
        members = imported.get('team_members', [])
        if not isinstance(members, list) or len(members) > 500 or any(not isinstance(row, dict) for row in members):
            raise ValueError('Import at most 500 team member objects at a time')
        candidates += members
    ids = set()
    with internal_authority(db):
        csv_text = values.get('csv_text', data.get('csv_text'))
        if csv_text:
            if len(csv_text.encode()) > 2 * 1024 * 1024:
                raise PlanningConflict('planning_scope_oversized', 'Preview at most 500 vacation rows at a time.')
            rows = list(islice(csv.DictReader(StringIO(csv_text)), 501))
            if len(rows) > 500:
                raise PlanningConflict('planning_scope_oversized', 'Preview at most 500 vacation rows at a time.')
            members = (await db.scalars(select(TeamMember).where(TeamMember.iteration_id == values.get('iteration_id')).limit(501))).all()
            if len(members) > 500:
                raise PlanningConflict('planning_scope_oversized', 'This team exceeds the supported context limit.')
            for member in members:
                if member.profile_id and any(str(member.id) == str(row.get('member_id', '')).strip()
                    or member.email and member.email.strip().lower() == str(row.get('email', '')).strip().lower() for row in rows):
                    ids.add(member.profile_id)
        service = TeamService(db)
        for candidate in candidates:
            if values.get("iteration_id") and not values.get("member_id"):
                from app.services.operating_teams import require_capacity_profile
                await require_capacity_profile(db, values["iteration_id"], candidate.get("profile_id"), candidate.get("agent_id"))
            profile = await service._resolve_profile_for_member(name=candidate.get('name', ''), email=candidate.get('email'),
                profile_id=candidate.get('profile_id'), create_if_missing=False)
            if profile is not None:
                ids.add(profile.id)
    return ids


async def affected_iteration_ids(db, kind, values):
    """Resolve one complete scope for both read observations and atomic writes."""
    from app.models.calendar import Calendar, iteration_annual_calendars, profile_annual_calendars
    from app.models.capacity import ProfileAvailability
    from app.models.iteration import Iteration
    from app.models.project import Project
    from app.models.task import Task
    from app.models.team_member import TeamMember, TeamMemberProfile, Vacation

    resource = {"calendar": Calendar, "project": Project, "iteration": Iteration,
                "profile": TeamMemberProfile, "member": TeamMember, "vacation": Vacation}
    field = {"calendar": "calendar_id", "project": "project_id", "iteration": "iteration_id",
             "profile": "profile_id", "member": "member_id", "vacation": "vacation_id"}.get(kind)
    identifier = values.get(field) if field else None
    entity = None
    if identifier is not None:
        entity = await db.get(resource[kind], identifier, populate_existing=True)
        if entity is None:
            raise PlanningInputUnavailable("Planning input not found or inaccessible")
    authority = db.info.get("authority")
    trusted = authority is None and get_settings().workchord_auth_mode == "trusted_local" or authority is not None and authority.local
    if kind in {"calendar", "profile"} and not trusted:
        require_operator(db)
    if kind == "project":
        require_project(db, identifier, "edit")
    with internal_authority(db):
        if kind == "calendar":
            indirect = select(iteration_annual_calendars.c.iteration_id).where(iteration_annual_calendars.c.calendar_id == identifier)
            profile_years = select(profile_annual_calendars.c.profile_id).where(profile_annual_calendars.c.calendar_id == identifier)
            direct = select(Iteration.id).where((Iteration.calendar_id == identifier) | Iteration.id.in_(indirect))
            shared = select(TeamMember.iteration_id).join(ProfileAvailability, ProfileAvailability.profile_id == TeamMember.profile_id).where(
                (ProfileAvailability.calendar_id == identifier) | ProfileAvailability.profile_id.in_(profile_years), TeamMember.iteration_id.is_not(None))
            query = direct.union(shared)
        elif kind == "project":
            query = select(Iteration.id).where(Iteration.project_id == identifier).union(
                select(Task.iteration_id).where(Task.project_id == identifier, Task.iteration_id.is_not(None)))
        elif kind == "profile":
            query = select(TeamMember.iteration_id).where(TeamMember.profile_id == identifier, TeamMember.iteration_id.is_not(None)).distinct()
        else:
            iteration_id = values.get("iteration_id")
            if kind == "iteration":
                iteration_id = identifier
            elif entity is not None and kind == "member":
                iteration_id = entity.iteration_id
            elif entity is not None and kind == "vacation":
                iteration_id = await db.scalar(select(TeamMember.iteration_id).where(TeamMember.id == entity.team_member_id))
            query = select(Iteration.id).where(Iteration.id == iteration_id)
            if kind in {'member', 'vacation'}:
                profile_ids = await prospective_member_profiles(db, values)
                member = entity if kind == 'member' else await db.get(TeamMember, entity.team_member_id) if entity is not None else None
                if member is not None and member.profile_id is not None:
                    profile_ids.add(member.profile_id)
                query = query.union(select(TeamMember.iteration_id).where(TeamMember.profile_id.in_(profile_ids), TeamMember.iteration_id.is_not(None)))
        ids = sorted(set((await db.scalars(query.limit(501))).all()))
        if len(ids) > 500:
            raise PlanningConflict("planning_scope_oversized", "This planning input affects more than the supported revision context limit.")
        if authority is not None and not authority.operator and not authority.local:
            scopes = set((await db.scalars(select(Iteration.project_id).where(Iteration.id.in_(ids)))).all())
            scopes.update((await db.scalars(select(Task.project_id).where(Task.iteration_id.in_(ids)).distinct())).all())
            if any(not authority.allows(scope, "read") for scope in scopes):
                raise AuthorityError("incomplete_authorized_graph", "This context requires access to all scheduling inputs.")
            if kind in {"iteration", "member", "vacation"} and any(not authority.allows(scope, "edit") for scope in scopes):
                raise AuthorityError()
    return ids


async def observe_planning_input(db, kind, resource_id, *, creating_member=False, intent=None):
    """Read data and revisions together; reject drift without advancing any state."""
    import json
    from app.models.calendar import Calendar
    from app.models.iteration import Iteration
    from app.models.project import Project
    from app.models.team_member import TeamMember, TeamMemberProfile, Vacation

    field = {"calendar": "calendar_id", "project": "project_id", "iteration": "iteration_id",
             "profile": "profile_id", "member": "member_id", "vacation": "vacation_id"}[kind]
    values = {"iteration_id": resource_id} if creating_member else {field: resource_id}
    if intent:
        values['data'] = intent
    model = Iteration if creating_member else {"calendar": Calendar, "project": Project,
        "iteration": Iteration, "profile": TeamMemberProfile, "member": TeamMember, "vacation": Vacation}[kind]

    async def revisions():
        ids = await affected_iteration_ids(db, kind, values)
        with internal_authority(db):
            return dict((await db.execute(select(Iteration.id, Iteration.revision).where(Iteration.id.in_(ids)).order_by(Iteration.id))).all())

    before = await revisions()
    columns = list(model.__table__.columns)
    if model is Project:
        # Observe the inherited roster and the project fields in a single statement.
        columns.append(Project)
    row = (await db.execute(select(*columns).where(model.id == resource_id)
                            .execution_options(populate_existing=True))).mappings().first()
    if row is None:
        raise PlanningInputUnavailable("Planning input not found or inaccessible")
    resource = dict(row)
    if model is Project:
        project = resource.pop("Project")
        resource.update(team_revision=project.team_revision, effective_team_id=project.effective_team_id,
                        effective_team_source=project.effective_team_source)
    if kind == "iteration":
        from app.models.calendar import iteration_annual_calendars
        annual = iteration_annual_calendars.c
        resource["additional_calendar_ids"] = list((await db.scalars(
            select(annual.calendar_id).where(annual.iteration_id == resource_id).order_by(annual.calendar_id)
        )).all())
    if kind == 'member' and not creating_member:
        vacations = (await db.execute(select(*Vacation.__table__.columns).where(Vacation.team_member_id == resource_id)
            .order_by(Vacation.id).limit(501))).mappings().all()
        if len(vacations) > 500:
            raise PlanningConflict('planning_scope_oversized', 'This member exceeds the supported vacation context limit.')
        resource['vacations'] = [dict(vacation) for vacation in vacations]
        from app.models.team_member import TeamMemberCapacityAdjustment as Adjustment
        adjustments = (await db.execute(select(*Adjustment.__table__.columns).where(Adjustment.team_member_id == resource_id,
            Adjustment.withdrawn_at.is_(None)).order_by(Adjustment.start_date, Adjustment.id).limit(501))).mappings().all()
        if len(adjustments) > 500:
            raise PlanningConflict('planning_scope_oversized', 'This member exceeds the supported adjustment context limit.')
        resource['capacity_adjustments'] = [dict(adjustment) for adjustment in adjustments]
    if kind == 'profile':
        from app.models.team_member import TeamMemberProfileSkill
        skills = (await db.execute(select(*TeamMemberProfileSkill.__table__.columns)
            .where(TeamMemberProfileSkill.profile_id == resource_id).order_by(TeamMemberProfileSkill.id).limit(501))).mappings().all()
        if len(skills) > 500:
            raise PlanningConflict('planning_scope_oversized', 'This profile exceeds the supported initial skill context limit.')
        resource['skills'] = [dict(skill) for skill in skills]
    after = await revisions()
    if before != after:
        raise PlanningConflict("planning_context_changed", "Planning input changed during this initial read. Reload before opening a draft.")
    if len(json.dumps(before, separators=(",", ":")).encode()) > 16384:
        raise PlanningConflict("planning_scope_oversized", "The complete revision context exceeds the supported header limit.")
    return {"kind": kind, "resource_id": resource_id, "resource": resource,
            "expected_revisions": before, "complete": True}
