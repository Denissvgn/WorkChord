"""Saved-view task filter normalization and matching behavior."""

from datetime import UTC, datetime
from math import nan
from types import SimpleNamespace
from typing import Any, cast

import httpx
import pytest
import sqlalchemy as sa
from alembic import command
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app import database, mcp_agent_tools
from app.commands import command_transaction
from app.database import get_db, request_command_mode
from app.main import app
from app.models.identity import Principal
from app.models.saved_view import SavedView
from app.models.user_session import UserSession
from app.schemas.saved_view import SavedViewCreateRequest, SavedViewType
from app.services.saved_view_service import DEFAULT_SAVED_VIEW_DEFINITIONS, SavedViewService
from app.services.upgrade_service import (
    alembic_config,
    head_revision,
    run_alembic_upgrade,
    run_database_repairs,
)
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401


def service_without_database() -> SavedViewService:
    return SavedViewService(cast(AsyncSession, None))


@pytest.mark.parametrize("filters_json", [
    {"milestoneId": 12, "needsAttention": True},
    {"milestoneId": None, "needsAttention": False},
])
def test_task_milestone_and_attention_filters_normalize(filters_json: dict[str, Any]) -> None:
    filters, is_valid, invalid_reason = service_without_database().normalize_filters(
        SavedViewType.TASKS,
        filters_json,
    )

    assert is_valid is True
    assert invalid_reason is None
    assert filters["milestoneId"] == filters_json["milestoneId"]
    assert filters["needsAttention"] == filters_json["needsAttention"]


@pytest.mark.parametrize("filters_json", [
    {"milestoneId": True}, {"milestoneId": 0}, {"milestoneId": "12"},
    {"needsAttention": 1}, {"needsAttention": "true"},
])
def test_task_milestone_and_attention_filters_reject_invalid_values(filters_json: dict[str, Any]) -> None:
    filters, is_valid, invalid_reason = service_without_database().normalize_filters(
        SavedViewType.TASKS,
        filters_json,
    )

    assert filters == {}
    assert is_valid is False
    assert invalid_reason is not None


def test_legacy_task_view_filters_keep_their_values_and_default_new_filters() -> None:
    filters, is_valid, invalid_reason = service_without_database().normalize_filters(
        SavedViewType.TASKS,
        {"assigneeId": 7, "status": "planned"},
    )

    assert is_valid is True
    assert invalid_reason is None
    assert filters["assigneeId"] == 7
    assert filters["status"] == "planned"
    assert filters["milestoneId"] is None
    assert filters["needsAttention"] is None


@pytest.mark.parametrize("state", ["postponed", "canceled", "superseded"])
def test_task_view_can_be_saved_filtered_by_a_stopped_state(state: str) -> None:
    filters, is_valid, invalid_reason = service_without_database().normalize_filters(SavedViewType.TASKS, {"status": state})

    assert is_valid is True, invalid_reason
    assert filters["status"] == state


def test_task_view_still_refuses_an_unknown_status() -> None:
    _, is_valid, invalid_reason = service_without_database().normalize_filters(SavedViewType.TASKS, {"status": "paused"})

    assert is_valid is False
    assert "postponed, canceled, superseded" in (invalid_reason or "")


def task_response(
    *,
    assignee: Any = None,
    effort_days: Any = 1,
    is_deferred: bool = False,
    is_composite: bool = False,
    children: list[Any] | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        assignee=assignee,
        effort_days=effort_days,
        is_deferred=is_deferred,
        is_composite=is_composite,
        children=children or [],
        project_id=None,
        priority=5,
        status="planned",
        dependencies=[],
        is_overdue=False,
        agent_readiness=SimpleNamespace(is_ready=True),
        start_date=None,
        end_date=None,
        tags=[],
    )


@pytest.mark.parametrize(
    "planning_issue",
    [None, "unassigned", "missing-effort", "any"],
)
def test_task_planning_issue_filter_normalizes_supported_values(
    planning_issue: str | None,
) -> None:
    filters, is_valid, invalid_reason = service_without_database().normalize_filters(
        SavedViewType.TASKS,
        {"planningIssue": planning_issue},
    )

    assert is_valid is True
    assert invalid_reason is None
    assert filters["planningIssue"] == planning_issue


@pytest.mark.parametrize(
    "planning_issue",
    ["", "missing_effort", "UNASSIGNED", True, ["unassigned"]],
)
def test_task_planning_issue_filter_rejects_unknown_values(
    planning_issue: Any,
) -> None:
    filters, is_valid, invalid_reason = service_without_database().normalize_filters(
        SavedViewType.TASKS,
        {"planningIssue": planning_issue},
    )

    assert filters == {}
    assert is_valid is False
    assert invalid_reason is not None
    assert "planningIssue" in invalid_reason


@pytest.mark.asyncio
async def test_task_planning_issue_filter_persists_in_saved_view(
    db_session: AsyncSession,
) -> None:
    owner = UserSession(
        public_id="planningview",
        ip_address="127.0.0.1",
        user_agent="pytest",
    )
    db_session.add(owner)
    await db_session.flush()

    service = SavedViewService(db_session)
    created = await service.create_for_session(
        SavedViewCreateRequest(
            name="Planning blockers",
            view_type=SavedViewType.TASKS,
            filters_json={"planningIssue": "any"},
        ),
        owner.id,
    )

    stored = await service.get_by_id(created.id)
    visible = await service.get_visible_by_id(created.id, owner.id)

    assert stored is not None
    assert stored.filters_json["planningIssue"] == "any"
    assert visible is not None
    assert visible.filters_json["planningIssue"] == "any"


@pytest.mark.asyncio
async def test_task_milestone_and_attention_filters_persist_in_saved_view(
    db_session: AsyncSession,
) -> None:
    owner = UserSession(public_id="milestoneview", ip_address="127.0.0.1", user_agent="pytest")
    db_session.add(owner)
    await db_session.flush()

    service = SavedViewService(db_session)
    created = await service.create_for_session(
        SavedViewCreateRequest(
            name="Milestone follow-up",
            view_type=SavedViewType.TASKS,
            filters_json={"milestoneId": 12, "needsAttention": True},
        ),
        owner.id,
    )

    visible = await service.get_visible_by_id(created.id, owner.id)
    assert visible is not None
    assert visible.filters_json["milestoneId"] == 12
    assert visible.filters_json["needsAttention"] is True


@pytest.mark.asyncio
async def test_triage_view_keeps_every_filter_and_reads_an_older_view_with_defaults(
    db_session: AsyncSession,
) -> None:
    owner = UserSession(public_id="triageview", ip_address="127.0.0.1", user_agent="pytest")
    db_session.add(owner)
    await db_session.flush()
    filters = {
        "active": False, "statuses": ["snoozed"], "q": 'a&b %#?=+ ё "x"', "source": "x,y&z",
        "labels": ["метка/1 100%"], "needs_details": True,
    }

    service = SavedViewService(db_session)
    created = await service.create_for_session(
        SavedViewCreateRequest(
            name="Everything", view_type=SavedViewType.TRIAGE, filters_json={**filters, "future": 1}, schema_version=2,
        ),
        owner.id,
    )
    older = SavedView(
        name="Older", view_type="triage", scope="personal", filters_json={"statuses": ["new"]},
        sort_json={}, columns_json={}, created_by_session_id=owner.id, schema_version=1,
    )
    db_session.add(older)
    await db_session.flush()

    visible = await service.get_visible_by_id(created.id, owner.id)
    assert visible is not None
    assert visible.filters_json == filters
    read = await service.get_visible_by_id(older.id, owner.id)
    assert read is not None and read.is_valid
    assert read.filters_json == {
        "active": True, "statuses": ["new"], "q": "", "source": "", "labels": [], "needs_details": None,
    }


def test_task_planning_issue_matching_uses_planning_leaf_semantics() -> None:
    service = service_without_database()
    assigned = SimpleNamespace(id=7)

    unassigned = task_response(assignee=None, effort_days=2)
    missing_effort = task_response(assignee=assigned, effort_days=0)
    both = task_response(assignee=None, effort_days=nan)
    ready = task_response(assignee=assigned, effort_days=2)

    assert service._task_matches_planning_issue(unassigned, "unassigned") is True
    assert service._task_matches_planning_issue(unassigned, "missing-effort") is False
    assert service._task_matches_planning_issue(missing_effort, "unassigned") is False
    assert service._task_matches_planning_issue(missing_effort, "missing-effort") is True
    assert service._task_matches_planning_issue(both, "any") is True
    assert service._task_matches_planning_issue(ready, "any") is False

    assert service._task_matches_planning_issue(
        task_response(assignee=None, effort_days=0, is_deferred=True),
        "any",
    ) is False
    assert service._task_matches_planning_issue(
        task_response(assignee=None, effort_days=0, is_composite=True),
        "any",
    ) is False
    assert service._task_matches_planning_issue(
        task_response(
            assignee=None,
            effort_days=0,
            children=[task_response(assignee=None, effort_days=1)],
        ),
        "any",
    ) is False


def test_task_planning_issue_filter_preserves_matching_child_context() -> None:
    service = service_without_database()
    matching_child = task_response(assignee=None, effort_days=2)
    parent = task_response(
        assignee=None,
        effort_days=0,
        is_composite=True,
        children=[matching_child],
    )
    filters, is_valid, _ = service.normalize_filters(
        SavedViewType.TASKS,
        {"planningIssue": "unassigned"},
    )

    assert is_valid is True
    assert service._task_matches_filters(parent, filters, {}) is False
    assert service._task_filter_includes_row(parent, filters, {}) is True


# What a new workspace and an upgraded one both say about each built-in view.
BUILT_IN_DESCRIPTIONS = {
    "triage_needs_triage": "New requests that need review.",
    "tasks_unassigned": "Tasks without an assignee.",
    "tasks_blocked": "Tasks with a reported blocker.",
    "tasks_overdue": "Tasks forecast to finish after the iteration ends.",
    "tasks_high_priority": "Priority 1 tasks.",
    "tasks_ready_for_agent": "Tasks that satisfy explicit agent-readiness criteria.",
    "tasks_active_this_iteration": "Active tasks in the selected iteration.",
    "tasks_verification_required": "Resolved tasks waiting for an independent reviewer.",
    "tasks_executing": "Active work that someone is carrying out now.",
    "triage_agent_discovery": "Out-of-scope work that agents reported, for the PM to review.",
    "projects_at_risk": "Projects with at-risk health.",
}
# What releases up to 1.14.2 stored for the views whose wording has changed since.
RELEASED_DESCRIPTIONS = {
    "triage_needs_triage": "New intake items that need review.",
    "tasks_unassigned": "Tasks without an assigned owner.",
    "tasks_overdue": "Work forecast beyond its iteration boundary; this retains the legacy view predicate.",
    "tasks_verification_required": "Resolved tasks waiting for independent verification.",
    "tasks_executing": "Active work requiring execution supervision.",
    "triage_agent_discovery": "Out-of-scope work reported by execution agents for PM review.",
}
SEEDED_AT = datetime(2026, 1, 1, tzinfo=UTC)


async def stored_views(db: AsyncSession) -> dict[str, dict[str, Any]]:
    """Every stored column of every view, keyed by seed key, or by name for a person's own view."""
    rows = (await db.execute(sa.select(SavedView.__table__))).mappings()
    return {row["seed_key"] or row["name"]: dict(row) for row in rows}


async def change_view(db: AsyncSession, seed_key: str, **values: Any) -> None:
    await db.execute(
        sa.update(SavedView).where(SavedView.seed_key == seed_key)
        .values(**{"updated_at": SEEDED_AT, **values})
    )


async def seed_released_workspace(db: AsyncSession) -> None:
    """Built-in views as a released version left them: today's rows with the earlier descriptions."""
    await SavedViewService(db).seed_default_views()
    for seed_key in BUILT_IN_DESCRIPTIONS:
        values = {"created_at": SEEDED_AT}
        if seed_key in RELEASED_DESCRIPTIONS:
            values["description"] = RELEASED_DESCRIPTIONS[seed_key]
        await change_view(db, seed_key, **values)
    await db.commit()


async def wording_on_rest_and_mcp(factory, monkeypatch: pytest.MonkeyPatch) -> list[dict[str, tuple[str, str]]]:
    async def isolated_db(request: Request):
        async with factory() as db:
            async with command_transaction(db, mode=await request_command_mode(request)):
                yield db

    monkeypatch.setitem(app.dependency_overrides, get_db, isolated_db)
    rest: list[dict[str, Any]] = []
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        for view_type in SavedViewType:
            response = await client.get("/api/saved-views", params={"view_type": view_type.value})
            assert response.status_code == 200, response.text
            rest.extend(response.json())
    async with factory() as db:
        mcp = await mcp_agent_tools.list_saved_views(db)
    return [{view["seed_key"]: (view["name"], view["description"]) for view in views} for views in (rest, mcp)]


@both_databases
async def test_new_and_upgraded_workspaces_word_built_in_views_alike_on_rest_and_mcp(
    db_session_factory, monkeypatch: pytest.MonkeyPatch,
) -> None:
    expected = {
        definition["seed_key"]: (definition["name"], BUILT_IN_DESCRIPTIONS[definition["seed_key"]])
        for definition in DEFAULT_SAVED_VIEW_DEFINITIONS
    }
    assert set(expected) == set(BUILT_IN_DESCRIPTIONS)

    async with db_session_factory() as db:
        assert len(await SavedViewService(db).seed_default_views()) == len(expected)
        await db.commit()
    assert await wording_on_rest_and_mcp(db_session_factory, monkeypatch) == [expected, expected]

    async with db_session_factory() as db:
        for seed_key, description in RELEASED_DESCRIPTIONS.items():
            await change_view(db, seed_key, description=description)
        await db.commit()
    released = await wording_on_rest_and_mcp(db_session_factory, monkeypatch)
    assert released[0]["triage_needs_triage"][1] == "New intake items that need review."

    async with db_session_factory() as db:
        upgraded = await SavedViewService(db).seed_default_views()
        assert {view.seed_key for view in upgraded} == set(RELEASED_DESCRIPTIONS)
    assert await wording_on_rest_and_mcp(db_session_factory, monkeypatch) == [expected, expected]


@both_databases
async def test_repair_changes_only_descriptions_that_still_hold_a_released_default(db_session: AsyncSession) -> None:
    await seed_released_workspace(db_session)
    owner = Principal(kind="human", display_name="Owner")
    visitor = UserSession(public_id="ownview", ip_address="127.0.0.1", user_agent="pytest")
    db_session.add_all([owner, visitor])
    await db_session.flush()

    # Renamed, refiltered and owned rows that still carry the released description.
    await change_view(db_session, "triage_needs_triage", name="Sort these", owner_principal_id=owner.id,
                      filters_json={"statuses": ["new", "snoozed"]})
    await change_view(db_session, "tasks_overdue", sort_json={"sortKey": "title"}, columns_json={"order": ["title"]})
    # Edited descriptions: one character short, one character more, removed, rewritten, and another view's default.
    await change_view(db_session, "tasks_unassigned", description="Tasks without an assigned owner")
    await change_view(db_session, "tasks_executing", description="Active work requiring execution supervision. ")
    await change_view(db_session, "tasks_verification_required", description=None)
    await change_view(db_session, "projects_at_risk", description="Ours to watch.", filters_json={"health": "off_track"})
    await change_view(db_session, "tasks_high_priority", description="New intake items that need review.")
    await db_session.execute(sa.delete(SavedView).where(SavedView.seed_key == "triage_agent_discovery"))
    await db_session.commit()
    service = SavedViewService(db_session)
    await service.create_for_session(SavedViewCreateRequest(
        name="My intake", description="New intake items that need review.", view_type=SavedViewType.TRIAGE), visitor.id)
    before = await stored_views(db_session)

    touched = await service.seed_default_views()

    after = await stored_views(db_session)
    upgraded = {"triage_needs_triage", "tasks_overdue"}
    assert {view.seed_key for view in touched} == upgraded | {"triage_agent_discovery"}
    assert after.pop("triage_agent_discovery")["description"] == BUILT_IN_DESCRIPTIONS["triage_agent_discovery"]
    assert set(after) == set(before)
    for key, row in after.items():
        if key in upgraded:
            assert row["description"] == BUILT_IN_DESCRIPTIONS[key]
            assert row["updated_at"] > before[key]["updated_at"]
            assert {**row, "description": None, "updated_at": None} == {**before[key], "description": None, "updated_at": None}
        else:
            assert row == before[key], key

    repeated = await stored_views(db_session)
    assert await service.seed_default_views() == []
    assert await stored_views(db_session) == repeated


@pytest.mark.parametrize("revision", ["20261212_0070", "20261215_0071"])
@pytest.mark.parametrize("dialect", [
    pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network]),
])
def test_upgrade_command_rewords_released_views_and_a_downgrade_leaves_them(
    dialect: str, revision: str, request: pytest.FixtureRequest, tmp_path, configure_database,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
        sync_url, async_url = url, url
    else:
        path = tmp_path / "workchord_test_saved_view_wording.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        sync_url, async_url = f"sqlite:///{path}", f"sqlite+aiosqlite:///{path}"
    repairs = create_async_engine(async_url, poolclass=NullPool)
    monkeypatch.setattr(database, "async_session_maker", async_sessionmaker(repairs, expire_on_commit=False))
    engine = sa.create_engine(sync_url, poolclass=NullPool)

    def upgrade() -> None:
        run_alembic_upgrade(backup=False, run_repairs=False, external_backup_reference="disposable")
        run_database_repairs()

    def descriptions() -> dict[str, str]:
        with engine.connect() as db:
            return dict(db.execute(sa.select(SavedView.seed_key, SavedView.description)).all())

    try:
        with engine.connect() as db:
            command.upgrade(alembic_config(connection=db), revision)
            service = SavedViewService(cast(AsyncSession, None))
            for definition in DEFAULT_SAVED_VIEW_DEFINITIONS:
                row = service._normalized_system_definition(definition)
                key = row["seed_key"]
                row["description"] = RELEASED_DESCRIPTIONS.get(key, BUILT_IN_DESCRIPTIONS[key])
                if key == "tasks_unassigned":
                    row["description"] = "Nobody has taken these."
                db.execute(SavedView.__table__.insert().values(**row))
            db.commit()
        expected = {**BUILT_IN_DESCRIPTIONS, "tasks_unassigned": "Nobody has taken these."}

        upgrade()
        assert descriptions() == expected
        with engine.connect() as db:
            upgraded = db.execute(sa.select(SavedView.__table__).order_by(SavedView.id)).all()
            assert db.scalar(sa.text("SELECT version_num FROM alembic_version")) == head_revision()

        with engine.connect() as db:
            command.downgrade(alembic_config(connection=db), "20261212_0070")
            db.commit()
        assert descriptions() == expected
        upgrade()
        with engine.connect() as db:
            assert db.execute(sa.select(SavedView.__table__).order_by(SavedView.id)).all() == upgraded
    finally:
        engine.dispose()
