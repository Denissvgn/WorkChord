"""A small frozen candidate and a WorkChord stand-in for the advisory commands.

The stand-in answers the few routes those commands use, in this process through
a mock transport or to other processes over a loopback port. What the real
server does with the same requests is tested on its routes.
"""

from contextlib import contextmanager
from copy import deepcopy
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
from urllib.parse import parse_qs, urlsplit

import httpx

from app.schemas.agent import TaskEventCreate
from tests.support.host_names import CHECKOUT, REVIEWS, STATE


ORIGIN = "http://workchord.example/api"
ADMIN, WORKER, REVIEWER, SECOND = "coordinator-key", "worker-key", "reviewer-key", "second-key"
CLI = Path(sys.executable).with_name("workchord-iteration")
CRITERION = {"id": "limits", "revision": 1}


def git(root, *args):
    return subprocess.check_output(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                                    "-c", "commit.gpgsign=false", "-C", str(root), *args], text=True).strip()


def commit(root, message, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    git(root, "add", ".")
    git(root, "commit", "--allow-empty", "-qm", message)
    return git(root, "rev-parse", "HEAD")


def words(length):
    """Ordinary text. The search for credentials needs seconds for one endless word of this size."""
    return ("word " * length)[:length]


def longest_observed(path, text=words):
    """The longest observed text with which this saved answer could still be noted.

    Only the size is worked out here. A test then runs the command on both sides of it.
    """
    from app.cli.iteration_advisory import AdvisoryHold, _require_notable

    answer = json.loads(path.read_text())
    accepted, refused = 0, 32_768
    while refused - accepted > 1:
        middle = (accepted + refused) // 2
        answer["assessment"]["findings"][0]["observed"] = text(middle)
        try:
            _require_notable(answer)
            accepted = middle
        except AdvisoryHold:
            refused = middle
    return accepted


def finding(name="F1", **changes):
    return {"id": name, "kind": "blocking", "criterion": CRITERION, "statement": "Attempts of one watch reset another",
            "reproduction": "python -m pytest tests/test_watch.py -k alternating", "expected": "Polling stops",
            "observed": "Polling goes on", **changes}


def model(alias="reviewer@high", *, tools=("host-shell",), publisher="reviews"):
    return {"tool_tags": list(tools), "model_catalog": {"configured_model_alias": alias, "publisher_key": publisher}}


def person(actor, role, profile, **changes):
    return {"id": actor, "role": role, "enabled": True, "lifecycle_state": "active", "profile_id": profile,
            "project_access": True, "eligible_model_bindings": [model()],
            "profile": {"skills": [{"skill_key": "backend-python", "level": 4}]}, **changes}


class WorkChord:
    def __init__(self):
        self.keys = {WORKER: 5, REVIEWER: 8, SECOND: 9}
        self.task = {"id": 41, "title": "Stop polling at the limit", "version": 12, "status": "active", "project_id": 7,
                     "iteration_id": 9, "brief_revision": 2, "artifact_revision": 1, "external_links": [],
                     "brief": {"goal": "Respect limits", "scope": "The watch loop", "exclusions": "No other service",
                               "acceptance_criteria": [{**CRITERION, "text": "Polling stops", "verification": "Alternate"}]}}
        self.strict = False
        self.runs = [{"id": 33, "actor_id": 5, "assignment_id": 22, "status": "running",
                      "harness_sessions": [{"kind": "codex", "session_id": "session-of-the-worker"}]}]
        self.assignments = [{"id": 22, "actor_id": 5, "task_id": 41, "state": "accepted", "purpose": "execution"}]
        self.roster = {row["id"]: row for row in (
            person(4, "pm", 24), person(5, "worker", 25, eligible_model_bindings=[model("worker@high", publisher="work")]),
            person(8, "verifier", 28), person(9, "verifier", 29))}
        self.timeline, self.receipts, self.requests = [], {}, []
        self.claimed, self.assigned, self.lose_reply = True, 5, False

    def answer(self, method, path, query, headers, body):
        headers = {key.lower(): value for key, value in headers.items()}
        self.requests.append((method, path))
        route = path.removeprefix("/api/")
        if headers.get("x-admin-api-key") == ADMIN:
            page = {"has_more": False, "next_cursor": None}
            return 200, {
                "tasks/41": self.task, "projects/7": {"id": 7, "require_different_review_publisher": self.strict},
                "tasks/41/timeline/page": {"task_id": 41, "items": self.timeline[::-1], **page},
                "agent/assignments/page": {"items": self.assignments, **page},
                "agent/runs": self.runs, "agent/actors": list(self.roster.values()),
            }[route]
        actor = self.keys.get(headers.get("x-agent-api-key"))
        if actor is None:
            return 401, {"detail": "Unknown key"}
        if route == "agent/capabilities":
            scopes = {"verifier": ["verification:read", "verification:write"], "worker": ["work:execute", "events:write"]}
            return 200, {"actor": self.roster[actor], "scopes": scopes.get(self.roster[actor]["role"], [])}
        if route == "agent/tasks/41/context":
            if actor != self.assigned:
                return 403, {"detail": {"code": "agent_permission_denied"}}
            return 200, {"task": self.task, "timeline": self.timeline}
        if route == "agent/me/claims":
            return 200, [{"task_id": 41, "claim_id": "c" * 32, "claim_generation": 3}] if self.claimed else []
        assert (method, route) == ("POST", "agent/tasks/41/events"), (method, route)
        return self._append(actor, headers["idempotency-key"], json.loads(body))

    def _append(self, actor, key, sent):
        if (actor, key) not in self.receipts:
            if not self.claimed:
                return 409, {"detail": "Claim fence is missing"}
            try:
                TaskEventCreate.model_validate(sent)
            except ValueError as exc:
                return 422, {"detail": str(exc)}
            self.receipts[actor, key] = len(self.receipts) + 1
            self.timeline.append({"item_type": "task_event", "title": sent["event_type"], "actor_type": "agent",
                                  "actor_id": actor, "payload": {**sent["payload"], "source": "agent_rest"}})
        if self.lose_reply:
            self.lose_reply = False
            raise httpx.ReadTimeout("Lost reply")
        return 200, {"id": self.receipts[actor, key]}

    def notes(self):
        return [item["payload"]["advisory"] for item in self.timeline if item["title"] == "agent.checkpoint"]


class Delivery:
    """One candidate with its operator files; ``cli`` runs the command as one of the four processes."""

    def __init__(self, tmp, monkeypatch):
        self.monkeypatch, self.server = monkeypatch, WorkChord()
        self.root, self.state, self.reviews = tmp / CHECKOUT, tmp / STATE, tmp / REVIEWS
        for directory in (self.root, self.state, self.reviews):
            directory.mkdir()
        source = Path(__file__).resolve().parents[3]
        for name in (".github/workflows/ci.yml", ".github/workflows/client-baseline.yml", "backend/app/ci_scope.py"):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, self.root / name)
        git(self.root, "init", "-qb", "trunk")
        git(self.root, "remote", "add", "origin", "https://github.com/acme/demo.git")
        self.base = self.target = commit(self.root, "base", {
            "config/model-aware-routing-closeout.json": "{}", "contract": "1", "src/watch": "old"})
        git(self.root, "switch", "--no-track", "-qc", "feature", "trunk")
        self.head = commit(self.root, "candidate", {"src/watch": "new"})
        self.journal, self.packet = self.state / "41.advisory.json", self.state / "packet.json"
        self.origin, self.corrections = ORIGIN, 0
        from app.cli import iteration_publish

        monkeypatch.setattr(iteration_publish.GitHubCli, "current_base", lambda _client, repository, branch: self.target)
        monkeypatch.setattr(httpx, "Client", partial(httpx.Client, transport=httpx.MockTransport(self._mock)))
        monkeypatch.delenv("WORKCHORD_API_PREFIX", raising=False)

    def _mock(self, request):
        status, value = self.server.answer(request.method, request.url.path, dict(request.url.params), request.headers,
                                           request.read())
        return httpx.Response(status, json=deepcopy(value), request=request)

    # -- the operator's inputs -------------------------------------------------------------------

    def plan(self, **changes):
        check = {"id": "watch", "command": "pytest tests/test_watch.py", "head": self.head, "base_head": self.base,
                 "result": "passed"}
        value = {"allowed_paths": ["src"], "contracts": {"contract": "unchanged"}, "checks": [check],
                 "required_tools": ["host-shell"], "required_skills": {"backend-python": 3}, **changes}
        path = self.state / "plan.json"
        path.write_text(json.dumps(value))
        return path

    def request_arguments(self, **plan):
        return ["advisory", "request", "--journal", self.journal, "--packet", self.packet, "--plan", self.plan(**plan),
                "--task-id", 41, *self.target_arguments()]

    def target_arguments(self):
        return ["--repository-root", self.root, "--head", self.head, "--base", self.base,
                "--target-repository", "acme/demo", "--target-branch", "trunk", "--remote", "origin"]

    def answer_arguments(self, name="first", *, findings=(), session=None, harness="claude-code", packet=None, root=None,
                         observed_model="reviewer@high", **assessment):
        value = {"observed_model": observed_model, "checked": "Read the diff and ran the watch loop", "findings": list(findings),
                 "earlier_findings": [], "missing_evidence": [], **assessment}
        path = self.reviews / f"{name}-assessment.json"
        path.write_text(json.dumps(value))
        return ["advisory", "answer", "--packet", packet or self.packet, "--answer", self.reviews / f"{name}.json",
                "--assessment", path, "--repository-root", root or self.root, "--harness", harness,
                *(["--session", session] if session else [])]

    def accept_arguments(self, name="first"):
        return ["advisory", "accept", "--journal", self.journal, "--answer", self.reviews / f"{name}.json"]

    def proceed_arguments(self, reason="No reviewer is free this week"):
        return ["advisory", "accept", "--journal", self.journal, "--proceed-without", reason, "--head", self.head,
                "--base", self.base]

    # -- running the command -----------------------------------------------------------------------

    @staticmethod
    def environment(key, origin):
        role = "WORKCHORD_ADMIN_API_KEY" if key == ADMIN else "AGENT_API_KEY"
        return {"WORKCHORD_BASE_URL": origin, role: key} if key else {}

    def cli(self, arguments, key=ADMIN):
        from app.cli import iteration_publish

        with self.monkeypatch.context() as patch:
            for name in ("WORKCHORD_BASE_URL", "WORKCHORD_ADMIN_API_KEY", "AGENT_API_KEY"):
                patch.delenv(name, raising=False)
            for name, value in self.environment(key, self.origin).items():
                patch.setenv(name, value)
            return iteration_publish.main([str(argument) for argument in arguments])

    def expect(self, code, arguments, key=ADMIN):
        exited = self.cli(arguments, key)
        assert exited == code, f"{' '.join(map(str, arguments[:2]))} exited with {exited} instead of {code}"

    def ask(self, code=0, **plan):
        self.expect(code, self.request_arguments(**plan))

    def reply(self, name="first", key=REVIEWER, code=0, **answer):
        self.expect(code, self.answer_arguments(name, **answer), key)

    def accept(self, name="first", code=0):
        self.expect(code, self.accept_arguments(name))

    def note(self, key=WORKER, code=0):
        self.expect(code, ["advisory", "note", "--journal", self.journal], key)

    def gate(self, code=0):
        self.expect(code, ["ci-contract", *self.target_arguments(), "--advisory", self.journal])

    def record(self):
        return json.loads(self.journal.read_text())

    def correct(self):
        """A new candidate commit on the same base, also when the same head is corrected twice within one second."""
        self.corrections += 1
        self.head = commit(self.root, "corrected", {"src/watch": f"correction {self.corrections} after {self.head}"})
        return self.head

    def return_to(self, head):
        """An exact earlier candidate on the same base."""
        git(self.root, "checkout", "-q", head)
        self.head = head

    # -- separate processes ------------------------------------------------------------------------

    @contextmanager
    def processes(self, tmp):
        """Serve the stand-in on a loopback port and yield a function that starts the installed command."""
        server, lock, target = self.server, threading.Lock(), self.target

        class Handler(BaseHTTPRequestHandler):
            def answer(self):
                url = urlsplit(self.path)
                body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                with lock:
                    status, value = server.answer(self.command, url.path, parse_qs(url.query), dict(self.headers), body)
                    content = json.dumps(value).encode()
                self.send_response(status)
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)

            do_GET = do_POST = answer

            def log_message(self, *_):
                pass

        tools = tmp / "tools"
        tools.mkdir()
        (tools / "gh").write_text(f"#!/bin/sh\necho '{json.dumps({'object': {'sha': target}})}'\n")
        (tools / "gh").chmod(0o755)
        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as listener:
            threading.Thread(target=listener.serve_forever, daemon=True).start()
            origin = f"http://127.0.0.1:{listener.server_port}/api"

            def start(arguments, key=ADMIN):
                clean = {name: value for name, value in os.environ.items() if not name.startswith(("WORKCHORD_", "AGENT_"))}
                path = f"{tools}{os.pathsep}{os.environ['PATH']}"
                return subprocess.Popen([str(CLI), *map(str, arguments)], text=True, stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE, env={**clean, "PATH": path, **self.environment(key, origin)})
            try:
                yield start
            finally:
                listener.shutdown()
