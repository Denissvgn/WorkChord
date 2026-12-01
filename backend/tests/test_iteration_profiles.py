from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys

from fastapi import FastAPI, Request
import httpx
import pytest

from app.cli.iteration_profiles import doctor, load_profiles
from app.cli.iteration_profiles import _get_json, _service_origin
from app.cli.iteration_profiles import ProfileError


def _git(path: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True, text=True).stdout.strip()


def _repo(path: Path, default: str) -> None:
    path.mkdir(parents=True)
    subprocess.run(["git", "init", "--quiet", "--initial-branch", default, str(path)], check=True)
    (path / "README.md").write_text("fixture\n")
    _git(path, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "add", "README.md")
    _git(path, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "--quiet", "-m", "fixture")
    _git(path, "update-ref", f"refs/remotes/origin/{default}", "HEAD")
    _git(path, "symbolic-ref", f"refs/remotes/origin/HEAD", f"refs/remotes/origin/{default}")
    (path / ".workchord").mkdir()
    (path / ".workchord" / "repository.toml").write_text(
        f'remote = "origin"\nremote_url = "{path}"\nbase_branch = "{default}"\nauthorized_stages = ["inspect", "plan", "execute", "verify"]\n')
    subprocess.run(["git", "-C", str(path), "remote", "add", "origin", str(path)], check=True)


def _caps(role: str, actor_id: int, profile_id: int, scope: str, key: str, alias: str, mode: str = "shadow") -> dict:
    return {
        "server_version": "1.11.0", "api_contract": "workchord-agent/v1",
        "actor": {"id": actor_id, "role": role, "profile_id": profile_id, "enabled": True,
                  "lifecycle_state": "active", "work_policy": "assigned_only", "max_parallel_work": 1,
                  "scopes": sorted({scope, "assignments:read", "events:write", "runs:write", "triage:write",
                    "verification:read", "verification:write", "work:execute"})},
        "scopes": sorted({scope, "assignments:read", "events:write", "runs:write", "triage:write",
                    "verification:read", "verification:write", "work:execute"}),
        "features": ["agent-capabilities-v1", "verification-v1", "typed-rework-recovery",
                     "actor-task-assignments", "agent-team-master-v1", "review-provenance-v1",
                     "agent-discovery-triage-v1", "atomic-renew-v1", "fenced-claims",
                     "complete-task-context", "canonical-task-brief-v1", "atomic-begin-submit",
                     "work-delivery-links-v1", "my-work-v1", "snapshot-pagination-v1", "work-etag-v1",
                     "pm-control-v1"] + (["model-aware-routing-v1"] if mode != "off" else []),
        "model_aware_routing": {"configured_mode": mode, "effective_mode": mode,
                                 "feature_advertised": mode != "off", "blocker_codes": [],
                                 "topology_readiness": {"status": "ready"}},
    }


class _Server:
    def __init__(self, capabilities: dict):
        self.capabilities = capabilities
        self.requests: list[tuple[str, str]] = []
        roster = [
            {"id": 30, "enabled": True, "lifecycle_state": "active", "role": "worker", "profile_id": 38,
             "eligible_model_bindings": [{"enabled": True, "model_catalog_key": "pi.openai.gpt-6-luna.medium",
                "model_catalog": {"enabled": True, "configured_model_alias": "gpt-6-luna@medium"}}]},
            {"id": 20, "enabled": True, "lifecycle_state": "active", "role": "verifier", "profile_id": 40,
             "profile": {"id": 40, "automation_enabled": True, "assignment_modes": ["verification"]},
             "eligible_model_bindings": [{"enabled": True, "model_catalog_key": "pi.openai.gpt-6.1-terra.medium",
                "model_catalog": {"enabled": True, "configured_model_alias": "gpt-6.1-terra@medium"}}]},
        ]
        self.app = FastAPI()

        @self.app.get("/api/agent/capabilities")
        async def capabilities(request: Request):
            key = request.headers.get("X-Agent-API-Key", "")
            self.requests.append((request.url.path, key))
            return self.capabilities.get(key, {})

        @self.app.get("/api/agent/actors")
        async def actors(request: Request):
            self.requests.append((request.url.path, request.headers.get("X-Agent-API-Key", "")))
            return roster

        self.origin = "http://127.0.0.1:8480"

    def get_json(self, _origin: str, path: str, key: str):
        async def request():
            transport = httpx.ASGITransport(app=self.app)
            async with httpx.AsyncClient(transport=transport, base_url=self.origin) as client:
                response = await client.get("/api" + path, headers={"X-Agent-API-Key": key, "Accept": "application/json"})
                response.raise_for_status()
                return response.json()
        return asyncio.run(request())

    def close(self):
        return None


def _profiles(tmp_path: Path, root: Path, server: _Server) -> tuple[dict, Path, Path]:
    instance, host = tmp_path / "instance.toml", tmp_path / "host.toml"
    instance.write_text(f'''base_url = "{server.origin}"
secret_refs = {{ worker_key = "TEST_WORKER_KEY", reviewer_key = "TEST_REVIEWER_KEY", pm_key = "TEST_PM_KEY" }}
authorized_stages = ["inspect", "plan", "execute", "verify"]
requested_stages = ["inspect", "execute", "verify"]
[worker]
secret_ref = "worker_key"
profile_id = 38
[reviewer]
secret_ref = "reviewer_key"
profile_id = 40
[routing_reader]
secret_ref = "pm_key"
[rework_route]
owner = "WorkChord administrator"
reviewer_profile_id = 40
''')
    host.write_text('''state_root = ".workchord-state"
evidence_root = ".workchord-evidence"
architecture = "any"
authorized_stages = ["inspect", "plan", "execute", "verify"]
[models.worker]
harness = "fixture"
catalog_key = "pi.openai.gpt-6-luna.medium"
alias = "gpt-6-luna@medium"
probe_argv = ["{python}", "{adapter}", "{model_alias}", "{prompt}"]
timeout_seconds = 4
[models.reviewer]
harness = "fixture"
catalog_key = "pi.openai.gpt-6.1-terra.medium"
alias = "gpt-6.1-terra@medium"
probe_argv = ["{python}", "{adapter}", "{model_alias}", "{prompt}"]
timeout_seconds = 4
''')
    env = {"TEST_WORKER_KEY": "worker-secret-fixture", "TEST_REVIEWER_KEY": "reviewer-secret-fixture",
           "TEST_PM_KEY": "pm-secret-fixture"}
    return load_profiles(root, instance, host), instance, host, env


def test_portable_two_checkouts_remote_default_and_no_wiki_hook(tmp_path: Path):
    first, second = tmp_path / "first", tmp_path / "nested" / "second"
    _repo(first, "trunk")
    second.parent.mkdir()
    subprocess.run(["git", "clone", "--quiet", "--bare", str(first), str(tmp_path / "source.git")], check=True)
    subprocess.run(["git", "clone", "--quiet", "--branch", "trunk", str(tmp_path / "source.git"), str(second)], check=True)
    _git(second, "remote", "set-url", "origin", str(first))
    _git(second, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    (second / ".workchord").mkdir()
    (second / ".workchord" / "repository.toml").write_text((first / ".workchord" / "repository.toml").read_text())
    for root in (first, second):
        row = doctor(load_profiles(root, None, None))
        assert row["repository"] == str(root.resolve())
        assert next(x for x in row["checks"] if x["check"] == "base branch")["status"] == "ready"
        assert next(x for x in row["checks"] if x["check"] == "remote default")["status"] == "ready"
        assert not any("wiki" in x["check"].lower() for x in row["checks"])
        assert row["ready"] is False  # live actors and runtime are not inferred


def test_in_process_workchord_111_shape_and_bounded_mock_model_adapter(tmp_path: Path, monkeypatch, capsys):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    server = _Server({
        "worker-secret-fixture": _caps("worker", 30, 38, "work:execute", "pi.openai.gpt-6-luna.medium", "gpt-6-luna@medium"),
        "reviewer-secret-fixture": _caps("verifier", 20, 40, "verification:write", "pi.openai.gpt-6.1-terra.medium", "gpt-6.1-terra@medium"),
    })
    try:
        _, instance, host, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        adapter = tmp_path / "adapter.py"
        nonce_log = tmp_path / "probe-prompts.txt"
        adapter.write_text(f'import json,os,sys\na=sys.argv[1]; p=sys.argv[2]\nassert "TEST_WORKER_KEY" not in os.environ and "TEST_REVIEWER_KEY" not in os.environ and "TEST_PM_KEY" not in os.environ\nassert "worker-secret-fixture" not in os.environ.values() and "reviewer-secret-fixture" not in os.environ.values() and "pm-secret-fixture" not in os.environ.values()\nassert "OPERATOR_SECRET" not in os.environ and "SAFE_MODEL_CONFIG" not in os.environ and os.environ.get("CODEX_HOME")=="/safe/config"\nopen({str(nonce_log)!r},"a").write(p+"\\n")\nprint(json.dumps({{"model_alias":a,"text":p.split("Return exactly ",1)[1].split(" and no other text",1)[0]}}))\n')
        source = host.read_text().replace('"{python}"', f'"{sys.executable}"')
        host.write_text(source.replace('"{adapter}"', f'"{adapter}"'))
        monkeypatch.setenv("CODEX_HOME", "/safe/config")
        monkeypatch.setenv("SAFE_MODEL_CONFIG", "not-forwarded")
        monkeypatch.setenv("OPERATOR_SECRET", "must-not-forward")
        profiles = load_profiles(root, instance, host)
        exit_code = __import__("app.cli.iteration_profiles", fromlist=["main"]).main(
            ["doctor", "--repository", str(root), "--instance-profile", str(instance),
             "--host-profile", str(host), "--probe-models", "--format", "json"],
            http_get=server.get_json)
        assert exit_code == 0
        cli_output = capsys.readouterr().out
        assert '"workchord": "injected test transport; not live"' in cli_output
        assert '"stage": "publish"' in cli_output and '"status": "not_requested"' in cli_output
        assert all(secret not in cli_output for secret in env.values())
        assert {path for path, _ in server.requests} == {"/api/agent/capabilities", "/api/agent/actors"}
        assert [key for path, key in server.requests if path == "/api/agent/capabilities"] == [
            "worker-secret-fixture", "reviewer-secret-fixture"]
        # The normal CLI makes fixture transport provenance visible in output.
        # capsys is used below by the dedicated adapter test.
        result = doctor(profiles, probe_models=True, http_get=server.get_json)
        assert result["interfaces"]["workchord"] == "injected test transport; not live"
        assert result["interfaces"]["model_runtime"] == "mock model harness behind bounded subprocess adapter"
        rendered = json.dumps(result)
        assert all(secret not in rendered for secret in env.values())
        assert next(row for row in result["checks"] if row["check"] == "model invocation:worker")["status"] == "ready"
        prompts = nonce_log.read_text().splitlines()
        assert len(prompts) == 4 and len(set(prompts)) == 4
        assert all("WORKCHORD_PROBE_" in prompt and "7f92c1" not in prompt for prompt in prompts)
    finally:
        server.close()


def test_wrong_live_actor_mode_and_model_alias_are_blocked_without_secret_leaks(tmp_path: Path, monkeypatch):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    invalid = _caps("worker", 30, 38, "work:execute", "wrong", "wrong")
    invalid["actor"]["id"] = 99
    invalid["model_aware_routing"]["effective_mode"] = "off"
    server = _Server({"worker-secret-fixture": invalid,
                      "reviewer-secret-fixture": _caps("worker", 20, 40, "work:execute", "x", "y")})
    try:
        profiles, _, _, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        result = doctor(profiles, probe_models=True, http_get=server.get_json)
        statuses = {row["check"]: row["status"] for row in result["checks"]}
        assert statuses["capabilities:reviewer"] == "blocked"
        assert statuses["model binding:worker"] == "blocked"
        assert statuses["rework route"] == "diagnostic"
        assert statuses["reviewer routing eligibility"] == "blocked"
        assert all(secret not in json.dumps(result) for secret in env.values())
    finally:
        server.close()


def test_probe_rejects_echo_ready_even_with_live_configured_bindings(tmp_path: Path, monkeypatch):
    # Adapter output that merely prints READY is explicitly not accepted.
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    server = _Server({"worker-secret-fixture": _caps("worker", 30, 38, "work:execute", "pi.openai.gpt-6-luna.medium", "gpt-6-luna@medium"),
                      "reviewer-secret-fixture": _caps("verifier", 20, 40, "verification:write", "pi.openai.gpt-6.1-terra.medium", "gpt-6.1-terra@medium")})
    try:
        _, instance, host, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        config = host.read_text().replace('"{python}"', '"sh"').replace('"{adapter}", "{model_alias}", "{prompt}"', '"-c", "echo READY", "{model_alias}", "{prompt}"')
        host.write_text(config)
        profiles = load_profiles(root, instance, host)
        result = doctor(profiles, probe_models=True, http_get=server.get_json)
        rows = {row["check"]: row for row in result["checks"]}
        assert rows["model binding:worker"]["status"] == "ready"
        assert rows["model invocation:worker"]["status"] == "blocked"
    finally:
        server.close()


def test_requested_plan_requires_separate_pm_write_principal_and_external_stage_is_held(tmp_path: Path, monkeypatch):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    worker = _caps("worker", 30, 38, "work:execute", "x", "y")
    reviewer = _caps("verifier", 20, 40, "verification:read", "x", "y")
    reviewer["actor"]["scopes"].remove("verification:write")
    reviewer["scopes"].remove("verification:write")
    pm = _caps("pm", 10, 10, "planning:write", "x", "y")
    server = _Server({"worker-secret-fixture": worker, "reviewer-secret-fixture": reviewer,
                      "pm-secret-fixture": pm})
    try:
        profiles, instance_path, _, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        text = instance_path.read_text().replace('requested_stages = ["inspect", "execute", "verify"]',
                                                'requested_stages = ["plan", "verify", "publish"]')
        text = text.replace('[routing_reader]', '[planning_principal]\nsecret_ref = "pm_key"\nprofile_id = 10\n[routing_reader]')
        instance_path.write_text(text)
        result = doctor(load_profiles(root, instance_path, profiles["host_file"]), http_get=server.get_json)
        rows = {row["check"]: row for row in result["checks"]}
        assert rows["stage:plan"]["status"] == "ready"
        assert rows["stage:verify"]["status"] == "blocked"
        assert "missing scopes: verification:write" in rows["stage:verify"]["reason"]
        assert rows["stage:publish"]["status"] == "blocked"
        assert "TOML declarations cannot grant" in rows["stage:publish"]["reason"]
        assert result["ready"] is False
        assert any(path == "/api/agent/capabilities" and key == env["TEST_PM_KEY"] for path, key in server.requests)
    finally:
        server.close()


def test_missing_pm_write_principal_cannot_plan_despite_worker_assignment_read(tmp_path: Path, monkeypatch):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    server = _Server({"worker-secret-fixture": _caps("worker", 30, 38, "work:execute", "x", "y"),
                      "reviewer-secret-fixture": _caps("verifier", 20, 40, "verification:write", "x", "y")})
    try:
        profiles, instance_path, _, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        text = instance_path.read_text().replace('requested_stages = ["inspect", "execute", "verify"]',
                                                'requested_stages = ["plan"]')
        instance_path.write_text(text)
        result = doctor(load_profiles(root, instance_path, profiles["host_file"]), http_get=server.get_json)
        plan = next(row for row in result["checks"] if row["check"] == "stage:plan")
        assert plan["status"] == "blocked"
        assert "planning:write" in plan["reason"]
        assert ("/api/agent/capabilities", env["TEST_WORKER_KEY"]) in server.requests
        assert not any(path == "/api/agent/capabilities" and key == env["TEST_PM_KEY"]
                       for path, key in server.requests)
    finally:
        server.close()


def test_assigned_role_contract_missing_features_holds_requested_stages(tmp_path: Path, monkeypatch):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    worker = _caps("worker", 30, 38, "work:execute", "x", "y")
    reviewer = _caps("verifier", 20, 40, "verification:write", "x", "y")
    worker["features"].remove("actor-task-assignments")
    reviewer["features"].remove("review-provenance-v1")
    server = _Server({"worker-secret-fixture": worker, "reviewer-secret-fixture": reviewer})
    try:
        profiles, _, _, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        result = doctor(profiles, http_get=server.get_json)
        rows = {row["check"]: row for row in result["checks"]}
        assert rows["stage:inspect"]["status"] == "blocked"
        assert "missing features: actor-task-assignments" in rows["stage:inspect"]["reason"]
        assert rows["stage:execute"]["status"] == "blocked"
        assert "missing features: actor-task-assignments" in rows["stage:execute"]["reason"]
        assert rows["stage:verify"]["status"] == "blocked"
        assert "missing features: review-provenance-v1" in rows["stage:verify"]["reason"]
        assert "missing features:" not in rows["stage:execute"]["reason"].replace(
            "missing features: actor-task-assignments", "")
        assert rows["stage:execute"]["owner"] == "WorkChord administrator"
        assert rows["stage:verify"]["owner"] == "WorkChord administrator"
    finally:
        server.close()


@pytest.mark.parametrize("role,mutation", [
    ("reviewer", lambda record: record.update(actor=None)),
    ("reviewer", lambda record: record.update(actor="invalid")),
    ("worker", lambda record: record.update(actor=None)),
    ("worker", lambda record: record.update(features=["valid", None])),
    ("worker", lambda record: record.update(scopes="invalid")),
])
def test_normal_doctor_cli_blocks_malformed_capability_records_safely(
        tmp_path: Path, monkeypatch, capsys, role: str, mutation):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    worker = _caps("worker", 30, 38, "work:execute", "x", "y")
    reviewer = _caps("verifier", 20, 40, "verification:write", "x", "y")
    mutation(worker if role == "worker" else reviewer)
    server = _Server({"worker-secret-fixture": worker, "reviewer-secret-fixture": reviewer})
    try:
        _, instance, host, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        cli = __import__("app.cli.iteration_profiles", fromlist=["main"])
        exit_code = cli.main(["doctor", "--repository", str(root), "--instance-profile", str(instance),
                              "--host-profile", str(host), "--format", "json"],
                             http_get=server.get_json)
        assert exit_code == 1
        output = capsys.readouterr().out
        payload = json.loads(output)
        rows = {row["check"]: row for row in payload["checks"]}
        assert rows[f"capabilities:{role}"]["status"] == "blocked"
        assert "owner:" in rows[f"capabilities:{role}"]["reason"]
        assert rows[f"stage:{'verify' if role == 'reviewer' else 'execute'}"]["status"] == "blocked"
        assert all(secret not in output for secret in env.values())
    finally:
        server.close()


def test_planning_principal_contract_features_and_profile_are_required(tmp_path: Path, monkeypatch):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    worker = _caps("worker", 30, 38, "work:execute", "x", "y")
    reviewer = _caps("verifier", 20, 40, "verification:write", "x", "y")
    bad_pm = _caps("pm", 10, 10, "planning:write", "x", "y")
    server = _Server({"worker-secret-fixture": worker, "reviewer-secret-fixture": reviewer,
                      "pm-secret-fixture": bad_pm})
    try:
        profiles, instance_path, _, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        instance_path.write_text(instance_path.read_text().replace(
            'requested_stages = ["inspect", "execute", "verify"]',
            'requested_stages = ["plan"]'))
        instance_path.write_text(instance_path.read_text().replace(
            '[routing_reader]', '[planning_principal]\nsecret_ref = "pm_key"\nprofile_id = 10\n[routing_reader]'))

        for mutate in (
            lambda facts: facts.update(api_contract="other/v1"),
            lambda facts: facts["features"].remove("pm-control-v1"),
            lambda facts: facts["actor"].update(profile_id=11),
        ):
            candidate = json.loads(json.dumps(bad_pm))
            mutate(candidate)
            server.capabilities["pm-secret-fixture"] = candidate
            result = doctor(load_profiles(root, instance_path, profiles["host_file"]), http_get=server.get_json)
            plan = next(row for row in result["checks"] if row["check"] == "stage:plan")
            assert plan["status"] == "blocked"
            assert ("API contract" in plan["reason"] or "missing features: pm-control-v1" in plan["reason"]
                    or "configured profile/actor identity" in plan["reason"])
            assert plan["owner"] == "WorkChord administrator"
        assert ("/api/agent/capabilities", env["TEST_PM_KEY"]) in server.requests
    finally:
        server.close()


@pytest.mark.parametrize("actor_value", [None, "invalid", {"role": "pm", "scopes": "invalid"}])
def test_normal_doctor_cli_blocks_malformed_planning_actor(tmp_path: Path, monkeypatch, capsys, actor_value):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    worker = _caps("worker", 30, 38, "work:execute", "x", "y")
    reviewer = _caps("verifier", 20, 40, "verification:write", "x", "y")
    pm = _caps("pm", 10, 10, "planning:write", "x", "y")
    pm["actor"] = actor_value
    server = _Server({"worker-secret-fixture": worker, "reviewer-secret-fixture": reviewer,
                      "pm-secret-fixture": pm})
    try:
        _, instance_path, host_path, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        instance_path.write_text(instance_path.read_text().replace(
            'requested_stages = ["inspect", "execute", "verify"]', 'requested_stages = ["plan"]'))
        instance_path.write_text(instance_path.read_text().replace(
            '[routing_reader]', '[planning_principal]\nsecret_ref = "pm_key"\nprofile_id = 10\n[routing_reader]'))
        cli = __import__("app.cli.iteration_profiles", fromlist=["main"])
        exit_code = cli.main(["doctor", "--repository", str(root), "--instance-profile", str(instance_path),
                              "--host-profile", str(host_path), "--format", "json"], http_get=server.get_json)
        assert exit_code == 1
        output = capsys.readouterr().out
        payload = json.loads(output)
        plan = next(row for row in payload["checks"] if row["check"] == "stage:plan")
        assert plan["status"] == "blocked"
        assert plan["owner"] == "WorkChord administrator"
        assert "actor role/status" in plan["reason"]
        assert all(secret not in output for secret in env.values())
    finally:
        server.close()


def test_normal_doctor_cli_accepts_healthy_planning_capabilities(tmp_path: Path, monkeypatch, capsys):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    worker = _caps("worker", 30, 38, "work:execute", "x", "y")
    reviewer = _caps("verifier", 20, 40, "verification:write", "x", "y")
    pm = _caps("pm", 10, 10, "planning:write", "x", "y")
    server = _Server({"worker-secret-fixture": worker, "reviewer-secret-fixture": reviewer,
                      "pm-secret-fixture": pm})
    try:
        _, instance_path, host_path, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        instance_path.write_text(instance_path.read_text().replace(
            'requested_stages = ["inspect", "execute", "verify"]', 'requested_stages = ["plan"]'))
        instance_path.write_text(instance_path.read_text().replace(
            '[routing_reader]', '[planning_principal]\nsecret_ref = "pm_key"\nprofile_id = 10\n[routing_reader]'))
        cli = __import__("app.cli.iteration_profiles", fromlist=["main"])
        exit_code = cli.main(["doctor", "--repository", str(root), "--instance-profile", str(instance_path),
                              "--host-profile", str(host_path), "--format", "json"], http_get=server.get_json)
        assert exit_code == 0
        payload = json.loads(capsys.readouterr().out)
        plan = next(row for row in payload["checks"] if row["check"] == "stage:plan")
        assert plan["status"] == "ready"
        assert plan["owner"] == "PM"
    finally:
        server.close()


def test_primary_iteration_command_routes_doctor_and_keeps_pm_null_diagnostic(tmp_path: Path, monkeypatch, capsys):
    from app.cli.iteration_publish import main as iteration_main

    root = tmp_path / "checkout"
    _repo(root, "trunk")
    worker = _caps("worker", 30, 38, "work:execute", "x", "y")
    reviewer = _caps("verifier", 20, 40, "verification:write", "x", "y")
    server = _Server({"worker-secret-fixture": worker, "reviewer-secret-fixture": reviewer,
                      "pm-secret-fixture": {"actor": None}})
    try:
        _, instance_path, host_path, env = _profiles(tmp_path, root, server)
        instance_path.write_text(instance_path.read_text().replace(
            'requested_stages = ["inspect", "execute", "verify"]', 'requested_stages = ["plan"]'))
        instance_path.write_text(instance_path.read_text().replace(
            '[routing_reader]', '[planning_principal]\nsecret_ref = "pm_key"\nprofile_id = 10\n[routing_reader]'))
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        status = iteration_main(["doctor", "--repository", str(root), "--instance-profile", str(instance_path),
                                 "--host-profile", str(host_path), "--format", "json"],
                               doctor_http_get=server.get_json)
        assert status == 1
        payload = json.loads(capsys.readouterr().out)
        plan = next(row for row in payload["checks"] if row["check"] == "stage:plan")
        assert plan["status"] == "blocked"
        assert plan["owner"] == "WorkChord administrator"
        assert "actor role/status" in plan["reason"]
        assert ("/api/agent/capabilities", env["TEST_PM_KEY"]) in server.requests
        assert all(secret not in json.dumps(payload) for secret in env.values())
    finally:
        server.close()


def test_installed_iteration_entrypoint_exposes_doctor(tmp_path: Path):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    command = Path(sys.executable).with_name("workchord-iteration")
    result = subprocess.run([str(command), "doctor", "--repository", str(root), "--format", "json"],
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["repository"] == str(root.resolve())
    assert any(row["check"] == "capabilities:worker" for row in payload["checks"])
    assert "invalid choice" not in result.stderr


def test_unconfigured_profile_reports_each_owner_and_missing_evidence_root(tmp_path: Path):
    root = tmp_path / "plain-checkout"
    root.mkdir()
    subprocess.run(["git", "init", "--quiet", str(root)], check=True)
    report = doctor(load_profiles(root, None, None))
    rows = {row["check"]: row for row in report["checks"]}
    for check in ("repository", "state", "evidence", "architecture"):
        assert rows[check]["status"] == "blocked", check
        assert rows[check]["owner"], check
    for check in ("capabilities:worker", "capabilities:reviewer", "reviewer routing eligibility",
                  "model binding:worker", "model invocation:worker"):
        assert rows[check]["status"] == "diagnostic", check
        assert rows[check]["owner"], check


def test_origin_policy_allows_approved_loopback_and_remote_tls_only():
    for origin in ("http://127.0.0.1:8480", "http://localhost:8480", "https://workchord.example"):
        assert _service_origin(origin)
    for origin in ("http://workchord.example", "http://127.0.0.1.evil:8480",
                   "https://user:pass@workchord.example", "https://workchord.example/api",
                   "https://workchord.example?token=x", "https://workchord.example#frag"):
        assert not _service_origin(origin), origin
    try:
        _get_json("http://workchord.example", "/agent/capabilities", "secret")
    except ProfileError as exc:
        assert "without credentials" in str(exc)
    else:
        raise AssertionError("remote plaintext origin must be rejected before request")


def test_role_origin_override_cannot_receive_role_secret_on_another_origin(tmp_path: Path, monkeypatch):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    server = _Server({})
    try:
        profiles, instance_path, _, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        instance_path.write_text(instance_path.read_text().replace('[reviewer]', '[reviewer]\nbase_url = "https://other.example"'))
        profiles = load_profiles(root, instance_path, profiles["host_file"])
        result = doctor(profiles, http_get=server.get_json)
        reviewer = next(row for row in result["checks"] if row["check"] == "capabilities:reviewer")
        assert reviewer["status"] == "blocked"
        assert not any(key == env["TEST_REVIEWER_KEY"] for _, key in server.requests)
    finally:
        server.close()


def test_pm_roster_failure_never_qualifies_reviewer(tmp_path: Path, monkeypatch):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    server = _Server({"worker-secret-fixture": _caps("worker", 30, 38, "work:execute", "x", "y"),
                      "reviewer-secret-fixture": _caps("verifier", 20, 40, "verification:write", "x", "y")})
    def fail_roster(origin, path, key):
        if path == "/agent/actors":
            raise ProfileError("unavailable")
        return server.get_json(origin, path, key)
    try:
        profiles, _, _, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        result = doctor(profiles, http_get=fail_roster)
        row = next(row for row in result["checks"] if row["check"] == "reviewer routing eligibility")
        assert row["status"] == "blocked"
        assert "unobserved" in row["reason"]
    finally:
        server.close()


def test_skipped_pm_roster_reads_never_qualify_reviewer(tmp_path: Path, monkeypatch):
    for skipped in ("missing-secret", "disallowed-origin"):
        root = tmp_path / skipped
        _repo(root, "trunk")
        server = _Server({"worker-secret-fixture": _caps("worker", 30, 38, "work:execute", "x", "y"),
                          "reviewer-secret-fixture": _caps("verifier", 20, 40, "verification:write", "x", "y")})
        profiles, instance_path, host_path, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        raw = instance_path.read_text()
        if skipped == "missing-secret":
            raw = raw.replace('secret_refs = { worker_key = "TEST_WORKER_KEY", reviewer_key = "TEST_REVIEWER_KEY", pm_key = "TEST_PM_KEY" }',
                              'secret_refs = { worker_key = "TEST_WORKER_KEY", reviewer_key = "TEST_REVIEWER_KEY" }')
        else:
            raw = raw.replace('[routing_reader]', '[routing_reader]\nbase_url = "https://unapproved.example"')
        instance_path.write_text(raw)
        profiles = load_profiles(root, instance_path, host_path)
        result = doctor(profiles, http_get=server.get_json)
        eligibility = next(row for row in result["checks"] if row["check"] == "reviewer routing eligibility")
        assert eligibility["status"] == "blocked"
        assert "unobserved" in eligibility["reason"]
        assert not any(path == "/api/agent/actors" for path, _ in server.requests)
        server.close()


def test_stage_authorization_intersects_profiles_and_never_grants_external_stages(tmp_path: Path):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    server = _Server({})
    try:
        profiles, instance_path, host_path, _ = _profiles(tmp_path, root, server)
        host_path.write_text(host_path.read_text().replace('authorized_stages = ["inspect", "plan", "execute", "verify"]',
                                                           'authorized_stages = ["inspect", "execute", "publish", "merge", "deploy"]'))
        instance_path.write_text(instance_path.read_text().replace(
            'requested_stages = ["inspect", "execute", "verify"]',
            'requested_stages = ["plan", "verify", "publish", "merge", "deploy"]'))
        # Repository profile authorizes inspect/plan/execute/verify. The
        # host mismatch blocks plan/verify; publish/merge/deploy stay blocked.
        profiles = load_profiles(root, instance_path, host_path)
        result = doctor(profiles, http_get=server.get_json)
        stages = {row["stage"]: row for row in result["stages"]}
        assert stages["inspect"]["status"] == "not_requested"
        assert "not authorized in every" in stages["plan"]["reason"]
        assert "not authorized in every" in stages["verify"]["reason"]
        for stage in ("publish", "merge", "deploy"):
            assert stages[stage]["status"] == "blocked"
            assert "cannot be verified" in stages[stage]["reason"] or "cannot grant" in stages[stage]["reason"]
    finally:
        server.close()


def test_effective_routing_modes_report_preview_and_dispatch_limits(tmp_path: Path, monkeypatch):
    root = tmp_path / "checkout"
    _repo(root, "trunk")
    for mode, expected in (("off", "unavailable in effective Off"),
                           ("shadow", "automatic model-aware dispatch is held in Shadow"),
                           ("enforced", "enforced model-aware dispatch is available")):
        server = _Server({"worker-secret-fixture": _caps("worker", 30, 38, "work:execute", "x", "y", mode),
                          "reviewer-secret-fixture": _caps("verifier", 20, 40, "verification:write", "x", "y", mode)})
        profiles, _, _, env = _profiles(tmp_path, root, server)
        for name, value in env.items():
            monkeypatch.setenv(name, value)
        result = doctor(profiles, http_get=server.get_json)
        route = next(row for row in result["checks"] if row["check"] == "rework route")
        assert expected in route["reason"]
        server.close()
