"""Requests without the encoded reason header are answered and stored as they were before that header existed.

``tests/fixtures/agent-rationale-replay.json`` holds the answers, the stored reasons and the audit entries that the
code gave before ``X-Agent-Rationale-Base64`` was added. This module records it and checks it; it imports nothing of
the new code, so the recording runs on the older commit. To record, copy this file into a checkout of that commit and
run it with ``AGENT_RATIONALE_REPLAY_RECORD=<path of the fixture>`` on SQLite (``-k sqlite``).

One route of each way the reason is validated is replayed: the planning dependency, a team handler, a service command,
and a route where the header is optional. Each request has an idempotency key of its own. Times, random identifiers,
digests and the Pydantic version in an error link are replaced, as they differ between runs.

A refusal is compared byte for byte. An accepted request is compared field by field: every recorded field must still be
there with its value, and a field added later is not a difference, since the older commit cannot record it.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

import httpx
import pytest
from sqlalchemy import select

from app.main import app
from app.models.agent import AgentActor, AgentIdempotencyRecord, AgentTeamApplyRun, TaskEvent
from app.models.identity import CommandAudit
from app.models.project import ProjectUpdateEntry
from app.services.agent_service import hash_api_key
from tests.test_agent_team_setup import example_payload
from tests.test_agent_team_setup_stored_contract import store_team
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)

pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")

FIXTURE = Path(__file__).with_name("fixtures") / "agent-rationale-replay.json"
RECORD = os.environ.get("AGENT_RATIONALE_REPLAY_RECORD")
KEY = "agent-rationale-replay-fixture-key"
SCOPES = ["admin", "planning:read", "planning:write", "reports:write", "tasks:read", "tasks:write", "assignments:write",
          "recovery:write"]
QUALIFICATION_KEYS = "/api/agent/routing-qualification-keys"
ACKNOWLEDGE = "/api/agent/team-setup/members/nobody/runtime-identity/acknowledge-change"
ACKNOWLEDGE_BODY = {"topology_key": "none-here", "previous_instance_id": "rti-" + "1" * 32, "acknowledged_instance_id": None}
RECONCILE = "/api/agent/model-catalog/execution-provenance/{}/reconcile"
PROJECT_UPDATE = {"health": "on_track", "summary": "Replayed update"}

# Reasons a client may have sent before: plain ones, and ones that only look encoded.
ACCEPTED = {
    "ascii": b"Checked by hand before the change",
    "latin-1": "D\u00e9cid\u00e9 apr\u00e8s contr\u00f4le \u00abok\u00bb".encode("latin-1"),
    "starts like the command reason prefix": b"utf-8''%D0%BF",
    "looks like base64url": b"0J_RgNC40LzQtdGA",
    "percent escapes": b"%D0%BF",
    "looks like an encoded word": b"=?utf-8?B?0J8=?=",
    "C1 byte inside": b"a\x85b",
}
DEFECTS = {
    "missing": None,
    "empty": b"",
    "2001 characters": b"a" * 2001,
    "inner tab": b"a\tb",
    "latin-1 ending in a no-break space": b"caf\xe9\xa0",
}
WRONG_PATHS = {
    "planning dependency": "/api/agent/planning/tasks/not-a-number/routing-assessment",
    "team handler": ACKNOWLEDGE,
    "service command": "/api/agent/recovery/not-a-number/requeue",
    "optional header": RECONCILE.format("not-a-number"),
}


def _normalized(text: str) -> str:
    text = re.sub(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|\+00:00)?", "<time>", text)
    text = re.sub(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", "<digest>", text)
    text = re.sub(r"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])", "<random>", text)
    return re.sub(r"errors\.pydantic\.dev/\d+\.\d+/", "errors.pydantic.dev/x/", text)


def _differences(recorded: Any, current: Any, where: str = "") -> list[str]:
    """Where ``current`` lacks or changes something ``recorded`` holds; JSON texts are compared by their content."""
    if isinstance(recorded, str) and recorded[:1] in "{[":
        recorded, current = json.loads(recorded), json.loads(current)
    if isinstance(recorded, dict) and isinstance(current, dict):
        return [found for key, value in recorded.items()
                for found in ([f"{where}.{key} is gone"] if key not in current else _differences(value, current[key], f"{where}.{key}"))]
    if isinstance(recorded, list) and isinstance(current, list) and len(recorded) == len(current):
        return [found for index, value in enumerate(recorded) for found in _differences(value, current[index], f"{where}[{index}]")]
    return [] if recorded == current else [f"{where}: {recorded!r} is now {current!r}"]


def _reason_records(stored: list[dict]) -> tuple[list[dict], set]:
    """The records that hold the command's text or audit entry, and the reasons the command audit rows hold."""
    return ([row for row in stored if "audit" not in row], {row["reason"] for row in stored if "audit" in row})


class Replay:
    def __init__(self, factory, client: httpx.AsyncClient) -> None:
        self.factory = factory
        self.client = client
        self.number = 0

    async def send(self, path: str, value: bytes | None, body: Any, *, command_headers: bool = True) -> tuple[dict, str]:
        self.number += 1
        correlation = f"replay-{self.number}"
        headers: list[tuple[str, str | bytes]] = [("X-Agent-API-Key", KEY)]
        if command_headers:
            headers += [("Idempotency-Key", correlation), ("X-Correlation-ID", correlation)]
        if value is not None:
            headers.append(("X-Agent-Rationale", value))
        response = await self.client.post(path, headers=headers, **({} if body is None else {"json": body}))
        return {"status": response.status_code, "body": _normalized(response.text)}, correlation

    async def stored(self, correlation: str) -> list[dict]:
        """Every record the request left: task events, team apply runs, project updates and command audit rows."""
        rows: list[dict] = []
        async with self.factory() as db:
            for event in await db.scalars(select(TaskEvent).where(TaskEvent.correlation_id == correlation).order_by(TaskEvent.id)):
                rows.append({"event": event.event_type, "actor": [event.actor_type, event.actor_id],
                             "payload": _normalized(event.payload or "")})
            for run in await db.scalars(select(AgentTeamApplyRun).where(AgentTeamApplyRun.correlation_id == correlation)):
                rows.append({"apply_run": run.status, "rationale": run.rationale})
            for update in await db.scalars(select(ProjectUpdateEntry).where(ProjectUpdateEntry.correlation_id == correlation)):
                rows.append({"project_update": _normalized(json.dumps(update.evidence_json, sort_keys=True, ensure_ascii=False))})
            for audit in await db.scalars(select(CommandAudit).where(CommandAudit.correlation_id == correlation).order_by(CommandAudit.id)):
                rows.append({"audit": audit.action, "reason": audit.reason})
        return rows


async def _team(factory, client: httpx.AsyncClient) -> dict[str, Any]:
    """A saved team and one of its applicable plans, so that each apply request stores a run."""
    async with factory() as db:
        await store_team(db, example_payload(), key="agent-rationale-replay-team")
    points = await client.get("/api/agent/team-setup/starting-points", headers={"X-Agent-API-Key": KEY},
                              params={"topology_key": example_payload()["topology_key"]})
    assert points.status_code == 200, points.text
    return points.json()


async def _apply_request(client: httpx.AsyncClient, points: dict[str, Any]) -> dict[str, Any]:
    current = await client.get("/api/agent/team-setup/starting-points", headers={"X-Agent-API-Key": KEY},
                               params={"topology_key": points["current"]["topology_key"]})
    assert current.status_code == 200, current.text
    request = {"manifest": current.json()["current"], "expected_topology_revision": current.json()["topology_revision"]}
    plan = await client.post("/api/agent/team-setup/plan", headers={"X-Agent-API-Key": KEY}, json=request)
    assert plan.status_code == 200, plan.text
    actions = plan.json()["actions"]
    return {**request, "plan_digest": plan.json()["plan_digest"],
            "approved_action_ids": [action["action_id"] for action in actions],
            "confirmed_action_ids": [action["action_id"] for action in actions if action["requires_explicit_confirmation"]]}


async def _replay(factory, scenario) -> dict[str, Any]:
    async with factory() as db:
        db.add(AgentActor(name="replay-operator", display_name="Replay operator", role="pm",
                          api_key_hash=hash_api_key(KEY), scopes=json.dumps(SCOPES)))
        await db.commit()
    results: dict[str, Any] = {"accepted": {}, "defects": {}, "receipt": {}}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        replay = Replay(factory, client)
        points = await _team(factory, client)
        update = f"/api/agent/projects/{scenario.projects[0]}/updates"
        for label, value in ACCEPTED.items():
            apply = await _apply_request(client, points)
            requests = {
                "planning dependency": (QUALIFICATION_KEYS, {"key": f"replay-{replay.number}", "label": "Replayed key"}),
                "team handler": ("/api/agent/team-setup/apply", apply),
                "service command": (update, PROJECT_UPDATE),
                "optional header": (RECONCILE.format(999999), None),
            }
            for family, (path, body) in requests.items():
                answer, correlation = await replay.send(path, value, body)
                results["accepted"][f"{family}: {label}"] = {**answer, "stored": await replay.stored(correlation)}
        defect_requests = {
            "planning dependency": (QUALIFICATION_KEYS, {"key": "replay-defect", "label": "Replayed key"}),
            "team handler": (ACKNOWLEDGE, ACKNOWLEDGE_BODY),
            "service command": (update, PROJECT_UPDATE),
            "optional header": (RECONCILE.format(999999), None),
        }
        for family, (path, body) in defect_requests.items():
            for label, value in DEFECTS.items():
                answer, correlation = await replay.send(path, value, body)
                results["defects"][f"{family}: {label}"] = {**answer, "stored": await replay.stored(correlation)}
            answer, correlation = await replay.send(WRONG_PATHS[family], None, None, command_headers=False)
            results["defects"][f"{family}: no command header, wrong path value, no body"] = {**answer, "stored": []}
            # Which refusal comes first when a command header and the path are both wrong.
            answer, correlation = await replay.send(WRONG_PATHS[family], b"", body)
            results["defects"][f"{family}: empty reason and a wrong path value"] = {**answer, "stored": await replay.stored(correlation)}
        # The receipt an agent's command leaves, for a repeat of the same command after the change.
        key_body = {"key": "replay-receipt", "label": "Replayed key"}
        answer, correlation = await replay.send(QUALIFICATION_KEYS, ACCEPTED["ascii"], key_body)
        async with factory() as db:
            record = await db.scalar(select(AgentIdempotencyRecord).where(AgentIdempotencyRecord.idempotency_key == correlation))
            results["receipt"] = {"request": {"body": key_body, "idempotency_key": correlation}, "answer": answer, "record": {
                name: getattr(record, name)
                for name in ("operation", "target_type", "target_id", "idempotency_key", "request_hash", "response_payload")}}
    return results


async def test_requests_without_the_encoded_header_are_answered_and_stored_as_before(delivery_store):  # noqa: F811
    factory, scenario, _ = delivery_store
    results = await _replay(factory, scenario)
    if RECORD:
        Path(RECORD).write_text(json.dumps(results, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        pytest.skip("recorded the replay fixture")
    recorded = json.loads(FIXTURE.read_text(encoding="utf-8"))
    for part in ("accepted", "defects"):
        assert results[part].keys() == recorded[part].keys()
    for name, answer in results["defects"].items():
        assert answer == recorded["defects"][name], name
    for name, answer in results["accepted"].items():
        before = recorded["accepted"][name]
        assert answer["status"] == before["status"], name
        assert _differences(before["body"], answer["body"]) == [], name
        records, reasons = _reason_records(answer["stored"])
        records_before, reasons_before = _reason_records(before["stored"])
        assert reasons == reasons_before, name
        assert _differences(records_before, records) == [], name
    # A command sent before the change and repeated after it has the same request hash, so it replays its receipt.
    assert results["receipt"]["record"]["request_hash"] == recorded["receipt"]["record"]["request_hash"]
