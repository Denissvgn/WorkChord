"""Filing a triage item requires what is needed to find and plan it."""
import json

import httpx
import pytest

from app import mcp_agent_tools
from app.main import app
from app.mcp_server import mcp
from app.models.agent import AgentActor
from app.models.label import Label, LabelGroup
from app.models.project import Project
from app.models.triage import TriageItem
from app.schemas.triage import TriageItemCreate
from app.services.identity_service import IdentityService
from app.services.triage_service import TriageService
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (shared fixture)

AGENT_HEADERS = {"Idempotency-Key": "required-fields-1", "X-Agent-Rationale": "Check the required fields", "X-Correlation-ID": "required-fields-corr"}


async def _seed_labels(factory):
    async with factory() as db:
        group = LabelGroup(key="triage-test", name="Triage test")
        db.add(group)
        await db.flush()
        db.add_all([Label(slug="defect", name="Defect", group_id=group.id), Label(slug="improvement", name="Improvement", group_id=group.id)])
        await db.commit()


def _full(scenario, **changes):
    body = {"title": "Complete item", "project_hint_id": scenario.projects[0], "labels": ["defect"], "priority_hint": 3, "source": "review"}
    body.update(changes)
    return body


async def _agent_headers(factory, scenario):
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        actor.scopes = json.dumps(["planning:write", "tasks:read"])
        await db.commit()
    return {"X-Agent-API-Key": scenario.actor_keys[0]}


def _assert_refusal(text, missing, project_name):
    for name in missing:
        assert name in text
    assert "Valid projects" in text and project_name in text
    assert "defect" in text and "improvement" in text


async def _project_name(factory, scenario):
    async with factory() as db:
        return (await db.get(Project, scenario.projects[0])).name


async def test_http_create_refuses_naming_every_missing_field(delivery_store):  # noqa: F811
    factory, scenario, _ = delivery_store
    await _seed_labels(factory)
    name = await _project_name(factory, scenario)
    async with factory() as db:
        db.add(Project(name="Closed project", status="completed"))
        await db.commit()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        refused = await client.post("/api/triage", json={"title": "Bare"})
        assert refused.status_code == 400, refused.text
        _assert_refusal(refused.json()["detail"], ["project_hint_id", "labels", "priority_hint"], name)
        assert "Closed project" not in refused.json()["detail"]

        partial = await client.post("/api/triage", json={"title": "Partial", "project_hint_id": scenario.projects[0], "labels": ["  "]})
        assert partial.status_code == 400
        assert "labels" in partial.json()["detail"] and "priority_hint" in partial.json()["detail"]
        assert "project_hint_id (" not in partial.json()["detail"]

        created = await client.post("/api/triage", json=_full(scenario, source=None))
        assert created.status_code == 201, created.text
        assert created.json()["needs_details"] is False and created.json()["missing_details"] == []


async def test_agent_route_refuses_and_requires_source(delivery_store):  # noqa: F811
    factory, scenario, _ = delivery_store
    await _seed_labels(factory)
    name = await _project_name(factory, scenario)
    keys = await _agent_headers(factory, scenario)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        refused = await client.post("/api/agent/planning/triage", headers={**keys, **AGENT_HEADERS}, json={"title": "Bare"})
        assert refused.status_code == 400, refused.text
        _assert_refusal(refused.json()["detail"], ["project_hint_id", "labels", "priority_hint", "source"], name)

        no_source = await client.post(
            "/api/agent/planning/triage", headers={**keys, **AGENT_HEADERS, "Idempotency-Key": "required-fields-2"}, json=_full(scenario, source=None)
        )
        assert no_source.status_code == 400
        assert "source" in no_source.json()["detail"] and "labels (" not in no_source.json()["detail"]

        created = await client.post(
            "/api/agent/planning/triage", headers={**keys, **AGENT_HEADERS, "Idempotency-Key": "required-fields-3"}, json=_full(scenario)
        )
        assert created.status_code == 201, created.text
        assert created.json()["needs_details"] is False


async def test_mcp_handler_refuses_and_accepts(delivery_store):  # noqa: F811
    factory, scenario, _ = delivery_store
    await _seed_labels(factory)
    await _agent_headers(factory, scenario)
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        db.info["authority"] = await IdentityService(db).actor_context(actor)
        with pytest.raises(ValueError) as caught:
            await mcp_agent_tools.create_triage_item(
                db, actor, {"title": "Bare"},
                idempotency_key="mcp-required-1", rationale="Check the refusal", correlation_id="mcp-required-corr",
            )
        text = str(caught.value)
        for field in ["project_hint_id", "labels", "priority_hint", "source"]:
            assert field in text
        assert "defect" in text and "Valid projects" in text
    async with factory() as db:
        actor = await db.get(AgentActor, scenario.actors[0])
        db.info["authority"] = await IdentityService(db).actor_context(actor)
        created = await mcp_agent_tools.create_triage_item(
            db, actor, _full(scenario),
            idempotency_key="mcp-required-2", rationale="Complete item", correlation_id="mcp-required-corr",
        )
        assert created["needs_details"] is False


async def test_tool_schema_marks_required_fields():
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    schema = tools["workspace_create_triage_item"].inputSchema
    payload = schema["properties"]["payload"]
    assert {"title", "project_hint_id", "labels", "priority_hint", "source"} <= set(payload["required"])
    assert "assignee_hint" not in payload["required"] and "iteration_hint_id" not in payload["required"]
    assert "payload" in schema["required"]
    description = tools["workspace_create_triage_item"].description
    assert "assignee_hint" in description and "iteration_hint_id" in description


async def test_imported_and_existing_items_are_accepted_and_report_needs_details(delivery_store):  # noqa: F811
    factory, scenario, _ = delivery_store
    async with factory() as db:
        imported = await TriageService(db).create(TriageItemCreate(title="Mirrored", source="github-webhook", labels=["github"]))
        legacy = TriageItem(title="Legacy", labels=[], metadata_json={}, project_hint_id=scenario.projects[0], priority_hint=2)
        complete = TriageItem(title="Complete", labels=["defect"], metadata_json={}, project_hint_id=scenario.projects[0], priority_hint=2)
        db.add_all([legacy, complete])
        await db.commit()
        ids = (imported.id, legacy.id, complete.id)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        first, second, third = [(await client.get(f"/api/triage/{item_id}")).json() for item_id in ids]
        assert first["needs_details"] is True and first["missing_details"] == ["project_hint_id", "priority_hint"]
        assert second["needs_details"] is True and second["missing_details"] == ["labels"]
        assert third["needs_details"] is False and third["missing_details"] == []
        assert first["title"] == "Mirrored" and first["labels"] == ["github"]
        listed = await client.get("/api/triage")
        assert {item["id"]: item["needs_details"] for item in listed.json()} == {ids[0]: True, ids[1]: True, ids[2]: False}


async def test_web_intake_without_fields_is_accepted_as_needing_details(delivery_store):  # noqa: F811
    factory, scenario, _ = delivery_store
    from app.schemas.intake import WebIntakeRequest
    from app.services.web_intake_service import WebIntakeService

    async with factory() as db:
        service = WebIntakeService(db, token="intake-token")
        item = await service.create_triage_item(
            WebIntakeRequest(title="From a form"), authorization_header="Bearer intake-token", client_ip="203.0.113.5", user_agent="test"
        )
        assert item.id and item.project_hint_id is None
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        body = (await client.get(f"/api/triage/{item.id}")).json()
        assert body["needs_details"] is True
