"""Supervised publication rechecks the verified prerequisite merges its lane started from."""

from collections import Counter
import json

import pytest

from app.services.delivery_dependency_service import DeliveryDependencyService
from tests.support.host_names import tmp_path  # noqa: F401
from tests.test_agent_discovery_report import frozen_working_day  # noqa: F401
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_iteration_publish import qualification_store  # noqa: F401
from tests.test_iteration_supervisor import _arguments, _run_arguments, _status_arguments, _statuses, runner  # noqa: F401

REPO = "https://github.com/acme/demo"
PREREQUISITE = 4242


def ready_edge(merge, head="1" * 40, branch="trunk"):
    return {"id": -1, "kind": "task", "target_id": PREREQUISITE, "title": "Prerequisite", "ready": True,
            "reason": None, "hold": None, "evidence_kind": "provider_merge", "target_branch": branch,
            "merge": {"verified": True, "state": "merged_on_target", "target_branch": branch,
                      "repository": "acme/demo", "pr_url": f"{REPO}/pull/9", "head_sha": head,
                      "merge_commit_sha": merge}}


@pytest.fixture
def decision(runner, monkeypatch):
    """Serve a controlled prerequisite decision for the published task's route read only."""
    driver, args, begun, _ = runner
    task_id = begun["task"]["id"]
    merge = driver.provider.base_head
    state = {"edges": [ready_edge(merge)], "route": False, "reads": 0, "change_after": None, "changed": None}
    original = DeliveryDependencyService.projection

    async def projection(self, requested, **kwargs):
        if state["route"] and requested == task_id:
            return state["edges"]
        return await original(self, requested, **kwargs)

    monkeypatch.setattr(DeliveryDependencyService, "projection", projection)
    request = driver.client.request

    async def routed(method, url, **kwargs):
        if str(url).endswith(f"/tasks/{task_id}/delivery-dependencies"):
            if state["change_after"] is not None and state["reads"] >= state["change_after"]:
                state["edges"] = state["changed"]
            state["reads"] += 1
            state["route"] = True
            try:
                return await request(method, url, **kwargs)
            finally:
                state["route"] = False
        return await request(method, url, **kwargs)

    monkeypatch.setattr(driver.client, "request", routed)
    auth = json.loads(args.authorization.read_text())
    auth["prerequisite_merges"] = [{"task_id": PREREQUISITE, "pr_url": f"{REPO}/pull/9", "head": "1" * 40,
                                    "merge_commit": merge}]
    args.authorization.write_text(json.dumps(auth))
    return state


async def test_unchanged_prerequisites_allow_publication(runner, decision):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args))
    assert code == 2 and "separate coordinator readback" in error
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)
    assert decision["reads"] == 3 and [w[0] for w in driver.writes if w[0] != "renew"] == ["submit"]


@pytest.mark.parametrize("effects", [0, 1, 2])
@pytest.mark.parametrize("change", ["rework", "different_merge", "wrong_branch"])
async def test_changed_prerequisite_holds_publication_with_owner(runner, decision, effects, change):
    driver, args, _, _ = runner
    edge = ready_edge(driver.provider.base_head)
    if change == "rework":
        edge.update(ready=False, reason="prerequisite_acceptance_required", evidence_kind=None, merge=None,
                    hold={"case": "prerequisite_acceptance_required", "reason": "prerequisite_acceptance_required",
                          "next_owner": "pm", "next_action": "Reconcile"})
        expected = "prerequisite_acceptance_required"
    elif change == "different_merge":
        edge = ready_edge("2" * 40)
        expected = "prerequisite_evidence_changed"
    else:
        edge = ready_edge(driver.provider.base_head, branch="release")
        expected = "prerequisite_merge_wrong_branch"
    decision.update(change_after=effects, changed=[edge])
    code, _, error = await driver.cli(_run_arguments(args))
    assert code == 2 and expected in error, error
    published = [Counter(), Counter(push=1), Counter(push=1, create_pull_request=1)][effects]
    assert driver.provider.counts == published and "submit" not in [w[0] for w in driver.writes]
    for status in await _statuses(driver, args):
        assert status["next_owner"]["role"] == "coordinator" and status["next_action"] == "reconcile_publication"
        assert expected in status["blocker"]


async def test_failed_read_of_the_prerequisites_keeps_its_whole_route(runner, decision):
    driver, args, begun, _ = runner
    route = f"/tasks/{begun['task']['id']}/delivery-dependencies"
    expected = f"WorkChord read failed (503) at {route}"
    code, _, error = await driver.cli(_run_arguments(args), fail_before=f"/api{route}")
    assert code == 2 and expected in error, error
    for _ in range(2):
        state = json.loads(args.journal.read_text())["supervisor"]
        assert state["blocked"] == expected and state["recheck"]["action"] == "retry_readback"
        code, _, error = await driver.cli(["resume", *_arguments(args)], fail_before=f"/api{route}")
        assert code == 2 and expected in error, error
    code, output, error = await driver.cli([*_status_arguments(args), "--live"], fail_before=f"/api{route}")
    assert code == 2 and json.loads(output)["blocker"] == expected, (output, error)


async def test_base_without_the_verified_merge_holds_publication(runner, decision):
    driver, args, _, _ = runner
    auth = json.loads(args.authorization.read_text())
    stray = "3" * 40
    auth["prerequisite_merges"][0]["merge_commit"] = stray
    args.authorization.write_text(json.dumps(auth))
    decision["edges"] = [ready_edge(stray)]
    code, _, error = await driver.cli(_run_arguments(args))
    assert code == 2 and "prerequisite_merge_not_in_target" in error, error
    assert not driver.provider.counts and "submit" not in [w[0] for w in driver.writes]


async def test_malformed_prerequisite_merges_refuse_the_run(runner, decision):
    driver, args, _, _ = runner
    auth = json.loads(args.authorization.read_text())
    auth["prerequisite_merges"] = [{"task_id": PREREQUISITE}]
    args.authorization.write_text(json.dumps(auth))
    code, _, error = await driver.cli(_run_arguments(args))
    assert code == 2 and "prerequisite_merges" in error
    assert not driver.provider.counts and "submit" not in [w[0] for w in driver.writes]
