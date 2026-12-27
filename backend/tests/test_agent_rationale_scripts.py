"""The two operator scripts that send ``--rationale`` carry it whole, whatever its letters.

Each script runs as a command against a local listener that keeps what it sent. The kept request is then given to the
application, so the check covers the bytes on the wire and the reason the server stores.
"""

from __future__ import annotations

import base64
import importlib.util
import json
import os
import subprocess
import sys
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import ModuleType

import httpx
import pytest
from sqlalchemy import select

from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor, AgentTeamApplyRun, TaskEvent
from app.services.agent_service import hash_api_key
from app.utils.agent_rationale import decode_agent_rationale
from tests.test_agent_rationale_replay import _apply_request
from tests.test_agent_team_setup import example_payload
from tests.test_agent_team_setup_stored_contract import store_team
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)

ROOT = Path(__file__).resolve().parents[2]
SETUP = ROOT / "scripts" / "api_keys" / "setup_agent_team.py"
CARDS = ROOT / "scripts" / "model_cards" / "explorer_cards.py"
KEY = "rationale-script-operator-key"
ADMIN = "rationale-script-admin-key"
ENCODED = "X-Agent-Rationale-Base64"
# Accepted by the server: encoded, and sent as before.
RUSSIAN = "Загрузили карточки «из обозревателя» — проверено 👍"
ASCII = "Load the reviewed cards, 100% of them."


def _script(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("path", [SETUP, CARDS], ids=["setup_agent_team", "explorer_cards"])
@pytest.mark.parametrize("reason", [
    "", "a", ASCII, "  spaces at both ends  ", "~", "Café décidé", "«quotes»", RUSSIAN, "a\tb", "line\r\nbreak",
    "  пробелы по краям  ", "🚀" * 2000, "nul\x00byte", "del\x7f",
])
def test_each_script_and_the_server_agree_on_every_character(path, reason):
    headers = _script(path).reason_headers(reason)
    if all(" " <= character <= "~" for character in reason):
        assert headers == {"X-Agent-Rationale": reason}
        return
    assert headers.keys() == {"X-Agent-Rationale", ENCODED} and headers["X-Agent-Rationale"] == ""
    assert decode_agent_rationale(headers[ENCODED]) == reason


class Listener:
    """A local HTTP server that keeps each request and answers the next canned body."""

    def __init__(self, answers: list[dict]) -> None:
        self.requests: list[tuple[str, list[tuple[str, str]], bytes]] = []
        listener = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802 - the name http.server calls
                body = self.rfile.read(int(self.headers["Content-Length"]))
                listener.requests.append((self.path, list(self.headers.items()), body))
                answer = json.dumps(answers[len(listener.requests) - 1]).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(answer)))
                self.end_headers()
                self.wfile.write(answer)

            def log_message(self, *args) -> None:
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def __enter__(self) -> "Listener":
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *args) -> None:
        self.server.shutdown()
        self.server.server_close()

    def header(self, index: int, name: str) -> str | None:
        return next((value for key, value in self.requests[index][1] if key.lower() == name.lower()), None)


def _run(script: Path, *arguments: str | bytes, **environment: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(script), *arguments], capture_output=True, text=True, timeout=120,
                          env={**os.environ, **environment})


async def _send_to_application(listener: Listener, index: int) -> httpx.Response:
    """Give the application the request a script sent, header for header."""
    path, headers, body = listener.requests[index]
    skipped = {"host", "content-length", "connection", "accept-encoding", "user-agent"}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as http:
        return await http.post(path, content=body, headers=[
            (name, value.encode("latin-1")) for name, value in headers if name.lower() not in skipped])


@pytest.mark.allow_network
@pytest.mark.parametrize("reason", [RUSSIAN, ASCII], ids=["Russian", "printable ASCII"])
async def test_the_card_import_stores_the_reason_of_the_command_line(delivery_store, tmp_path, reason):  # noqa: F811
    factory = delivery_store[0]
    async with factory() as db:
        db.add(AgentActor(name="card-author", display_name="Card author", role="pm", api_key_hash=hash_api_key(KEY),
                          scopes='["catalog:write", "planning:read"]'))
        await db.commit()
    cards = tmp_path / "cards.json"
    cards.write_text(json.dumps({"cards": [{"key": "fixture-card", "name": "Fixture card", "provider": "fixture"}]}))
    report = {"dry_run": True, "created": [], "updated": [], "unchanged": [], "refused": []}
    with Listener([report, {**report, "dry_run": False}]) as listener:
        done = _run(CARDS, "import", "--cards", str(cards), "--base-url", listener.url, "--apply", "--rationale", reason,
                    WORKCHORD_AGENT_API_KEY=KEY)
    assert done.returncode == 0, done.stderr
    assert len(listener.requests) == 2
    plain = reason if reason == ASCII else ""
    assert [listener.header(i, "X-Agent-Rationale") for i in range(2)] == [plain, plain]
    assert (listener.header(1, ENCODED) is None) == (reason == ASCII)
    applied = await _send_to_application(listener, 1)
    assert applied.status_code == 200, applied.text
    async with factory() as db:
        events = await db.scalars(select(TaskEvent).where(TaskEvent.event_type == "agent.model_card_changed"))
        assert [json.loads(event.payload)["rationale"] for event in events] == [reason]


@pytest.mark.allow_network
@pytest.mark.usefixtures("deployed_agent_skill_release")
@pytest.mark.parametrize("reason", [RUSSIAN, ASCII, "  По краям пробелы  ", b"\xff broken"],
                         ids=["Russian", "printable ASCII", "outer spaces", "bytes that are not UTF-8"])
async def test_the_team_apply_stores_the_reason_of_the_command_line(
        delivery_store, tmp_path, monkeypatch, reason):  # noqa: F811
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", ADMIN)
    get_settings.cache_clear()
    factory = delivery_store[0]
    async with factory() as db:
        await store_team(db, example_payload(), key="script-team")

    class Operator:
        def __init__(self, http):
            self.http = http

        async def get(self, path, *, headers, **kwargs):
            return await self.http.get(path, headers={"X-Admin-API-Key": ADMIN}, **kwargs)

        async def post(self, path, *, headers, **kwargs):
            return await self.http.post(path, headers={"X-Admin-API-Key": ADMIN}, **kwargs)

    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as http:
        points = await Operator(http).get("/api/agent/team-setup/starting-points", headers={},
                                          params={"topology_key": example_payload()["topology_key"]})
        assert points.status_code == 200, points.text
        request = await _apply_request(Operator(http), points.json())
    manifest, plan = tmp_path / "manifest.json", tmp_path / "plan.json"
    manifest.write_text(json.dumps(request["manifest"]))
    plan.write_text(json.dumps({"expected_topology_revision": request["expected_topology_revision"],
                                "plan_digest": request["plan_digest"], "actions": [
                                    {"action_id": action} for action in request["approved_action_ids"]]}))
    approvals = [word for action in request["approved_action_ids"] for word in ("--approve", action)]
    confirmations = [word for action in request["confirmed_action_ids"] for word in ("--confirm", action)]
    with Listener([{}]) as listener:
        done = _run(SETUP, "--base-url", listener.url, "--admin-key", ADMIN, "apply", str(manifest), "--plan", str(plan),
                    *approvals, *confirmations, "--correlation-id", "script-apply", "--idempotency-key", "script-apply",
                    "--rationale", reason)
    assert done.returncode == 0, done.stderr
    assert (listener.header(0, ENCODED) is None) == (reason == ASCII)
    if isinstance(reason, bytes):
        value = listener.header(0, ENCODED)
        assert base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)) == reason
    applied = await _send_to_application(listener, 0)
    async with factory() as db:
        stored = list(await db.scalars(select(AgentTeamApplyRun.rationale).where(
            AgentTeamApplyRun.correlation_id == "script-apply")))
    if reason in (RUSSIAN, ASCII):
        assert applied.status_code == 200, applied.text
        assert stored == [reason]
    else:
        # The script changes no character; the server answers what it does not accept.
        assert applied.status_code == 400, applied.text
        code = applied.json()["detail"]["code"]
        assert code == ("agent_rationale_malformed" if isinstance(reason, bytes) else "agent_validation_error")
        assert stored == []
