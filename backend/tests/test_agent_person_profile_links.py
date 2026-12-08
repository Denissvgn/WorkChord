"""An agent actor is never newly linked to a person's profile; a link it already has is kept and reported."""

import httpx
import pytest
from sqlalchemy import select

from app.main import app
from app.models.agent import AgentActor
from app.models.team_member import TeamMemberProfile
from app.services.agent_service import hash_api_key
from tests.test_delivery_scenarios import delivery_store  # noqa: F401 - fixture used by managed_store
from tests.test_managed_authority import managed_store  # noqa: F401 - fixture


ADMIN_KEY = "managed-operator-fixture"


def operator_client():
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
                             headers={"X-Admin-API-Key": ADMIN_KEY})


async def _profiles(factory):
    async with factory() as db:
        profiles = {
            kind: TeamMemberProfile(display_name=f"{kind.title()} profile", profile_kind=kind,
                                    automation_enabled=kind != "human", assignment_modes=["execution"])
            for kind in ("human", "agent", "hybrid")
        }
        db.add_all(profiles.values())
        await db.commit()
        return {kind: profile.id for kind, profile in profiles.items()}


async def _actor(factory, name, profile_id=None, *, enabled=True):
    async with factory() as db:
        actor = AgentActor(name=name, display_name=name.title(), role="worker", api_key_hash=hash_api_key(f"{name}-key"),
                           scopes='["tasks:read"]', enabled=enabled, lifecycle_state="active" if enabled else "disabled",
                           profile_id=profile_id)
        db.add(actor)
        await db.commit()
        return actor.id


def _refused(response, code, kind):
    assert response.status_code == 409, response.text
    detail = response.json()["detail"]
    assert detail["code"] == code
    assert detail["next_step"]["kind"] == kind
    assert detail["next_step"]["message"].endswith(".")
    return detail


async def test_creating_an_agent_on_a_persons_profile_is_refused_with_a_next_step(managed_store):
    factory, _, _, _ = managed_store
    profiles = await _profiles(factory)
    async with operator_client() as operator:
        refused = await operator.post("/api/agent/actors", json={
            "name": "person-linked-worker", "display_name": "Person linked worker", "scopes": ["tasks:read"],
            "profile_id": profiles["human"]})
        detail = _refused(refused, "agent_profile_is_person", "use_agent_or_hybrid_profile")
        assert "agent or hybrid profile" in detail["message"]
        for kind in ("agent", "hybrid"):
            created = await operator.post("/api/agent/actors", json={
                "name": f"{kind}-linked-worker", "display_name": f"{kind.title()} linked worker", "scopes": ["tasks:read"],
                "profile_id": profiles[kind]})
            assert created.status_code == 201, created.text
            assert created.json()["profile_id"] == profiles[kind]
    async with factory() as db:
        names = set((await db.scalars(select(AgentActor.name).where(AgentActor.name.like("%-linked-worker")))).all())
    assert names == {"agent-linked-worker", "hybrid-linked-worker"}


async def test_a_new_link_is_refused_and_an_existing_link_is_kept_and_reported(managed_store):
    factory, _, _, _ = managed_store
    profiles = await _profiles(factory)
    # A link made before such links were refused.
    linked = await _actor(factory, "earlier-person-linked", profiles["human"])
    unlinked = await _actor(factory, "unlinked-worker")
    on_agent = await _actor(factory, "agent-profile-worker", profiles["agent"])
    async with operator_client() as operator:
        refused = await operator.patch(f"/api/agent/actors/{unlinked}", json={"profile_id": profiles["human"]})
        _refused(refused, "agent_profile_is_person", "use_agent_or_hybrid_profile")
        moved = await operator.patch(f"/api/agent/actors/{on_agent}", json={"profile_id": profiles["human"]})
        _refused(moved, "agent_profile_is_person", "use_agent_or_hybrid_profile")
        # The existing link is not broken: the actor can still be updated with it in place.
        kept = await operator.patch(f"/api/agent/actors/{linked}", json={
            "display_name": "Earlier person linked", "profile_id": profiles["human"]})
        assert kept.status_code == 200, kept.text
        assert kept.json()["profile_id"] == profiles["human"]
        roster = await operator.get("/api/agent/actors", params={"include_disabled": True})
        assert roster.status_code == 200, roster.text
    by_id = {item["id"]: item for item in roster.json()}
    assert [warning["code"] for warning in by_id[linked]["warnings"]] == ["agent_profile_is_person"]
    assert "agent or hybrid profile" in by_id[linked]["warnings"][0]["message"]
    assert by_id[unlinked]["warnings"] == [] and by_id[on_agent]["warnings"] == []
    async with factory() as db:
        assert (await db.get(AgentActor, unlinked)).profile_id is None
        assert (await db.get(AgentActor, on_agent)).profile_id == profiles["agent"]
        assert (await db.get(AgentActor, linked)).profile_id == profiles["human"]


@pytest.mark.parametrize("enabled", [True, False])
async def test_a_profile_with_a_linked_agent_cannot_become_a_persons(managed_store, enabled):
    factory, _, _, _ = managed_store
    profiles = await _profiles(factory)
    await _actor(factory, "hybrid-linked-agent", profiles["hybrid"], enabled=enabled)
    async with operator_client() as operator:
        refused = await operator.put(f"/api/team-member-profiles/{profiles['hybrid']}", json={"profile_kind": "human"})
        detail = _refused(refused, "profile_kind_person_agent_linked", "relink_agent_before_person_kind")
        assert detail["next_step"]["commands"] == {"rest": "GET /api/agent/actors", "mcp": "agent_list_actor_roster"}
        # Other changes to the profile, and making an unlinked profile a person's, are unaffected.
        renamed = await operator.put(f"/api/team-member-profiles/{profiles['hybrid']}", json={"display_name": "Pair profile"})
        assert renamed.status_code == 200, renamed.text
        unlinked = await operator.put(f"/api/team-member-profiles/{profiles['agent']}", json={"profile_kind": "human"})
        assert unlinked.status_code == 200, unlinked.text
        assert unlinked.json()["profile_kind"] == "human"
    async with factory() as db:
        assert (await db.get(TeamMemberProfile, profiles["hybrid"])).profile_kind == "hybrid"
