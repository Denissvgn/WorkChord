"""Compact WorkChord reads and blocking waits through scripted server, provider and host state."""

import json
import subprocess
from types import SimpleNamespace

import pytest

from app.cli import iteration_publish as cli
from app.cli import iteration_watch
from app.cli.iteration_ci import Hold
from app.cli.iteration_profiles import ProfileError


KEY = "fixture-reader-key"
ORIGIN = "http://127.0.0.1:8000"


@pytest.fixture
def profile(tmp_path, monkeypatch):
    monkeypatch.setenv("WC_FIXTURE_READER", KEY)
    path = tmp_path / "instance.toml"
    path.write_text(f'base_url = "{ORIGIN}"\nsecret_refs = {{ reader = "WC_FIXTURE_READER" }}\n'
                    '[dispatch]\nreader_secret_ref = "reader"\n')
    return path


def _task(task_id, status="active", **changes):
    return {"id": task_id, "title": f"Task {task_id}", "status": status, "displayed_state": status,
            "is_implemented": False, "is_accepted": False, "agent_working": True, "blocked_reason": None,
            "assignee": {"name": "Worker"}, "version": 1, **changes}


class _Clock:
    def __init__(self):
        self.now, self.sleeps = 0.0, []

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def _serve(*samples):
    """Return each scripted response in turn, then repeat the last one."""
    calls, headers = [], []

    def http_get(origin, path, key, *, header):
        assert (origin, key) == (ORIGIN, KEY)
        headers.append(header)
        calls.append(path)
        value = samples[min(len(calls), len(samples)) - 1]
        if isinstance(value, Exception):
            raise value
        return value
    http_get.calls, http_get.headers = calls, headers
    return http_get


def _run(command, argv, capsys, **injected):
    args = cli.build_parser().parse_args(argv)
    assert getattr(iteration_watch, command)(args, **injected) == 0
    output = capsys.readouterr().out
    assert KEY not in output
    return json.loads(output)


def _wait(argv, capsys, clock=None, **injected):
    clock = clock or _Clock()
    return _run("wait", ["wait", *argv], capsys, clock=clock, sleep=clock.sleep, **injected), clock


def test_api_prints_only_matching_rows_and_requested_fields(profile, capsys):
    rows = [_task(1), _task(2, "closed"), _task(3)]
    http_get = _serve(rows)
    result = _run("api", ["api", "--instance-profile", str(profile), "/iterations/5/tasks", "--fields",
                          "id,status,assignee.name", "--where", "status=active", "--limit", "1"], capsys,
                  http_get=http_get)
    assert http_get.calls == ["/iterations/5/tasks"]
    assert result == {"count": 2, "rows": [{"id": 1, "status": "active", "assignee.name": "Worker"}]}


def test_api_reads_one_object_and_a_paged_list(profile, capsys):
    argv = ["api", "--instance-profile", str(profile), "--secret-ref", "reader"]
    one = _run("api", [*argv, "/tasks/1", "--fields", "id,is_accepted"], capsys, http_get=_serve(_task(1)))
    assert one == {"id": 1, "is_accepted": False}
    page = _run("api", [*argv, "/tasks/1/progress/history?limit=20", "--where", "is_accepted=false"], capsys,
                http_get=_serve({"items": [_task(1)], "has_more": False}))
    assert page["count"] == 1


def test_the_dispatch_reader_is_sent_as_an_operator_credential_and_other_references_as_agent(profile, capsys, monkeypatch):
    monkeypatch.setenv("WC_FIXTURE_WORKER", KEY)
    profile.write_text(profile.read_text().replace('reader = "WC_FIXTURE_READER"',
                                                   'reader = "WC_FIXTURE_READER", worker = "WC_FIXTURE_WORKER"'))
    argv = ["api", "--instance-profile", str(profile), "/tasks/1"]
    reader, worker = _serve(_task(1)), _serve(_task(1))
    _run("api", argv, capsys, http_get=reader)
    _run("api", [*argv, "--secret-ref", "worker"], capsys, http_get=worker)
    assert (reader.headers, worker.headers) == (["X-Admin-API-Key"], ["X-Agent-API-Key"])


def test_wait_sees_a_change_in_a_nested_task(profile, tmp_path, capsys):
    argv = ["--instance-profile", str(profile), "--state", str(tmp_path / "wait.json"), "--iteration", "5",
            "--interval", "5"]
    before = [_task(1, children=[_task(2, children=[_task(3)])])]
    after = [_task(1, children=[_task(2, children=[_task(3, blocked_reason="waiting")])])]
    result, _ = _wait(argv, capsys, http_get=_serve(before, after))
    assert result["events"] == [{"watch": "iteration:5/task:3", "before": {"blocked_reason": None},
                                 "after": {"blocked_reason": "waiting"}}]


def test_a_baseline_from_another_instance_or_repository_is_not_compared(profile, tmp_path, capsys):
    state = str(tmp_path / "wait.json")
    argv = ["--instance-profile", str(profile), "--state", state, "--task", "1", "--timeout", "5", "--interval", "5"]
    _wait(argv, capsys, http_get=_serve(_task(1)))
    profile.write_text(profile.read_text().replace(ORIGIN, "http://127.0.0.1:8001"))

    def other_instance(origin, path, key, *, header):
        assert origin == "http://127.0.0.1:8001"
        return _task(1, "closed")
    result, _ = _wait(argv, capsys, http_get=other_instance)
    assert result["changed"] is False

    run = _pull_requests([_check("COMPLETED", "SUCCESS")])
    pr = ["--instance-profile", str(profile), "--task", "1", "--state", str(tmp_path / "pr.json"), "--pr", "7", "--timeout", "5", "--interval", "5", "--repository"]
    _wait([*pr, "example/project"], capsys, run=run, http_get=other_instance)
    failing = lambda argv, **options: SimpleNamespace(stdout=json.dumps({  # noqa: E731
        "state": "OPEN", "isDraft": False, "headRefOid": "b" * 40, "reviewDecision": "",
        "statusCheckRollup": [_check("COMPLETED", "FAILURE")]}))
    result, _ = _wait([*pr, "example/other"], capsys, run=failing, http_get=other_instance)
    assert result["changed"] is False


@pytest.mark.parametrize("path", ["tasks/1", "/tasks/../admin", "//example.invalid/x", "/tasks/1 extra"])
def test_api_refuses_a_path_outside_the_api(profile, path):
    args = cli.build_parser().parse_args(["api", "--instance-profile", str(profile), path])
    with pytest.raises(Hold):
        iteration_watch.api(args, http_get=_serve([]))


def test_missing_credential_holds_through_the_command_entry_point(profile, monkeypatch, capsys):
    monkeypatch.delenv("WC_FIXTURE_READER")
    assert cli.main(["api", "--instance-profile", str(profile), "/tasks/1"]) == 2
    assert "HOLD: read_credential_unavailable" in capsys.readouterr().err


def test_wait_ends_on_a_task_change_and_reports_only_changed_fields(profile, tmp_path, capsys):
    http_get = _serve(_task(1), _task(1), _task(1, "closed", agent_working=False))
    result, clock = _wait(["--instance-profile", str(profile), "--state", str(tmp_path / "wait.json"),
                           "--task", "1", "--interval", "10"], capsys, http_get=http_get)
    assert clock.sleeps == [10, 15]
    assert result == {"changed": True, "waited_s": 25, "unavailable": [], "events": [{
        "watch": "task:1", "before": {"status": "active", "displayed_state": "active", "agent_working": True},
        "after": {"status": "closed", "displayed_state": "closed", "agent_working": False}}]}


def test_wait_reports_no_change_at_the_timeout(profile, tmp_path, capsys):
    result, clock = _wait(["--instance-profile", str(profile), "--state", str(tmp_path / "wait.json"),
                           "--task", "1", "--timeout", "100", "--interval", "40"], capsys, http_get=_serve(_task(1)))
    assert clock.sleeps == [40, 60]
    assert result == {"changed": False, "waited_s": 100, "unavailable": [], "watching": ["task:1"]}


def test_a_change_between_two_waits_is_reported_by_the_next_wait(profile, tmp_path, capsys):
    argv = ["--instance-profile", str(profile), "--state", str(tmp_path / "wait.json"), "--iteration", "5",
            "--timeout", "5", "--interval", "5"]
    first, _ = _wait(argv, capsys, http_get=_serve([_task(1), _task(2)]))
    assert first["changed"] is False
    second, clock = _wait(argv, capsys, http_get=_serve([_task(1), _task(2, is_implemented=True)]))
    assert clock.sleeps == []
    assert second["events"] == [{"watch": "iteration:5/task:2", "before": {"is_implemented": False},
                                 "after": {"is_implemented": True}}]
    third, _ = _wait(argv, capsys, http_get=_serve([_task(1), _task(2, is_implemented=True)]))
    assert third["changed"] is False


def test_an_unreadable_watch_is_not_a_change(profile, tmp_path, capsys):
    argv = ["--instance-profile", str(profile), "--state", str(tmp_path / "wait.json"), "--task", "1",
            "--timeout", "20", "--interval", "10"]
    http_get = _serve(_task(1), ProfileError("unavailable"), ProfileError("unavailable"))
    result, _ = _wait(argv, capsys, http_get=http_get)
    assert result == {"changed": False, "waited_s": 20, "unavailable": ["task:1"], "watching": ["task:1"]}
    argv[3] = str(tmp_path / "never-read.json")
    args = cli.build_parser().parse_args(["wait", *argv])
    with pytest.raises(Hold, match="Nothing watched could be read"):
        iteration_watch.wait(args, http_get=_serve(ProfileError("unavailable")), sleep=lambda _: None)


def _pull_requests(*rollups):
    calls = []

    def run(argv, **options):
        assert argv[:3] == ["gh", "pr", "view"] and argv[4:6] == ["--repo", "github.com/example/project"]
        assert "WC_FIXTURE_READER" not in options["env"]
        calls.append(argv[3])
        rollup = rollups[min(len(calls), len(rollups)) - 1]
        return SimpleNamespace(stdout=json.dumps({"state": "OPEN", "isDraft": False, "headRefOid": "a" * 40,
                                                  "reviewDecision": "", "statusCheckRollup": rollup}))
    return run


def _check(status, conclusion=None):
    return {"__typename": "CheckRun", "status": status, "conclusion": conclusion}


def test_wait_ignores_each_finished_check_until_the_pull_request_has_an_outcome(profile, tmp_path, capsys):
    run = _pull_requests([_check("IN_PROGRESS"), _check("QUEUED")],
                         [_check("COMPLETED", "SUCCESS"), _check("IN_PROGRESS")],
                         [_check("COMPLETED", "SUCCESS"), _check("COMPLETED", "FAILURE")])
    result, clock = _wait(["--instance-profile", str(profile), "--state", str(tmp_path / "wait.json"), "--task", "1",
                           "--pr", "7", "--repository", "example/project", "--interval", "10"], capsys,
                          http_get=_serve(_task(1)), run=run)
    assert clock.sleeps == [10, 15]
    assert result["events"] == [{"watch": "pr:7", "before": {"checks": "pending"}, "after": {"checks": "failed"}}]


def test_wait_ends_when_a_process_exits_or_a_result_file_appears(tmp_path, capsys):
    alive = iter([True, True, False])
    result, _ = _wait(["--state", str(tmp_path / "pid.json"), "--pid", "4242", "--interval", "1"], capsys,
                      pid_alive=lambda pid: next(alive))
    assert result["events"] == [{"watch": "pid:4242", "before": "running", "after": "exited"}]

    target = tmp_path / "result.json"
    clock = _Clock()

    def sleep(seconds):
        clock.sleep(seconds)
        target.write_text("{}")
    args = cli.build_parser().parse_args(["wait", "--state", str(tmp_path / "file.json"), "--file", str(target)])
    assert iteration_watch.wait(args, clock=clock, sleep=sleep) == 0
    event = json.loads(capsys.readouterr().out)["events"][0]
    assert (event["watch"], event["before"], event["after"]["size"]) == (f"file:{target}", None, 2)


@pytest.mark.parametrize("content", ['{"unrelated": true}', "{}", '{"identity": [], "sample": {}}', "not json"])
def test_wait_never_overwrites_a_file_that_is_not_its_baseline(tmp_path, content):
    other = tmp_path / "other.json"
    other.write_text(content)
    args = cli.build_parser().parse_args(["wait", "--state", str(other), "--pid", "4242"])
    with pytest.raises(Hold):
        iteration_watch.wait(args, pid_alive=lambda pid: False)
    assert other.read_text() == content


@pytest.mark.parametrize("argv", [
    [],
    ["--task", "1"],
    ["--pr", "7"],
    ["--pid", "1", "--timeout", "0"],
])
def test_wait_refuses_an_incomplete_request(tmp_path, argv):
    args = cli.build_parser().parse_args(["wait", "--state", str(tmp_path / "wait.json"), *argv])
    with pytest.raises(Hold):
        iteration_watch.wait(args, run=subprocess.run)


def test_throttle_persists_only_for_the_affected_service(profile, tmp_path, capsys):
    from app.cli.iteration_throttle import ReadThrottle

    path = tmp_path / "watch.json"
    args = ["--state", str(path), "--instance-profile", str(profile), "--task", "1",
            "--pr", "7", "--repository", "example/project", "--interval", "1", "--timeout", "2"]
    get = _serve(ReadThrottle(120))
    provider = _pull_requests([_check("IN_PROGRESS")], [_check("COMPLETED", "SUCCESS")])
    result, _ = _wait(args, capsys, http_get=get, run=provider, wall=lambda: 100)
    assert result["changed"] and result["paused"]["workchord"]["recheck_at"] == 120
    assert len(get.calls) == 1
    _wait(args, capsys, http_get=get, run=provider, wall=lambda: 119)
    assert len(get.calls) == 1 and KEY not in path.read_text()
    result, _ = _wait(args, capsys, http_get=_serve(_task(1)), run=provider, wall=lambda: 120)
    assert "paused" not in result and "pauses" not in json.loads(path.read_text())


def test_github_rate_limit_survives_restart_and_caps_failed_probes(tmp_path, capsys):
    calls = []

    def refused(argv, **kwargs):
        calls.append(True)
        raise subprocess.CalledProcessError(1, argv, stderr="HTTP 403 secondary rate limit")

    argv = ["--state", str(tmp_path / "github.json"), "--pr", "7", "--repository", "example/project"]
    for i, t in enumerate([20, 80, 200, 440]):
        result, _ = _wait(argv, capsys, run=refused, wall=lambda: t)
        assert result["paused"]["github"]["needs_review"] == (i == 3)
    _wait(argv, capsys, run=refused, wall=lambda: 2000)
    assert len(calls) == 4


def test_healthy_sibling_does_not_reset_retry_budget(profile, tmp_path, capsys):
    from app.cli.iteration_throttle import ReadThrottle
    attempts = []

    def request(origin, path, key, *, header):
        if path == "/tasks/2":
            attempts.append(True)
            raise ReadThrottle()
        return _task(1)

    argv = ["--state", str(tmp_path / "pair.json"), "--instance-profile", str(profile),
            "--task", "1", "--task", "2", "--timeout", "1"]
    for t in (10, 70, 190, 430, 2000):
        result, _ = _wait(argv, capsys, http_get=request, wall=lambda: t)
    assert result["paused"]["workchord"]["needs_review"] and len(attempts) == 4


def test_alternating_failures_leave_the_previous_watch_budget_intact(profile, tmp_path, capsys):
    from app.cli.iteration_throttle import ReadThrottle
    requests = []

    def request(origin, path, key, *, header):
        if path == "/tasks/1" and t % 2:
            raise ReadThrottle()
        if path == "/tasks/2":
            requests.append(t)
            raise ReadThrottle()
        return _task(1)

    argv = ["--state", str(tmp_path / "both.json"), "--instance-profile", str(profile),
            "--task", "1", "--task", "2", "--timeout", "1"]
    for t in range(10):
        result, _ = _wait(argv, capsys, http_get=request, wall=lambda: t * 1000)
    assert result["paused"]["workchord"]["needs_review"] and requests == [0, 2, 4, 6]
