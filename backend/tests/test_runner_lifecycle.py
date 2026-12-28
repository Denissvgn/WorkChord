"""The shared runner lifecycle reference matches merged code and is built identically into every role."""

from __future__ import annotations

import copy
import importlib.util
import json
import re
import shutil
import sys
import tarfile
import urllib.error
from pathlib import Path
from zipfile import ZipFile

import pytest

from app.agent_contract import AGENT_CONTRACT_FEATURES
from app.cli import iteration_publish, iteration_review
from app.main import app as main_app
from app.mcp_server import mcp
from app.server_features import SERVER_FEATURES
from app.services import delivery_merge_gate

# CI puts only backend/ on the path, and the order of collection must not decide what imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts import build_agent_skills as builder  # noqa: E402


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_PATH = REPOSITORY_ROOT / "examples/integrations/role-lifecycle/role_lifecycle_example.py"
ROLE_CODES = {name: meta["role"] for name, meta in builder.ROLE_METADATA.items()}


def _load_example():
    spec = importlib.util.spec_from_file_location("role_lifecycle_example", EXAMPLE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


example = _load_example()


@pytest.fixture()
def staged(tmp_path: Path) -> tuple[Path, Path]:
    """A disposable copy of the sources with the lifecycle adopted and a fresh baseline."""
    root = tmp_path / "checkout"
    shutil.copytree(REPOSITORY_ROOT / "config", root / "config")
    shutil.copytree(REPOSITORY_ROOT / "agent-skills", root / "agent-skills")
    skills = root / "agent-skills"
    (skills / builder.RELEASE_BASELINE_FILENAME).unlink()
    builder.adopt_runner_lifecycle(root, skills)
    builder.write_catalog(skills)
    builder.freeze_release(skills)
    return root, skills


def _capabilities(role: str, features, scopes=None) -> dict:
    meta = builder.ROLE_METADATA[f"workchord-{'reviewer' if role == 'verifier' else role}"]
    return {
        "api_contract": "workchord-agent/v1",
        "actor": {"role": role, "enabled": True, "lifecycle_state": "active"},
        "scopes": list(meta["required_scopes"]) if scopes is None else scopes,
        "features": list(features),
    }


SUPPORTED = list(AGENT_CONTRACT_FEATURES)
# The oldest server a role package supports advertises only what the packages require.
OLDER = sorted({feature for meta in builder.ROLE_METADATA.values() for feature in meta["required_features"]})
PM_SCOPES = [*builder.ROLE_METADATA["workchord-pm"]["required_scopes"]]


def _states(plan: dict) -> dict[str, str]:
    return {item["id"]: item["state"] for item in plan["operations"]}


@pytest.mark.contract
@pytest.mark.asyncio
async def test_contract_names_only_merged_routes_tools_and_features() -> None:
    contract = builder.load_runner_lifecycle(REPOSITORY_ROOT)
    paths = main_app.openapi()["paths"]
    tools = {tool.name for tool in await mcp.list_tools()}
    for operation in contract["operations"]:
        rest = operation["rest"]
        assert rest["method"].lower() in paths[rest["path"]], operation["id"]
        if operation["mcp"]:
            assert operation["mcp"] in tools, operation["id"]
        advertised = {
            "agent_capabilities": set(AGENT_CONTRACT_FEATURES),
            "server_features": set(SERVER_FEATURES),
            "root": set(),
        }[operation["advertised_by"]]
        assert set(operation["requires"]) <= advertised, operation["id"]
    shared = {item["id"]: item for item in builder.ASSIGNED_WORK_V1_CONTRACT["operations"]}
    for operation in contract["operations"]:
        if operation["id"] in shared:
            assert (shared[operation["id"]]["rest"]["method"], shared[operation["id"]]["rest"]["path"]) == (
                operation["rest"]["method"], operation["rest"]["path"],
            )
            assert shared[operation["id"]]["mcp"]["tool"] == operation["mcp"]
    for command in contract["runner_commands"]:
        with pytest.raises(SystemExit) as stop:
            iteration_publish.main([command, "--help"])
        assert stop.value.code == 0, command


def test_reference_documents_the_codes_the_server_returns() -> None:
    text = builder.render_runner_lifecycle_markdown(REPOSITORY_ROOT)
    holds = set(delivery_merge_gate._MESSAGES) - {"commit_unknown"}
    assert holds == set(re.findall(r"`(\w+)`", text.split("`merge_hold` explains", 1)[1].split("The PM runs", 1)[0])) & holds
    service = (REPOSITORY_ROOT / "backend/app/services/merge_approval_service.py").read_text(encoding="utf-8")
    for code in set(re.findall(r'"(merge_approval_\w+|task_not_implemented|evidence_changed|task_context_changed|submission_changed)"', service)):
        assert f"`{code}`" in text, code
    assert f"`{delivery_merge_gate.MERGE_HOLD_CODE}`" in text
    assert "`merge-approval-receipt-v1`" in text


def test_the_example_follows_the_review_path_the_runner_chooses() -> None:
    contract = example.load_contract()
    for features in (SUPPORTED, OLDER):
        caps = _capabilities("verifier", features)
        verdict_path = iteration_review._review_path(caps, require_server_approval=False)
        plan = example.plan("verifier", caps, SERVER_FEATURES, contract)
        close = _states(plan)["merge-close"]
        assert (verdict_path == iteration_review.SERVER_APPROVAL) is (close == "available")
        assert (verdict_path == iteration_review.VERDICT_AFTER_MERGE) is (close == "fallback")


def test_supported_set_succeeds_for_every_role() -> None:
    contract = example.load_contract()
    for role in example.ROLES:
        plan = example.plan(role, _capabilities(role, SUPPORTED), SERVER_FEATURES, contract)
        assert plan["status"] == "ready", plan
        assert {item["state"] for item in plan["operations"]} == {"available"}, role


def test_older_set_falls_back_without_calling_an_unadvertised_operation() -> None:
    contract = example.load_contract()
    plans = {role: example.plan(role, _capabilities(role, OLDER), None, contract) for role in example.ROLES}
    assert {role: plan["status"] for role, plan in plans.items()} == {role: "ready" for role in example.ROLES}
    assert _states(plans["verifier"])["merge-approval"] == "fallback"
    assert _states(plans["verifier"])["merge-close"] == "fallback"
    assert _states(plans["verifier"])["review-verdict"] == "available"
    assert {_states(plans["pm"])[name] for name in ("recovery-release", "github-reconciliation", "github-catch-up")} == {"fallback"}
    fallback = next(item for item in plans["verifier"]["operations"] if item["id"] == "merge-close")
    assert "verdict" in fallback["next"] and "never send a pass" in fallback["next"].lower()
    # Roles agree on every operation they share.
    shared = set(_states(plans["worker"])) & set(_states(plans["verifier"]))
    assert shared and all(_states(plans["worker"])[name] == _states(plans["verifier"])[name] for name in shared)


@pytest.mark.parametrize(
    ("role", "caps", "reason"),
    [
        ("verifier", lambda: _capabilities("worker", SUPPORTED), "role_mismatch"),
        ("verifier", lambda: _capabilities("verifier", SUPPORTED, scopes=["verification:read"]), "required_operation_missing"),
        ("verifier", lambda: _capabilities("verifier", [f for f in OLDER if f != "verification-v1"]), "required_operation_missing"),
        ("worker", lambda: {**_capabilities("worker", SUPPORTED), "api_contract": "workchord-agent/v2"}, "api_contract_mismatch"),
        ("worker", lambda: {**_capabilities("worker", SUPPORTED), "actor": {"role": "worker", "enabled": False, "lifecycle_state": "disabled"}}, "actor_not_active"),
    ],
)
def test_rejection_names_the_reason_and_stops(role, caps, reason) -> None:
    plan = example.plan(role, caps(), SERVER_FEATURES, example.load_contract())
    assert plan["status"] == "rejected" and reason in plan["reasons"]


def test_unreadable_capabilities_are_unavailable(tmp_path: Path, monkeypatch, capsys) -> None:
    contract = example.load_contract()
    assert example.plan("worker", None, None, contract)["status"] == "unavailable"
    assert example.plan("worker", {"features": "no"}, None, contract)["status"] == "unavailable"
    saved = tmp_path / "caps.json"
    saved.write_text("null", encoding="utf-8")
    assert example.main(["--role", "worker", "--capabilities", str(saved)]) == 3
    assert json.loads(capsys.readouterr().out)["status"] == "unavailable"

    def refuse(url, key):
        raise urllib.error.URLError("refused")

    monkeypatch.setenv("AGENT_API_KEY", "disposable-key")
    monkeypatch.setattr(example, "_get", refuse)
    assert example.main(["--role", "worker", "--base-url", "http://server.test"]) == 3
    saved.write_text(json.dumps(_capabilities("worker", SUPPORTED)), encoding="utf-8")
    assert example.main(["--role", "worker", "--capabilities", str(saved)]) == 0
    assert example.main(["--role", "pm", "--capabilities", str(saved)]) == 2


def test_the_repository_validates_whether_or_not_the_lifecycle_is_adopted() -> None:
    builder.validate_runner_lifecycle(REPOSITORY_ROOT, REPOSITORY_ROOT / "agent-skills")
    builder.validate_generated_skill_sources(REPOSITORY_ROOT, REPOSITORY_ROOT / "agent-skills")


def test_built_archives_carry_one_identical_reference_for_every_role(staged, tmp_path: Path) -> None:
    root, skills = staged
    assert builder.validate_runner_lifecycle(root, skills, require_adopted=True)
    builder.validate_generated_skill_sources(root, skills)
    catalog = builder.validate_catalog(skills)
    rendered = builder.render_runner_lifecycle_markdown(root).encode("utf-8")
    digests = {
        skill["name"]: next(f for f in skill["files"] if f["path"] == builder.RUNNER_LIFECYCLE_REFERENCE)["sha256"]
        for skill in catalog["skills"]
    }
    assert len(set(digests.values())) == 1 and set(digests) == set(builder.ROLE_METADATA)

    release = tmp_path / "release"
    builder.build_release(skills, release)
    adapters = builder.build_adapters(skills, tmp_path / "adapters")
    assert adapters
    contract = builder.load_runner_lifecycle(root)
    for role_name, meta in builder.ROLE_METADATA.items():
        member = f"{role_name}/{builder.RUNNER_LIFECYCLE_REFERENCE}"
        with ZipFile(release / f"{role_name}-{meta['version']}.zip") as archive:
            assert archive.read(member) == rendered
            skill = archive.read(f"{role_name}/SKILL.md").decode("utf-8")
        assert "references/runner-lifecycle.md" in skill
        with tarfile.open(release / f"{role_name}-{meta['version']}.tar.gz") as archive:
            assert archive.extractfile(member).read() == rendered
        text = rendered.decode("utf-8")
        for operation in contract["operations"]:
            if ROLE_CODES[role_name] in operation["roles"]:
                assert f"`{operation['id']}`" in text and operation["rest"]["path"] in text
                granted = {*meta["required_scopes"], *meta["optional_scopes"]}
                assert not operation["scope_any"] or granted.intersection(operation["scope_any"])
                assert set(operation.get("scope_all", [])) <= granted
    for built in Path(tmp_path / "adapters").rglob("runner-lifecycle.md"):
        assert built.read_bytes() == rendered


def test_roles_must_adopt_together_and_stay_identical(staged) -> None:
    root, skills = staged
    reviewer = skills / "workchord-reviewer" / builder.RUNNER_LIFECYCLE_REFERENCE
    reviewer.write_text(reviewer.read_text(encoding="utf-8") + "\nExtra line.\n", encoding="utf-8")
    with pytest.raises(builder.SkillPackError, match="Runner lifecycle drift"):
        builder.validate_runner_lifecycle(root, skills)
    assert builder.sync_generated_skill_sources(root, skills)
    builder.validate_runner_lifecycle(root, skills)

    worker = skills / "workchord-worker" / "SKILL.md"
    text = worker.read_text(encoding="utf-8")
    worker.write_text(text.replace(builder.render_runner_lifecycle_link(), ""), encoding="utf-8")
    with pytest.raises(builder.SkillPackError, match="adopted by the PM, worker and reviewer roles together|without linking"):
        builder.validate_runner_lifecycle(root, skills)


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda c: c["operations"][2].update(scope_any=["not:declared"]), "scope the worker role package does not declare"),
        (lambda c: c["operations"][2].update(requires=["unrequired-feature-v1"]), "does not require"),
        (lambda c: next(o for o in c["operations"] if o["id"] == "merge-close").update(requires=["verification-v1"]), "already requires"),
        (lambda c: c["operations"][2].update(roles=["auditor"]), "unknown role"),
        (lambda c: c["operations"].append(copy.deepcopy(c["operations"][2])), "invalid or repeated"),
    ],
)
def test_contract_checks_reject_unsupported_declarations(tmp_path: Path, mutate, message) -> None:
    shutil.copytree(REPOSITORY_ROOT / "config", tmp_path / "config")
    path = tmp_path / builder.RUNNER_LIFECYCLE_SOURCE
    contract = json.loads(path.read_text(encoding="utf-8"))
    mutate(contract)
    path.write_text(json.dumps(contract), encoding="utf-8")
    with pytest.raises(builder.SkillPackError, match=message):
        builder.load_runner_lifecycle(tmp_path)


def test_reference_reply_fields_match_the_schemas() -> None:
    from app.schemas.agent import AgentMergeClose, AgentWorkSubmit, AgentWorkTerminalResponse

    text = builder.render_runner_lifecycle_markdown(REPOSITORY_ROOT)
    row = next(line for line in text.splitlines() if line.startswith("| Begin, work, renew, submit"))
    reply = {"assignment", "task", "run", "recovery_required"}
    assert reply == set(AgentWorkTerminalResponse.model_fields)
    assert all(f"`{field}`" in row for field in reply)
    assert "review_assignment" not in row
    assert "`{assignment_id, approval_id}`" in text
    assert set(AgentMergeClose.model_fields) == {"assignment_id", "approval_id"}
    # delivery_trace lives in evidence; only the link fields are top-level submit fields.
    assert {"pr_url", "branch_url", "commit_urls"} <= set(AgentWorkSubmit.model_fields)
    assert "delivery_trace" not in AgentWorkSubmit.model_fields


def test_unreadable_server_features_are_reported_as_skipped() -> None:
    plan = example.plan("worker", _capabilities("worker", SUPPORTED), None, example.load_contract())
    assert _states(plan)["server-features"] == "skipped" and plan["status"] == "ready"


def test_contract_rejects_bad_advertisements_and_methods(tmp_path: Path) -> None:
    shutil.copytree(REPOSITORY_ROOT / "config", tmp_path / "config")
    path = tmp_path / builder.RUNNER_LIFECYCLE_SOURCE
    original = json.loads(path.read_text(encoding="utf-8"))
    for mutate, message in (
        (lambda c: c["advertisements"].pop("server_features"), "advertisements"),
        (lambda c: c["operations"][2]["rest"].update(method="FETCH"), "REST method"),
    ):
        contract = copy.deepcopy(original)
        mutate(contract)
        path.write_text(json.dumps(contract), encoding="utf-8")
        with pytest.raises(builder.SkillPackError, match=message):
            builder.load_runner_lifecycle(tmp_path)


@pytest.mark.parametrize("missing", ["planning:write", "recovery:write"])
def test_estimate_needs_both_write_scopes(missing):
    caps = _capabilities("pm", SUPPORTED, scopes=[scope for scope in PM_SCOPES if scope != missing])
    result = example.plan("pm", caps, list(SERVER_FEATURES), builder.load_runner_lifecycle(REPOSITORY_ROOT))
    assert _states(result)["recovery-estimate"] == "stop"
