"""The directory cleanup preserves people and commits the reviewed changes together."""

from datetime import date

from sqlalchemy import select

from app.models.agent import AgentActor
from app.models.capacity import ProfileAbsence
from app.models.team_member import TeamMemberProfile
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401


URL = "/api/team-directory/cleanup"


async def test_cleanup_preserves_people_and_refuses_a_stale_review(managed_store):
    factory, scenario, tokens, _ = managed_store
    async with factory() as db:
        profile = TeamMemberProfile(display_name="Hybrid", profile_kind="hybrid")
        db.add(profile)
        await db.flush()
        person_actor = await db.get(AgentActor, scenario.actors[0])
        person_actor.profile_id = scenario.profile
        waiting = await db.get(AgentActor, scenario.actors[1])
        waiting.profile_id = profile.id
        waiting.enabled = False
        waiting.lifecycle_state = "onboarding"
        await db.commit()
    async with client(tokens[0]) as member:
        assert (await member.get(URL)).status_code == 403
        assert (await member.post(URL, json={"revision": "0"*64},
                    headers={"X-CSRF-Token": "csrf-0", "Origin": "https://test"})).status_code == 403
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        preview = await admin.get(URL)
        assert preview.status_code == 200, preview.text
        plan = preview.json()
        assert (plan["people"], plan["profiles"], plan["agents"]) == (1, 1, 1)
        async with factory() as db:
            db.add(TeamMemberProfile(display_name="New agent", profile_kind="agent"))
            await db.commit()
        assert (await admin.post(URL, json={"revision": plan["revision"]})).status_code == 409
        plan = (await admin.get(URL)).json()
        response = await admin.post(URL, json={"revision": plan["revision"]})
        assert response.status_code == 200, response.text
        remaining = (await admin.get(URL)).json()
        assert (remaining["people"], remaining["agents"], remaining["profiles"]) == (1, 0, 0)
    async with factory() as db:
        assert (await db.get(AgentActor, scenario.actors[0])).enabled
        assert (await db.get(AgentActor, scenario.actors[1])).lifecycle_state == "disabled"
        assert list(await db.scalars(select(TeamMemberProfile.id))) == [scenario.profile]


async def test_retained_absence_rolls_back_agent_disablement(managed_store):
    factory, scenario, _, _ = managed_store
    async with factory() as db:
        profile = TeamMemberProfile(display_name="Agent with history", profile_kind="agent")
        db.add(profile)
        await db.flush()
        db.add(ProfileAbsence(profile_id=profile.id, start_date=date(2026, 1, 5), end_date=date(2026, 1, 6)))
        await db.commit()
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as admin:
        plan = (await admin.get(URL)).json()
        response = await admin.post(URL, json={"revision": plan["revision"]})
        assert response.status_code == 409, response.text
        assert response.json()["detail"]["code"] == "availability_history_retained"
        assert (await admin.get(URL)).json() == plan
