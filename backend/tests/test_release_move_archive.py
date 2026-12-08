"""A release moves between projects as one record, duplicates are archived with provenance,
and automation selects exactly one eligible release by project and version."""

from datetime import date, datetime, timezone
import json

import httpx
import pytest
from sqlalchemy import func, select

from app import mcp_agent_tools
from app.authority import Authority
from app.main import app
from app.mcp_server import _structured_tool_error, mcp
from app.models.agent import AgentActor, TaskEvent
from app.models.external_link import ExternalLink
from app.models.identity import Principal
from app.models.outbound_webhook import OutboundWebhookEvent
from app.models.project import Project
from app.models.release import Release, ReleaseHistoryEntry, release_tasks
from app.models.task import Task
from app.schemas.release import ReleaseMoveRequest
from app.services.release_service import ReleaseRefusal, ReleaseService
from app.utils.time import utc_now
from tests.support.authority import as_authority, http_authority_override  # noqa: F401
from tests.test_delivery_scenarios import delivery_store

__all__ = ["delivery_store"]

TAG_URL = "https://github.com/example-org/example-repo/releases/tag/v3.2.0"


def _client(**headers):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test", headers=headers)


async def _release(db, project_id, *, name="Atlas 3.2.0", version="3.2.0", status="building", task_ids=()):
    release = Release(project_id=project_id, name=name, version=version, status=status,
                      description="Release notes for the spring launch.\nSecond line of notes.",
                      target_date=date(2026, 11, 28), environment="production",
                      shipped_at=datetime(2026, 11, 28, 12, tzinfo=timezone.utc) if status == "shipped" else None)
    db.add(release)
    await db.flush()
    for task_id in task_ids:
        await db.execute(release_tasks.insert().values(release_id=release.id, task_id=task_id, created_at=utc_now()))
    return release


async def _snapshot(factory, release_id):
    """Everything a refused move must leave as it was."""
    async with factory() as db:
        release = await db.get(Release, release_id)
        links = (await db.execute(select(release_tasks.c.task_id).where(release_tasks.c.release_id == release_id)
                                  .order_by(release_tasks.c.task_id))).scalars().all()
        history = (await db.execute(select(func.count()).select_from(ReleaseHistoryEntry)
                                    .where(ReleaseHistoryEntry.release_id == release_id))).scalar_one()
        return (release.project_id, release.name, release.version, release.status, release.archived_at, list(links), history)


async def _ids(client, project_id):
    response = await client.get(f"/api/projects/{project_id}/releases")
    assert response.status_code == 200, response.text
    return {item["id"] for item in response.json()}


async def test_a_move_keeps_the_release_id_dates_notes_links_and_history(delivery_store):
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    async with factory() as db:
        # The linked task already lives in the destination, so the link is compatible.
        release = await _release(db, source, status="shipped", task_ids=[scenario.tasks["other_project"]])
        db.add(ExternalLink(entity_type="release", entity_id=release.id, provider="github", url=TAG_URL))
        await db.commit()
        await ReleaseService(db)._emit_release_shipped_events(await ReleaseService(db).get_by_id(release.id))
        await db.commit()
        release_id = release.id
    async with _client() as client:
        before = (await client.get(f"/api/releases/{release_id}")).json()
        check = (await client.get(f"/api/releases/{release_id}/move-check",
                                  params={"target_project_id": target})).json()
        assert check["can_move"] and check["authorized"] and check["refusals"] == []
        moved = await client.post(f"/api/releases/{release_id}/move", json={
            "target_project_id": target, "expected_project_id": source, "reason": "Belongs with the platform work"})
        assert moved.status_code == 200, moved.text
        body = moved.json()
        detail = (await client.get(f"/api/releases/{release_id}")).json()
        assert release_id in await _ids(client, target)
        assert release_id not in await _ids(client, source)
    for record in (body, detail):
        assert record["id"] == release_id and record["project_id"] == target
        for field in ("name", "description", "status", "target_date", "shipped_at", "version", "environment",
                      "task_ids", "created_at"):
            assert record[field] == before[field], field
        assert record["is_eligible"] is True and record["archived_at"] is None
        [entry] = record["history"]
        assert (entry["kind"], entry["from_project_id"], entry["to_project_id"]) == ("moved", source, target)
        assert entry["reason"] == "Belongs with the platform work"
        assert entry["details"]["unlinked_task_ids"] == [] and entry["details"]["task_ids"] == before["task_ids"]
    async with factory() as db:
        # References to the release keep pointing at the same record.
        link = (await db.scalars(select(ExternalLink).where(ExternalLink.entity_type == "release"))).one()
        assert link.entity_id == release_id
        shipped = (await db.scalars(select(TaskEvent).where(TaskEvent.event_type == "release_shipped"))).all()
        assert [json.loads(event.payload)["release_id"] for event in shipped] == [release_id]


async def test_incompatible_links_are_refused_until_resolved_deliberately(delivery_store):
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    planned = scenario.tasks["planned"]
    async with factory() as db:
        release_id = (await _release(db, source, task_ids=[planned, scenario.tasks["other_project"]])).id
        await db.commit()
    before = await _snapshot(factory, release_id)
    async with _client() as client:
        check = (await client.get(f"/api/releases/{release_id}/move-check", params={"target_project_id": target})).json()
        assert not check["can_move"]
        assert [task["id"] for task in check["incompatible_tasks"]] == [planned]
        assert check["incompatible_tasks"][0]["project_id"] == source
        refused = await client.post(f"/api/releases/{release_id}/move", json={"target_project_id": target})
        assert refused.status_code == 409
        assert refused.json()["detail"]["code"] == "release_move_incompatible_links"
        assert refused.json()["detail"]["incompatible_task_ids"] == [planned]
        assert await _snapshot(factory, release_id) == before
        # Naming a task the release does not link is refused too.
        stray = await client.post(f"/api/releases/{release_id}/move", json={
            "target_project_id": target, "unlink_task_ids": [scenario.tasks["active"]]})
        assert stray.status_code == 400 and stray.json()["detail"]["code"] == "release_move_unlink_not_linked"
        assert await _snapshot(factory, release_id) == before
        resolved = (await client.get(f"/api/releases/{release_id}/move-check", params={
            "target_project_id": target, "unlink_task_ids": [planned]})).json()
        assert resolved["can_move"] and resolved["incompatible_tasks"] == []
        moved = await client.post(f"/api/releases/{release_id}/move", json={
            "target_project_id": target, "unlink_task_ids": [planned]})
        assert moved.status_code == 200, moved.text
    assert moved.json()["task_ids"] == [scenario.tasks["other_project"]]
    assert moved.json()["history"][0]["details"]["unlinked_task_ids"] == [planned]


async def test_an_active_version_conflict_is_refused_and_an_archived_or_canceled_one_is_not(delivery_store):
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    async with factory() as db:
        moving = (await _release(db, source, name="Source 3.2.0")).id
        live = (await _release(db, target, name="Destination 3.2.0", version=" 3.2.0 ")).id
        await db.commit()
    before = await _snapshot(factory, moving)
    async with _client() as client:
        refused = await client.post(f"/api/releases/{moving}/move", json={"target_project_id": target})
        assert refused.status_code == 409
        assert refused.json()["detail"]["code"] == "release_version_conflict"
        assert refused.json()["detail"]["conflicting_release_ids"] == [live]
        assert await _snapshot(factory, moving) == before
        same = await client.post(f"/api/releases/{moving}/move", json={"target_project_id": source})
        assert same.status_code == 400 and same.json()["detail"]["code"] == "release_move_same_project"
        stale = await client.post(f"/api/releases/{moving}/move", json={"target_project_id": target,
                                                                        "expected_project_id": target})
        assert stale.json()["detail"]["code"] == "release_move_source_changed"
        missing = await client.post(f"/api/releases/{moving}/move", json={"target_project_id": 9999})
        assert missing.status_code == 404
        assert await _snapshot(factory, moving) == before
        archived = await client.post(f"/api/releases/{live}/archive", json={"reason": "Recreated by mistake"})
        assert archived.status_code == 200, archived.text
        moved = await client.post(f"/api/releases/{moving}/move", json={"target_project_id": target})
        assert moved.status_code == 200, moved.text
        # An archived release stays where it was archived.
        frozen = await client.post(f"/api/releases/{live}/move", json={"target_project_id": source})
        assert frozen.status_code == 409 and frozen.json()["detail"]["code"] == "release_archived"


@pytest.mark.usefixtures("http_authority_override")
async def test_a_move_needs_management_in_both_projects(delivery_store):
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    async with factory() as db:
        pm = Principal(kind="human", display_name="Release PM")
        db.add(pm)
        await db.flush()
        pm_id = pm.id
        release_id = (await _release(db, source)).id
        await db.commit()
    roles = {
        "source-only": {source: "manager", target: "editor"},
        "target-only": {source: "editor", target: "manager"},
        "both": {source: "manager", target: "manager"},
    }
    before = await _snapshot(factory, release_id)
    async with _client() as plain:
        as_pm = {name: as_authority(plain, "human", principal_id=pm_id, workspace_role="member", project_roles=project_roles)
                 for name, project_roles in roles.items()}
        for refused_roles in ("source-only", "target-only"):
            client = as_pm[refused_roles]
            check = (await client.get(f"/api/releases/{release_id}/move-check",
                                      params={"target_project_id": target})).json()
            assert check["authorized"] is False and check["can_move"] is False
            assert check["refusals"][0]["code"] == "permission_denied"
            refused = await client.post(f"/api/releases/{release_id}/move", json={"target_project_id": target})
            assert refused.status_code == 403, refused.text
            assert refused.json()["detail"]["code"] == "permission_denied"
            archive = await client.post(f"/api/releases/{release_id}/archive", json={"reason": "Not yours"})
            assert archive.status_code == (200 if refused_roles == "source-only" else 403)
            if archive.status_code == 200:
                async with factory() as db:
                    # Undo the archive so the next role starts from the same record.
                    row = await db.get(Release, release_id)
                    row.archived_at = row.archive_reason = row.archived_by_principal_id = None
                    await db.execute(ReleaseHistoryEntry.__table__.delete())
                    await db.commit()
            assert await _snapshot(factory, release_id) == before
        moved = await as_pm["both"].post(f"/api/releases/{release_id}/move", json={"target_project_id": target})
        assert moved.status_code == 200, moved.text
    entry = moved.json()["history"][0]
    assert (entry["recorded_by_principal_id"], entry["source"]) == (pm_id, "rest")


async def test_the_service_refuses_a_move_without_authority_in_the_old_project(delivery_store):
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    async with factory() as db:
        pm = Principal(kind="human", display_name="Destination PM")
        db.add(pm)
        await db.flush()
        release_id = (await _release(db, source)).id
        await db.commit()
        # Even a direct write that skips the service cannot take a release out of a project it cannot manage.
        db.info["authority"] = Authority(pm.id, "human", workspace_role="member", projects={source: "editor", target: "manager"})
        row = await db.get(Release, release_id)
        row.project_id = target
        with pytest.raises(Exception, match="permission"):
            await db.flush()
        await db.rollback()
    async with factory() as db:
        assert (await db.get(Release, release_id)).project_id == source


async def test_duplicate_releases_archive_with_provenance_and_automation_selects_one(delivery_store):
    """The pair recreated in two projects: the canceled original and the live replacement."""
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    async with factory() as db:
        original = (await _release(db, source, status="canceled", task_ids=[scenario.tasks["planned"]])).id
        replacement = (await _release(db, target, task_ids=[scenario.tasks["other_project"]])).id
        recreated = (await _release(db, target, name="Atlas 3.2.0 (again)", version="3.2.0")).id
        await db.commit()
    async with _client() as client:
        ambiguous = await client.get(f"/api/projects/{target}/releases/by-version", params={"version": "3.2.0"})
        assert ambiguous.status_code == 409
        assert ambiguous.json()["detail"]["code"] == "release_version_ambiguous"
        assert ambiguous.json()["detail"]["candidate_release_ids"] == [replacement, recreated]
        for release_id in (recreated, original):
            archived = await client.post(f"/api/releases/{release_id}/archive", json={
                "reason": "Duplicate of the live 3.2.0 release", "superseded_by_release_id": replacement})
            assert archived.status_code == 200, archived.text
            body = archived.json()
            assert body["archived_at"] and body["archive_reason"] == "Duplicate of the live 3.2.0 release"
            assert body["superseded_by_release_id"] == replacement and body["is_eligible"] is False
            [entry] = body["history"]
            assert entry["kind"] == "archived" and entry["details"]["superseded_by_release_id"] == replacement
        original_body = body
        # Archiving keeps the status and every link of the historical record.
        assert original_body["status"] == "canceled" and original_body["task_ids"] == [scenario.tasks["planned"]]
        again = await client.post(f"/api/releases/{original}/archive", json={"reason": "Twice"})
        assert again.status_code == 409 and again.json()["detail"]["code"] == "release_already_archived"
        itself = await client.post(f"/api/releases/{replacement}/archive", json={
            "reason": "Loop", "superseded_by_release_id": replacement})
        assert itself.status_code == 400
        by_archived = await client.post(f"/api/releases/{replacement}/archive", json={
            "reason": "Wrong way round", "superseded_by_release_id": original})
        assert by_archived.status_code == 409 and by_archived.json()["detail"]["code"] == "release_supersede_invalid"
        blank = await client.post(f"/api/releases/{replacement}/archive", json={"reason": "   "})
        assert blank.status_code == 400
        found = await client.get(f"/api/projects/{target}/releases/by-version", params={"version": " 3.2.0"})
        assert found.status_code == 200 and found.json()["id"] == replacement
        none = await client.get(f"/api/projects/{source}/releases/by-version", params={"version": "3.2.0"})
        assert none.status_code == 404
        assert none.json()["detail"]["code"] == "release_version_not_found"
        assert none.json()["detail"]["ineligible_release_ids"] == [original]
        unknown = await client.get("/api/projects/9999/releases/by-version", params={"version": "3.2.0"})
        assert unknown.status_code == 404 and unknown.json()["detail"]["code"] == "project_not_found"
        # Both lists still return the archived records, flagged for their own group.
        listed = {item["id"]: item for item in (await client.get(f"/api/projects/{target}/releases")).json()}
        assert listed[recreated]["archived_at"] and listed[replacement]["archived_at"] is None


async def test_mcp_moves_archives_and_looks_up_releases_once_per_key(delivery_store):
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    async with factory() as db:
        moving = (await _release(db, source, version="2.0.0")).id
        first = (await _release(db, target, version="2.0.0", name="First 2.0.0")).id
        await db.commit()
    command = dict(rationale="Consolidate 2.0.0 in one project.", correlation_id="release-move")
    async with factory() as db:
        pm = await db.get(AgentActor, scenario.actors[0])
        with pytest.raises(ReleaseRefusal) as conflict:
            await mcp_agent_tools.move_release(db, pm, moving, target, idempotency_key="move-1", **command)
        assert json.loads(_structured_tool_error(conflict.value))["code"] == "release_version_conflict"
    async with factory() as db:
        pm = await db.get(AgentActor, scenario.actors[0])
        archived = await mcp_agent_tools.archive_release(
            db, pm, first, "Superseded by the moved record", superseded_by_release_id=moving,
            idempotency_key="archive-1", **command)
        assert archived["is_eligible"] is False and archived["superseded_by_release_id"] == moving
    async with factory() as db:
        pm = await db.get(AgentActor, scenario.actors[0])
        check = await mcp_agent_tools.check_release_move(db, moving, target)
        assert check["can_move"] is True
        moved = await mcp_agent_tools.move_release(db, pm, moving, target, idempotency_key="move-2", **command)
        assert moved["id"] == moving and moved["project_id"] == target
        assert moved["history"][0]["reason"] == command["rationale"]
    async with factory() as db:
        pm = await db.get(AgentActor, scenario.actors[0])
        replay = await mcp_agent_tools.move_release(db, pm, moving, target, idempotency_key="move-2", **command)
        assert replay == moved
        found = await mcp_agent_tools.find_release_by_version(db, target, "2.0.0")
        assert found["id"] == moving
        with pytest.raises(ReleaseRefusal) as missing:
            await mcp_agent_tools.find_release_by_version(db, 9999, "2.0.0")
        # The same refusal REST answers with a 404.
        assert json.loads(_structured_tool_error(missing.value))["code"] == "project_not_found"
        history = (await db.scalars(select(ReleaseHistoryEntry).where(ReleaseHistoryEntry.release_id == moving))).all()
        assert [entry.kind for entry in history] == ["moved"]
    tools = {tool.name for tool in await mcp.list_tools()}
    assert {"workspace_get_release_by_version", "workspace_preview_release_move",
            "workspace_move_release", "workspace_archive_release"} <= tools


async def test_every_writer_keeps_one_eligible_release_per_version(delivery_store):
    """Create, version edits and un-canceling are held to the same rule as a move."""
    factory, scenario, _ = delivery_store
    project = scenario.projects[0]
    async with factory() as db:
        live = (await _release(db, project, name="Live 4.0.0", version="4.0.0")).id
        canceled = (await _release(db, project, name="Canceled 4.0.0", version="4.0.0", status="canceled")).id
        other = (await _release(db, project, name="Other 4.1.0", version="4.1.0")).id
        await db.commit()
    async with _client() as client:
        duplicate = await client.post(f"/api/projects/{project}/releases", json={"name": "Again", "version": " 4.0.0"})
        assert duplicate.status_code == 409
        assert duplicate.json()["detail"]["code"] == "release_version_conflict"
        assert duplicate.json()["detail"]["conflicting_release_ids"] == [live]
        # A canceled record with the version is history, not a second eligible release.
        assert (await client.post(f"/api/projects/{project}/releases", json={
            "name": "Canceled copy", "version": "4.0.0", "status": "canceled"})).status_code == 201
        renamed = await client.put(f"/api/releases/{other}", json={"version": "4.0.0"})
        assert renamed.status_code == 409 and renamed.json()["detail"]["code"] == "release_version_conflict"
        revived = await client.put(f"/api/releases/{canceled}", json={"status": "building"})
        assert revived.status_code == 409 and revived.json()["detail"]["code"] == "release_version_conflict"
        # Editing other fields of an existing release is unaffected.
        assert (await client.put(f"/api/releases/{live}", json={"environment": "staging"})).status_code == 200
        archived = await client.post(f"/api/releases/{live}/archive", json={"reason": "Superseded"})
        assert archived.status_code == 200
        assert (await client.put(f"/api/releases/{canceled}", json={"status": "building"})).status_code == 200
    async with factory() as db:
        assert (await db.get(Release, other)).version == "4.1.0"


async def test_an_archived_release_is_not_edited_and_links_follow_the_current_project(delivery_store):
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    async with factory() as db:
        archived = (await _release(db, source, name="Old", version="5.0.0")).id
        moving = (await _release(db, source, name="Moving", version="5.1.0")).id
        await db.commit()
    async with _client() as client:
        assert (await client.post(f"/api/releases/{archived}/archive", json={"reason": "Historical"})).status_code == 200
        frozen = await client.put(f"/api/releases/{archived}", json={"status": "building", "version": "5.0.1"})
        assert frozen.status_code == 409 and frozen.json()["detail"]["code"] == "release_archived"
        assert (await client.post(f"/api/releases/{moving}/move", json={"target_project_id": target})).status_code == 200
        # A link edit prepared before the move is validated against the project the release is in now.
        stale = await client.put(f"/api/releases/{moving}", json={"task_ids": [scenario.tasks["planned"]]})
        assert stale.status_code == 400
        current = await client.put(f"/api/releases/{moving}", json={"task_ids": [scenario.tasks["other_project"]]})
        assert current.status_code == 200 and current.json()["task_ids"] == [scenario.tasks["other_project"]]
    async with factory() as db:
        row = await db.get(Release, archived)
        assert (row.status, row.version) == ("building", "5.0.0")


async def test_a_move_check_counts_linked_tasks_the_caller_cannot_read(delivery_store):
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    async with factory() as db:
        private = Project(name="Private")
        db.add(private)
        await db.flush()
        hidden = Task(title="Private work", project_id=private.id, status="planned")
        db.add(hidden)
        await db.flush()
        release_id = (await _release(db, source, task_ids=[scenario.tasks["planned"], hidden.id])).id
        hidden_id = hidden.id
        await db.commit()
    async with factory() as db:
        db.info["authority"] = Authority(None, "human", workspace_role="member",
                                         projects={source: "manager", target: "manager"})
        check = await ReleaseService(db).check_move(release_id, ReleaseMoveRequest(target_project_id=target))
    assert [task["id"] for task in check["incompatible_tasks"]] == [scenario.tasks["planned"]]
    assert check["hidden_incompatible_task_count"] == 1
    [links] = [refusal for refusal in check["refusals"] if refusal["code"] == "release_move_incompatible_links"]
    assert links["incompatible_task_ids"] == [scenario.tasks["planned"]]
    assert "Private work" not in json.dumps(check) and hidden_id not in links["incompatible_task_ids"]


async def test_a_move_tells_webhook_subscribers_which_project_the_release_left(delivery_store):
    factory, scenario, _ = delivery_store
    source, target = scenario.projects
    async with factory() as db:
        release_id = (await _release(db, source, version="6.0.0")).id
        await db.commit()
    async with _client() as client:
        assert (await client.post(f"/api/releases/{release_id}/move", json={"target_project_id": target})).status_code == 200
    async with factory() as db:
        events = (await db.scalars(select(OutboundWebhookEvent).where(
            OutboundWebhookEvent.entity_type == "release", OutboundWebhookEvent.entity_id == release_id))).all()
    [moved] = [event.payload_json for event in events if event.payload_json.get("moved")]
    assert (moved["project_id"], moved["previous_project_id"]) == (target, source)
    assert moved["changes"]["project_id"] == {"from": source, "to": target}
