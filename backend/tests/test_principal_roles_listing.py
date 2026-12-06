"""The principal list tells an admin each person's workspace role, so an admin screen
offers only changes that mean something."""

from app.models.identity import WorkspaceMembership
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)
from tests.test_workspace_admin_authority import client, key_client, set_role


async def test_principal_list_names_each_workspace_role_for_admin_readers(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "owner")
    async with factory() as db:
        membership = await db.get(WorkspaceMembership, ids[0])
        membership.granted_by_principal_id, membership.granted_at = ids[0], utc_now()
        await db.commit()
    async with key_client() as cli:
        rows = {row["id"]: row for row in (await cli.get("/api/auth/principals")).json()}
    assert rows[ids[0]]["workspace_role"] == "owner"
    assert rows[ids[0]]["granted_by_principal_id"] == ids[0]
    assert rows[ids[0]]["granted_at"] is not None
    assert rows[ids[1]]["workspace_role"] is None
    assert rows[ids[1]]["granted_by_principal_id"] is None and rows[ids[1]]["granted_at"] is None


async def test_principal_list_stays_closed_to_a_person_without_admin_access(managed_store):
    _, _, tokens, _ = managed_store
    async with client(tokens[1], csrf="csrf-1") as member:
        assert (await member.get("/api/auth/principals")).status_code == 403
