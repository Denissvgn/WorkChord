"""A published GitHub release ships the one eligible WorkChord release its tag names, once."""

from datetime import date, datetime, timezone
import hashlib
import hmac
import json

import httpx
import pytest
from sqlalchemy import func, select

from app.authority import Authority, AuthorityError
from app.config import get_settings
from app.main import app
from app.models.agent import TaskEvent
from app.models.external_link import ExternalLink
from app.models.outbound_webhook import OutboundWebhookEvent
from app.models.release import Release, release_tasks
from app.models.triage import TriageItem
from app.services.project_github_repository_service import ProjectGitHubRepositoryService
from app.services.release_service import ReleaseRefusal, ReleaseService
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store

__all__ = ["delivery_store"]

SECRET = "release-publication-secret"
REPO = "example-org/example-repo"
PUBLISHED = "2026-12-01T16:30:00Z"
PUBLISHED_AT = datetime(2026, 12, 1, 16, 30, tzinfo=timezone.utc)


def _client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


@pytest.fixture(autouse=True)
def webhook_secret(monkeypatch):
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", SECRET)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _payload(tag="v1.10.0", *, action="published", draft=False, prerelease=False, repo=REPO, published_at=PUBLISHED):
    return {
        "action": action,
        "release": {
            "tag_name": tag, "draft": draft, "prerelease": prerelease, "published_at": published_at,
            "html_url": f"https://github.com/{repo}/releases/tag/{tag}",
        },
        "repository": {"full_name": repo},
        "sender": {"login": "release-bot"},
    }


async def _deliver(payload, *, delivery="delivery-1", signature=True, event="release"):
    body = json.dumps(payload).encode()
    headers = {"X-GitHub-Event": event, "X-GitHub-Delivery": delivery}
    if signature:
        headers["X-Hub-Signature-256"] = "sha256=" + hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
    async with _client() as client:
        return await client.post("/api/github/webhooks", content=body, headers=headers)


async def _release(db, project_id, *, version="1.10.0", status="building", task_ids=(), **fields):
    fields.setdefault("name", f"Atlas {version}")
    release = Release(project_id=project_id, version=version, status=status, target_date=date(2026, 12, 1), **fields)
    db.add(release)
    await db.flush()
    for task_id in task_ids:
        await db.execute(release_tasks.insert().values(release_id=release.id, task_id=task_id, created_at=utc_now()))
    return release.id


async def _map(project_id, *repositories):
    async with _client() as client:
        response = await client.put(f"/api/projects/{project_id}/github-repositories",
                                    json={"repositories": list(repositories)})
    assert response.status_code == 200, response.text
    return response.json()


async def _state(factory, release_id):
    async with factory() as db:
        release = await db.get(Release, release_id)
        links = (await db.execute(select(ExternalLink.url).where(
            ExternalLink.entity_type == "release", ExternalLink.entity_id == release_id))).scalars().all()
        events = (await db.execute(select(TaskEvent).where(TaskEvent.event_type == "release_shipped"))).scalars().all()
        webhooks = (await db.execute(select(func.count()).select_from(OutboundWebhookEvent).where(
            OutboundWebhookEvent.event_type == "release.shipped",
            OutboundWebhookEvent.entity_id == release_id))).scalar_one()
        return {"status": release.status, "shipped_at": release.shipped_at, "links": list(links),
                "events": [(event.task_id, event.actor_type, json.loads(event.payload)) for event in events
                           if json.loads(event.payload)["release_id"] == release_id],
                "shipped_webhooks": webhooks}


async def test_a_published_release_of_a_mapped_repository_ships_the_matching_release(delivery_store):
    factory, scenario, _ = delivery_store
    project, task = scenario.projects[0], scenario.tasks["planned"]
    async with factory() as db:
        release_id = await _release(db, project, task_ids=[task])
        await _release(db, scenario.projects[1], version="1.10.0")
        await db.commit()
    await _map(project, REPO)

    response = await _deliver(_payload())
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["matched"] and body["release_shipped"] is True and body["ignored_reason"] is None
    assert (body["project_id"], body["release_id"]) == (project, release_id)

    state = await _state(factory, release_id)
    assert state["status"] == "shipped" and state["shipped_at"] == PUBLISHED_AT
    assert state["links"] == [f"https://github.com/{REPO}/releases/tag/v1.10.0"]
    [(task_id, actor, payload)] = state["events"]
    assert (task_id, actor) == (task, "github")
    assert payload["shipped_at"] == PUBLISHED_AT.isoformat()
    assert payload["source"]["tag"] == "v1.10.0" and payload["source"]["url"] == state["links"][0]
    assert state["shipped_webhooks"] == 1
    # The same project's other-project release of that version is untouched.
    async with factory() as db:
        other = (await db.scalars(select(Release).where(Release.project_id == scenario.projects[1]))).one()
        assert other.status == "building"


async def test_the_tag_names_the_version_with_or_without_a_leading_v(delivery_store):
    factory, scenario, _ = delivery_store
    project = scenario.projects[0]
    async with factory() as db:
        bare = await _release(db, project, version="2.0.0")
        prefixed = await _release(db, project, version="v3.0.0")
        await db.commit()
    await _map(project, REPO.upper())

    assert (await _deliver(_payload("v2.0.0"), delivery="a")).json()["release_id"] == bare
    assert (await _deliver(_payload("v3.0.0"), delivery="b")).json()["release_id"] == prefixed
    # A bare tag does not reach a v-prefixed version: the lookup is exact.
    async with factory() as db:
        other = await _release(db, project, version="v4.0.0")
        await db.commit()
    miss = (await _deliver(_payload("4.0.0"), delivery="c")).json()
    assert miss["ignored_reason"] == "release_not_found"
    assert (await _state(factory, other))["status"] == "building"


@pytest.mark.parametrize("payload,reason", [
    (_payload(draft=True), "draft_release"),
    (_payload(prerelease=True), "prerelease"),
    (_payload(action="created"), "unsupported_action"),
    (_payload(action="edited"), "unsupported_action"),
    (_payload(action="released"), "unsupported_action"),
    (_payload(repo="other-org/other-repo"), "repository_not_mapped"),
])
async def test_drafts_prereleases_other_actions_and_unmapped_repositories_ship_nothing(delivery_store, payload, reason):
    factory, scenario, _ = delivery_store
    project = scenario.projects[0]
    async with factory() as db:
        release_id = await _release(db, project)
        await db.commit()
    await _map(project, REPO)
    before = await _state(factory, release_id)

    response = await _deliver(payload)
    assert response.status_code == 200, response.text
    assert response.json()["matched"] is False and response.json()["ignored_reason"] == reason
    assert await _state(factory, release_id) == before and before["status"] == "building"


async def test_a_bad_signature_or_a_malformed_publication_changes_nothing(delivery_store):
    factory, scenario, _ = delivery_store
    project = scenario.projects[0]
    async with factory() as db:
        release_id = await _release(db, project)
        await db.commit()
    await _map(project, REPO)

    assert (await _deliver(_payload(), signature=False)).status_code == 401
    for broken in ({**_payload(), "release": {"tag_name": "v1.10.0"}},
                   {**_payload(), "release": {"published_at": PUBLISHED}}):
        assert (await _deliver(broken)).status_code == 400
    assert (await _state(factory, release_id))["status"] == "building"


async def test_missing_canceled_only_archived_only_and_ambiguous_matches_are_diagnosable(delivery_store, monkeypatch):
    monkeypatch.setenv("GITHUB_WEBHOOK_CREATE_TRIAGE_FOR_UNMATCHED", "true")
    get_settings.cache_clear()
    factory, scenario, _ = delivery_store
    project = scenario.projects[0]
    async with factory() as db:
        canceled = await _release(db, project, version="1.0.0", status="canceled")
        archived = await _release(db, project, version="1.1.0", status="building",
                                  archived_at=utc_now(), archive_reason="Duplicate")
        first = await _release(db, project, version="1.2.0")
        second = await _release(db, project, version="1.2.0", name="Atlas 1.2.0 again")
        await db.commit()
    await _map(project, REPO)
    before = [await _state(factory, release_id) for release_id in (canceled, archived, first, second)]

    cases = [("v0.9.0", "release_not_found", []),
             ("v1.0.0", "release_only_canceled_or_archived", [canceled]),
             ("v1.1.0", "release_only_canceled_or_archived", [archived]),
             ("v1.2.0", "release_ambiguous", [first, second])]
    for number, (tag, reason, candidates) in enumerate(cases):
        for delivery in (f"d{number}", f"d{number}-again"):
            response = await _deliver(_payload(tag), delivery=delivery)
            assert response.status_code == 200, response.text
            body = response.json()
            assert body["matched"] is False and body["ignored_reason"] == reason
            assert body["candidate_release_ids"] == candidates and body["release_id"] is None
            assert body["triage_item_id"]
    assert [await _state(factory, release_id) for release_id in (canceled, archived, first, second)] == before
    async with factory() as db:
        # One triage item per tag however often GitHub delivers it.
        items = (await db.scalars(select(TriageItem).where(TriageItem.source == "github-webhook"))).all()
        assert sorted(item.external_key for item in items) == sorted(f"{REPO}@refs/tags/{tag}" for tag, _, _ in cases)


async def test_diagnosed_matches_raise_no_triage_item_unless_enabled(delivery_store):
    factory, scenario, _ = delivery_store
    await _map(scenario.projects[0], REPO)
    body = (await _deliver(_payload("v9.9.9"))).json()
    assert body["ignored_reason"] == "release_not_found" and body["triage_item_id"] is None
    async with factory() as db:
        assert (await db.scalar(select(func.count()).select_from(TriageItem))) == 0


async def test_repeated_and_redelivered_events_converge_on_one_shipment_and_one_link(delivery_store):
    factory, scenario, _ = delivery_store
    project, task = scenario.projects[0], scenario.tasks["planned"]
    async with factory() as db:
        release_id = await _release(db, project, task_ids=[task])
        await db.commit()
    await _map(project, REPO)

    first = (await _deliver(_payload(), delivery="same")).json()
    settled = await _state(factory, release_id)
    assert first["release_shipped"] is True and len(settled["links"]) == 1 and len(settled["events"]) == 1

    # The same delivery again, a redelivery under a new ID, and a republish with a later time.
    for delivery, published in (("same", PUBLISHED), ("redelivered", PUBLISHED), ("republished", "2026-12-02T08:00:00Z")):
        again = (await _deliver(_payload(published_at=published), delivery=delivery)).json()
        if delivery == "same":
            assert again["matched"] is False and again["ignored_reason"] == "duplicate_delivery"
        else:
            assert again["matched"] and again["release_shipped"] is False and again["ignored_reason"] == "already_shipped"
            assert again["release_id"] == release_id
        assert await _state(factory, release_id) == settled


async def test_a_release_shipped_by_hand_keeps_its_shipment_and_gains_one_link(delivery_store):
    factory, scenario, _ = delivery_store
    project, task = scenario.projects[0], scenario.tasks["planned"]
    manual = datetime(2026, 12, 1, 9, tzinfo=timezone.utc)
    async with factory() as db:
        release_id = await _release(db, project, status="shipped", shipped_at=manual, task_ids=[task])
        db.add(ExternalLink(entity_type="release", entity_id=release_id, provider="github",
                            external_key=f"{REPO}@refs/tags/v1.10.0",
                            url=f"https://github.com/{REPO}/releases/tag/v1.10.0"))
        await db.commit()
    await _map(project, REPO)

    body = (await _deliver(_payload())).json()
    assert body["matched"] and body["release_shipped"] is False
    state = await _state(factory, release_id)
    assert state["shipped_at"] == manual and len(state["links"]) == 1
    assert state["events"] == [] and state["shipped_webhooks"] == 0


async def test_a_release_canceled_or_moved_after_the_lookup_is_never_shipped(delivery_store):
    factory, scenario, _ = delivery_store
    project, other = scenario.projects
    async with factory() as db:
        release_id = await _release(db, project)
        await db.commit()
    async with factory() as db:
        release = await db.get(Release, release_id)
        release.status = "canceled"
        await db.commit()
        with pytest.raises(ReleaseRefusal) as refusal:
            await ReleaseService(db).record_github_publication(
                release_id, project, published_at=PUBLISHED_AT, release_url="https://github.com/a/b/releases/tag/v1",
                source={})
        assert refusal.value.code == "release_changed"
        release.status = "building"
        await db.commit()
        with pytest.raises(ReleaseRefusal) as moved:
            await ReleaseService(db).record_github_publication(
                release_id, other, published_at=PUBLISHED_AT, release_url="https://github.com/a/b/releases/tag/v1",
                source={})
        assert moved.value.code == "release_changed"
    assert (await _state(factory, release_id))["status"] == "building"


async def test_repository_mapping_is_unique_case_insensitive_and_needs_management_permission(delivery_store):
    factory, scenario, _ = delivery_store
    project, other = scenario.projects
    assert [row["repo_full_name"] for row in await _map(project, REPO, REPO.upper(), "example-org/second")] == [
        REPO, "example-org/second"]
    async with _client() as client:
        taken = await client.put(f"/api/projects/{other}/github-repositories", json={"repositories": [REPO.upper()]})
        assert taken.status_code == 409 and taken.json()["detail"]["code"] == "github_repository_mapped_elsewhere"
        invalid = await client.put(f"/api/projects/{other}/github-repositories", json={"repositories": ["not a repo"]})
        assert invalid.status_code == 400 and invalid.json()["detail"]["code"] == "github_repository_invalid"
        assert (await client.put("/api/projects/999999/github-repositories", json={"repositories": []})).status_code == 404
        assert [row["repo_full_name"] for row in (await client.get(
            f"/api/projects/{project}/github-repositories")).json()] == [REPO, "example-org/second"]
        # Replacing the set drops what is no longer listed, and frees the repository for another project.
        assert [row["repo_full_name"] for row in await _map(project, "example-org/second")] == ["example-org/second"]
        assert (await client.put(f"/api/projects/{other}/github-repositories",
                                 json={"repositories": [REPO]})).status_code == 200
    async with factory() as db:
        service = ProjectGitHubRepositoryService(db)
        db.info["authority"] = Authority(7, "human", projects={project: "editor", other: "viewer"})
        with pytest.raises(AuthorityError):
            await service.replace_for_project(project, [REPO])
        db.info["authority"] = Authority(7, "human", projects={project: "manager"})
        assert [row.repo_full_name for row in await service.replace_for_project(project, ["example-org/second"])] == [
            "example-org/second"]
        # A manager may remove a repository from their project but not claim another one.
        with pytest.raises(AuthorityError) as claim:
            await service.replace_for_project(project, ["example-org/second", "example-org/third"])
        assert claim.value.code == "operator_required"
        assert await service.replace_for_project(project, []) == []
        db.info["authority"] = Authority(None, "human", workspace_role="operator")
        assert [row.repo_full_name for row in await service.replace_for_project(project, ["example-org/third"])] == [
            "example-org/third"]


async def test_replaying_a_delivery_after_the_release_was_reset_ships_nothing(delivery_store):
    factory, scenario, _ = delivery_store
    project = scenario.projects[0]
    async with factory() as db:
        release_id = await _release(db, project)
        await db.commit()
    await _map(project, REPO)
    assert (await _deliver(_payload(), delivery="once")).json()["release_shipped"] is True
    async with factory() as db:
        release = await db.get(Release, release_id)
        release.status, release.shipped_at = "planned", None
        await db.commit()
    again = (await _deliver(_payload(), delivery="once")).json()
    assert again["matched"] is False and again["ignored_reason"] == "duplicate_delivery"
    assert (await _state(factory, release_id))["status"] == "planned"
    # A different delivery is a new publication and ships it again.
    assert (await _deliver(_payload(), delivery="twice")).json()["release_shipped"] is True


async def test_the_v_prefix_is_tried_only_when_the_exact_tag_matches_no_release_at_all(delivery_store):
    factory, scenario, _ = delivery_store
    project = scenario.projects[0]
    async with factory() as db:
        await _release(db, project, version="v5.0.0", status="canceled")
        live = await _release(db, project, version="5.0.0")
        await db.commit()
    await _map(project, REPO)
    body = (await _deliver(_payload("v5.0.0"))).json()
    assert body["ignored_reason"] == "release_only_canceled_or_archived" and body["release_id"] is None
    assert (await _state(factory, live))["status"] == "building"


async def test_a_version_edited_after_the_lookup_is_refused_under_the_lock(delivery_store):
    factory, scenario, _ = delivery_store
    project = scenario.projects[0]
    async with factory() as db:
        release_id = await _release(db, project, version="6.0.0")
        await db.commit()
        with pytest.raises(ReleaseRefusal) as refusal:
            await ReleaseService(db).record_github_publication(
                release_id, project, published_at=PUBLISHED_AT, release_url="https://github.com/a/b/releases/tag/v7",
                source={}, versions=["v7.0.0", "7.0.0"])
        assert refusal.value.code == "release_version_changed"
    assert (await _state(factory, release_id))["status"] == "building"
