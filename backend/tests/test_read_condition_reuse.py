"""The row conditions of a caller are kept within one transaction of one session, and never serve another caller.

A session keeps the conditions of its last scoped statement with the values that decided them. These tests
change one value at a time, in the order A B A B, and read rows; they check how the values are taken from the
authority, how long the conditions live, and that a request really builds them once.
"""

import asyncio
import copy
import dataclasses
import gc
import itertools
import json
import os
from datetime import UTC, date, datetime
from pathlib import Path
import subprocess
import sys
import weakref

import httpx
import pytest
from sqlalchemy import insert, select, update
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.orm import selectinload

from app import authority as authority_module
from app import database, mcp_server
from app.authority import Authority, AuthorityError, _ReadScope, attributed_command, internal_authority
from app.commands import command_transaction
from app.config import get_settings
from app.database import Base
from app.main import app
from app.models.agent import AgentActor, AgentTeamTopology, AgentTeamTopologyMember
from app.models.identity import Principal, ProjectMembership
from app.models.label import Label, LabelGroup
from app.models.project import Project
from app.models.saved_view import SavedView
from app.models.task import Task
from app.models.team_member import TeamMemberProfile
from app.models.time_entry import TimeEntry
from app.models.user_session import UserSession
from app.services.agent_service import hash_api_key
from app.services.identity_service import IdentityService, initialize_control_plane
from app.services.merge_approval_service import _command_snapshot, _restore_command
from app.services.pm_ownership_service import PMOwnership, begin_pm_command
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401

# No id belongs to two kinds of row, so an id taken from the wrong attribute finds other rows or none.
ONE, TWO = 11, 12
PM, WORKER, OUTSIDER, SECOND_PM = 21, 22, 23, 24
PM_PRINCIPAL, WORKER_PRINCIPAL, OUTSIDER_PRINCIPAL, SECOND_PM_PRINCIPAL, ANNA, BEN = 31, 32, 33, 34, 35, 36
PROFILES = {PM: 41, WORKER: 42, OUTSIDER: 43, SECOND_PM: 44}
FIRST_SESSION, SECOND_SESSION = 51, 52
NAMES = {PM: "pm", WORKER: "worker", OUTSIDER: "outsider", SECOND_PM: "second pm"}
KEYS = {actor: f"read-condition-{name.replace(' ', '-')}-key" for actor, name in NAMES.items()}
ADMIN = {"X-Admin-API-Key": "read-condition-operator-key"}


def member(actor, role):
    text = {name: "x" for name in ("scope_preset", "profile_key", "skill_package_name", "skill_package_version",
                                   "skill_package_checksum", "default_model_binding_key", "desired_member_digest")}
    return AgentTeamTopologyMember(
        topology_id=1, actor_id=actor, actor_key=NAMES[actor], actor_name=NAMES[actor], role=role,
        lifecycle_state="runtime_ready", desired_member_payload="{}", model_binding_keys="[]", assignment_modes="[]",
        runtime_ref=f"runtime://{actor}", credential_ref=f"sink/{actor}", **text)


@pytest.fixture
async def world(db_session_factory):
    """Two projects, a team of two PMs and a worker, an agent outside it, and two people."""
    async with db_session_factory() as db:
        db.add_all([Project(id=ONE, name="One"), Project(id=TWO, name="Two"), LabelGroup(id=1, key="kind", name="Kind")])
        db.add_all([TeamMemberProfile(id=profile, display_name=NAMES[actor], seed_key=NAMES[actor])
                    for actor, profile in PROFILES.items()])
        await db.flush()
        db.add_all([Task(id=1, title="in one", project_id=ONE), Task(id=2, title="in two", project_id=TWO),
                    Label(slug="kind", name="Kind", group_id=1)])
        db.add_all([AgentActor(id=actor, name=name, display_name=name, api_key_hash=hash_api_key(KEYS[actor]), enabled=True,
                               role="pm" if "pm" in name else "worker", profile_id=PROFILES[actor],
                               scopes=json.dumps(["planning:read", "planning:write", "tasks:read"]))
                    for actor, name in NAMES.items()])
        await db.flush()
        db.add_all([Principal(id=PM_PRINCIPAL + index, kind="agent", display_name=NAMES[actor], agent_actor_id=actor)
                    for index, actor in enumerate(NAMES)])
        db.add_all([Principal(id=ANNA, kind="human", display_name="Anna"), Principal(id=BEN, kind="human", display_name="Ben")])
        db.add(AgentTeamTopology(id=1, topology_key="team", manifest_digest="d" * 64, manifest_payload="{}",
                                 state="runtime_ready", primary_actor_id=PM))
        await db.flush()
        db.add_all([ProjectMembership(principal_id=PM_PRINCIPAL, project_id=ONE, role="manager"),
                    ProjectMembership(principal_id=SECOND_PM_PRINCIPAL, project_id=ONE, role="manager"),
                    ProjectMembership(principal_id=WORKER_PRINCIPAL, project_id=ONE, role="executor"),
                    ProjectMembership(principal_id=OUTSIDER_PRINCIPAL, project_id=TWO, role="executor"),
                    member(PM, "pm"), member(SECOND_PM, "pm"), member(WORKER, "worker"),
                    UserSession(id=FIRST_SESSION, principal_id=ANNA, ip_address="192.0.2.1"),
                    UserSession(id=SECOND_SESSION, principal_id=ANNA, ip_address="192.0.2.2")])
        await db.flush()
        db.add_all([SavedView(name=name, view_type="tasks", scope="personal", created_by_session_id=session)
                    for name, session in (("first", FIRST_SESSION), ("second", SECOND_SESSION))])
        await db.flush()
        moment = datetime(2026, 1, 5, tzinfo=UTC)
        await (await db.connection()).execute(insert(TimeEntry.__table__), [
            dict(project_id=ONE, principal_id=principal, request_id=str(principal), creation_digest="x", work_date=date(2026, 1, 5),
                 timezone="UTC", minutes=principal, note="", version=1, voided=False, created_at=moment, updated_at=moment)
            for principal in (PM_PRINCIPAL, WORKER_PRINCIPAL, ANNA, BEN)])
        await db.commit()


@dataclasses.dataclass(frozen=True)
class Pair:
    """Two callers that differ in one respect. ``field`` is the value of the scope that must tell them apart."""

    field: str
    first: Authority
    second: Authority
    statement: object
    sees_first: list
    sees_second: list


def person(**values):
    return Authority(**{"principal_id": ANNA, "kind": "human", "projects": {ONE: "editor"}, "profile_id": PROFILES[OUTSIDER],
                        "session_id": FIRST_SESSION, **values})


def agent(**values):
    return Authority(**{"principal_id": WORKER_PRINCIPAL, "kind": "agent", "projects": {ONE: "executor"}, "actor_id": WORKER,
                        "actor_role": "worker", "profile_id": PROFILES[WORKER], "scopes": frozenset({"planning:read"}), **values})


def manager(**values):
    return agent(**{"principal_id": PM_PRINCIPAL, "actor_id": PM, "actor_role": "pm", "profile_id": PROFILES[PM],
                    "projects": {ONE: "manager"}, "scopes": frozenset({"planning:read", "planning:write"}), **values})


TASKS, ENTRIES, ROSTER = select(Task.title), select(TimeEntry.minutes), select(AgentTeamTopologyMember.actor_name)
TEAM = ["pm", "second pm", "worker"]
PAIRS = {
    "another project": Pair("projects", person(), person(projects={TWO: "editor"}), TASKS, ["in one"], ["in two"]),
    "a project lost": Pair("projects", person(projects={ONE: "editor", TWO: "viewer"}), person(), TASKS, ["in one", "in two"], ["in one"]),
    "a role that reads nothing": Pair("projects", person(), person(projects={ONE: "unknown"}), TASKS, ["in one"], []),
    "a scope lost": Pair("projects", agent(), agent(scopes=frozenset({"triage:write"})), TASKS, ["in one"], []),
    "workspace role": Pair("workspace_read", person(workspace_role="member"), person(), select(Label.slug), ["kind"], []),
    "a project role changed": Pair("managed", manager(), manager(projects={ONE: "viewer"}), ROSTER, TEAM, ["pm"]),
    "a project handed over": Pair("managed", manager(pm_ownership=PMOwnership(1, 1, PM, {})),
                                  manager(pm_ownership=PMOwnership(1, 1, PM, {ONE: (SECOND_PM, 1)})), ROSTER, TEAM, ["pm"]),
    "the same agent as a worker": Pair("managed", manager(), manager(actor_role="worker"), ROSTER, TEAM, ["pm"]),
    "a read-only credential": Pair("managed", manager(), manager(read_only=True), ROSTER, TEAM, ["pm"]),
    "a person with the values of a PM": Pair("managed", manager(), manager(kind="human"), ROSTER, TEAM, ["pm"]),
    "a PM with a workspace role": Pair("workspace_read", manager(projects={}), manager(projects={}, workspace_role="member"),
                                       ROSTER, ["pm"], TEAM),
    "person or agent": Pair("person", person(), person(kind="agent", scopes=frozenset({"planning:read"})), ENTRIES, [ANNA], []),
    "principal": Pair("principal_id", person(), person(principal_id=BEN), ENTRIES, [ANNA], [BEN]),
    "actor": Pair("actor_id", agent(), agent(actor_id=SECOND_PM), ROSTER, ["worker"], ["second pm"]),
    "profile": Pair("profile_id", person(), person(profile_id=PROFILES[WORKER]), select(TeamMemberProfile.display_name),
                    ["outsider"], ["worker"]),
    "sign-in session": Pair("session_id", person(principal_id=None), person(principal_id=None, session_id=SECOND_SESSION),
                            select(SavedView.name), ["first"], ["second"]),
}


@pytest.fixture
def counts(monkeypatch):
    """How often conditions were asked for and how often they were built."""
    seen = {"asked": 0, "built": 0}
    ask, build = authority_module._kept_scope_conditions, authority_module._build_scope_conditions

    def asked(*args, **kwargs):
        seen["asked"] += 1
        return ask(*args, **kwargs)

    def built(scope):
        seen["built"] += 1
        return build(scope)

    monkeypatch.setattr(authority_module, "_kept_scope_conditions", asked)
    monkeypatch.setattr(authority_module, "_build_scope_conditions", built)
    return seen


def kept(db):
    return db.info.get("scope_conditions")


async def read(db, authority, statement=TASKS):
    db.info["authority"] = authority
    return sorted((await db.scalars(statement)).all())


@both_databases
@pytest.mark.usefixtures("world")
@pytest.mark.parametrize("name", PAIRS)
async def test_a_caller_never_reads_with_the_conditions_of_another(db_session_factory, counts, name):
    pair = PAIRS[name]
    async with db_session_factory() as db:
        for authority, rows in ((pair.first, pair.sees_first), (pair.second, pair.sees_second)) * 2:
            assert await read(db, authority, pair.statement) == rows
            assert await read(db, authority, pair.statement) == rows
    assert counts == {"asked": 8, "built": 4}


def test_every_value_that_decides_has_a_pair_that_differs_in_it():
    """A new field needs a pair of callers above; the mapped classes have a test of their own."""
    fields = {field.name for field in dataclasses.fields(_ReadScope)}
    assert {pair.field for pair in PAIRS.values()} == fields - {"mappers"}
    assert all(field.compare for field in dataclasses.fields(_ReadScope))
    for name, pair in PAIRS.items():
        scopes = [authority_module._read_scope(authority, reading=True) for authority in (pair.first, pair.second)]
        assert getattr(scopes[0], pair.field) != getattr(scopes[1], pair.field), name


def filled(authority, *, reading=True):
    scope = authority_module._read_scope(authority, reading=reading)
    hash(scope)  # A list, a dictionary or a set in it could change after the conditions were built.
    assert scope.mappers == frozenset(Base.registry.mappers)
    return {field.name: getattr(scope, field.name) for field in dataclasses.fields(scope) if field.name != "mappers"}


def test_each_value_comes_from_its_own_attribute():
    caller = manager(principal_id=101, actor_id=102, profile_id=103, session_id=104, projects={1: "manager", 2: "viewer", 3: "unknown"})
    expected = dict(projects=(1, 2), workspace_read=False, managed=(1,), person=False,
                    principal_id=101, actor_id=102, profile_id=103, session_id=104)
    assert filled(caller) == expected

    def changed(**values):
        return filled(dataclasses.replace(caller, **values))
    assert filled(caller, reading=False) == {**expected, "managed": ()}
    assert changed(actor_role="worker") == {**expected, "managed": ()}
    assert changed(actor_role="verifier") == {**expected, "managed": ()}
    assert changed(read_only=True) == {**expected, "managed": ()}
    assert changed(scopes=frozenset({"planning:read"})) == {**expected, "managed": ()}
    assert changed(scopes=frozenset()) == {**expected, "managed": (), "projects": ()}
    assert changed(kind="human") == {**expected, "managed": (), "person": True}
    assert changed(actor_id=None) == {**expected, "managed": (), "actor_id": None}
    assert changed(workspace_role="member") == {**expected, "managed": (), "workspace_read": True}
    assert changed(principal_id=None) == {**expected, "principal_id": None}
    assert changed(profile_id=None) == {**expected, "profile_id": None}
    assert changed(session_id=None) == {**expected, "session_id": None}
    assert changed(pm_ownership=PMOwnership(1, 1, 102, {1: (105, 1)})) == {**expected, "managed": ()}
    assert changed(pm_ownership=PMOwnership(1, 1, 105, {1: (102, 1)})) == expected
    # What only the audit, the review rules or an admin write look at decides nothing here.
    assert changed(source="mcp", correlation_id="other", reason="why", review_override=True, elevated_until=datetime.now(UTC),
                   local_admin_confirmed=True, local_admin=True, local_integrity=("csrf_missing", None)) == expected


def compiled(conditions, dialect):
    texts = {}
    for model, condition in conditions.items():
        statement = condition.compile(dialect=dialect)
        texts[model.__name__] = str(statement), statement.params
    return texts


@pytest.mark.parametrize("dialect", [sqlite.dialect(), postgresql.dialect()], ids=lambda dialect: dialect.name)
async def test_kept_conditions_equal_fresh_ones_for_many_callers(db_session, dialect):
    """This proves the keeping. Both sides take their values the same way, so a value taken wrongly shows above, not here."""
    callers = [
        Authority(principal, kind, workspace_role=workspace, projects=projects, actor_id=actor, actor_role=role, profile_id=profile,
                  session_id=session, scopes=scopes, read_only=read_only)
        for (principal, actor, profile, session), kind, workspace, projects, role, scopes, read_only in itertools.product(
            [(7, 5, None, None), (None, None, None, 4)], ["human", "agent"], [None, "member"],
            [{}, {1: "manager", 2: "viewer"}], ["worker", "pm"], [frozenset(), frozenset({"planning:write", "tasks:read"})], [False, True])]
    session = db_session.sync_session
    for number, caller in enumerate(callers):
        for reading in (True, False, True) if number % 2 else (False, True):
            first = authority_module._kept_scope_conditions(session, caller, reading=reading)
            assert authority_module._kept_scope_conditions(session, caller, reading=reading) is first
        assert compiled(first, dialect) == compiled(authority_module._scope_conditions(caller, reading=True), dialect)


def test_a_class_that_is_mapped_later_has_its_condition():
    backend = Path(__file__).resolve().parents[1]
    result = subprocess.run([sys.executable, "-m", "tests.support.late_mapping_child"], cwd=backend, capture_output=True, text=True,
                            timeout=120, env={**os.environ, "PYTHONPATH": str(backend)})
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout.splitlines()[-1]) == {"its own table": [1], "a table that is mapped already": [1]}


@both_databases
@pytest.mark.usefixtures("world")
async def test_a_bulk_write_after_a_read_has_its_own_conditions(db_session_factory):
    async with db_session_factory() as db:
        assert await read(db, manager(), ROSTER) == TEAM
        for model, values in ((AgentTeamTopologyMember, {"ack_attempt_count": 1}), (TeamMemberProfile, {"display_name": "x"})):
            with pytest.raises(AuthorityError) as refused:
                await db.execute(update(model).values(**values))
            assert refused.value.code == "unscoped_write_denied"
        # The refusal comes first today, so the condition itself is looked at.
        reading, writing = (authority_module._kept_scope_conditions(db.sync_session, manager(), reading=reading)
                            for reading in (True, False))
        assert "agent_team_topologies" in str(reading[AgentTeamTopologyMember])
        assert "agent_team_topologies" not in str(writing[AgentTeamTopologyMember])
        rename = update(Task).values(title="renamed").execution_options(synchronize_session=False)
        assert (await db.execute(rename.where(Task.project_id == ONE))).rowcount == 1
        db.info["authority"] = manager(projects={TWO: "manager"})
        with pytest.raises(AuthorityError) as refused:
            await db.execute(rename.where(Task.project_id == ONE))
        assert refused.value.code == "permission_denied"


@both_databases
@pytest.mark.usefixtures("world")
async def test_the_authority_changes_in_the_middle(db_session_factory, counts):
    everything = ["in one", "in two"]
    async with db_session_factory() as db:
        caller = person(projects={ONE: "editor"})
        assert await read(db, caller) == ["in one"]
        with internal_authority(db):
            assert await read(db, caller) == everything
        assert await read(db, person(workspace_role="owner")) == everything
        assert await read(db, None) == everything
        assert await read(db, caller) == ["in one"]
        async with attributed_command(db, reason="Another reason", correlation_id="other"):
            assert db.info["authority"].reason == "Another reason"
            assert await read(db, db.info["authority"]) == ["in one"]
        assert counts == {"asked": 3, "built": 1}
        caller.projects[TWO] = "viewer"
        assert await read(db, caller) == everything
        del caller.projects[ONE]
        assert await read(db, caller) == ["in two"]


@both_databases
@pytest.mark.usefixtures("world")
async def test_a_command_that_is_put_back_leaves_no_conditions_of_the_other_caller(db_session_factory):
    """A held acceptance runs as its approver inside a savepoint; a refusal puts the session's state back."""
    async with db_session_factory() as db, command_transaction(db, mode="preview"):
        assert await read(db, person()) == ["in one"]
        before, snapshot = kept(db), _command_snapshot(db)
        savepoint = await db.begin_nested()
        assert await read(db, person(projects={TWO: "editor"})) == ["in two"]
        await savepoint.rollback()
        db.info["authority"] = person()
        _restore_command(db, snapshot)
        assert kept(db) is before
        assert await read(db, person()) == ["in one"]
        assert await read(db, person(projects={TWO: "editor"})) == ["in two"]


@both_databases
@pytest.mark.usefixtures("world")
async def test_an_object_loaded_by_one_caller_loads_its_relations_for_both(db_session_factory):
    """A loaded object applies the conditions of its own statement again, beside those of the current caller.

    With equal callers this is one object twice, with unequal ones two; a compiled statement must not serve both.
    """
    async with db_session_factory() as db:
        db.add_all([Project(id=13, name="Three"), Task(id=3, title="root", project_id=ONE)])
        await db.flush()
        db.add_all([Task(id=100 + project, title=f"child {project}", project_id=project, parent_id=3) for project in (ONE, TWO, 13)])
        await db.commit()
    groups = [{ONE}, {ONE, TWO}, {ONE, 13}, {ONE, TWO, 13}, {TWO, 13}]

    def children(_session, root):
        return {child.project_id for child in root.children}
    for first, second in [*itertools.product(groups[:4], groups)] * 2:
        a, b = (person(projects=dict.fromkeys(group, "viewer")) for group in (first, second))
        for options in ([], [selectinload(Task.children)]):
            async with db_session_factory() as db:
                db.info["authority"] = a
                root = await db.scalar(select(Task).where(Task.id == 3).options(*options))
                assert await db.run_sync(children, root) == first
                db.info["authority"] = b
                db.expire(root, ["children"])
                assert await db.run_sync(children, root) == first & second


@both_databases
@pytest.mark.usefixtures("world")
async def test_conditions_live_as_long_as_the_transaction(db_session_factory):
    async with db_session_factory() as db:
        await read(db, person())
        first = kept(db)
        async with db.begin_nested():
            await read(db, person())
            assert kept(db) is first
        savepoint = await db.begin_nested()
        await read(db, person())
        await savepoint.rollback()
        assert kept(db) is first
        for end in (db.commit, db.rollback, db.close):
            await read(db, person())
            assert kept(db) is not None
            await end()
            assert kept(db) is None
        # A closed session can be used again and still holds its authority; it builds anew.
        assert sorted((await db.scalars(TASKS)).all()) == ["in one"]


@both_databases
@pytest.mark.usefixtures("world")
async def test_nothing_is_shared_or_left_after_a_session(db_session_factory):
    async with db_session_factory() as first, db_session_factory() as second:
        assert await read(first, person()) == await read(second, person()) == ["in one"]
        assert kept(first)[0] == kept(second)[0] and kept(first)[1] is not kept(second)[1]
        assert copy.copy(kept(first)) is kept(first)
        with pytest.raises(TypeError):
            kept(first)[1][Task] = None
        for number in range(50):
            await read(first, person(principal_id=1000 + number))
        assert len(kept(first)) == 2 and kept(first)[0].principal_id == 1049
        scopes = [weakref.ref(kept(session)[0]) for session in (first, second)]
    del first, second
    gc.collect()
    assert [scope() for scope in scopes] == [None, None]


async def test_a_refusal_before_any_transaction_leaves_conditions_only_for_the_same_caller(db_session_factory, world):
    """No transaction ends here, so the conditions stay with the session object. An equal caller alone may use them."""
    async with db_session_factory() as db:
        db.info["authority"] = person()
        with pytest.raises(AuthorityError):
            await db.execute(update(TeamMemberProfile).values(display_name="x"))
        assert not db.in_transaction()
        await db.close()
        assert await read(db, person(projects={TWO: "editor"})) == ["in two"]


@pytest.fixture
async def server(db_session_factory, world, monkeypatch):
    """The application over both transports, with real keys and the project roles of the database."""
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", ADMIN["X-Admin-API-Key"])
    get_settings.cache_clear()
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)
    monkeypatch.setattr(mcp_server, "_session_factory", db_session_factory)
    async with db_session_factory() as db:
        await initialize_control_plane(db)
        await db.commit()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost") as client:
        yield client
    get_settings.cache_clear()


async def finds_task(client, transport, actor, task):
    if transport == "rest":
        response = await client.get(f"/api/tasks/{task}", headers={"X-Agent-API-Key": KEYS[actor]})
        assert response.status_code in {200, 404}, response.text
        return response.status_code == 200
    token = mcp_server._http_agent_key.set(KEYS[actor])
    try:
        result = await mcp_server.mcp.call_tool("agent_get_task_detail", {"task_id": task})
    finally:
        mcp_server._http_agent_key.reset(token)
    return result[1]["result"] is not None


@both_databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_a_request_builds_its_conditions_once(db_session_factory, server, counts, transport):
    for actor, own, foreign in ((WORKER, 1, 2), (OUTSIDER, 2, 1)) * 2:
        counts.update(asked=0, built=0)
        assert await finds_task(server, transport, actor, own)
        assert counts["asked"] > 1 and counts["built"] == 1, counts
        counts.update(asked=0, built=0)
        assert not await finds_task(server, transport, actor, foreign)
        assert counts["built"] == 1, counts


@both_databases
async def test_requests_at_the_same_time_keep_their_own_conditions(db_session_factory, server):
    calls = [(WORKER, 1, True), (OUTSIDER, 1, False), (WORKER, 2, False), (OUTSIDER, 2, True)] * 3
    found = await asyncio.gather(*(finds_task(server, "rest", actor, task) for actor, task, _ in calls))
    assert found == [expected for *_, expected in calls]


@both_databases
async def test_a_pm_that_hands_over_its_project_loses_the_team_in_its_next_command(db_session_factory, server):
    async def roster():
        async with db_session_factory() as db, command_transaction(db, mode="preview"):
            authority = await IdentityService(db).actor_context(await db.get(AgentActor, PM))
            return await read(db, await begin_pm_command(db, authority, KEYS[PM]), ROSTER)

    async def hand_to(actor, revision):
        response = await server.put(f"/api/agent/team-setup/teams/team/project-owners/{ONE}", headers=ADMIN, json={
            "expected_topology_revision": 1, "actor_key": NAMES[actor], "expected_revision": revision})
        assert response.status_code == 200, response.text
    assert await roster() == TEAM
    await hand_to(SECOND_PM, 0)
    assert await roster() == ["pm"]
    await hand_to(PM, 1)
    assert await roster() == TEAM
