"""The supervisor must stop before issuing work when reviewer facts change."""

from urllib.parse import parse_qs, urlsplit

import pytest

from app.cli.reviewer_preflight import REVISIONS, check_reviewer


def _response():
    return dict(status="eligible", task_id=1, task_version=2, assessment_id=3, executor_actor_id=4,
                executor_binding_id=5, reviewer_profile_id=6, reviewer_binding_id=7, reviewer_actor_id=8,
                different_publisher_required=False, required_skill_levels={"python": 3},
                observed_skill_levels={"python": 3}, blocker_codes=[],
                revisions={**dict.fromkeys(REVISIONS, "stable"), "task": "2", "assessment": "3", "rollout": "shadow"})


def _read(reply, **kwargs):
    def get(path):
        url = urlsplit(path)
        assert url.path == "/agent/tasks/1/reviewer-feasibility"
        assert parse_qs(url.query)["expected_task_version"] == ["2"]
        return reply
    return check_reviewer(get, 1, expected_task_version=2, executor_actor_id=4, executor_binding_id=5,
                          reviewer_profile_id=6, reviewer_binding_id=7, assessment_id=3, **kwargs)


def test_confirm_exact_candidate_and_repeat_after_a_policy_or_contributor_change():
    first = _read(_response())
    assert first["status"] == "eligible"
    assert _read(_response(), confirm=first["fingerprint"]) == first
    for field in sorted(REVISIONS):
        changed = _response()
        changed["revisions"][field] = "changed"
        assert "fingerprint" not in _read(changed, confirm=first["fingerprint"])


@pytest.mark.parametrize("change", [
    {"status": "blocked", "blocker_codes": ["required_skill_missing"]},
    {"status": "insufficient", "assessment_id": None}, {"reviewer_binding_id": 123},
    {"reviewer_actor_id": 4}, {"revisions": {}}, {"blocker_codes": ["runtime_stale"]},
    {"observed_skill_levels": {}}, {"observed_skill_levels": {"python": 2}}, {"required_skill_levels": None},
    {"task_version": 1}, {"different_publisher_required": True},
])
def test_changed_or_blocked_proposals_cannot_confirm(change):
    original = _read(_response())
    result = _read({**_response(), **change}, confirm=original["fingerprint"])
    assert "fingerprint" not in result and result["status"] in {"insufficient", "blocked"}
    if "observed_skill_levels" in change or "required_skill_levels" in change:
        assert _read({**_response(), **change})["status"] == "insufficient"


def test_pm_command_confirms_two_reads_and_stops_on_a_changed_profile(tmp_path, monkeypatch, capsys):
    import json
    from app.cli import iteration_publish, iteration_watch

    profile = tmp_path / "instance.toml"
    profile.write_text('base_url = "http://localhost:8000"\nsecret_refs = { pm = "WC_TEST_PM" }\n'
                       '[routing_reader]\nsecret_ref = "pm"\n')
    monkeypatch.setenv("WC_TEST_PM", "fixture-pm")
    reply = _response()
    calls = []

    def get(origin, path, key, *, header):
        assert key == "fixture-pm" and header == "X-Agent-API-Key"
        calls.append(path)
        if path == "/agent/capabilities":
            return {"features": ["reviewer-feasibility-v1"], "actor": {"role": "pm"}, "scopes": ["planning:read"]}
        return reply

    parse = iteration_publish.build_parser().parse_args
    args = parse(["reviewer-check", "--instance-profile", str(profile), "--task-id", "1",
                  "--expected-task-version", "2", "--executor-actor-id", "4", "--executor-binding-id", "5",
                  "--reviewer-profile-id", "6", "--reviewer-binding-id", "7", "--assessment-id", "3"])
    assert iteration_watch.reviewer_check(args, http_get=get) == 0
    args.confirm = json.loads(capsys.readouterr().out)["fingerprint"]
    assert iteration_watch.reviewer_check(args, http_get=get) == 0
    assert calls[:2] == calls[2:]
    reply["revisions"]["reviewer_profile"] = "new"
    assert iteration_watch.reviewer_check(args, http_get=get) == 2
    assert "fixture-pm" not in capsys.readouterr().out
