"""Delivery identity follows the current authenticated submission."""
import json

import httpx
from sqlalchemy import select

from app.main import app
from app.models.agent import AgentActor, AgentIdempotencyRecord, AgentRun, AgentTaskAssignment
from app.models.identity import Principal
from app.models.iteration import Iteration
from app.models.delivery_dependency import DeliveryDependency
from app.models.task import Task, TaskDependency
from app.models.task_brief import TaskReviewRecord
from app.services.delivery_dependency_service import DeliveryDependencyService
from app.services.external_link_service import ExternalLinkService
from app.services.github_status_service import GitHubStatusService
from app.utils.time import utc_now
from tests.test_delivery_dependencies import pair
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_github_reconciliation import github  # noqa: F401

REPO = "https://github.com/example/project"
HEAD = "a" * 40


async def test_strict_evidence_uses_current_submission(delivery_store, github):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        task, _ = await pair(db, scenario)
        old = await ExternalLinkService(db).create_task_github_link(task.id, f"{REPO}/pull/101", commit=False)
        current = await ExternalLinkService(db).create_task_github_link(task.id, f"{REPO}/pull/102", commit=False)
        await db.commit()
        github.pulls[101] = github.payload(HEAD, "2026-07-01T10:00:00Z", number=101, state="closed", merged_at="2026-07-01T10:00:00Z")
        github.pulls[102] = github.payload(HEAD, "2026-07-01T10:00:00Z", number=102)
        status = await GitHubStatusService.from_runtime(db)
        await status.refresh_pull_request_status(old.id)
        await status.refresh_pull_request_status(current.id)
        await db.refresh(task)
        worker = AgentActor(name="strict-evidence-worker", display_name="Worker", api_key_hash="strict-evidence-worker-hash")
        reviewer = Principal(kind="human", display_name="Reviewer")
        db.add_all([worker, reviewer])
        await db.flush()
        assignment = AgentTaskAssignment(task_id=task.id, actor_id=worker.id, purpose="execution", state="fulfilled", task_version=task.version)
        db.add(assignment)
        await db.flush()
        run = AgentRun(task_id=task.id, actor_id=worker.id, assignment_id=assignment.id, claim_generation=1,
                       status="succeeded", ended_at=utc_now(), commit_url=f"{REPO}/commit/{HEAD}", pr_url=f"{REPO}/pull/102")
        db.add(run)
        await db.flush()
        task.resolved_at = utc_now()

        response = {"task": {"id": task.id, "status": "resolved", "version": task.version,
                             "brief_revision": task.brief_revision, "artifact_revision": task.artifact_revision, "resolved_at": task.resolved_at.isoformat()},
                    "assignment": {"id": assignment.id, "task_version": task.version},
                    "run": {"id": run.id, "actor_id": worker.id, "status": "succeeded",
                            "commit_url": run.commit_url, "pr_url": run.pr_url, "artifact_links": []}}
        db.add(AgentIdempotencyRecord(actor_id=worker.id, operation="work.submit", target_type="assignment",
                                     target_id=assignment.id, idempotency_key="submit", request_hash="a" * 64,
                                     response_payload=json.dumps({"response": response})))
        task.status, task.accepted_at, task.accepted_version = "closed", utc_now(), task.version
        task.accepted_by_principal_id = reviewer.id
        db.add(TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=task.version,
                                brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
                                principal_id=reviewer.id, verdict="accept", kind="review", reason="Accepted", evidence="{}"))
        await db.commit()
        service = DeliveryDependencyService(db)
        held = await service.strict_delivery_evidence(task, "main", "example/project")
        assert not held["ready"] and held["hold"]["next_owner"] == "pm"
        # Draft, closed without merging and merged into another branch all keep the hold.
        elsewhere = github.payload(HEAD, "2026-07-01T13:00:00Z", number=102, state="closed", merged_at="2026-07-01T13:00:00Z")
        for observation in (github.payload(HEAD, "2026-07-01T11:00:00Z", number=102, draft=True),
                            {**github.payload(HEAD, "2026-07-01T12:00:00Z", number=102, state="closed"),
                             "closed_at": "2026-07-01T12:00:00Z"},
                            {**elsewhere, "base": {"ref": "release"}}):
            github.pulls[102] = observation
            await status.refresh_pull_request_status(current.id)
            await db.refresh(task)
            decision = await service.strict_delivery_evidence(task, "main", "example/project")
            assert decision["reason"] == "provider_merge_not_confirmed", decision
        github.pulls[102] = github.payload(HEAD, "2026-07-02T10:00:00Z", number=102, state="closed", merged_at="2026-07-02T10:00:00Z")
        await status.refresh_pull_request_status(current.id)
        await db.refresh(task)
        result = await service.strict_delivery_evidence(task, "main", "example/project")
        assert result["ready"] and result["evidence_kind"] == "provider_merge", result
        assert not (await service.strict_delivery_evidence(task, "release", "example/project"))["ready"]
        assert not (await service.strict_delivery_evidence(task, None))["ready"]
        await db.refresh(current)
        observed = dict(current.metadata_json)
        current.metadata_json = {**observed, "head_sha": "b" * 40}
        await db.flush()
        assert not (await service.strict_delivery_evidence(task, "main", "example/project"))["ready"]
        current.metadata_json = observed
        await db.flush()
        assert (await service.strict_delivery_evidence(task, "main", "example/project"))["ready"]
        assert not (await service.strict_delivery_evidence(task, "main", "other/project"))["ready"]
        # Merge metadata without the provider-written observation never qualifies.
        proof = dict(current.github_merge_observation)
        current.github_merge_observation = None
        await db.flush()
        assert (await service.strict_delivery_evidence(task, "main", "example/project"))["reason"] == "provider_merge_not_confirmed"
        current.github_merge_observation = {**proof, "external_key": "example/project#101"}
        await db.flush()
        assert (await service.strict_delivery_evidence(task, "main", "example/project"))["reason"] == "provider_merge_not_confirmed"
        current.github_merge_observation = proof
        for kind in ("owner_override", "review"):
            db.add(TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=response["task"]["version"],
                brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
                principal_id=reviewer.id, verdict="accept", kind=kind, reason="Accepted", evidence="{}"))
            await db.flush()
            decision = await service.strict_delivery_evidence(task, "main", "example/project")
            assert decision["ready"] is (kind == "review")
            if kind == "owner_override":
                assert decision["reason"] == "independent_acceptance_required"
        artifact = "https://example.org/accepted-report"
        await db.refresh(run)
        await db.refresh(assignment)
        run.pr_url = run.commit_url = None
        response["run"].update(pr_url=None, commit_url=None, artifact_links=[artifact])
        record = await db.scalar(select(AgentIdempotencyRecord).where(
            AgentIdempotencyRecord.target_id == assignment.id, AgentIdempotencyRecord.operation == "work.submit"))
        record.response_payload = json.dumps({"response": response})
        review = TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=response["task"]["version"],
            brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
            principal_id=task.accepted_by_principal_id, verdict="accept", kind="review", reason="Accepted",
            evidence=json.dumps({"non_pr_deliverable": artifact}))
        db.add(review)
        await db.flush()
        non_pr = await service.strict_delivery_evidence(task, None)
        assert non_pr.get("evidence_kind") == "non_pr", non_pr
        db.add(TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=response["task"]["version"],
            brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
            principal_id=task.accepted_by_principal_id, verdict="accept", kind="review", reason="Accepted", evidence="{}"))
        await db.flush()
        assert not (await service.strict_delivery_evidence(task, None))["ready"]


async def test_iteration_policy_projects_ordinary_links_without_mutation(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        prerequisite = await db.get(Task, scenario.tasks["resolved"])
        dependent = await db.get(Task, scenario.tasks["planned"])
        iteration = await db.get(Iteration, dependent.iteration_id)
        db.add(TaskDependency(task_id=dependent.id, depends_on_id=prerequisite.id))
        await db.commit()
        service = DeliveryDependencyService(db)
        assert await service.projection(dependent.id) == []
        iteration.require_merged_prerequisites = True
        iteration.prerequisite_repository = "example/project"
        iteration.prerequisite_branch = "main"
        await db.commit()
        holds = await service.holds(dependent.id)
        assert len(holds) == 1
        assert holds[0]["target_id"] == prerequisite.id
        assert holds[0]["hold"]["next_owner"] == "reviewer"
        assert dependent.status == "planned"
        iteration.require_merged_prerequisites = False
        await db.commit()
        assert await service.projection(dependent.id) == []


async def test_iteration_policy_rest_round_trip_preserves_task_versions(delivery_store):
    factory, scenario, _ = delivery_store
    iteration_id = scenario.iterations[0]
    async with factory() as db:
        active = await db.get(Task, scenario.tasks["active"])
        original_version = active.version
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        path = f"/api/iterations/{iteration_id}"
        before = await client.get(path)
        assert before.status_code == 200
        updated = await client.put(path, json={"expected_revisions": {str(iteration_id): before.json()["revision"]},
            "require_merged_prerequisites": True, "prerequisite_repository": "example/project", "prerequisite_branch": "main"})
        assert updated.status_code == 200, updated.text
        result = (await client.get(path)).json()
        assert result["require_merged_prerequisites"] is True
        assert result["prerequisite_repository"] == "example/project"
        assert result["prerequisite_branch"] == "main"
    async with factory() as db:
        active = await db.get(Task, scenario.tasks["active"])
        assert active.version == original_version


async def test_preview_and_export_import_ordinary_prerequisites(delivery_store, monkeypatch):
    from app.http_authority import require_workspace_admin
    monkeypatch.setitem(app.dependency_overrides, require_workspace_admin, lambda: None)
    factory, scenario, _ = delivery_store
    iteration_id = scenario.iterations[0]
    async with factory() as db:
        dependent = await db.get(Task, scenario.tasks["planned"])
        first = await db.get(Task, scenario.tasks["resolved"])
        second = await db.get(Task, scenario.tasks["closed_urgent"])
        db.add_all([TaskDependency(task_id=dependent.id, depends_on_id=first.id),
                    TaskDependency(task_id=dependent.id, depends_on_id=second.id),
                    DeliveryDependency(task_id=dependent.id, prerequisite_task_id=first.id, target_branch="release")])
        await db.commit()
        version = dependent.version
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        path = f"/api/iterations/{iteration_id}"
        preview = await client.post(path + "/prerequisite-policy/preview", json={
            "require_merged_prerequisites": True, "prerequisite_repository": "example/project",
            "prerequisite_branch": "main"})
        assert preview.status_code == 200, preview.text
        row = next(row for row in preview.json()["tasks"] if row["task_id"] == dependent.id)
        assert {edge["target_id"] for edge in row["prerequisites"]} == {first.id, second.id}
        assert {edge["target_branch"] for edge in row["prerequisites"]} == {"main", "release"}
        assert all(not edge["ready"] for edge in row["prerequisites"])
        iteration = (await client.get(path)).json()
        assert not iteration["require_merged_prerequisites"]
        updated = await client.put(path, json={"expected_revisions": {str(iteration_id): iteration["revision"]},
            "require_merged_prerequisites": True, "prerequisite_repository": "example/project", "prerequisite_branch": "main"})
        assert updated.status_code == 200, updated.text
        async with factory() as db:
            assert (await db.get(Task, dependent.id)).version == version
            # Prerequisites outside the exported tree: another iteration's task and a milestone.
            from app.models.project import ProjectMilestone
            milestone = ProjectMilestone(project_id=dependent.project_id, name="Component ready", status="planned",
                                         target_date=date(2026, 2, 1))
            outside = Task(title="Prerequisite outside the iteration", project_id=dependent.project_id)
            db.add_all([milestone, outside])
            await db.flush()
            db.add_all([DeliveryDependency(task_id=dependent.id, prerequisite_task_id=outside.id, target_branch="main"),
                        DeliveryDependency(task_id=dependent.id, prerequisite_milestone_id=milestone.id)])
            await db.commit()
            outside_id, milestone_id = outside.id, milestone.id
        exported = await client.get(path + "/export")
        assert exported.status_code == 200, exported.text
        payload = exported.json()
        imported = await client.post("/api/iterations/import", files={"file": ("iteration.json", json.dumps(payload), "application/json")})
        assert imported.status_code == 200, imported.text
    from app.routers.export import skipped_delivery_dependencies
    from app.services.import_review_service import run_import_with_changes
    skipped = skipped_delivery_dependencies(payload)
    assert {(row["task"], row["depends_on"], row["milestone_id"], row["reason"]) for row in skipped} == {
        (dependent.id, outside_id, None, "prerequisite_outside_import"),
        (dependent.id, None, milestone_id, "milestone_prerequisite")}
    async with factory() as db:
        _, changes = await run_import_with_changes(db, None, {**payload, "iteration": {
            **payload["iteration"], "name": "Reviewed copy"}}, expected_revisions=None)
        assert changes["dependencies"]["skipped"] == skipped
        created = [row for row in changes["dependencies"]["created"] if row.get("kind") == "delivery"]
        assert [(row["milestone_id"], row["target_branch"]) for row in created] == [(None, "release")]
        await db.rollback()
    async with factory() as db:
        imported_iteration = await db.scalar(select(Iteration).where(Iteration.name == "Imported: " + iteration["name"]))
        assert imported_iteration.require_merged_prerequisites
        assert (imported_iteration.prerequisite_repository, imported_iteration.prerequisite_branch) == ("example/project", "main")
        tasks = (await db.scalars(select(Task).where(Task.iteration_id == imported_iteration.id))).all()
        imported_dependent = next(task for task in tasks if task.title == dependent.title)
        edges = (await db.scalars(select(TaskDependency).where(TaskDependency.task_id == imported_dependent.id))).all()
        assert len(edges) == 2
        override = (await db.scalars(select(DeliveryDependency).where(
            DeliveryDependency.task_id == imported_dependent.id))).one()
        assert override.target_branch == "release"
        assert (await db.get(Task, override.prerequisite_task_id)).title == first.title


async def _accepted_artifact(db, task, index):
    """Seed an independently accepted submission for an ordinary prerequisite."""
    from app.models.agent import AgentActor
    artifact = f"https://example.org/report/{index}"
    worker = AgentActor(name=f"prerequisite-worker-{index}", display_name="Worker", api_key_hash=f"prerequisite-hash-{index}")
    reviewer = Principal(kind="human", display_name="Independent reviewer")
    db.add_all([worker, reviewer])
    await db.flush()
    assignment = AgentTaskAssignment(task_id=task.id, actor_id=worker.id, purpose="execution", state="fulfilled", task_version=task.version)
    db.add(assignment)
    await db.flush()
    run = AgentRun(task_id=task.id, actor_id=worker.id, assignment_id=assignment.id, claim_generation=1,
                   status="succeeded", ended_at=utc_now())
    db.add(run)
    await db.flush()
    task.resolved_at = utc_now()
    response = {"task": {"id": task.id, "status": "resolved", "version": task.version,
                         "brief_revision": task.brief_revision, "artifact_revision": task.artifact_revision,
                         "resolved_at": task.resolved_at.isoformat()},
                "assignment": {"id": assignment.id, "task_version": task.version},
                "run": {"id": run.id, "actor_id": worker.id, "status": "succeeded",
                        "commit_url": None, "pr_url": None, "artifact_links": [artifact]}}
    db.add(AgentIdempotencyRecord(actor_id=worker.id, operation="work.submit", target_type="assignment",
                                  target_id=assignment.id, idempotency_key=f"submission-{index}", request_hash="a" * 64,
                                  response_payload=json.dumps({"response": response})))
    task.status, task.accepted_at, task.accepted_version = "closed", utc_now(), task.version
    task.accepted_by_principal_id = reviewer.id
    db.add(TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=task.version,
                            brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
                            principal_id=reviewer.id, verdict="accept", kind="review", reason="Accepted",
                            evidence=json.dumps({"non_pr_deliverable": artifact})))


import pytest
from datetime import date
from tests.test_schedule_follows_actual_dates import _seed, fixed_clock  # noqa: F401
from tests.test_team_pm_recovery import recovery_api
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401


@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("changed", ["valid", "rework"])
async def test_begin_rechecks_two_prerequisites_after_readiness(delivery_store, fixed_clock, monkeypatch, transport, changed):
    factory, scenario, _ = delivery_store
    ids = await _seed(factory, scenario, {
        "first": (date(2026, 1, 20), date(2026, 1, 20), (), 1, False),
        "second": (date(2026, 1, 20), date(2026, 1, 20), (), 1, False),
        "dependent": (date(2026, 1, 20), date(2026, 1, 20), ("first", "second"), 1, True),
    })
    async with factory() as db:
        iteration = await db.get(Iteration, scenario.iterations[0])
        iteration.require_merged_prerequisites = True
        iteration.prerequisite_repository = "example/project"
        iteration.prerequisite_branch = "main"
        for index, name in enumerate(("first", "second")):
            await _accepted_artifact(db, await db.get(Task, ids[name]), index)
        await db.commit()
        assert await DeliveryDependencyService(db).holds(ids["dependent"]) == []
    async with recovery_api(transport, factory, monkeypatch) as call:
        work = await call("agent_get_my_work", "/api/agent/me/work", scenario.actor_keys[0])
        assert work["state"] == "start_assigned", work
        body = {"assignment_id": work["next"]["assignment"]["id"], "queue_revision": work["queue_revision"], "lease_seconds": 60}
        if changed == "valid":
            begun = await call("agent_begin_my_work", "/api/agent/me/work/begin", scenario.actor_keys[0],
                               payload=body, receipt="valid-prerequisites")
            assert begun["task"]["id"] == ids["dependent"]
            return
        async with factory() as db:
            first = await db.get(Task, ids["first"])
            from app.schemas.task_domain import TaskActionRequest
            from app.services.task_domain_service import TaskDomainService
            await TaskDomainService(db).command(first.id, TaskActionRequest(
                action="reopen", expected_version=first.version,
                reason="The accepted deliverable requires further work"))
            await db.commit()
        expected = "prerequisite_acceptance_required"
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            plan = await client.get(f"/api/tasks/{ids['dependent']}/delivery-dependencies")
            pipeline_response = await client.get("/api/agent/pipeline")
            assert plan.status_code == pipeline_response.status_code == 200
            plan_hold = next(item for item in plan.json() if item.get("target_id") == ids["first"])
            assert (plan_hold["reason"], plan_hold["hold"]["next_owner"]) == (expected, "pm")
            assert expected in pipeline_response.text and '"next_owner":"pm"' in pipeline_response.text
        async with factory() as db:
            from app.services.agent_service import AgentService
            pipeline = await AgentService(db).get_pipeline()
            shown = [task for tasks in pipeline.values() for task in tasks if task.id == ids["dependent"]]
            assert len(shown) == 1
            assert shown[0].delivery_holds[0]["reason"] == expected
        blocked = await call("agent_get_my_work", "/api/agent/me/work", scenario.actor_keys[0])
        item = next(item for item in blocked["blocked_assigned"] if item["task"]["id"] == ids["dependent"])
        assert item["task"]["delivery_holds"][0]["reason"] == expected
        assert item["task"]["delivery_holds"][0]["hold"]["next_owner"] == "pm"
        if transport == "rest":
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
                response = await client.post("/api/agent/me/work/begin", json=body, headers={
                    "X-Agent-API-Key": scenario.actor_keys[0], "Idempotency-Key": "stale-prerequisite"})
                assert response.status_code == 409
                message = response.json()["detail"]["message"]
                holds = json.loads(message.removeprefix("Work is not start-ready: "))
                assert (holds[0]["reason"], holds[0]["hold"]["next_owner"]) == (expected, "pm")
        else:
            await call("agent_begin_my_work", "/api/agent/me/work/begin", scenario.actor_keys[0],
                       payload=body, receipt="stale-prerequisite", error=expected)
        async with factory() as db:
            dependent = await db.get(Task, ids["dependent"])
            assert dependent.status == "planned" and dependent.claim_id is None and dependent.claimed_by is None
            assert (await db.get(AgentTaskAssignment, body["assignment_id"])).state == "queued"
            assert not await db.scalar(select(AgentRun.id).where(AgentRun.task_id == dependent.id))


async def test_reopen_serializes_with_begin(delivery_store, fixed_clock, monkeypatch):
    import asyncio
    import app.commands as commands
    from app.schemas.task_domain import TaskActionRequest
    from app.services.task_domain_service import TaskDomainService

    factory, scenario, _ = delivery_store
    if factory.kw["bind"].dialect.name != "postgresql":
        pytest.skip("requires independent PostgreSQL transactions")
    ids = await _seed(factory, scenario, {
        "first": (date(2026, 1, 20), date(2026, 1, 20), (), 1, False),
        "dependent": (date(2026, 1, 20), date(2026, 1, 20), ("first",), 1, True),
    })
    async with factory() as db:
        iteration = await db.get(Iteration, scenario.iterations[0])
        iteration.require_merged_prerequisites = True
        iteration.prerequisite_repository = "example/project"
        iteration.prerequisite_branch = "main"
        await _accepted_artifact(db, await db.get(Task, ids["first"]), 0)
        await db.commit()
    async with recovery_api("rest", factory, monkeypatch) as call:
        work = await call("agent_get_my_work", "/api/agent/me/work", scenario.actor_keys[0])
        body = {"assignment_id": work["next"]["assignment"]["id"],
                "queue_revision": work["queue_revision"], "lease_seconds": 60}
        entering = asyncio.Event()
        original = commands.lock_planning

        async def observed_lock(db, **kwargs):
            if asyncio.current_task().get_name() == "competing-begin":
                entering.set()
            return await original(db, **kwargs)

        # Begin reserves shared planning through the task scope lock, before the task row.
        import app.services.task_service as task_service_module
        monkeypatch.setattr(task_service_module, "lock_planning", observed_lock)
        async with factory() as writer:
            async with commands.command_transaction(writer):
                first = await writer.get(Task, ids["first"])
                await TaskDomainService(writer).command(first.id, TaskActionRequest(
                    action="reopen", expected_version=first.version,
                    reason="The accepted deliverable requires further work"))
                pending = asyncio.create_task(call(
                    "agent_begin_my_work", "/api/agent/me/work/begin", scenario.actor_keys[0],
                    payload=body, receipt="competing-begin", error="prerequisite_acceptance_required"),
                    name="competing-begin")
                await asyncio.wait_for(entering.wait(), 10)
                assert not pending.done()
            await asyncio.wait_for(pending, 10)
        async with factory() as db:
            task = await db.get(Task, ids["dependent"])
            assert task.status == "planned" and task.claim_id is None
            assert not await db.scalar(select(AgentRun.id).where(AgentRun.task_id == task.id))


@pytest.mark.parametrize("db_session_factory", [pytest.param("sqlite", marks=pytest.mark.sqlite),
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network])], indirect=True)
@pytest.mark.usefixtures("deployed_agent_skill_release")
async def test_two_provider_merges_follow_independent_agent_acceptance(
    db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, github,
):
    from app.config import get_settings
    from app.models.agent import AgentModelCatalogEntry
    from app.models.project import Project
    from app.schemas.task_brief import BriefCriterion, TaskBrief
    from app.schemas.task_routing import RoutingRung, TaskRouting
    from app.services.task_brief_service import TaskBriefService
    from tests.test_agent_team_setup_qualification import provision_ready_topology, routing_base
    from tests.test_review_provenance_transports import fence

    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "off")
    get_settings.cache_clear()
    def provider(request):
        if request.url.path.endswith("/commits"):
            number = int(request.url.path.split("/")[-2])
            head = github.pulls[number]["head"]["sha"]
            return httpx.Response(200, json=[{"sha": head, "commit": {"author": {"email": "bot@example.test"}, "message": "Update"}}])
        return httpx.Response(200, json=github.pulls[int(request.url.path.rsplit("/", 1)[-1])])
    async def from_runtime(cls, session, transport=None):
        return GitHubStatusService(session, transport=httpx.MockTransport(provider))
    monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(from_runtime))
    db = db_session
    team = await provision_ready_topology(db)
    member, verifier = team.manifest.workers[0], team.manifest.verifiers[0]
    worker, reviewer = team.actors[member.actor_key], team.actors[verifier.actor_key]
    worker_key, reviewer_key = team.sink.keys[member.actor_key], team.sink.keys[verifier.actor_key]
    pm_key = team.sink.keys[team.manifest.controller.actor_key]
    worker_model, reviewer_model = member.default_model_binding_key, verifier.default_model_binding_key
    first = await routing_base(db, topology=team, actor_key=member.actor_key,
        team_member_factory=team_member_factory, task_factory=task_factory, title="First delivery")
    iteration = await db.get(Iteration, first.task.iteration_id)
    second = await routing_base(db, topology=team, actor_key=member.actor_key, iteration=iteration,
        team_member_factory=team_member_factory, task_factory=task_factory, title="Second delivery")
    dependent_base = await routing_base(db, topology=team, actor_key=member.actor_key, iteration=iteration,
        team_member_factory=team_member_factory, task_factory=task_factory, title="Dependent delivery")
    dependent = dependent_base.task
    project = Project(name="Delivery project", require_different_review_publisher=True)
    db.add(project)
    await db.flush()
    iteration.project_id = project.id
    iteration.require_merged_prerequisites = True
    iteration.prerequisite_repository, iteration.prerequisite_branch = "example/project", "main"
    for task in (first.task, second.task, dependent):
        task.project_id = project.id
        task.effort_hours = 8
    db.add_all([TaskDependency(task_id=dependent.id, depends_on_id=first.task.id),
                TaskDependency(task_id=dependent.id, depends_on_id=second.task.id)])
    for key, publisher in ((worker_model, "execution-publisher"), (reviewer_model, "review-publisher")):
        (await db.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == key))).publisher_key = publisher
    for task in (first.task, second.task, dependent):
        await TaskBriefService(db).apply_brief(task, TaskBrief(
            goal="Deliver behavior", scope="One change", verification="Inspect the candidate",
            acceptance_criteria=[BriefCriterion(id="behavior", text="Behavior matches the contract")],
            routing=TaskRouting(first_rung=RoutingRung(catalog_key=worker_model), escalate_after_failed_runs=3),
        ), enforce=False)
    await db.commit()
    task_ids = [first.task.id, second.task.id]
    dependent_id = dependent.id
    async with recovery_api("rest", db_session_factory, monkeypatch) as call:
        for index, task_id in enumerate(task_ids, 1):
            head = str(index) * 40
            pr_url = f"{REPO}/pull/{100 + index}"
            github.pulls[100 + index] = {**github.payload(head, "2026-07-01T10:00:00Z", number=100 + index), "commits": 1}
            async with db_session_factory() as state:
                task = await state.get(Task, task_id)
                version = task.version
            assignment = await call("agent_create_assignment", "/api/agent/assignments", pm_key,
                payload={"task_id": task_id, "actor_id": worker.id, "expected_task_version": version,
                         "reviewer_profile_id": reviewer.profile_id}, receipt=f"dispatch-{index}")
            queue = await call("agent_get_my_work", "/api/agent/me/work", worker_key)
            begun = await call("agent_begin_my_work", "/api/agent/me/work/begin", worker_key,
                payload={"assignment_id": assignment["id"], "queue_revision": queue["queue_revision"], "model": worker_model},
                receipt=f"begin-{index}")
            commit_url = f"{REPO}/commit/{head}"
            submitted = await call("agent_submit_my_work", "/api/agent/me/work/submit", worker_key,
                payload={**fence(begun), "observed_model": worker_model, "summary": "Ready for review",
                    "evidence": {"check": "passed"}, "commit_url": commit_url, "pr_url": pr_url,
                    "commit_urls": [commit_url], "artifact_links": [pr_url],
                    "criterion_progress": [{"criterion_id": "behavior", "criterion_revision": 1,
                        "state": "completed", "evidence": "Inspected"}]}, receipt=f"submit-{index}")
            review = await call("agent_create_assignment", "/api/agent/assignments", pm_key,
                payload={"task_id": task_id, "actor_id": reviewer.id, "purpose": "verification",
                    "reviewer_profile_id": reviewer.profile_id, "expected_task_version": submitted["task"]["version"]},
                receipt=f"review-{index}")
            accepted = await call("agent_submit_review_verdict", "/api/agent/me/reviews/verdict", reviewer_key,
                payload={"assignment_id": review["id"], "verdict": "pass", "expected_task_version": submitted["task"]["version"],
                    "observed_model": reviewer_model, "reviewed_candidate_digest": review["review_selection"]["candidate"]["digest"],
                    "evidence": {"check": "Inspected candidate"}}, receipt=f"accept-{index}")
            # The pass waits for the pull request to merge; the reviewer closes it after the merge is observed.
            assert accepted["task"]["status"] == "resolved" and accepted["merge_approval"]
            approval_id = accepted["merge_approval"]["id"]
            async with db_session_factory() as state:
                from app.models.external_link import ExternalLink
                link = await state.scalar(select(ExternalLink).where(ExternalLink.url == pr_url))
                assert link is not None
                github.pulls[100 + index] = github.payload(head, "2026-07-02T10:00:00Z", number=100 + index,
                    state="closed", merged_at="2026-07-02T10:00:00Z")
                await (await GitHubStatusService.from_runtime(state)).refresh_pull_request_status(link.id)
                await state.commit()
            closed = await call("agent_close_review_after_merge", "/api/agent/me/reviews/merge-close", reviewer_key,
                payload={"assignment_id": review["id"], "approval_id": approval_id}, receipt=f"close-{index}")
            assert closed["task"]["status"] == "closed"
            async with db_session_factory() as state:
                projection = await DeliveryDependencyService(state).projection(dependent_id)
                current = next(row for row in projection if row["target_id"] == task_id)
                assert current["ready"], current
                assert sum(row["ready"] for row in projection) == index
                assert await DeliveryDependencyService(state).ready(dependent_id) is (index == 2)
        async with db_session_factory() as state:
            version = (await state.get(Task, dependent_id)).version
        assignment = await call("agent_create_assignment", "/api/agent/assignments", pm_key,
            payload={"task_id": dependent_id, "actor_id": worker.id, "expected_task_version": version,
                     "reviewer_profile_id": reviewer.profile_id}, receipt="dispatch-dependent")
        queue = await call("agent_get_my_work", "/api/agent/me/work", worker_key)
        begun = await call("agent_begin_my_work", "/api/agent/me/work/begin", worker_key,
            payload={"assignment_id": assignment["id"], "queue_revision": queue["queue_revision"], "model": worker_model},
            receipt="begin-dependent")
        assert begun["task"]["id"] == dependent_id


async def test_import_refuses_a_non_boolean_merge_policy(delivery_store, monkeypatch):
    from app.http_authority import require_workspace_admin
    monkeypatch.setitem(app.dependency_overrides, require_workspace_admin, lambda: None)
    payload = {"iteration": {"name": "Policy", "start_date": "2026-01-05", "end_date": "2026-01-16",
                             "require_merged_prerequisites": "yes"}, "tasks": [], "team_members": []}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/iterations/import", files={
            "file": ("iteration.json", json.dumps(payload), "application/json")})
    assert response.status_code == 422, response.text
    assert "require_merged_prerequisites" in response.text
