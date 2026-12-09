"""A command reason in any script reaches the server as percent-encoded UTF-8 in X-Command-Reason."""
import httpx
import pytest
from sqlalchemy import select

from app.cli import iteration_release
from app.models.identity import CommandAudit
from app.models.task import Task
from app.models.task_brief import TaskReviewRecord
from app.utils.command_reason import MalformedCommandReason, decode_command_reason, encode_command_reason
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401
from tests.test_owner_override_acceptance import acceptance_body, owner_client, policy_scope

REASON = "Владелец проверил слитое изменение вручную"
ENCODED = encode_command_reason(REASON)
OPERATOR_KEY = {"X-Admin-API-Key": "managed-operator-fixture"}


def test_the_encoded_value_is_latin1_safe_and_decodes_to_the_reason():
    assert ENCODED.startswith("utf-8''") and ENCODED.isascii()
    ENCODED.encode("latin-1")
    assert decode_command_reason(ENCODED) == REASON
    assert decode_command_reason("UTF-8''" + ENCODED[len("utf-8''"):]) == REASON
    for text in ("Plain reason (with) * and 'quotes' 100%", "Ünïcødé — 🚀", ""):
        assert decode_command_reason(encode_command_reason(text)) == text
    # A value without the prefix is plain text, as before.
    assert decode_command_reason("Owner asked to record 100% of it") == "Owner asked to record 100% of it"


UNPRINTABLE = ["utf-8''ab%00cd", "utf-8''line1%0AFAKE%20audit%20line", "utf-8''a%0Db", "utf-8''a%1B%5B31mb",
               "utf-8''a%C2%85b", "utf-8''a%E2%80%AEb", "utf-8''a%7Fb", "utf-8''a%E2%80%A8b", "utf-8''a%E2%81%A6b"]


def test_a_plain_reason_must_be_one_line_of_printable_text():
    assert decode_command_reason("Café décidé") == "Café décidé"
    for value in ("a\x85b", "a\nb", "a\tb", "a\x00b", "a\u202eb"):
        with pytest.raises(MalformedCommandReason):
            decode_command_reason(value)


@pytest.mark.parametrize("value", ["utf-8''%D0", "utf-8''%ZZ", "utf-8''has space", "utf-8''%C3%28", "utf-8''тест", *UNPRINTABLE])
def test_a_malformed_encoded_value_is_refused(value):
    with pytest.raises(MalformedCommandReason):
        decode_command_reason(value)


async def _audit_reasons(factory, correlation_id):
    async with factory() as db:
        return {row.reason for row in (await db.scalars(
            select(CommandAudit).where(CommandAudit.correlation_id == correlation_id))).all()}


async def test_a_review_override_keeps_a_cyrillic_reason_in_the_record_and_the_audit(managed_store):
    factory, _, _, _ = managed_store
    _, _, task_id = await policy_scope(managed_store)
    headers = {"X-Review-Override": "true", "X-Command-Reason": ENCODED, "X-Correlation-ID": "cyrillic-override"}
    async with owner_client(managed_store, **headers) as owner:
        body = await acceptance_body(factory, task_id, reason=REASON)
        accepted = await owner.post(f"/api/tasks/{task_id}/review", json={**body, "verdict": "accept"})
        assert accepted.is_success, accepted.text
        current = (await owner.get(f"/api/tasks/{task_id}/reviews/current")).json()["review"]
        assert current["kind"] == "owner_override"
    async with factory() as db:
        record = await db.scalar(select(TaskReviewRecord).where(TaskReviewRecord.original_task_id == task_id))
        assert record.reason == REASON
    assert await _audit_reasons(factory, "cyrillic-override") == {REASON}


async def test_a_system_close_with_an_override_accepts_a_cyrillic_reason_and_a_plain_one(managed_store):
    factory, scenario, _, _ = managed_store
    async with factory() as db:
        first = Task(title="Operator-closed work", status="resolved", project_id=scenario.projects[1],
                     iteration_id=scenario.iterations[1], effort_days=1, effort_hours=8)
        second = Task(title="Operator-closed in ASCII", status="resolved", project_id=scenario.projects[1],
                      iteration_id=scenario.iterations[1], effort_days=1, effort_hours=8)
        db.add_all([first, second])
        await db.commit()
        ids = first.id, second.id
    for task_id, reason, sent, correlation in ((ids[0], REASON, ENCODED, "cyrillic-close"),
                                               (ids[1], "Owner asked to close it", "Owner asked to close it", "ascii-close")):
        headers = {**OPERATOR_KEY, "X-Review-Override": "true", "X-Command-Reason": sent, "X-Correlation-ID": correlation}
        async with client(**headers) as operator_key:
            body = await acceptance_body(factory, task_id, reason=reason)
            closed = await operator_key.post(f"/api/tasks/{task_id}/review", json={**body, "verdict": "accept"})
            assert closed.is_success, closed.text
        async with factory() as db:
            assert (await db.get(Task, task_id)).status == "closed"
        assert await _audit_reasons(factory, correlation) == {reason}


async def test_a_malformed_encoded_reason_is_refused_with_a_stated_error(managed_store):
    factory, scenario, _, _ = managed_store
    task_id = scenario.tasks["resolved"]
    headers = {**OPERATOR_KEY, "X-Review-Override": "true", "X-Command-Reason": "utf-8''%D0%9F%D1"}
    async with client(**headers) as operator_key:
        body = await acceptance_body(factory, task_id)
        refused = await operator_key.post(f"/api/tasks/{task_id}/review", json={**body, "verdict": "accept"})
    assert refused.status_code == 400, refused.text
    detail = refused.json()["detail"]
    assert detail["code"] == "command_reason_malformed"
    assert "X-Command-Reason" in detail["message"] and "UTF-8" in detail["message"]
    assert detail["next_step"]["kind"] == "encode_command_reason"
    async with factory() as db:
        assert (await db.get(Task, task_id)).status == "resolved"


@pytest.mark.parametrize("encoded", ["%00", "%0A", "%0D", "%1B", "%C2%85", "%E2%80%AE"])
async def test_a_reason_with_a_control_character_is_refused_on_the_review_override_route(managed_store, encoded):
    factory, _, _, _ = managed_store
    _, _, task_id = await policy_scope(managed_store)
    correlation = f"control-{encoded}"
    headers = {"X-Review-Override": "true", "X-Command-Reason": f"utf-8''Owner%20checked{encoded}FAKE%20line",
               "X-Correlation-ID": correlation}
    async with owner_client(managed_store, **headers) as owner:
        body = await acceptance_body(factory, task_id)
        refused = await owner.post(f"/api/tasks/{task_id}/review", json={**body, "verdict": "accept"})
    assert refused.status_code == 400, refused.text
    detail = refused.json()["detail"]
    assert detail["code"] == "command_reason_malformed"
    assert "single line of printable text" in detail["message"]
    assert detail["next_step"]["kind"] == "encode_command_reason"
    async with factory() as db:
        assert (await db.get(Task, task_id)).status == "resolved"
        assert await db.scalar(select(TaskReviewRecord.id).where(TaskReviewRecord.original_task_id == task_id)) is None
    assert await _audit_reasons(factory, correlation) == set()


@pytest.mark.parametrize("raw", [b"Owner checked\x85FAKE line", b"Owner checked\x9b31m", b"Owner\x7fchecked"])
async def test_a_plain_reason_with_a_control_byte_is_refused_on_the_review_override_route(managed_store, raw):
    factory, _, _, _ = managed_store
    _, _, task_id = await policy_scope(managed_store)
    correlation = f"plain-control-{raw[-6:].hex()}"
    # Raw header bytes: the server reads them as Latin-1, so 0x85 arrives as U+0085.
    headers = {"X-Review-Override": "true", "X-Command-Reason": raw, "X-Correlation-ID": correlation}
    async with owner_client(managed_store, **headers) as owner:
        body = await acceptance_body(factory, task_id)
        refused = await owner.post(f"/api/tasks/{task_id}/review", json={**body, "verdict": "accept"})
    assert refused.status_code == 400, refused.text
    assert refused.json()["detail"]["code"] == "command_reason_malformed"
    async with factory() as db:
        assert (await db.get(Task, task_id)).status == "resolved"
    assert await _audit_reasons(factory, correlation) == set()


async def test_a_plain_printable_latin1_reason_is_kept_unchanged(managed_store):
    factory, _, _, _ = managed_store
    _, _, task_id = await policy_scope(managed_store)
    reason = "Café décidé par le propriétaire"
    headers = {"X-Review-Override": "true", "X-Command-Reason": reason.encode("latin-1"), "X-Correlation-ID": "plain-latin1"}
    async with owner_client(managed_store, **headers) as owner:
        body = await acceptance_body(factory, task_id)
        accepted = await owner.post(f"/api/tasks/{task_id}/review", json={**body, "verdict": "accept"})
        assert accepted.is_success, accepted.text
    assert await _audit_reasons(factory, "plain-latin1") == {reason}


def test_the_release_client_sends_an_encoded_latin1_safe_reason():
    seen = []

    def respond(request: httpx.Request):
        seen.append(request.headers["X-Command-Reason"])
        return httpx.Response(200, json={})

    api = iteration_release.ReleaseWorkChord("http://workchord.test", "key", transport=httpx.MockTransport(respond))
    try:
        api.post("/releases/1/publish", {}, REASON)
        api.put("/releases/1", {}, "Plain reason")
    finally:
        api.close()
    assert all(value.isascii() for value in seen)
    assert [decode_command_reason(value) for value in seen] == [REASON, "Plain reason"]
