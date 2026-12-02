"""Every acceptance records who accepted it, so the work reads as accepted everywhere."""

import json

import pytest
from sqlalchemy import func, select

from app.authority import Authority, AuthorityError
from app.models.agent import TaskEvent
from app.models.identity import IdentitySubject, Principal, PrincipalProfileLink
from app.models.release import Release
from app.models.task import Task
from app.models.task_brief import TaskProgressRecord, TaskReviewRecord
from app.models.team_member import TeamMemberProfile
from app.schemas.task import TaskCreate
from app.schemas.task_brief import TaskReviewWrite
from app.schemas.task_domain import TaskActionRequest
from app.services.delivery_metrics_service import DeliveryMetricsService
from app.services.identity_service import LOCAL_PROFILE_ISSUER
from app.services.task_brief_service import TaskBriefService
from app.services.task_domain_service import TaskDomainService
from app.services.task_service import TaskService
from app.services.work_metrics import aggregate_metrics, task_signals
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store
from tests.test_managed_authority import client
from tests.test_task_domain import human_context


async def resolved_work(db, authority, project_id, owner_profile_id, title="Reviewed delivery"):
    """A resolved leaf task, executed under the given authority."""
    db.info["authority"] = authority
    task = await TaskService(db).create(None, TaskCreate(title=title, project_id=project_id, owner_profile_id=owner_profile_id))
    task = await TaskDomainService(db).command(task.id, TaskActionRequest(action="start_manual", expected_version=task.version, reason="Do the work"))
    task = await TaskDomainService(db).command(task.id, TaskActionRequest(action="resolve_manual", expected_version=task.version, reason="Ready for review"))
    await db.commit()
    db.info.pop("authority", None)
    assert task.status == "resolved"
    return task


def accept(task):
    return {"expected_version": task.version, "brief_revision": task.brief_revision, "artifact_revision": task.artifact_revision,
            "verdict": "accept", "reason": "Checked the result"}


async def historical_acceptance(db, task, principal_id):
    task.status, task.accepted_at = "closed", utc_now()
    task.version += 1
    task.accepted_version, task.accepted_by_principal_id = task.version, principal_id
    row = TaskReviewRecord(task_id=task.id, original_task_id=task.id, principal_id=principal_id,
                           verdict="accept", reason="Historical review", evidence="", task_version=task.version,
                           reviewed_task_version=task.version - 1, brief_revision=task.brief_revision,
                           artifact_revision=task.artifact_revision)
    db.add(row)
    await db.commit()
    return row


async def test_local_person_acceptance_records_the_acceptor_and_reads_accepted(delivery_store):
    factory, scenario, _ = delivery_store
    project_id = scenario.projects[0]
    async with factory() as db:
        owner = TeamMemberProfile(display_name="Local owner", profile_kind="human")
        reviewer = TeamMemberProfile(display_name="Local reviewer", profile_kind="human")
        db.add_all([owner, reviewer])
        await db.commit()
        owner_id, reviewer_id = owner.id, reviewer.id
        executor = Authority(None, "local", local=True, profile_id=owner_id)
        first = await resolved_work(db, executor, project_id, owner_id)
        second = await resolved_work(db, executor, project_id, owner_id, title="Second reviewed delivery")
        legacy_id = scenario.tasks["closed_urgent"]
        legacy = await db.get(Task, legacy_id)
        legacy_before = (legacy.version, legacy.accepted_at, legacy.accepted_by_principal_id, legacy.accepted_version)
        assert legacy.accepted_by_principal_id is None
        links_before = await db.scalar(select(func.count()).select_from(PrincipalProfileLink))
        before = await aggregate_metrics(db, project_id=project_id)

    async with client() as browser:
        chosen = await browser.put("/api/auth/local-profile", json={"profile_id": owner_id})
        assert chosen.status_code == 200, chosen.text
        work = (await browser.get("/api/tasks/my-work")).json()
        assert first.id in {item["id"] for item in work["queues"]["awaiting_review"]}, work

        assert (await browser.put("/api/auth/local-profile", json={"profile_id": reviewer_id})).status_code == 200
        response = await browser.post(f"/api/tasks/{first.id}/review", json=accept(first))
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["status"] == "closed"
        assert body["is_accepted"] is True and body["acceptance_unknown"] is False
        read = (await browser.get(f"/api/tasks/{first.id}")).json()
        assert read["is_accepted"] is True and read["acceptance_unknown"] is False
        response = await browser.post(f"/api/tasks/{second.id}/review", json=accept(second))
        assert response.status_code == 200, response.text
        # The acceptor's own principal never turns the local session into a signed-in one.
        me = (await browser.get("/api/auth/me")).json()
        assert me["authenticated"] is False and me["principal"] is None
        assert me["profile"] == {"id": reviewer_id, "display_name": "Local reviewer", "verified": False}

        assert (await browser.put("/api/auth/local-profile", json={"profile_id": owner_id})).status_code == 200
        work = (await browser.get("/api/tasks/my-work")).json()
        assert work["state"] == "ready"
        assert first.id not in {item["id"] for queue in work["queues"].values() for item in queue}, work
        legacy_read = (await browser.get(f"/api/tasks/{legacy_id}")).json()
        assert legacy_read["is_accepted"] is False and legacy_read["acceptance_unknown"] is True

    async with factory() as db:
        task = await db.get(Task, first.id)
        acceptor = await db.get(Principal, task.accepted_by_principal_id)
        assert acceptor is not None and acceptor.kind == "human" and acceptor.display_name == "Local reviewer"
        assert task.accepted_version == task.version and task.accepted_at is not None
        assert (await db.get(Task, second.id)).accepted_by_principal_id == acceptor.id
        subject = await db.scalar(select(IdentitySubject).where(IdentitySubject.principal_id == acceptor.id))
        assert (subject.issuer, subject.subject) == (LOCAL_PROFILE_ISSUER, str(reviewer_id))
        # The profile stays free to be linked to a signed-in account later.
        assert await db.scalar(select(func.count()).select_from(PrincipalProfileLink)) == links_before
        review = await db.scalar(select(TaskReviewRecord).where(TaskReviewRecord.task_id == first.id))
        assert review.verdict == "accept" and review.principal_id == acceptor.id
        after = await aggregate_metrics(db, project_id=project_id)
        assert after["accepted_tasks"] == before["accepted_tasks"] + 2
        assert after["acceptance_unknown_tasks"] == before["acceptance_unknown_tasks"]
        report = await DeliveryMetricsService(db).report(project_id=project_id)
        assert report.accepted_leaf_tasks == 2 and report.acceptance_events == 2
        # Work closed earlier without an acceptor is neither rewritten nor counted as accepted.
        legacy = await db.get(Task, legacy_id)
        assert (legacy.version, legacy.accepted_at, legacy.accepted_by_principal_id, legacy.accepted_version) == legacy_before


@pytest.mark.parametrize("historical", [False, True])
async def test_local_executor_identity_on_review_and_release(delivery_store, historical):
    from app.services.release_service import ReleaseService
    from app.services.task_review_projection import current_verdict

    factory, scenario, _ = delivery_store
    async with factory() as db:
        worker = TeamMemberProfile(display_name="Contributor", profile_kind="human")
        reviewer = TeamMemberProfile(display_name="Reviewer", profile_kind="human")
        db.add_all([worker, reviewer])
        await db.commit()
        executor = Authority(None, "local", local=True, profile_id=worker.id)
        task = await resolved_work(db, executor, scenario.projects[0], worker.id)
        worker_principal = await db.scalar(select(IdentitySubject.principal_id).where(
            IdentitySubject.issuer == LOCAL_PROFILE_ISSUER, IdentitySubject.subject == str(worker.id)))
        assert worker_principal is not None and task.executed_by_principal_id == worker_principal
        if historical:
            # Older resolutions recorded the local profile on the event alone.
            task.executed_by_principal_id = None
        release = Release(name="Reviewed work", project_id=task.project_id, tasks=[task])
        db.add(release)
        await db.commit()

        db.info["authority"] = executor
        for accepting in (False, True):
            with pytest.raises(AuthorityError) as refused:
                await TaskBriefService(db).require_review(task, accepting=accepting)
            assert refused.value.code == "independent_review_required"
        assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 0
        if historical:
            # A retained verdict attributed to this same local profile has no independent provenance.
            db.info.pop("authority")
            row = await historical_acceptance(db, task, worker_principal)
            assert await current_verdict(db, task.id, task.version) is None
            counts = await ReleaseService(db).get_by_id(release.id)
            assert (counts.accepted_tasks, counts.acceptance_unknown_tasks) == (0, 1)
            assert await db.get(TaskReviewRecord, row.id) is row
        else:
            db.info["authority"] = Authority(None, "local", local=True, profile_id=reviewer.id)
            await TaskBriefService(db).review(task.id, TaskReviewWrite(**accept(task)))
            assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 1


async def test_selected_profile_and_linked_account_share_review_identity(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        project_id = scenario.projects[0]
        worker, _ = await human_context(db, project_id)
        task = await TaskService(db).create(None, TaskCreate(title="Submitted delivery", project_id=project_id))
        task.status, task.executed_by_principal_id = "resolved", worker.principal_id
        await db.commit()
        db.info["authority"] = Authority(None, "local", local=True, profile_id=worker.profile_id)
        with pytest.raises(AuthorityError) as refused:
            await TaskBriefService(db).require_review(task, accepting=True)
        assert refused.value.code == "independent_review_required"
        subjects = await db.scalar(select(func.count()).select_from(IdentitySubject).where(
            IdentitySubject.issuer == LOCAL_PROFILE_ISSUER))
        assert subjects == 0


@pytest.mark.parametrize("retained_self_review", [False, True])
async def test_historical_progress_attribution_uses_the_matching_audit_event(delivery_store, retained_self_review):
    from app.services.identity_service import acting_principal_id
    from app.services.release_service import ReleaseService
    from app.services.task_review_projection import acting_reviewer_contributed, current_verdict

    factory, scenario, _ = delivery_store
    async with factory() as db:
        resolver, contributor, reviewer = [TeamMemberProfile(display_name=name, profile_kind="human")
                                           for name in ("Resolver", "Contributor", "Reviewer")]
        db.add_all([resolver, contributor, reviewer])
        await db.commit()
        task = await resolved_work(db, Authority(None, "local", local=True, profile_id=resolver.id),
                                   scenario.projects[0], resolver.id)
        task.artifact_revision = 1
        progress = TaskProgressRecord(task_id=task.id, original_task_id=task.id, task_version=task.version - 1,
                                      artifact_revision=1, brief_revision=task.brief_revision, payload={})
        release = Release(name="Reviewed artifacts", project_id=task.project_id, tasks=[task])
        db.add_all([progress, release])

        def audit(task_id, revision, version, profile_id, actor_type="user", event_type="criterion_progress_recorded"):
            return TaskEvent(task_id=task_id, actor_type=actor_type, event_type=event_type,
                             payload=json.dumps({"artifact_revision": revision, "version": version,
                                                 "local_profile_id": profile_id}))

        version = progress.task_version
        db.info["authority"] = Authority(None, "local", local=True, profile_id=contributor.id)
        audit_event = await TaskService(db).record_task_event(task.id, "criterion_progress_recorded",
                                                            {"artifact_revision": 1, "version": version})
        db.info.pop("authority")
        db.add_all([audit(task.id, 1, version - 1, reviewer.id),
                    audit(task.id, 2, version, reviewer.id), audit(scenario.tasks["closed_urgent"], 1, version, reviewer.id),
                    audit(task.id, 1, version, reviewer.id, actor_type="agent"),
                    audit(task.id, 1, version, reviewer.id, event_type="status_changed")])
        await db.commit()
        for profile_id, contributed in ((contributor.id, True), (reviewer.id, False), (None, False)):
            db.info["authority"] = Authority(None, "local", local=True, profile_id=profile_id)
            predicate = await acting_reviewer_contributed(db)
            assert await db.scalar(select(predicate).where(Task.id == task.id)) is contributed
            assert await db.scalar(select(Task.id).where(Task.id == task.id, ~predicate)) == (None if contributed else task.id)
        assert await db.scalar(select(IdentitySubject.id).where(IdentitySubject.issuer == LOCAL_PROFILE_ISSUER,
                                   IdentitySubject.subject.in_([str(contributor.id), str(reviewer.id)]))) is None

        db.info["authority"] = Authority(None, "local", local=True, profile_id=contributor.id)
        for accepting in (False, True):
            with pytest.raises(AuthorityError) as refused:
                await TaskBriefService(db).require_review(task, accepting=accepting)
            assert refused.value.code == "independent_review_required"

        if retained_self_review:
            principal_id = await acting_principal_id(db)
            db.info.pop("authority")
            row = await historical_acceptance(db, task, principal_id)
            assert await current_verdict(db, task.id, task.version) is None
            counts = await ReleaseService(db).get_by_id(release.id)
            assert (counts.accepted_tasks, counts.acceptance_unknown_tasks) == (0, 1)
            assert await db.scalar(select(TaskReviewRecord.id).where(TaskReviewRecord.task_id == task.id)) == row.id
        else:
            db.info["authority"] = Authority(None, "local", local=True, profile_id=reviewer.id)
            await TaskBriefService(db).review(task.id, TaskReviewWrite(**accept(task)))
            assert (await ReleaseService(db).get_by_id(release.id)).accepted_tasks == 1
            verdict = await current_verdict(db, task.id, task.version)
            assert verdict.principal_id == task.accepted_by_principal_id
        assert progress.principal_id is None
        assert json.loads(audit_event.payload)["local_profile_id"] == contributor.id


async def test_signed_in_acceptance_records_the_signed_in_person(delivery_store):
    factory, scenario, _ = delivery_store
    project_id = scenario.projects[0]
    async with factory() as db:
        worker, reviewer_id = await human_context(db, project_id)
        task = await resolved_work(db, worker, project_id, worker.profile_id)
        db.info["authority"] = Authority(reviewer_id, "human", workspace_role="member", projects={project_id: "reviewer"})
        task = await TaskBriefService(db).review(task.id, TaskReviewWrite(**accept(task)))
        await db.commit()
        assert task.accepted_by_principal_id == reviewer_id
        signals = task_signals(task)
        assert signals["is_accepted"] is True and signals["acceptance_unknown"] is False
        subjects = await db.scalar(select(func.count()).select_from(IdentitySubject).where(IdentitySubject.issuer == LOCAL_PROFILE_ISSUER))
        assert subjects == 0
        report = await DeliveryMetricsService(db).report(project_id=project_id)
        assert report.accepted_leaf_tasks == 1


@pytest.mark.parametrize("override", [True, False])
async def test_operator_acceptance_records_the_operator_only_with_an_accountable_override(delivery_store, override):
    from app.authority import AuthorityError

    factory, scenario, _ = delivery_store
    project_id = scenario.projects[0]
    async with factory() as db:
        worker, _ = await human_context(db, project_id)
        task = await resolved_work(db, worker, project_id, worker.profile_id)
        operator = Principal(kind="system", display_name="Operator API")
        db.add(operator)
        await db.commit()
        db.info["authority"] = Authority(operator.id, "system", workspace_role="operator", review_override=override,
                                         reason="Owner asked the operator to accept" if override else None)
        if not override:
            task_id, request = task.id, TaskReviewWrite(**accept(task))
            with pytest.raises(AuthorityError, match="explicit operator override"):
                await TaskBriefService(db).review(task_id, request)
            await db.rollback()
            stored = (await db.execute(select(Task.status, Task.accepted_by_principal_id).where(Task.id == task_id))).one()
            assert tuple(stored) == ("resolved", None)
            return
        task = await TaskBriefService(db).review(task.id, TaskReviewWrite(**accept(task)))
        await db.commit()
        assert task.accepted_by_principal_id == operator.id
        signals = task_signals(task)
        assert signals["is_accepted"] is True and signals["acceptance_unknown"] is False


@pytest.mark.parametrize("retained", [False, True], ids=["new-review", "retained-review"])
@pytest.mark.parametrize("start_identity", ["account", "local-profile"])
async def test_manual_handoff_and_reopened_work(delivery_store, monkeypatch, retained, start_identity):
    import secrets

    from app.schemas.task_brief import BriefCriterion, TaskBrief
    from tests.test_delivery_prerequisite_tools import _agent
    from tests.test_release_review_verdicts import check_task_and_release

    factory, scenario, _ = delivery_store
    project = scenario.projects[0]
    reader = secrets.token_urlsafe()
    async with factory() as db:
        starter, _ = await human_context(db, project)
        resolver, reviewer = [TeamMemberProfile(display_name=name, profile_kind="human") for name in ("Resolver", "Inspector")]
        db.add_all([resolver, reviewer])
        await _agent(db, reader, "Delivery reader", scopes=["tasks:read"], memberships={project: "viewer"})
        await db.commit()
        db.info["authority"] = (starter if start_identity == "account" else
                                Authority(None, "local", local=True, profile_id=starter.profile_id))
        task = await TaskService(db).create(None, TaskCreate(title="Manual export", project_id=project,
            owner_profile_id=starter.profile_id, brief=TaskBrief(goal="Export the result",
            acceptance_criteria=[BriefCriterion(id="export", text="Produce the export")])))
        task = await TaskDomainService(db).command(task.id, TaskActionRequest(action="start_manual",
                                                  expected_version=task.version, reason="Prepare export"))
        starter_principal = task.executed_by_principal_id
        db.info.pop("authority")
        release = Release(name="Manual export", project_id=project, tasks=[task])
        db.add(release)
        await db.commit()

    path = f"/api/tasks/{task.id}"
    async with client() as browser:
        async def choose(profile):
            chosen = await browser.put("/api/auth/local-profile", json={"profile_id": profile})
            assert chosen.is_success, chosen.text

        async def command(action, version):
            result = await browser.post(path + "/commands", json={"action": action, "expected_version": version, "reason": "Export delivery"})
            assert result.is_success, result.text
            return result.json()

        async def progress(version, evidence):
            result = await browser.post(path + "/progress", json={"expected_version": version,
                "criteria": [{"criterion_id": "export", "criterion_revision": 1, "state": "completed", "evidence": evidence}]})
            assert result.is_success, result.text
            return result.json()["version"]

        async def review(state, verdict):
            return await browser.post(path + "/review", json={"expected_version": state["version"], "verdict": verdict,
                "brief_revision": state["brief_revision"], "artifact_revision": state["artifact_revision"], "reason": "Inspected the export"})

        await choose(starter.profile_id)
        version = await progress(task.version, "Prepared the export")
        await choose(resolver.id)
        first = await command("resolve_manual", await progress(version, "Checked the completed export"))
        for profile in (starter.profile_id, resolver.id):
            await choose(profile)
            for verdict in ("accept", "reject"):
                refused = await review(first, verdict)
                assert refused.status_code == 403 and refused.json()["detail"]["code"] == "independent_review_required", refused.text
            available = (await browser.get(path + "/actions")).json()["actions"]
            assert not any(a["allowed"] for a in available if a["action"] in {"review", "accept_review"})
            queue = (await browser.get("/api/tasks/review-queue", params={"project_id": project})).json()
            assert task.id not in {row["id"] for row in queue["items"]}
        assert (await browser.get(path + "/reviews")).json() == []
        if retained:
            async with factory() as audit:
                row = await historical_acceptance(audit, await audit.get(Task, task.id), starter_principal)
            assert (await browser.get(path + "/reviews/current")).json()["review"] is None
            assert [r["id"] for r in (await browser.get(path + "/reviews")).json()] == [row.id]
            # The task keeps the acceptance it recorded before the upgrade; the release
            # counts only an independent verdict.
            await check_task_and_release(factory, monkeypatch, reader, task.id, release.id,
                                         status="closed", accepted=False, counts=(1, 1, 0, 1), task_accepted=True)
            return

        await choose(reviewer.id)
        result = await review(first, "accept")
        assert result.is_success, result.text
        accepted = result.json()
        current = (await browser.get(path + "/reviews/current")).json()["review"]
        assert (current["reviewed_task_version"], current["brief_revision"], current["artifact_revision"]) == (
            first["version"], first["brief_revision"], first["artifact_revision"])
        async with factory() as audit:
            subject = await audit.scalar(select(IdentitySubject).where(IdentitySubject.issuer == LOCAL_PROFILE_ISSUER,
                                                                       IdentitySubject.subject == str(reviewer.id)))
            assert current["kind"] == "review" and current["principal_id"] == subject.principal_id
            assert (await audit.get(Task, task.id)).accepted_by_principal_id == subject.principal_id
        me = (await browser.get("/api/auth/me")).json()
        assert not me["authenticated"] and me["profile"]["id"] == reviewer.id
        await check_task_and_release(factory, monkeypatch, reader, task.id, release.id,
                                     status="closed", accepted=True, counts=(1, 1, 1, 0))
        await choose(resolver.id)
        reopened = await command("reopen", accepted["version"])
        assert reopened["status"] == "active" and not reopened["progress"] and not reopened["is_accepted"]
        assert (await browser.get(path + "/reviews/current")).json()["review"] is None
        second = await command("resolve_manual", await progress(reopened["version"], "Produced the revised export"))
        await choose(starter.profile_id)
        result = await review(second, "accept")
        assert result.is_success, result.text
        history = (await browser.get(path + "/reviews")).json()
        assert {r["reviewed_task_version"] for r in history} == {first["version"], second["version"]}
        await check_task_and_release(factory, monkeypatch, reader, task.id, release.id,
                                     status="closed", accepted=True, counts=(1, 1, 1, 0))
        metrics = (await browser.get("/api/tasks/delivery-metrics", params={"project_id": project})).json()
        assert metrics["acceptance_events"] == 2 and metrics["reopened_events"] == 1
