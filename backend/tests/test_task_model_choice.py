"""Model planning must pin an eligible actor without queueing work."""
from sqlalchemy import select, update, func
import pytest

from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentTaskAssignment
from app.models.operating_teams import OperatingTeam, OperatingTeamMember
from app.models.project import Project
from app.models.identity import Principal, WorkspaceAuthorityState
from app.models.task import Task
from app.authority import Authority
from app.commands import PlanningConflict
from app.services.task_model_choice import TaskModelChoiceService
from app.services.team_eligibility import require_task_actor
from tests.test_task_routing_consistency import _client, create_task, routing_scope
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_mcp_quota_card_tools import mcp_store  # noqa: F401
from tests.test_supplier_quota import operator_key, OPERATOR  # noqa: F401

pytestmark = pytest.mark.usefixtures("operator_key")


async def prepare(factory, scenario):
    members, profiles = await routing_scope(factory, scenario, policy=False)
    async with factory() as db:
        operator = Principal(kind="system", display_name="Operator API")
        db.add(operator)
        await db.flush()
        db.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
        target = await db.scalar(select(AgentActor).where(AgentActor.profile_id == profiles["gpt"]))
        target.quota_free_local = True
        target.scopes = '["work:execute"]'
        outsider = AgentActor(name="sibling", display_name="Sibling", role="worker", profile_id=target.profile_id,
                              api_key_hash="sibling-test-hash", scopes=target.scopes, quota_free_local=True)
        team = OperatingTeam(name="Product")
        db.add_all([team, outsider])
        await db.flush()
        db.add(OperatingTeamMember(team_id=team.id, agent_id=target.id))
        await db.execute(update(Project).where(Project.id == scenario.projects[0]).values(team_override_id=team.id))
        await db.execute(update(AgentModelCatalogEntry).values(local_first=True))
        entry = await db.scalar(select(AgentModelCatalogEntry.id).where(AgentModelCatalogEntry.key == "openai.gpt-astra.high"))
        for actor in (target, outsider):
            db.add(AgentModelBinding(actor_id=actor.id, model_catalog_id=entry, is_default=False))
        await db.commit()
        return members["gpt"], target.id, outsider.id, team.id


async def test_choice_preserves_exact_pair_without_dispatch_and_rechecks_team(delivery_store):
    factory, scenario, _ = delivery_store
    member, worker, sibling, team = await prepare(factory, scenario)
    async with _client() as client:
        created = await create_task(client, scenario, member, {"notes": "Retain the review notes", "escalation": [{"catalog_key": "openai.gpt-sol.high"}]})
        task_id = created["id"]
        url = f"/api/tasks/{task_id}/model-choice"
        pending = await client.get("/api/tasks/routing/unassigned")
        assert pending.status_code == 200 and task_id in [r["task_id"] for r in pending.json()["items"]], pending.text
        assert (await client.get(url)).json()["reason"] == "roster_permission_required"
        client.headers.update(OPERATOR)
        choices = await client.get(url)
        assert choices.status_code == 200, choices.text
        options = choices.json()["options"]
        assert {o["actor_id"] for o in options} == {worker}, choices.text
        selected = next(o for o in options if o["catalog_key"] == "openai.gpt-astra.high")
        assert selected["reason"] is None and selected["quota_mode"] == "free_local"
        assert selected["observation"]["state"] == "not_applicable"
        # A planner that may not read supplier quota still chooses, and learns nothing about the readings.
        planner = Authority(None, "agent", actor_role="pm", projects={scenario.projects[0]: "manager"},
                            scopes=frozenset({"tasks:read", "planning:write"}))
        async with factory() as db:
            db.info["authority"] = planner
            shown = await TaskModelChoiceService(db).options(task_id)
            db.info.pop("authority")
        assert {(o.actor_id, o.observation.state, o.observation.observed_at) for o in shown.options} == {
            (worker, "restricted", None)}
        payload = {k: selected[k] for k in ("actor_id", "assignee_id", "binding_id", "revision")}
        payload["expected_version"] = created["version"]
        assert (await client.post(url, json={**payload, "actor_id": sibling})).status_code == 409
        saved = await client.post(url, json=payload)
        assert saved.status_code == 200, saved.text
        assert (await client.post(url, json=payload)).status_code == 409
        readback = (await client.get(url)).json()
        assert readback["reason"] == "model_already_planned" and not readback["planned_stale"]
        assert (readback["planned_actor_id"], readback["planned_binding_id"]) == (worker, selected["binding_id"])
    async with factory() as db:
        task = await db.get(Task, task_id)
        assert task.planned_actor_id == worker
        assert task.planned_binding_id == selected["binding_id"]
        assert task.brief["routing"]["escalation"][0]["catalog_key"] == "openai.gpt-sol.high"
        assert task.brief["routing"]["notes"] == "Retain the review notes"
        assert task.brief["routing"]["first_rung"]["catalog_key"] == selected["catalog_key"]
        assert not await db.scalar(select(func.count()).select_from(AgentTaskAssignment).where(AgentTaskAssignment.task_id == task_id))
        actor = await db.get(AgentActor, worker)
        await require_task_actor(db, task, actor, "execution", selected["binding_id"])
        with pytest.raises(PlanningConflict, match="authorized member"):
            await require_task_actor(db, task, await db.get(AgentActor, sibling), "execution", selected["binding_id"])
        await db.execute(update(OperatingTeam).where(OperatingTeam.id == team).values(version=2))
        with pytest.raises(PlanningConflict, match="planned team"):
            await require_task_actor(db, task, actor, "execution", selected["binding_id"])


async def test_choice_requires_a_brief_and_preserves_a_live_assignment(delivery_store):
    factory, scenario, _ = delivery_store
    member, worker, _, _ = await prepare(factory, scenario)
    async with _client() as client:
        created = await create_task(client, scenario, member, None)
        task_id = created["id"]
        url = f"/api/tasks/{task_id}/model-choice"
        async with factory() as db:
            task = await db.get(Task, task_id)
            task.brief = None
            await db.commit()
        assert (await client.get(url)).json()["reason"] == "brief_required"
        async with factory() as db:
            db.add(AgentTaskAssignment(task_id=task_id, actor_id=worker, team_member_id=member, task_version=created["version"]))
            await db.commit()
        assert (await client.get(url)).json()["reason"] == "execution_already_assigned"


async def test_unassigned_choice_rechecks_quota_and_preserves_a_human(delivery_store):
    from app.models.team_member import TeamMember, TeamMemberProfile
    factory, scenario, _ = delivery_store
    member, worker, _, team = await prepare(factory, scenario)
    async with _client() as client:
        client.headers.update(OPERATOR)
        task = await create_task(client, scenario, None, None)
        url = f"/api/tasks/{task['id']}/model-choice"
        options = (await client.get(url)).json()
        assert options["team_id"] == team
        first = options["options"][0]
        after = await client.get(url, params={"after_binding_id": first["binding_id"]})
        assert all(o["binding_id"] > first["binding_id"] for o in after.json()["options"])
        payload = {k: first[k] for k in ("actor_id", "assignee_id", "binding_id", "revision")}
        payload["expected_version"] = task["version"]
        async with factory() as db:
            await db.execute(update(AgentActor).where(AgentActor.id == worker).values(quota_revision=2))
            await db.commit()
        assert (await client.post(url, json=payload)).status_code == 409
        payload["revision"] = (await client.get(url)).json()["options"][0]["revision"]
        saved = await client.post(url, json=payload)
        assert saved.status_code == 200, saved.text
        async with factory() as db:
            assert (await db.get(Task, task["id"])).assignee_id == member
            human = TeamMemberProfile(display_name="Jordan", profile_kind="human")
            allocation = TeamMember(name="Jordan", position="QA", profile=human, iteration_id=scenario.iterations[0])
            db.add(allocation)
            await db.flush()
            db.add(OperatingTeamMember(team_id=team, person_id=human.id))
            human_id = allocation.id
            await db.commit()
        protected = await create_task(client, scenario, human_id, None)
        url = f"/api/tasks/{protected['id']}/model-choice"
        assert (await client.get(url)).json()["reason"] == "human_assignee"
        assert (await client.post(url, json=payload)).status_code == 409


@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_connected_pm_can_review_over_http_and_save_once_via_mcp(mcp_store):
    from tests.test_agent_team_setup_qualification import provision_ready_topology
    from tests.test_mcp_quota_card_tools import call, refusal
    from app.models.team_member import TeamMember

    factory, scenario, _ = mcp_store
    async with factory() as db:
        runtime = await provision_ready_topology(db)
        pm_key = runtime.sink.keys[runtime.manifest.controller.actor_key]
        worker = runtime.actors[runtime.manifest.workers[0].actor_key]
        member = TeamMember(name="Operator", position="Developer", profile_id=worker.profile_id,
                            iteration_id=scenario.iterations[0])
        team = OperatingTeam(name="Delivery")
        db.add_all([team, member])
        await db.flush()
        db.add(OperatingTeamMember(team_id=team.id, agent_id=worker.id))
        await db.execute(update(Project).where(Project.id == scenario.projects[0]).values(team_override_id=team.id))
        await db.execute(update(AgentModelCatalogEntry).values(local_first=True))
        await db.execute(update(AgentActor).values(quota_free_local=True))
        await db.commit()
        member_id, team_id, actor_id = member.id, team.id, worker.id
    async with _client() as client:
        created = await create_task(client, scenario, member_id, None)
        task_id = created["id"]
        url = f"/api/tasks/{task_id}/model-choice"
        headers = {"X-Agent-API-Key": pm_key}
        team = await call("agent_get_project_team", pm_key, project_id=scenario.projects[0])
        assert team["team_id"] == team_id
        directory = await call("agent_list_directory_actors", pm_key, team_id=team_id)
        assert [row["id"] for row in directory["items"]] == [actor_id]
        http = await client.get(url, headers=headers)
        assert http.status_code == 200, http.text
        choices = await call("agent_get_task_model_options", pm_key, task_id=task_id)
        assert choices == http.json() and choices["options"], http.text
        option = next(opt for opt in choices["options"] if not opt["reason"])
        payload = {k: option[k] for k in ("actor_id", "assignee_id", "binding_id", "revision")}
        payload["expected_version"] = created["version"]
        assert await refusal("agent_set_task_model", scenario.actor_keys[0], task_id=task_id, payload=payload)
        assert (await client.post(url, headers={"X-Agent-API-Key": scenario.actor_keys[0]}, json=payload)).status_code == 403
        saved = await call("agent_set_task_model", pm_key, task_id=task_id, payload=payload)
        assert saved["actor_id"] == actor_id
        assert (await client.post(url, headers=headers, json=payload)).status_code == 409


async def test_two_competing_model_selections_save_exactly_one_pair(delivery_store):
    import asyncio

    factory, scenario, _ = delivery_store
    member, worker, _, _ = await prepare(factory, scenario)
    async with _client() as client:
        client.headers.update(OPERATOR)
        created = await create_task(client, scenario, member, None)
        url = f"/api/tasks/{created['id']}/model-choice"
        choices = (await client.get(url)).json()["options"]
        assert len(choices) == 2 and all(not row["reason"] for row in choices)

        async def submit(option):
            data = {k: option[k] for k in ("actor_id", "assignee_id", "binding_id", "revision")}
            return await client.post(url, json={**data, "expected_version": created["version"]})

        results = await asyncio.wait_for(asyncio.gather(*(submit(option) for option in choices)), timeout=30)
        assert sorted(r.status_code for r in results) == [200, 409]
        saved = next(r.json() for r in results if r.status_code == 200)
        current = (await client.get(url)).json()
        assert current["planned_actor_id"] == worker
        assert current["planned_binding_id"] == saved["binding_id"]
        assert current["planned_catalog_key"] == saved["catalog_key"]
