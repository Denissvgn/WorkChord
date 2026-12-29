"""A server reads GitHub only when it is set up to; a demo never does, whatever it is given.

``wire`` stands at httpx's own network transport, below every client the application creates, so it counts
any request that would leave the process, whichever code sent it.
"""

import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest
from cryptography.fernet import Fernet
from pydantic import ValidationError
from sqlalchemy import event, func, select, update

from app.authority import Authority, internal_authority
from app.commands import PlanningConflict, command_transaction
from app.config import Settings, get_settings
from app.mcp_agent_tools import get_github_reconciliation
from app.models.agent import TaskEvent
from app.models.external_link import ExternalLink
from app.models.identity import CommandAudit
from app.models.system_settings import SystemSetting
from app.models.task import Task
from app.models.task_merge_approval import TaskMergeApproval
from app.schemas.agent import AgentPipelinePageQuery
from app.schemas.system_settings import GitHubRuntimeSettingsUpdate
from app.services.delivery_merge_gate import merge_hold
from app.services.github_reconciliation_service import GitHubReconciliationService
from app.services.github_status_service import GitHubStatusService, github_reads_refusal
from app.services.manual_provenance_service import ManualProvenanceService
from app.services.pipeline_read_service import PipelineReadService
from app.services.system_settings_service import RuntimeSettingsError, RuntimeSettingsService
from app.services.task_service import TaskService
from tests.test_delivery_merge_gate import _observe, _reviewed_delivery
from tests.test_delivery_prerequisite_tools import PM_KEY, linked_team, transport_api  # noqa: F401
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_github_reconciliation import SHA_A, SHA_B, FakeGitHub, _delivery, _project
from tests.test_held_acceptance import _accept, _merge, _reviewer
from tests.test_managed_authority import client, managed_store  # noqa: F401
from tests.test_manual_provenance_record import provenance_scope, task_state, write
from tests.test_review_provenance_transports import databases
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401

TOKEN = "dummy-provider-token-for-tests"
SAVED = "dummy-saved-token-for-tests"
OPERATOR = {"X-Admin-API-Key": "managed-operator-fixture"}
NAMES = ("GITHUB_TOKEN", "GITHUB_API_URL", "GITHUB_ANONYMOUS_READS", "WORKCHORD_DEMO_MODE", "SETTINGS_ENCRYPTION_KEY")
UNCONFIGURED = {"GITHUB_ANONYMOUS_READS": "false"}
ADDRESS_ONLY = {**UNCONFIGURED, "GITHUB_API_URL": "https://github.example.com/api/v3"}
# A demo that inherited everything a real server could have.
DEMO = {"WORKCHORD_DEMO_MODE": "true", "GITHUB_TOKEN": TOKEN, "GITHUB_ANONYMOUS_READS": "true",
        "GITHUB_API_URL": "https://github.example.com/api/v3"}
REFUSED = pytest.mark.parametrize(("environment", "kind"), [
    (UNCONFIGURED, "configure_github_reads"), (ADDRESS_ONLY, "configure_github_reads"), (DEMO, "demo_reads_no_github"),
], ids=["no-token", "address-only", "demo-with-everything"])


@pytest.fixture
def server(monkeypatch):
    """Set the GitHub part of the server's environment; anything not named is absent."""
    def configure(environment):
        for name in NAMES:
            monkeypatch.delenv(name, raising=False)
        for name, value in environment.items():
            monkeypatch.setenv(name, value)
        get_settings.cache_clear()
    yield configure
    get_settings.cache_clear()


class Wire(FakeGitHub):
    def __init__(self):
        super().__init__()
        self.sent, self.answer = [], None


@pytest.fixture
def wire(monkeypatch):
    fake = Wire()
    provider = fake.transport()

    async def handle(_transport, request):
        fake.sent.append(request)
        if isinstance(fake.answer, Exception):
            raise fake.answer
        return fake.answer or await provider.handle_async_request(request)

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle)
    return fake


async def _saved(factory, task_id, link_id):
    """Everything a read could change about the task's pull request evidence."""
    async with factory() as db:
        with internal_authority(db):
            task, link = await db.get(Task, task_id), await db.get(ExternalLink, link_id)
            return {"version": task.version, "status": link.status, "metadata": link.metadata_json,
                    "proof": link.github_merge_observation, "title": link.title,
                    "events": await db.scalar(select(func.count(TaskEvent.id)).where(TaskEvent.task_id == task_id))}


READS = [("rest", "refresh"), ("rest", "catch-up"), ("mcp", "catch-up")]


async def _read(call, entry, task_id, link_id):
    if entry == "refresh":
        return await call(PM_KEY, None, "POST", f"/api/external-links/{link_id}/refresh-github")
    return await call(PM_KEY, "agent_run_github_catch_up", "POST", f"/api/tasks/{task_id}/github-reconciliation/catch-up",
                      arguments={"task_id": task_id})


@REFUSED
@pytest.mark.parametrize(("transport", "entry"), READS)
async def test_a_refused_read_sends_nothing_and_leaves_the_saved_evidence(
    linked_team, wire, server, monkeypatch, transport, entry, environment, kind,  # noqa: F811
):
    factory, task_id, _, link_id = linked_team
    server({"GITHUB_TOKEN": TOKEN})
    async with transport_api("rest", factory, monkeypatch) as call:
        assert (await _read(call, "refresh", task_id, link_id))[0]
    saved = await _saved(factory, task_id, link_id)
    assert saved["status"] == "open" and saved["metadata"]["head_sha"] == SHA_A
    wire.sent.clear()

    server(environment)
    async with transport_api(transport, factory, monkeypatch) as call:
        ok, refusal = await _read(call, entry, task_id, link_id)
    assert wire.sent == []
    assert not ok and "github_reads_not_configured" in refusal and kind in refusal
    assert "timed out" not in refusal and "request failed" not in refusal and TOKEN not in refusal
    if transport == "rest":
        status, body = refusal.split(" ", 1)
        detail = json.loads(body)["detail"]
        assert status == "409" and set(detail) == {"code", "message", "next_step"}
        assert "GitHub was not contacted" in detail["message"]
        assert "ask one of them" in detail["next_step"]["message"] or kind == "demo_reads_no_github"
    assert await _saved(factory, task_id, link_id) == saved


@REFUSED
async def test_recording_provenance_is_refused_with_the_cause_and_records_nothing(
    delivery_store, wire, server, environment, kind,  # noqa: F811
):
    factory, scenario, _ = delivery_store
    server(environment)
    _, recorder_id, executor_id, task_id = await provenance_scope(factory, scenario)
    task = await task_state(factory, task_id)
    async with factory() as db:
        db.info["authority"] = Authority(recorder_id, "human", workspace_role="owner")
        with pytest.raises(PlanningConflict) as refused:
            await ManualProvenanceService(db).record(task_id, write(task, executor_id))
    assert wire.sent == [] and await task_state(factory, task_id) == task
    assert (refused.value.code, refused.value.detail()["next_step"]["kind"]) == ("github_reads_not_configured", kind)


@pytest.mark.parametrize(("environment", "authorization"), [
    ({"GITHUB_TOKEN": TOKEN}, f"Bearer {TOKEN}"),
    ({"GITHUB_ANONYMOUS_READS": "true"}, None),
    ({"GITHUB_TOKEN": TOKEN, "GITHUB_ANONYMOUS_READS": "true"}, f"Bearer {TOKEN}"),
], ids=["token", "without-token", "token-wins"])
@pytest.mark.parametrize(("transport", "entry"), READS)
async def test_a_configured_server_reads_the_pull_request_and_its_checks(
    linked_team, wire, server, monkeypatch, transport, entry, environment, authorization,  # noqa: F811
):
    factory, task_id, _, link_id = linked_team
    server(environment)
    async with transport_api(transport, factory, monkeypatch) as call:
        ok, result = await _read(call, entry, task_id, link_id)
    assert ok, result
    # A catch-up with a token reads on for the elapsed times; this pull request does not say when it was opened, so its
    # runs are not asked for.
    further = ["https://api.github.com/repos/example/project/pulls/39/commits?per_page=100"]
    assert [str(request.url) for request in wire.sent] == [
        "https://api.github.com/repos/example/project/pulls/39",
        f"https://api.github.com/repos/example/project/commits/{SHA_A}/check-runs?per_page=100",
        *(further if entry == "catch-up" and authorization else [])]
    assert {request.headers.get("Authorization") for request in wire.sent} == {authorization}
    saved = await _saved(factory, task_id, link_id)
    assert (saved["status"], saved["metadata"]["head_sha"], saved["metadata"]["checks_state"]) == ("open", SHA_A, "success")
    assert TOKEN not in json.dumps(result)


@pytest.mark.parametrize(("answer", "message", "code"), [
    (httpx.Response(401, json={"message": "Bad credentials"}), "GitHub returned 401", "unauthorized"),
    (httpx.Response(403, json={"message": "Forbidden"}), "GitHub returned 403", "forbidden"),
    (httpx.Response(500, json={}), "GitHub returned 500", "server_error"),
    (httpx.ConnectTimeout("slow"), "GitHub request timed out", "timeout"),
    (httpx.ConnectError("text of the network library"), "GitHub request failed", "unreachable"),
], ids=["wrong-token", "forbidden", "outage", "timeout", "unreachable"])
@pytest.mark.parametrize("entry", ["refresh", "catch-up"])
async def test_a_provider_failure_stays_a_provider_failure(
    linked_team, wire, server, monkeypatch, caplog, entry, answer, message, code,  # noqa: F811
):
    factory, task_id, _, link_id = linked_team
    server({"GITHUB_TOKEN": TOKEN})
    async with transport_api("rest", factory, monkeypatch) as call:
        assert (await _read(call, entry, task_id, link_id))[0]
        before = await _saved(factory, task_id, link_id)
        wire.answer = answer
        with caplog.at_level(logging.DEBUG):
            ok, result = await _read(call, entry, task_id, link_id)
    # The read was made and answered as before: the error is cached on the link and the evidence stays.
    assert ok, result
    after = await _saved(factory, task_id, link_id)
    assert after["metadata"]["status_refresh_error"] == message
    assert after["metadata"]["status_refresh_error_code"] == code
    for changed in ("status_refresh_error", "status_refresh_error_code", "status_refreshed_at"):
        after["metadata"].pop(changed), before["metadata"].pop(changed, None)
    assert (after["status"], after["metadata"], after["proof"]) == (before["status"], before["metadata"], before["proof"])
    async with factory() as db:
        with internal_authority(db):
            events = " ".join((await db.scalars(select(TaskEvent.payload).where(TaskEvent.task_id == task_id))).all())
    shown = json.dumps(result) + events + json.dumps(after)
    assert "github_reads_not_configured" not in shown and "text of the network library" not in shown
    # The failure is logged with its traceback, and neither that nor anything a caller sees holds the token.
    assert "GitHub pull-request refresh failed" in caplog.text
    assert TOKEN not in shown + caplog.text


async def test_the_setting_is_saved_audited_and_resolved_like_its_neighbours(managed_store, server):  # noqa: F811
    factory, _, tokens, _ = managed_store
    server({})
    path = "/api/system-settings/github"

    async def audits():
        async with factory() as db:
            rows = (await db.scalars(select(CommandAudit).order_by(CommandAudit.id))).all()
            return [(row.action, row.principal_id, row.reason) for row in rows]

    async with client(**OPERATOR) as operator:
        async def current():
            github = (await operator.get("/api/system-settings")).json()["github"]
            return github["anonymous_reads"], github["field_sources"]["anonymous_reads"]

        assert await current() == (False, "default")
        server({"GITHUB_ANONYMOUS_READS": "true"})
        assert await current() == (True, "environment")

        # The neighbouring switch and this one leave the same trail for the same reason.
        trails = []
        for field in ("webhook_create_triage_for_unmatched", "anonymous_reads"):
            start = len(await audits())
            saved = await operator.put(path, json={field: False}, headers={"X-Command-Reason": "Reviewed"})
            assert saved.status_code == 200, saved.text
            trails.append((await audits())[start:])
        assert trails[0] and trails[0] == trails[1]
        # A saved value wins over the environment, and a client that does not know the field leaves it alone.
        assert await current() == (False, "runtime")
        older = await operator.put(path, json={"request_timeout_seconds": 12, "webhook_create_triage_for_unmatched": True})
        assert older.status_code == 200 and (older.json()["anonymous_reads"], older.json()["request_timeout_seconds"]) == (False, 12)
        for invalid in ("sometimes", 7, {}):
            assert (await operator.put(path, json={"anonymous_reads": invalid})).status_code == 422
        reset = await operator.put(path, json={"reset_fields": ["anonymous_reads"]})
        assert (reset.json()["anonymous_reads"], reset.json()["field_sources"]["anonymous_reads"]) == (True, "environment")
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0", "Origin": "https://test"}) as member:
        for field in ("webhook_create_triage_for_unmatched", "anonymous_reads"):
            assert (await member.put(path, json={field: True})).status_code == 403


def test_the_environment_value_is_off_by_default_and_never_guessed(server):
    server({})
    assert Settings(_env_file=None).github_anonymous_reads is False
    server({"GITHUB_ANONYMOUS_READS": "maybe"})
    with pytest.raises(ValidationError, match="github_anonymous_reads"):
        Settings(_env_file=None)


async def test_a_saved_value_that_is_no_boolean_never_allows_a_read(linked_team, wire, server):  # noqa: F811
    factory, _, _, link_id = linked_team
    server(UNCONFIGURED)
    async with factory() as db:
        db.add(SystemSetting(key="github.anonymous_reads", category="github", is_secret=False, value_json="yes"))
        await db.commit()
    async with factory() as db:
        with pytest.raises(RuntimeSettingsError, match="anonymous_reads must be a boolean"):
            await (await GitHubStatusService.from_runtime(db)).refresh_pull_request_status(link_id)
        # Reading the task itself does not fail on it: the hold text takes the reads as off.
        assert (await github_reads_refusal(db)).code == "github_reads_not_configured"
    assert wire.sent == []


async def test_changing_the_setting_in_a_demo_turns_nothing_on(linked_team, wire, server, monkeypatch):  # noqa: F811
    factory, task_id, _, link_id = linked_team
    server({"WORKCHORD_DEMO_MODE": "true"})
    async with client(**OPERATOR) as operator:
        saved = await operator.put("/api/system-settings/github", json={"anonymous_reads": True})
        assert saved.status_code == 200 and saved.json()["anonymous_reads"]
    async with transport_api("rest", factory, monkeypatch) as call:
        for entry in ("refresh", "catch-up"):
            ok, refusal = await _read(call, entry, task_id, link_id)
            assert not ok and "demo_reads_no_github" in refusal
    assert wire.sent == []


CAUSE = {"configure_github_reads": "This server is not configured to read GitHub.",
         "demo_reads_no_github": "This is a demo workspace, which never reads GitHub."}


@REFUSED
@pytest.mark.parametrize(("status", "proof", "submitted", "reason", "observes"), [
    (None, False, SHA_A, "unconfirmed", True), ("open", False, SHA_A, "open", True),
    ("draft", False, SHA_A, "draft", True), ("closed", False, SHA_A, "closed_unmerged", True),
    ("merged", True, SHA_B, "stale_head", False),
], ids=["unobserved", "open", "draft", "closed", "stale-head"])
async def test_a_hold_keeps_its_facts_and_recommends_no_refused_read(
    db_session, task_factory, actor_factory, wire, server, environment, kind, status, proof, submitted, reason, observes,
):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project, submitted=submitted)
    if status is not None:
        _observe(link, status, proof=proof)
    await db_session.flush()
    server({"GITHUB_TOKEN": TOKEN})
    configured = await merge_hold(db_session, task)
    server(environment)
    hold = await merge_hold(db_session, task)
    assert hold["reason"] == configured["reason"] == reason
    assert configured["next_step"]["commands"] and hold["next_step"]["commands"] == {}
    text = ("message", "next_step")
    assert {k: v for k, v in hold.items() if k not in text} == {k: v for k, v in configured.items() if k not in text}
    assert "catch-up" not in hold["message"] and hold["message"].endswith(hold["next_step"]["message"])
    assert (CAUSE[kind] in hold["message"]) is observes
    # A webhook can still deliver the merge, so the hold never says that the work is stuck.
    assert ("GitHub webhook can" in hold["message"]) is observes
    assert wire.sent == []


@databases
@REFUSED
async def test_every_view_of_a_held_task_agrees_and_a_webhook_still_closes_it(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, server,  # noqa: F811
    environment, kind,
):
    db = db_session
    project, task, *_ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    server(environment)
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        close = await browser.put(f"/api/tasks/{task_id}/status", json={
            "status": "closed", "expected_version": task.version, "brief_revision": task.brief_revision,
            "artifact_revision": task.artifact_revision, "reason": "Looks right", "evidence": "Checked the change"})
        assert close.status_code == 409, close.text
        reviewed = await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))
        assert reviewed.status_code == 200, reviewed.text
        view = (await browser.get(f"/api/tasks/{task_id}/github-reconciliation")).json()
        listed = (await browser.get(f"/api/tasks/{task_id}/actions")).json()["actions"]
        detail = (await browser.get(f"/api/tasks/{task_id}/detail")).json()["task"]
        refused = await browser.post(f"/api/tasks/{task_id}/github-reconciliation/catch-up")
        assert refused.status_code == 409 and refused.json()["detail"]["next_step"]["kind"] == kind
    holds = [close.json()["detail"]["merge_hold"], reviewed.json()["merge_hold"], reviewed.json()["merge_approval"]["merge_hold"],
             view["merge_hold"], view["merge_approval"]["merge_hold"], detail["merge_hold"], detail["merge_approval"]["merge_hold"]]
    holds.append((await get_github_reconciliation(db, None, task_id))["merge_hold"])  # the MCP answer
    holds += [action["merge_hold"] for action in listed if action.get("merge_hold")]
    assert len(holds) > 8 and len({hold["message"] for hold in holds}) == 1
    assert CAUSE[kind] in holds[0]["message"] and "catch-up" not in holds[0]["message"]
    assert close.json()["detail"]["message"] == holds[0]["message"]

    await _merge(db, project)
    closed = await db.get(Task, task_id)
    assert closed.status == "closed"
    assert (await db.scalar(select(TaskMergeApproval.state).where(TaskMergeApproval.task_id == task_id))) == "closed"


@REFUSED
async def test_the_reconciliation_names_the_cause_where_it_would_recommend_a_read(
    db_session, task_factory, actor_factory, wire, server, environment, kind,
):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    task_id = task.id
    server(environment)
    pull, = (await GitHubReconciliationService(db_session).view(task_id))["pull_requests"]
    assert pull["state"] == "unobserved" and pull["next_action"].startswith(CAUSE[kind])
    link.status, link.metadata_json = "open", {**(link.metadata_json or {}), "head_sha": SHA_A, "status_refresh_error": "GitHub returned 500"}
    await db_session.flush()
    pull, = (await GitHubReconciliationService(db_session).view(task_id))["pull_requests"]
    # An error saved while reads were on stays visible as what it is.
    assert pull["observation_error"] == "GitHub returned 500" and pull["next_action"].startswith(CAUSE[kind])
    link.metadata_json = {**link.metadata_json, "status_refresh_error": None, "checks_sha": SHA_A, "checks_state": "success"}
    await db_session.flush()
    pull, = (await GitHubReconciliationService(db_session).view(task_id))["pull_requests"]
    assert pull["next_action"] == "Assign an independent reviewer for the submitted commit."
    assert wire.sent == []


# What the environment holds, what was saved in Settings after that, and the token a read then sends.
TOKENS = {
    "none": ({}, [], None),
    "saved": ({}, [{"token": SAVED}], SAVED),
    "environment": ({"GITHUB_TOKEN": TOKEN}, [], TOKEN),
    "only-spaces": ({"GITHUB_TOKEN": "   "}, [], None),
    "only-line-breaks": ({"GITHUB_TOKEN": "\n\r\n"}, [], None),
    "cleared": ({}, [{"token": SAVED}, {"clear_token": True}], None),
    "saved-beside-environment": ({"GITHUB_TOKEN": TOKEN}, [{"token": SAVED}], SAVED),
}
CHOICES = {
    "never-set": ({}, [], False),
    "on": ({}, [{"anonymous_reads": True}], True),
    "off": ({"GITHUB_ANONYMOUS_READS": "true"}, [{"anonymous_reads": False}], False),
}
ADVICE = {"token": "catch-up", "anonymous": "catch-up", "off": CAUSE["configure_github_reads"], "demo": CAUSE["demo_reads_no_github"]}


@pytest.fixture(params=[(demo, token, choice) for demo in (False, True) for token in TOKENS for choice in CHOICES],
                ids=lambda state: "-".join(("demo" if state[0] else "server", f"token-{state[1]}", f"setting-{state[2]}")))
async def state(request, db_session, server):
    """One server state: the session it was saved in, what a read there does, and the token it sends."""
    demo, token, choice = request.param
    (environment, saved, sends), (allowed_by, chosen, allowed) = TOKENS[token], CHOICES[choice]
    server({**environment, **allowed_by, "SETTINGS_ENCRYPTION_KEY": Fernet.generate_key().decode(),
            **({"WORKCHORD_DEMO_MODE": "true"} if demo else {})})
    for change in [*saved, *chosen]:
        await RuntimeSettingsService(db_session).update_github(GitHubRuntimeSettingsUpdate(**change))
    return db_session, "demo" if demo else "token" if sends else "anonymous" if allowed else "off", sends


async def test_a_read_is_sent_only_as_the_state_says(state, task_factory, actor_factory, wire):
    db, reads, token = state
    _, link = await _delivery(db, task_factory, actor_factory, await _project(db))
    service = await GitHubStatusService.from_runtime(db)
    if reads in ("off", "demo"):
        with pytest.raises(PlanningConflict) as refused:
            await service.refresh_pull_request_status(link.id)
        assert wire.sent == []
        assert refused.value.detail()["next_step"]["kind"] == ("demo_reads_no_github" if reads == "demo" else "configure_github_reads")
    else:
        await service.refresh_pull_request_status(link.id)
        assert {request.headers.get("Authorization") for request in wire.sent} == {f"Bearer {token}" if token else None}


async def test_the_hold_says_what_a_read_would_do(state, task_factory, actor_factory):
    db, reads, _ = state
    task, _ = await _delivery(db, task_factory, actor_factory, await _project(db))
    hold = await merge_hold(db, task)
    assert ADVICE[reads] in hold["message"]
    assert bool(hold["next_step"]["commands"]) is (reads in ("token", "anonymous"))


async def test_the_next_action_says_what_a_read_would_do(state, task_factory, actor_factory):
    db, reads, _ = state
    task, _ = await _delivery(db, task_factory, actor_factory, await _project(db))
    pull, = (await GitHubReconciliationService(db).view(task.id))["pull_requests"]
    assert ADVICE[reads] in pull["next_action"]


async def test_the_settings_answer_says_what_a_read_would_do(state):
    db, reads, _ = state
    assert (await RuntimeSettingsService(db).github_response()).model_dump().get("reads") == reads


async def test_the_settings_answer_has_a_token_only_when_one_would_be_sent(state):
    db, _, token = state
    answer = await RuntimeSettingsService(db).github_response()
    assert (answer.has_token, answer.field_sources["token"]) == (
        token is not None, {None: "default", SAVED: "runtime", TOKEN: "environment"}[token])


async def test_a_new_address_asks_for_a_new_token_only_when_there_is_one(state):
    db, _, token = state
    try:
        await RuntimeSettingsService(db).update_github(GitHubRuntimeSettingsUpdate(api_url="https://github.example.com/api/v3"))
        refusal = ""
    except RuntimeSettingsError as refused:
        refusal = str(refused)
    assert ("rotating or clearing the secret" in refusal) is (token is not None)


async def test_a_token_that_cannot_be_decrypted_is_never_said_to_be_used(
    db_session, task_factory, actor_factory, wire, server,
):
    server({"SETTINGS_ENCRYPTION_KEY": Fernet.generate_key().decode()})
    settings = RuntimeSettingsService(db_session)
    await settings.update_github(GitHubRuntimeSettingsUpdate(token=SAVED))
    await db_session.execute(update(SystemSetting).where(SystemSetting.key == "github.token").values(secret_ciphertext="unreadable"))
    task, link = await _delivery(db_session, task_factory, actor_factory, await _project(db_session))
    task_id = task.id
    with pytest.raises(RuntimeSettingsError):
        await (await GitHubStatusService.from_runtime(db_session)).refresh_pull_request_status(link.id)
    # The task and the settings stay readable, and neither names a read that would fail.
    hold = await merge_hold(db_session, task)
    assert "cannot be read" in hold["message"] and hold["next_step"]["commands"] == {}
    pull, = (await GitHubReconciliationService(db_session).view(task_id))["pull_requests"]
    assert "cannot be read" in pull["next_action"]
    assert (await settings.github_response()).reads is None
    assert wire.sent == []


async def test_a_list_of_held_tasks_reads_the_setting_once(db_session, task_factory, actor_factory, server):
    db = db_session
    project = await _project(db)
    engine, reads = db.sync_session.get_bind(), []

    def statement(_connection, _cursor, sql, *_):
        if "system_settings" in sql:
            reads.append(sql)

    async def listed():
        """How many held tasks a new request lists, what their holds say, and how often it asks for the settings."""
        await db.commit()
        reads.clear()
        page = await PipelineReadService(db, TaskService(db)).page(AgentPipelinePageQuery(stage="verification_required"))
        holds = [task.merge_hold["message"] for task in page.items if task.merge_hold]
        return len(holds), {("catch-up" in text) for text in holds}, len(reads)

    async def hold_more(count):
        for _ in range(count):
            task, _ = await _delivery(db, task_factory, actor_factory, project)
            task.status = "resolved"

    server(UNCONFIGURED)
    event.listen(engine, "before_cursor_execute", statement)
    try:
        await hold_more(1)
        one = await listed()
        await hold_more(5)
        six = await listed()
        assert (one[0], six[0]) == (1, 6)
        assert six[2] == one[2]
        # The next request sees a change.
        await RuntimeSettingsService(db).update_github(GitHubRuntimeSettingsUpdate(anonymous_reads=True))
        assert (one[1], six[1], (await listed())[1]) == ({False}, {False}, {True})
    finally:
        event.remove(engine, "before_cursor_execute", statement)


async def test_a_command_that_changes_the_setting_answers_with_the_change(db_session, server):
    server(UNCONFIGURED)
    settings = RuntimeSettingsService(db_session)
    async with command_transaction(db_session):
        assert await settings.github_reads() == "off"
        assert (await settings.update_github(GitHubRuntimeSettingsUpdate(anonymous_reads=True))).reads == "anonymous"


_HELD = "Pull request example/project#39"
_DEMO_CAUSE = ("This is a demo workspace, which never reads GitHub. Only a GitHub webhook can update the pull request"
               " here.")


@pytest.mark.parametrize(("environment", "status", "reads", "message"), [
    (UNCONFIGURED, "open", "off",
     f"{_HELD} is open and not merged yet. The work stays Implemented until WorkChord observes the merge; merge the pull"
     " request. This server is not configured to read GitHub. A GitHub webhook can still update the pull request."
     " Otherwise a workspace owner or operator has to save a GitHub token in Settings → GitHub, or allow reading public"
     " repositories without a token there."),
    (DEMO, "closed", "demo",
     f"{_HELD} was closed without merging. The work stays Implemented; reopen and merge the pull request, or replace the"
     f" task. {_DEMO_CAUSE}"),
], ids=["off-open", "demo-closed"])
async def test_a_hold_names_why_no_read_is_advised(
    db_session, task_factory, actor_factory, server, environment, status, reads, message,
):
    task, link = await _delivery(db_session, task_factory, actor_factory, await _project(db_session))
    _observe(link, status, proof=False)
    await db_session.flush()
    server(environment)
    hold = await merge_hold(db_session, task)
    remedy = "closed_unmerged" if status == "closed" else status
    assert (hold["reason"], hold["next_step"]["kind"]) == (remedy, "wait_for_delivery_merge")
    assert (hold["next_step"]["remedy"], hold["next_step"]["reads"], hold["next_step"]["commands"]) == (remedy, reads, {})
    assert hold["message"] == message


async def test_a_sentence_that_advises_no_read_names_no_cause(db_session, task_factory, actor_factory, server):
    task, link = await _delivery(db_session, task_factory, actor_factory, await _project(db_session), submitted=SHA_B)
    _observe(link, "merged")
    await db_session.flush()
    server({"GITHUB_TOKEN": TOKEN})
    configured = await merge_hold(db_session, task)
    server(UNCONFIGURED)
    hold = await merge_hold(db_session, task)
    assert (hold["next_step"]["remedy"], hold["next_step"]["commands"]) == ("stale_head", {})
    assert "reads" not in hold["next_step"] and hold["message"] == configured["message"]


async def test_only_a_merge_hold_step_carries_a_remedy_or_a_cause(
    linked_team, wire, server, monkeypatch,  # noqa: F811
):
    factory, task_id, _, link_id = linked_team
    server(UNCONFIGURED)
    plain = {"kind", "authority", "message", "commands", "ui_action"}
    async with transport_api("rest", factory, monkeypatch) as call:
        _, refusal = await _read(call, "refresh", task_id, link_id)
        ok, listed = await call(PM_KEY, None, "GET", f"/api/tasks/{task_id}/actions")
    assert set(json.loads(refusal.split(" ", 1)[1])["detail"]["next_step"]) == plain
    steps = [blocker["next_step"] for action in listed["actions"] for blocker in action["blockers"]
             if blocker.get("next_step")]
    assert ok and steps and all(set(step) == plain for step in steps), steps


async def test_an_unreadable_token_names_that_cause(db_session, task_factory, actor_factory, wire, server):
    server({"SETTINGS_ENCRYPTION_KEY": Fernet.generate_key().decode()})
    await RuntimeSettingsService(db_session).update_github(GitHubRuntimeSettingsUpdate(token=SAVED))
    await db_session.execute(update(SystemSetting).where(SystemSetting.key == "github.token").values(secret_ciphertext="unreadable"))
    task, _ = await _delivery(db_session, task_factory, actor_factory, await _project(db_session))
    hold = await merge_hold(db_session, task)
    assert (hold["next_step"]["remedy"], hold["next_step"]["reads"], hold["next_step"]["commands"]) == (
        "unconfirmed", "unreadable", {})


# A token that is not ASCII cannot be put into a header at all.
async def test_a_token_that_cannot_be_sent_is_not_quoted_to_anyone(
    db_session, task_factory, actor_factory, wire, server,
):
    task, _ = await _delivery(db_session, task_factory, actor_factory, await _project(db_session))
    server({"GITHUB_TOKEN": "dummy\u00e9token"})
    view = await GitHubReconciliationService(db_session).catch_up(task.id)
    pull, = view["pull_requests"]
    assert (pull["observation_error"], pull["observation_error_code"]) == ("GitHub refresh failed", "unreachable")
    shown = json.dumps(view, default=str, ensure_ascii=False)
    assert "\u00e9" not in shown and "xe9" not in shown and "position" not in shown
    assert wire.sent == []


class _Provider(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("content-length", "2")
        self.end_headers()
        self.wfile.write(b"{}")

    def log_message(self, *args):
        pass


@pytest.mark.allow_network
async def test_no_part_of_a_token_that_cannot_be_sent_reaches_an_answer_or_the_log(
    db_session, task_factory, actor_factory, server, caplog,
):
    """A real transport, so that the libraries below would write the header they refuse into their own records."""
    task, link = await _delivery(db_session, task_factory, actor_factory, await _project(db_session))
    task_id, link_id = task.id, link.id
    provider = ThreadingHTTPServer(("127.0.0.1", 0), _Provider)
    threading.Thread(target=provider.serve_forever, daemon=True).start()
    try:
        for token, error in (("SECRETPART\nTOKENPART", "GitHub request failed"),
                             ("dummy\u00e9token", "GitHub refresh failed")):
            server({"GITHUB_TOKEN": token, "ALLOW_PRIVATE_EGRESS_URLS": "true",
                    "GITHUB_API_URL": f"http://127.0.0.1:{provider.server_port}"})
            caplog.clear()
            with caplog.at_level(logging.DEBUG):
                view = await GitHubReconciliationService(db_session).catch_up(task_id)
            pull, = view["pull_requests"]
            stored = (await db_session.get(ExternalLink, link_id, populate_existing=True)).metadata_json
            seen = json.dumps(view, default=str, ensure_ascii=False) + json.dumps(stored, ensure_ascii=False) + caplog.text
            # Booleans, so that a failure prints neither the token nor the log.
            found = [part in seen for part in ("SECRETPART", "TOKENPART", "\u00e9", "xe9")]
            assert found == [False, False, False, False]
            assert (pull["observation_error"], pull["observation_error_code"]) == (error, "unreachable")
            # The warning carries the error's class and no exception, whose text could quote what was sent.
            warnings = [record for record in caplog.records if record.getMessage() == "GitHub pull-request refresh failed"]
            assert [(bool(record.exc_info), record.error_class) for record in warnings] == [
                (False, "LocalProtocolError" if "\n" in token else "UnicodeError")]
    finally:
        provider.shutdown()
        provider.server_close()
