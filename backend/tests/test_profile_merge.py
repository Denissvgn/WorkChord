"""Merging a duplicate profile: a preview of every conflict and every move, then an atomic apply."""

from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy import func, select

from app.commands import AggregateVersionConflict, PlanningConflict
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, TaskEvent
from app.models.identity import CommandAudit
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.recovery import ApplicationSnapshot
from app.models.task import Task
from app.models.team_member import (
    TeamMember,
    TeamMemberCapacityAdjustment,
    TeamMemberProfile,
    TeamMemberProfileSkill,
    Vacation,
)
from app.schemas.team import TeamMemberCreate, TeamMemberProfileMerge
from app.services.agent_service import hash_api_key
from app.services.profile_merge_service import MERGE_AUDIT_ACTION, ProfileMergeService
from app.services.team_service import TeamService
from tests.test_delivery_scenarios import delivery_store  # noqa: F401 - fixture
from tests.test_managed_authority import client, managed_store  # noqa: F401 - fixture


async def _agent(db, name, model_key, profile, modes):
    entry = await db.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == model_key))
    if entry is None:
        entry = AgentModelCatalogEntry(
            key=model_key, provider="configured-provider", configured_model_alias=model_key, reasoning_tier=2,
            context_tier="medium", modality_tags=["text"], cost_tier="medium", latency_tier="balanced",
            enabled=True, revision=1)
        db.add(entry)
        await db.flush()
    actor = AgentActor(name=name, display_name=name.title(), role="worker", profile_id=profile.id,
                       api_key_hash=hash_api_key(f"{name}-{uuid4().hex}"), scopes='["tasks:read"]')
    db.add(actor)
    await db.flush()
    db.add(AgentModelBinding(actor_id=actor.id, model_catalog_id=entry.id, is_default=True, enabled=True, revision=1))
    profile.assignment_modes = modes
    await db.flush()
    return actor


async def _duplicates(db, scenario, *, shared_iteration=False):
    """Two per-model profiles of one agent: Opus survives, Sonnet is merged into it."""
    survivor = TeamMemberProfile(display_name="Coding agent (Opus)", profile_kind="agent", assignment_modes=[])
    source = TeamMemberProfile(display_name="Coding agent (Sonnet)", profile_kind="agent", assignment_modes=[])
    db.add_all([survivor, source])
    await db.flush()
    keep_row = TeamMember(name=survivor.display_name, position="Agent", profile_id=survivor.id,
                          iteration_id=scenario.iterations[0], availability_percent=100)
    move_row = TeamMember(name=source.display_name, position="Agent", profile_id=source.id,
                          iteration_id=scenario.iterations[0 if shared_iteration else 1], availability_percent=50)
    db.add_all([keep_row, move_row])
    await db.flush()
    survivor_actor = await _agent(db, "coding-opus", "opus-model", survivor, ["execution"])
    source_actor = await _agent(db, "coding-sonnet", "sonnet-model", source, ["execution", "verification"])
    db.add(Vacation(team_member_id=move_row.id, start_date=date(2026, 1, 14), end_date=date(2026, 1, 14)))
    db.add(TeamMemberCapacityAdjustment(
        team_member_id=move_row.id, start_date=date(2026, 1, 19), end_date=date(2026, 1, 20),
        availability_percent=25, base_availability_percent=50, reason="Shared quota", group_token=str(uuid4())))
    db.add(TeamMemberProfileSkill(profile_id=source.id, skill_key="python", skill_name="Python"))
    assigned = Task(title="Assigned to the duplicate", status="planned", priority=2, iteration_id=move_row.iteration_id,
                    project_id=scenario.projects[1], assignee_id=move_row.id, effort_days=1, effort_hours=8)
    owned = Task(title="Owned by the duplicate", status="planned", priority=3, project_id=scenario.projects[1],
                 owner_profile_id=source.id)
    db.add_all([assigned, owned])
    project = await db.get(Project, scenario.projects[1])
    project.owner_profile_id = source.id
    await db.commit()
    return {"survivor": survivor.id, "source": source.id, "keep_row": keep_row.id, "move_row": move_row.id,
            "survivor_actor": survivor_actor.id, "source_actor": source_actor.id,
            "assigned": assigned.id, "owned": owned.id, "project": project.id}


def _request(preview, reason="Consolidate the per-model duplicates", **changes):
    values = {"source_profile_id": preview.source_profile_id, "preview_digest": preview.preview_digest,
              "expected_revisions": preview.expected_revisions, "reason": reason, **changes}
    return TeamMemberProfileMerge(**values)


async def _state(db, ids):
    rows = (await db.execute(select(TeamMember.id, TeamMember.profile_id).order_by(TeamMember.id))).all()
    actors = (await db.execute(select(AgentActor.id, AgentActor.profile_id).order_by(AgentActor.id))).all()
    tasks = (await db.execute(select(Task.id, Task.owner_profile_id, Task.version).order_by(Task.id))).all()
    profiles = (await db.execute(select(TeamMemberProfile.id, TeamMemberProfile.merged_into_profile_id,
                                        TeamMemberProfile.assignment_modes).order_by(TeamMemberProfile.id))).all()
    audits = await db.scalar(select(func.count()).select_from(CommandAudit).where(
        CommandAudit.action == MERGE_AUDIT_ACTION))
    return [tuple(row) for row in rows], [tuple(row) for row in actors], [tuple(row) for row in tasks], \
        [tuple(row) for row in profiles], audits


async def test_preview_lists_moves_and_clean_merge_applies_atomically(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        ids = await _duplicates(db, scenario)
    async with factory() as db:
        service = ProfileMergeService(db)
        preview = await service.preview(ids["survivor"], ids["source"])
        assert preview.can_apply and [item for item in preview.conflicts if item.blocking] == []
        assert [(row.id, row.iteration_id, row.vacations, row.adjustments) for row in preview.rows] == [
            (ids["move_row"], scenario.iterations[1], 1, 1)]
        assert [(actor.id, actor.models) for actor in preview.actors] == [(ids["source_actor"], ["sonnet-model"])]
        assert {task.id: task.references for task in preview.tasks} == {
            ids["assigned"]: ["assignee"], ids["owned"]: ["owner"]}
        assert preview.tasks_total == 2 and not preview.tasks_truncated
        assert preview.owned_project_ids == [ids["project"]]
        assert preview.models_after == ["opus-model", "sonnet-model"] and preview.models_added == ["sonnet-model"]
        assert preview.skills_added == ["python"] and preview.assignment_modes_added == ["verification"]
        assert set(preview.expected_revisions) == set(scenario.iterations)
        before = {task.id: task.version for task in (await db.scalars(select(Task))).all()}

        result = await service.merge(ids["survivor"], _request(preview))
        assert result["merged_profile_id"] == ids["source"]

    async with factory() as db:
        assert (await db.get(TeamMember, ids["move_row"])).profile_id == ids["survivor"]
        assert (await db.get(TeamMember, ids["move_row"])).name == "Coding agent (Opus)"
        assert (await db.get(AgentActor, ids["source_actor"])).profile_id == ids["survivor"]
        assert (await db.get(Task, ids["owned"])).owner_profile_id == ids["survivor"]
        assert (await db.get(Task, ids["assigned"])).assignee_id == ids["move_row"]
        assert (await db.get(Project, ids["project"])).owner_profile_id == ids["survivor"]
        # Vacations and adjustments stay on the moved row; bindings stay on the moved actor.
        assert await db.scalar(select(func.count()).select_from(Vacation).where(
            Vacation.team_member_id == ids["move_row"])) == 1
        assert await db.scalar(select(func.count()).select_from(TeamMemberCapacityAdjustment).where(
            TeamMemberCapacityAdjustment.team_member_id == ids["move_row"])) == 1
        assert await db.scalar(select(func.count()).select_from(AgentModelBinding).where(
            AgentModelBinding.actor_id == ids["source_actor"])) == 1
        survivor = await db.get(TeamMemberProfile, ids["survivor"])
        assert survivor.assignment_modes == ["execution", "verification"]
        assert await db.scalar(select(TeamMemberProfileSkill.profile_id).where(
            TeamMemberProfileSkill.skill_key == "python")) == ids["survivor"]
        tombstone = await db.get(TeamMemberProfile, ids["source"])
        assert tombstone.merged_into_profile_id == ids["survivor"] and tombstone.merged_at is not None
        assert tombstone.automation_enabled is False
        audit = await db.scalar(select(CommandAudit).where(CommandAudit.action == MERGE_AUDIT_ACTION))
        assert audit.reason == "Consolidate the per-model duplicates"
        assert audit.details["row_ids"] == [ids["move_row"]] and audit.details["actor_ids"] == [ids["source_actor"]]
        assert audit.details["owned_task_ids"] == [ids["owned"]]
        events = (await db.scalars(select(TaskEvent).where(TaskEvent.event_type == "task.profile_merged"))).all()
        assert sorted(event.task_id for event in events) == sorted([ids["assigned"], ids["owned"]])
        after = {task.id: task.version for task in (await db.scalars(select(Task))).all()}
        assert after[ids["owned"]] == before[ids["owned"]] + 1 and after[ids["assigned"]] == before[ids["assigned"]] + 1
        assert await db.scalar(select(func.count()).select_from(ApplicationSnapshot).where(
            ApplicationSnapshot.iteration_id.in_(scenario.iterations))) == 2

        # The tombstone resolves by id, leaves the profile list and takes no new rows or links.
        team = TeamService(db)
        assert (await team.get_profile(ids["source"])).merged_into_profile_id == ids["survivor"]
        assert ids["source"] not in {profile.id for profile in await team.list_profiles()}
        with pytest.raises(PlanningConflict) as refused:
            await team.create(scenario.iterations[0], TeamMemberCreate(
                name="Again", position="Agent", profile_id=ids["source"]))
        assert refused.value.code == "profile_merged"
        assert refused.value.detail()["merged_into_profile_id"] == ids["survivor"]


async def test_conflicting_rows_block_the_merge_and_change_nothing(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        ids = await _duplicates(db, scenario, shared_iteration=True)
        person = TeamMemberProfile(display_name="A person", profile_kind="human", assignment_modes=[])
        db.add(person)
        await db.commit()
        person_id = person.id
    async with factory() as db:
        service = ProfileMergeService(db)
        preview = await service.preview(ids["survivor"], ids["source"])
        assert not preview.can_apply
        shared = [item for item in preview.conflicts if item.code == "rows_share_iteration"]
        assert len(shared) == 1 and shared[0].blocking
        assert shared[0].iteration_id == scenario.iterations[0] and shared[0].iteration_name == "January delivery"
        assert shared[0].row_ids == [ids["keep_row"], ids["move_row"]]
        # The rows, actors and tasks that would move are listed even while the merge is blocked.
        assert [row.id for row in preview.rows] == [ids["move_row"]]
        assert [actor.id for actor in preview.actors] == [ids["source_actor"]]
        kinds = await service.preview(ids["survivor"], person_id)
        assert [item.code for item in kinds.conflicts if item.blocking] == ["profile_kind_differs"]

        before = await _state(db, ids)
        with pytest.raises(PlanningConflict) as refused:
            await service.merge(ids["survivor"], _request(preview))
        assert refused.value.code == "profile_merge_conflicts"
        assert [item["code"] for item in refused.value.detail()["conflicts"]] == ["rows_share_iteration"]
    async with factory() as db:
        assert await _state(db, ids) == before


async def test_a_stale_preview_is_refused_and_changes_nothing(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        ids = await _duplicates(db, scenario)
    async with factory() as db:
        service = ProfileMergeService(db)
        preview = await service.preview(ids["survivor"], ids["source"])
        before = await _state(db, ids)
    # Another command revised an affected iteration after the preview.
    async with factory() as db:
        iteration = await db.get(Iteration, scenario.iterations[1])
        iteration.revision += 1
        await db.commit()
    async with factory() as db:
        with pytest.raises(AggregateVersionConflict) as stale:
            await ProfileMergeService(db).merge(ids["survivor"], _request(preview))
        assert stale.value.iteration_id == scenario.iterations[1]
    async with factory() as db:
        assert await _state(db, ids) == before
        # What moves changed without an iteration revision: the digest catches it.
        db.add(Task(title="Owned later", status="planned", priority=4, project_id=scenario.projects[0],
                    owner_profile_id=ids["source"]))
        await db.commit()
    async with factory() as db:
        fresh = await ProfileMergeService(db).preview(ids["survivor"], ids["source"])
        with pytest.raises(PlanningConflict) as changed:
            await ProfileMergeService(db).merge(ids["survivor"], _request(
                preview, expected_revisions=fresh.expected_revisions))
        assert changed.value.code == "profile_merge_preview_stale"
    async with factory() as db:
        assert (await _state(db, ids))[:2] == before[:2]
        assert await db.scalar(select(func.count()).select_from(CommandAudit).where(
            CommandAudit.action == MERGE_AUDIT_ACTION)) == 0
        refreshed = await ProfileMergeService(db).preview(ids["survivor"], ids["source"])
        await ProfileMergeService(db).merge(ids["survivor"], _request(refreshed))
    async with factory() as db:
        assert (await db.get(TeamMemberProfile, ids["source"])).merged_into_profile_id == ids["survivor"]
        with pytest.raises(PlanningConflict) as merged:
            await ProfileMergeService(db).preview(ids["survivor"], ids["source"])
        assert merged.value.code == "profile_merged"


async def test_only_an_operator_merges_over_http(managed_store):
    factory, scenario, tokens, _ = managed_store
    async with factory() as db:
        ids = await _duplicates(db, scenario)
    preview_url = f"/api/team-member-profiles/{ids['survivor']}/merge-preview?source_profile_id={ids['source']}"
    merge_url = f"/api/team-member-profiles/{ids['survivor']}/merge"
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0", "Origin": "https://test"}) as editor:
        denied = await editor.get(preview_url)
        assert denied.status_code == 403, denied.text
        refused = await editor.post(merge_url, json={"source_profile_id": ids["source"], "reason": "x",
                                                     "preview_digest": "0" * 64, "expected_revisions": {}})
        assert refused.status_code == 403, refused.text
    async with client(**{"X-Agent-API-Key": scenario.actor_keys[0]}) as agent:
        assert (await agent.get(preview_url)).status_code == 403
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        previewed = await admin.get(preview_url)
        assert previewed.status_code == 200, previewed.text
        body = previewed.json()
        assert body["can_apply"] is True and [row["id"] for row in body["rows"]] == [ids["move_row"]]
        missing_reason = await admin.post(merge_url, json={
            "source_profile_id": ids["source"], "preview_digest": body["preview_digest"],
            "expected_revisions": body["expected_revisions"]})
        assert missing_reason.status_code == 422, missing_reason.text
        merged = await admin.post(merge_url, json={
            "source_profile_id": ids["source"], "preview_digest": body["preview_digest"],
            "expected_revisions": body["expected_revisions"], "reason": "One profile per agent"})
        assert merged.status_code == 200, merged.text
        assert merged.json()["survivor"]["id"] == ids["survivor"]
        assert merged.json()["merged_profile_id"] == ids["source"]
        tombstone = await admin.get(f"/api/team-member-profiles/{ids['source']}")
        assert tombstone.status_code == 200 and tombstone.json()["merged_into_profile_id"] == ids["survivor"]
        listed = await admin.get("/api/team-member-profiles")
        assert ids["source"] not in {item["id"] for item in listed.json()}
        again = await admin.post(merge_url, json={
            "source_profile_id": ids["source"], "preview_digest": body["preview_digest"],
            "expected_revisions": body["expected_revisions"], "reason": "Twice"})
        assert again.status_code == 409 and again.json()["detail"]["code"] == "profile_merged"
        for profile_id in (ids["source"], ids["survivor"]):
            deleted = await admin.delete(f"/api/team-member-profiles/{profile_id}")
            assert deleted.status_code == 409, deleted.text
            assert deleted.json()["detail"]["code"] == "profile_merge_history_retained"
    async with factory() as db:
        audit = await db.scalar(select(CommandAudit).where(CommandAudit.action == MERGE_AUDIT_ACTION))
        assert audit.reason == "One profile per agent" and audit.principal_id is not None


async def _merged_person(db):
    """Two profiles of one person, the second merged into the first; returns (survivor, tombstone) ids."""
    survivor = TeamMemberProfile(display_name="Dana", profile_kind="human", assignment_modes=[])
    source = TeamMemberProfile(display_name="Dana (old profile)", profile_kind="human", assignment_modes=[])
    db.add_all([survivor, source])
    await db.commit()
    service = ProfileMergeService(db)
    await service.merge(survivor.id, _request(await service.preview(survivor.id, source.id)))
    return survivor.id, source.id


def _assert_merged_refusal(response, survivor_id):
    assert response.status_code == 409, response.text
    detail = response.json()["detail"]
    assert (detail["code"], detail["merged_into_profile_id"]) == ("profile_merged", survivor_id)


async def test_a_merged_profile_is_refused_as_an_owner_over_http(managed_store):
    factory, scenario, _, principal_ids = managed_store
    async with factory() as db:
        survivor_id, merged_id = await _merged_person(db)
        task = Task(title="Owned task", status="planned", priority=3, project_id=scenario.projects[0])
        db.add(task)
        await db.commit()
        task_id = task.id
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        _assert_merged_refusal(await admin.post("/api/projects", json={
            "name": "Owned by a merged profile", "owner_profile_id": merged_id}), survivor_id)
        _assert_merged_refusal(await admin.put(f"/api/projects/{scenario.projects[0]}", json={
            "owner_profile_id": merged_id}), survivor_id)
        _assert_merged_refusal(await admin.post("/api/initiatives", json={
            "name": "Owned by a merged profile", "owner_profile_id": merged_id}), survivor_id)
        _assert_merged_refusal(await admin.post(f"/api/iterations/{scenario.iterations[0]}/tasks", json={
            "title": "Owned by a merged profile", "project_id": scenario.projects[0], "effort_days": 1,
            "owner_profile_id": merged_id}), survivor_id)
        _assert_merged_refusal(await admin.put(f"/api/tasks/{task_id}", json={
            "owner_profile_id": merged_id}), survivor_id)
        _assert_merged_refusal(await admin.put(f"/api/auth/principals/{principal_ids[0]}/profile", json={
            "profile_id": merged_id, "reason": "Link the old profile"}), survivor_id)
        _assert_merged_refusal(await admin.post(f"/api/team-member-profiles/{merged_id}/absences", json={
            "start_date": "2026-02-02", "end_date": "2026-02-03"}), survivor_id)
        # The survivor is accepted where the merged profile was refused.
        created = await admin.post("/api/projects", json={"name": "Owned by the survivor", "owner_profile_id": survivor_id})
        assert created.status_code == 201, created.text
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(Project).where(
            Project.owner_profile_id == merged_id)) == 0
        assert (await db.get(Task, task_id)).owner_profile_id is None


async def test_a_merged_profile_is_refused_as_a_reviewer(delivery_store):
    from app.schemas.task_routing import RoutingReviewer, TaskRouting
    from app.services.agent_work_service import AgentWorkService
    from app.services.task_routing_service import resolve_routing

    factory, scenario, _ = delivery_store
    async with factory() as db:
        survivor_id, merged_id = await _merged_person(db)
        db.add(AgentModelCatalogEntry(
            key="review-model", provider="configured-provider", configured_model_alias="review-model",
            reasoning_tier=2, context_tier="medium", modality_tags=["text"], cost_tier="medium",
            latency_tier="balanced", enabled=True, revision=1))
        task = Task(title="Reviewed task", status="planned", priority=3, project_id=scenario.projects[0])
        db.add(task)
        await db.commit()
    async with factory() as db:
        task = await db.get(Task, task.id)
        with pytest.raises(PlanningConflict) as assignment:
            await AgentWorkService(db)._validate_assignment_context(
                task, team_member_id=None, reviewer_profile_id=merged_id)
        with pytest.raises(PlanningConflict) as routing:
            await resolve_routing(db, TaskRouting(reviewer=RoutingReviewer(catalog_key="review-model",
                                                                           profile_id=merged_id)))
        for refused in (assignment, routing):
            assert refused.value.code == "profile_merged"
            assert refused.value.detail()["merged_into_profile_id"] == survivor_id
        await AgentWorkService(db)._validate_assignment_context(task, team_member_id=None, reviewer_profile_id=survivor_id)
        resolved = await resolve_routing(db, TaskRouting(reviewer=RoutingReviewer(catalog_key="review-model",
                                                                                  profile_id=survivor_id)))
        assert resolved.reviewer.profile_id == survivor_id
