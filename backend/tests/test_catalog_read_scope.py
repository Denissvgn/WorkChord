"""Read scope of the workspace-wide tables and of the model catalog entries."""

from __future__ import annotations

import httpx
import pytest
from sqlalchemy import select, update

from app.authority import SHARED_READ_TABLES, WORKSPACE_READ_TABLES, Authority, AuthorityError, _scope_conditions
from app.config import get_settings
from app.database import Base, get_db
from app.main import app
from app.models.agent import AgentActor, AgentModelCatalogEntry
from app.models.identity import Principal, ProjectMembership
from app.models.project import Project
from app.services.agent_service import hash_api_key
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401


def _entry(key: str) -> AgentModelCatalogEntry:
    return AgentModelCatalogEntry(key=key, provider="configured-provider", configured_model_alias=f"{key}-alias",
                                  reasoning_tier=2, context_tier="medium", modality_tags=["text"], cost_tier="medium",
                                  latency_tier="balanced", enabled=True, revision=1)


def test_every_scope_table_name_is_a_mapped_table():
    tables = set(Base.metadata.tables)
    assert WORKSPACE_READ_TABLES <= tables, sorted(WORKSPACE_READ_TABLES - tables)
    assert SHARED_READ_TABLES <= tables, sorted(SHARED_READ_TABLES - tables)


@pytest.mark.parametrize("kind", ["agent", "human"])
def test_catalog_entries_have_a_defined_read_condition_without_a_workspace_role(kind):
    authority = Authority(principal_id=7, kind=kind, projects={1: "viewer"}, scopes=frozenset({"planning:read"}))
    conditions = _scope_conditions(authority)
    assert AgentModelCatalogEntry in conditions
    for name in WORKSPACE_READ_TABLES:
        mapper = next(m for m in Base.registry.mappers if m.local_table.name == name)
        assert str(conditions[mapper.class_].compile(compile_kwargs={"literal_binds": True})) in {"false", "0 = 1"}


@both_databases
@pytest.mark.parametrize("kind", ["agent", "human"])
async def test_project_only_readers_list_and_read_every_catalog_entry(db_session_factory, kind):
    async with db_session_factory() as db:
        project = Project(name="Catalog readers")
        db.add_all([project, _entry("first-code"), _entry("second-code")])
        await db.commit()
        project_id = project.id
    authority = Authority(principal_id=7, kind=kind, projects={project_id: "viewer"}, actor_id=3 if kind == "agent" else None,
                          scopes=frozenset({"planning:read"}) if kind == "agent" else frozenset())
    async with db_session_factory() as db:
        db.info["authority"] = authority
        keys = (await db.scalars(select(AgentModelCatalogEntry.key).order_by(AgentModelCatalogEntry.key))).all()
        assert keys == ["first-code", "second-code"]
        one = await db.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == "second-code"))
        assert one is not None and one.configured_model_alias == "second-code-alias"
        # Reading is shared; a bulk write still needs an explicit scope.
        with pytest.raises(AuthorityError) as refused:
            await db.execute(update(AgentModelCatalogEntry).values(cost_tier="high"))
        assert refused.value.code == "unscoped_write_denied"


@both_databases
async def test_managed_agent_with_only_a_project_role_lists_the_catalog(db_session_factory, monkeypatch):
    key = "catalog-project-reader-key"
    async with db_session_factory() as db:
        project = Project(name="Catalog project")
        actor = AgentActor(name="catalog-project-reader", display_name="Catalog Project Reader", api_key_hash=hash_api_key(key),
                           scopes='["planning:read"]', enabled=True, role="pm")
        db.add_all([project, actor, _entry("listed-code")])
        await db.flush()
        principal = Principal(kind="agent", display_name=actor.display_name, agent_actor_id=actor.id)
        db.add(principal)
        await db.flush()
        db.add(ProjectMembership(principal_id=principal.id, project_id=project.id, role="viewer"))
        await db.commit()

    async def scoped_db():
        async with db_session_factory() as db:
            yield db

    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    get_settings.cache_clear()
    app.dependency_overrides[get_db] = scoped_db
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://workchord.test") as client:
            listed = await client.get("/api/agent/model-catalog", headers={"X-Agent-API-Key": key})
            one = await client.get("/api/agent/model-catalog/listed-code", headers={"X-Agent-API-Key": key})
    finally:
        app.dependency_overrides.pop(get_db, None)
        get_settings.cache_clear()
    assert listed.status_code == 200, listed.text
    assert [entry["key"] for entry in listed.json()] == ["listed-code"]
    assert one.status_code == 200, one.text
    assert one.json()["key"] == "listed-code"
