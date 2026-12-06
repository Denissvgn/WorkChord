"""Both well-known discovery documents answer in managed mode with their documented access rules."""
from __future__ import annotations

import shutil
from collections.abc import AsyncIterator
from pathlib import Path

import httpx
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.main import app
from app.models.agent import AgentActor
from app.models.identity import Principal, WorkspaceAuthorityState
from app.services.agent_service import hash_api_key
from app.services.agent_skill_bundle_service import AgentSkillBundleService

SKILLS_DOCUMENT = "/.well-known/workchord-agent-skills.json"
CONNECT_DOCUMENT = "/.well-known/workchord/agent-connect.json"
READER_KEY = "discovery-reader-key"
PLAIN_KEY = "discovery-plain-key"
DISABLED_KEY = "discovery-disabled-key"


@pytest_asyncio.fixture
async def managed_client(
    db_session: AsyncSession,
    tmp_path: Path,
    agent_skill_artifact_root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> AsyncIterator[httpx.AsyncClient]:
    release = tmp_path / "role-artifacts"
    shutil.copytree(agent_skill_artifact_root, release)
    monkeypatch.setenv("WORKCHORD_AGENT_SKILL_ARTIFACTS_DIR", str(release))
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    monkeypatch.setenv("AGENT_SKILL_BUNDLES_PUBLIC", "false")
    monkeypatch.setenv("AGENT_SKILL_BUNDLE_TRUSTED_CHECKSUMS_SHA256", "")
    monkeypatch.setenv("CORS_ORIGINS", '["https://workchord.test"]')
    get_settings.cache_clear()
    AgentSkillBundleService.clear_cache()

    system = Principal(kind="system", display_name="Operator API")
    db_session.add(system)
    await db_session.flush()
    db_session.add(WorkspaceAuthorityState(id=1, operator_principal_id=system.id))
    for name, key, scopes in (
        ("discovery-reader", READER_KEY, '["skills:read"]'),
        ("discovery-plain", PLAIN_KEY, '["tasks:read"]'),
        ("discovery-disabled", DISABLED_KEY, '["skills:read"]'),
    ):
        actor = AgentActor(
            name=name, display_name=name, api_key_hash=hash_api_key(key),
            scopes=scopes, enabled=True, role="worker",
        )
        db_session.add(actor)
        await db_session.flush()
        db_session.add(Principal(
            kind="agent", display_name=name, agent_actor_id=actor.id,
            enabled=key != DISABLED_KEY,
        ))
    await db_session.commit()

    async def override_db():
        yield db_session

    app.dependency_overrides[get_db] = override_db
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="https://workchord.test"
    ) as client:
        try:
            yield client
        finally:
            app.dependency_overrides.pop(get_db, None)
            AgentSkillBundleService.clear_cache()
            get_settings.cache_clear()


async def test_agent_connect_document_is_public_json(managed_client: httpx.AsyncClient) -> None:
    response = await managed_client.get(CONNECT_DOCUMENT)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    assert response.json()["schema_version"] == "workchord-agent-connect/v1"
    assert response.json()["skill_discovery_path"] == SKILLS_DOCUMENT


async def test_skill_discovery_serves_an_authorized_reader(managed_client: httpx.AsyncClient) -> None:
    response = await managed_client.get(SKILLS_DOCUMENT, headers={"X-Agent-API-Key": READER_KEY})
    assert response.status_code == 200, response.text
    assert response.headers["content-type"].startswith("application/json")
    assert response.json()["catalog_url"] == "/api/agent/skill-bundles"


async def test_skill_discovery_keeps_its_normal_access_decisions(managed_client: httpx.AsyncClient) -> None:
    anonymous = await managed_client.get(SKILLS_DOCUMENT)
    assert anonymous.status_code == 401
    wrong_key = await managed_client.get(SKILLS_DOCUMENT, headers={"X-Agent-API-Key": "not-a-key"})
    assert wrong_key.status_code == 401
    without_scope = await managed_client.get(SKILLS_DOCUMENT, headers={"X-Agent-API-Key": PLAIN_KEY})
    assert without_scope.status_code == 403
    assert "skills:read" in without_scope.json()["detail"]


async def test_skill_discovery_refuses_an_actor_whose_identity_is_disabled(managed_client: httpx.AsyncClient) -> None:
    disabled = await managed_client.get(SKILLS_DOCUMENT, headers={"X-Agent-API-Key": DISABLED_KEY})
    assert disabled.status_code == 401
    catalog = await managed_client.get("/api/agent/skill-bundles", headers={"X-Agent-API-Key": DISABLED_KEY})
    assert catalog.status_code == 401
