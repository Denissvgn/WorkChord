"""Operating membership is independent of identity, runtime and allocation."""
from datetime import date

import pytest
from sqlalchemy import func, select

from app.authority import Authority, AuthorityError
from app.commands import PlanningConflict, command_transaction
from app.models.agent import AgentActor
from app.models.calendar import Calendar
from app.models.iteration import Iteration
from app.models.operating_teams import OperatingTeamEvent
from app.models.team_member import TeamMember, TeamMemberProfile
from app.schemas.operating_teams import ActorRef, OperatingTeamChange, OperatingTeamCreate
from app.schemas.project import InitiativeCreate, InitiativeUpdate, ProjectCreate, ProjectUpdate
from app.schemas.team import TeamMemberCreate, TeamMemberUpdate
from app.services.operating_teams import (
    OperatingTeamService, actor_directory, initialize_team_policy, list_teams, require_assignee,
    resolve_project_team, teams_required, transition_report,
)
from app.services.project_service import ProjectService
from app.services.team_service import TeamService
from tests.test_delivery_scenarios import delivery_store


def operator(db):
    db.info["authority"] = Authority(None, "system", workspace_role="operator")
    return OperatingTeamService(db)


async def test_directory_visibility_and_reuse(db_session, actor_factory, profile_factory):
    db = db_session
    service = operator(db)
    person = await profile_factory(profile_kind="human", display_name="Casey")
    shared = await profile_factory(profile_kind="hybrid")
    first = await actor_factory(profile=shared)
    second = await actor_factory(profile=shared)
    disabled = await actor_factory(enabled=False, profile=shared)
    await actor_factory()
    await db.commit()
    assert person.id == first.id
    directory = await actor_directory(db, limit=2)
    assert directory.next_offset == 2
    assert {a.id for a in directory.items} == {first.id, second.id}
    page = await actor_directory(db, offset=2)
    assert {a.reason for a in page.items} == {"inactive", "profile_required", None, "person_mapping_required"}
    assert (await actor_directory(db, q="casey")).items[0].kind == "person"
    refs = [ActorRef(kind="person", id=person.id), ActorRef(kind="agent", id=first.id)]
    local_agent = Authority(None, "agent", local=True, actor_id=first.id, profile_id=shared.id,
                            scopes=frozenset({"planning:read"}))
    blocked = ActorRef(kind="agent", id=disabled.id)
    key = first.api_key_hash
    draft = await service.save(OperatingTeamCreate(name="Draft"))
    assert not await teams_required(db)
    team = await service.save(OperatingTeamChange(expected_version=1, members=refs), draft.id)
    assert await teams_required(db)
    other = await service.save(OperatingTeamCreate(name="Other", members=refs[1:]))
    report = await transition_report(db)
    assert report.shared_profiles == [shared.id]
    assert report.records["shared_profiles"][0].name == shared.display_name
    for invalid in ([refs[0], refs[0]], [blocked], [ActorRef(kind="person", id=9999)]):
        with pytest.raises(ValueError):
            await service.save(OperatingTeamCreate(name="Invalid", members=invalid))
    with pytest.raises(PlanningConflict):
        await service.save(OperatingTeamChange(expected_version=1, members=[]), team.id)
    await service.save(OperatingTeamChange(expected_version=2, members=refs[:1]), team.id)
    assert (await db.get(AgentActor, refs[1].id)).api_key_hash == key
    assert (await list_teams(db))[1].members == other.members
    assert await db.scalar(select(func.count()).select_from(OperatingTeamEvent)) == 4
    db.info["authority"] = Authority(None, "human", workspace_role="member")
    directory = await actor_directory(db)
    assert not directory.roster_complete and all(item.kind == "person" for item in directory.items)
    assert (await list_teams(db))[1].members == []
    with pytest.raises(AuthorityError):
        await service.save(OperatingTeamCreate(name="Denied"))
    db.info["authority"] = local_agent
    assert not (await actor_directory(db, q="Casey")).items
    assert (await list_teams(db))[0].members == []
    db.info["authority"] = Authority(None, "human", local=True)
    assert (await actor_directory(db, q="Casey")).items[0].id == refs[0].id
    assert (await list_teams(db))[0].members == refs[:1]


async def test_archived_agents_do_not_consume_directory_pages(db_session, actor_factory, profile_factory):
    operator(db_session)
    archived = await actor_factory(enabled=False, lifecycle_state="disabled", directory_archived_revision=1)
    disabled = await actor_factory(enabled=False, lifecycle_state="disabled")
    person = await profile_factory(profile_kind="human")
    await db_session.commit()
    first = await actor_directory(db_session, limit=1)
    assert [(a.kind, a.id) for a in first.items] == [("agent", disabled.id)]
    assert first.next_offset == 1
    last = await actor_directory(db_session, offset=first.next_offset, limit=1)
    assert [(a.kind, a.id) for a in last.items] == [("person", person.id)]
    assert last.next_offset is None
    assert (await transition_report(db_session)).unlinked_agents == [disabled.id]
    assert (await transition_report(db_session)).records["unlinked_agents"][0].name == disabled.display_name
    archived.queue_revision += 1
    await db_session.commit()
    assert (await actor_directory(db_session, limit=1)).items[0].id == archived.id


async def test_scope_and_imports(delivery_store):
    factory, _, _ = delivery_store
    async with factory() as db:
        teams = operator(db)
        projects = ProjectService(db)
        people = [TeamMemberProfile(display_name="Jordan") for _ in range(2)]
        db.add_all(people)
        await db.flush()
        refs = [ActorRef(kind="person", id=p.id) for p in people]
        mixed = await teams.save(OperatingTeamCreate(name="Both", members=refs))
        single = await teams.save(OperatingTeamCreate(name="One", members=refs[:1]))
        initiative = await projects.create_initiative(InitiativeCreate(name="Goal", team_id=mixed.id))
        initiative_id = initiative.id
        project = await projects.create(ProjectCreate(name="Inherited", initiative_id=initiative_id))
        override = await projects.create(ProjectCreate(name="Override", initiative_id=initiative_id, team_override_id=mixed.id))
        project_id, override_id = project.id, override.id
        scope = await resolve_project_team(db, project_id)
        fixed = await resolve_project_team(db, override_id)
        assert scope.team_id == mixed.id and scope.source == "initiative"
        await projects.update_initiative(initiative_id, InitiativeUpdate(team_id=single.id, expected_team_revision=initiative.team_revision))
        now = await resolve_project_team(db, project_id)
        assert now.team_id == single.id and now.revision != scope.revision
        assert await resolve_project_team(db, override_id) == fixed
        restored = await projects.update(override_id, ProjectUpdate(team_override_id=None, expected_team_revision=fixed.revision))
        assert restored.effective_team_id == single.id
        with pytest.raises(PlanningConflict):
            await projects.update(project_id, ProjectUpdate(team_override_id=mixed.id, expected_team_revision=scope.revision))
        with pytest.raises(PlanningConflict):
            await projects.delete_initiative(initiative_id)
        with pytest.raises(ValueError):
            await projects.update(project_id, ProjectUpdate(initiative_id=None))
        with pytest.raises(ValueError):
            await projects.create(ProjectCreate(name="Missing team"))
        with pytest.raises(ValueError):
            await projects.create_initiative(InitiativeCreate(name="Missing team"))
        with pytest.raises(PlanningConflict):
            await teams.save(OperatingTeamChange(expected_version=1, archived=True), single.id)
        await projects.update(project_id, ProjectUpdate(team_override_id=mixed.id, initiative_id=None))
        iteration = Iteration(name="Sprint", project_id=project_id, calendar=Calendar(name="Year", year=2026),
                              start_date=date(2026, 1, 1), end_date=date(2026, 1, 31))
        db.add(iteration)
        await db.commit()
        iteration_id = iteration.id
        count = await db.scalar(select(func.count()).select_from(TeamMemberProfile))
        service = TeamService(db)
        with pytest.raises(ValueError, match="profile ID"):
            await service.create(iteration_id, TeamMemberCreate(name="Jordan", position="Author"))
        with pytest.raises(ValueError, match="profile ID"):
            await service.import_members(iteration_id, '-- "Jordan" Author 100 1 0')
        from app.routers.export import _process_import
        data = {"team_members": [{"name": "Jordan", "profile_id": ref.id} for ref in refs],
                "tasks": [{"title": "Proof", "assignee_name": "Jordan", "assignee_profile_id": refs[1].id}]}
        async with command_transaction(db):
            await _process_import(iteration_id, data, db, create_snapshots=False)
        from app.models.task import Task
        member_id = await db.scalar(select(Task.assignee_id).where(Task.iteration_id == iteration_id))
        assert (await db.get(TeamMember, member_id)).profile_id == refs[1].id
        with pytest.raises(ValueError):
            await require_assignee(db, override_id, member_id)
        with pytest.raises(PlanningConflict):
            await teams.save(OperatingTeamChange(expected_version=1, members=refs[:1]), mixed.id)
        with pytest.raises(ValueError):
            await service.update(member_id, TeamMemberUpdate(profile_id=None))
        assert await db.scalar(select(func.count()).select_from(TeamMemberProfile)) == count


async def test_new_workspace_requires_registration_and_teams(db_session):
    from app.models.system_settings import SystemSetting
    from app.services.operating_teams import TEAM_POLICY_KEY

    db = db_session
    await initialize_team_policy(db)
    await db.commit()
    await initialize_team_policy(db)
    assert await db.scalar(select(func.count()).select_from(OperatingTeamEvent)) == 0
    assert (await db.scalars(select(SystemSetting.value_json).where(SystemSetting.key == TEAM_POLICY_KEY))).all() == [True]
    assert await teams_required(db)
    with pytest.raises(ValueError):
        await ProjectService(db).create_initiative(InitiativeCreate(name="Missing team"))


async def test_shared_profile_never_grants_sibling_membership(db_session, actor_factory, profile_factory):
    db = db_session
    teams = operator(db)
    profile = await profile_factory()
    eligible, outsider = await actor_factory(profile=profile), await actor_factory(profile=profile)
    ref = ActorRef(kind="agent", id=eligible.id)
    team = await teams.save(OperatingTeamCreate(name="Workers", members=[ref]))
    project = await ProjectService(db).create(ProjectCreate(name="Build", team_override_id=team.id))
    iteration = Iteration(name="Sprint", project_id=project.id, calendar=Calendar(name="Year", year=2026),
                          start_date=date(2026, 1, 1), end_date=date(2026, 1, 31))
    db.add(iteration)
    await db.commit()
    iteration_id = iteration.id
    service = TeamService(db)
    data = TeamMemberCreate(name="Ignored", position="Worker", profile_id=profile.id, agent_id=eligible.id)
    outsider_id = outsider.id
    with pytest.raises(ValueError, match="outside"):
        await service.import_members(iteration_id, '-- "Worker" Developer 100 1 0',
                                     profile_ids=[data.profile_id], agent_ids=[outsider_id])
    with pytest.raises(ValueError, match="outside"):
        await service.create(iteration_id, data.model_copy(update={"agent_id": outsider_id}))
    member = await service.create(iteration_id, data)
    assert member.profile_id == data.profile_id
    with pytest.raises(ValueError, match="already assigned"):
        await service.create(iteration_id, data)
    with pytest.raises(PlanningConflict):
        await service.delete_profile(data.profile_id)


async def test_backfill_is_reviewed_restartable_and_never_guesses(delivery_store):
    from app.models.project import Initiative, Project
    from app.schemas.operating_teams import TeamMapping
    from app.services.team_transition import TeamTransition

    factory, scenario, _ = delivery_store
    async with factory() as db:
        teams = operator(db)
        person = TeamMemberProfile(display_name="Jordan")
        initiative = Initiative(name="Legacy", description="Coordinate delivery")
        project = Project(name="Standalone", description="An independent project")
        inherited = Project(name="Linked", initiative=initiative)
        db.add(project)
        await db.flush()
        iteration = Iteration(name="Old", project_id=project.id, calendar=Calendar(name="Old", year=2025),
                              start_date=date(2025, 1, 1), end_date=date(2025, 2, 1))
        unknown = TeamMember(name="Unknown", position="QA", iteration=iteration)
        db.add_all([person, unknown, initiative, project, inherited])
        await db.commit()
        await initialize_team_policy(db)
        await db.commit()
        assert await teams_required(db)
        before = await transition_report(db)
        assert unknown.id in before.unmapped_allocations and project.id in before.unmapped_projects
        for key, rows in before.records.items():
            assert [row.id for row in rows] == getattr(before, key)
        goal = next(row for row in before.records["unmapped_initiatives"] if row.id == initiative.id)
        assert (goal.name, goal.description) == ("Legacy", "Coordinate delivery")
        projects = {row.id: row for row in before.records["unmapped_projects"]}
        assert projects[project.id].description == "An independent project"
        assert projects[inherited.id].initiative_name == "Legacy"
        capacity = next(row for row in before.records["unmapped_allocations"] if row.id == unknown.id)
        assert (capacity.name, capacity.description, capacity.iteration_name, capacity.project_name) == (
            "Unknown", "QA", "Old", "Standalone")
        assert (capacity.iteration_id, capacity.project_id) == (iteration.id, project.id)
        ref = ActorRef(kind="person", id=person.id)
        team = await teams.save(OperatingTeamCreate(name="Review", members=[ref]))
        mapping = TeamMapping(allocations={unknown.id: ref}, initiatives={initiative.id: team.id},
                              projects={project.id: team.id})
        service = TeamTransition(db)
        first = await service.map_existing(mapping)
        assert first == await service.map_existing(mapping)
        assert before == await transition_report(db)
        with pytest.raises(PlanningConflict):
            await service.map_existing(mapping.model_copy(update={"dry_run": False, "expected_digest": "0"*64}))
        assert before == await transition_report(db)
        approved = mapping.model_copy(update={"dry_run": False, "expected_digest": first.digest})
        applied = await service.map_existing(approved)
        assert applied.changed == first.changed and len(applied.changed) == 3
        assert (await service.map_existing(approved)).changed == []
        assert applied.remaining == await transition_report(db)
        assert not set(mapping.projects).intersection(applied.remaining.unmapped_projects)
        assert not set(mapping.initiatives).intersection(applied.remaining.unmapped_initiatives)
        assert not set(mapping.allocations).intersection(applied.remaining.unmapped_allocations)


@pytest.mark.parametrize("dialect", [
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network]),
])
def test_upgrading_legacy_scope_does_not_infer_membership(dialect, request, tmp_path, configure_database):
    from datetime import datetime, timezone
    import sqlalchemy as sa
    from alembic import command
    from app.services.upgrade_service import alembic_config

    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_transition.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = sa.create_engine(url)
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, "20261211_0067")
            now = datetime.now(timezone.utc)
            projects = sa.Table("projects", sa.MetaData(), autoload_with=db)
            db.execute(projects.insert().values(id=1, name="Legacy", health="unknown", status="planned",
                                                sort_order=0, created_at=now, updated_at=now))
            if dialect == "sqlite":
                db.execute(sa.text("UPDATE sqlite_sequence SET seq=51 WHERE name='projects'"))
                db.execute(sa.text("DELETE FROM sqlite_sequence WHERE name='tasks'"))
                db.execute(sa.text("INSERT INTO sqlite_sequence(name, seq) VALUES ('tasks', 72)"))
                sequences = sa.text("SELECT name, seq FROM sqlite_sequence WHERE name IN ('projects','tasks')")
            db.commit()
            for _ in range(2):
                command.upgrade(config, "head")
                assert db.execute(sa.text("SELECT id, team_override_id FROM projects")).all() == [(1, None)]
                assert db.scalar(sa.text("SELECT count(*) FROM operating_team_members")) == 0
                if dialect == "sqlite":
                    assert dict(db.execute(sequences).all()) == {"projects": 51, "tasks": 72}
                db.commit()
                command.downgrade(config, "20261211_0067")
                assert db.scalar(sa.text("SELECT name FROM projects WHERE id=1")) == "Legacy"
                if dialect == "sqlite":
                    assert dict(db.execute(sequences).all()) == {"projects": 51, "tasks": 72}
                db.commit()
    finally:
        engine.dispose()
