"""The self-hosted acceptance flow records only safe facts of an accepted deployment on its release."""

from pathlib import Path
from hashlib import sha256
import io
import json
import sys

import pytest

# CI puts only backend/ on the path, and the order of collection must not decide what imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.server import record_release_deployment as recorder  # noqa: E402
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401

REVISION = "c" * 40
API_KEY = "wcagent_" + "f" * 40
DEPLOYED_AT = "2026-11-25T10:05:00Z"


def sealed(receipt):
    unsigned = json.dumps(receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return {**receipt, "receipt_digest": sha256(unsigned.encode()).hexdigest()}


def accepted_receipt(revision=REVISION):
    """A synthetic accepted receipt carrying the kinds of fields a real one holds."""
    return sealed({
        "schema_version": "workchord-self-hosted-server-acceptance-v1",
        "decision": "SELF-HOSTED-SERVER-ACCEPTED",
        "candidate": {
            "evaluated_at": "2026-11-25T10:06:00Z",
            "source_revision": revision,
            "release_fingerprint": "d" * 64,
            "object_store": {"bucket": "workchord-server-acceptance", "endpoint": "http://evidence-store:9000"},
            "signer": {"public_key_base64": "AAAA", "key_name": "workchord-acceptance"},
        },
        "valid_until": "2026-11-26T10:06:00Z",
        "remote_signature": "vault:v1:c2lnbmF0dXJl",
        "receipt_signature": "vault:v1:c2lnbmF0dXJl",
        "evidence_object": {"bucket": "workchord-server-acceptance", "object_key": "server-acceptance/x.signed.json"},
        "production_program_decision": "NO-SHIP",
    })


def blocked_receipt():
    return sealed({
        "schema_version": "workchord-self-hosted-server-acceptance-v1",
        "decision": "SELF-HOSTED-SERVER-BLOCKED",
        "evaluated_at": "2026-11-25T10:06:00Z",
        "source_revision": REVISION,
        "release_fingerprint": "d" * 64,
        "blocker_code": "trusted-signer-public-key-mismatch",
    })


class Capture:
    def __init__(self, status=201):
        self.status, self.requests = status, []

    def __call__(self, request, timeout):
        self.requests.append(request)
        body = json.loads(request.data)
        status = self.status

        class Response(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        response = Response(json.dumps({"id": 7, **body}).encode())
        response.status = status
        return response


@pytest.fixture
def sent(monkeypatch):
    capture = Capture()
    monkeypatch.setattr(recorder.urllib.request, "urlopen", capture)
    monkeypatch.setenv(recorder.API_KEY_ENV, API_KEY)
    return capture


def arguments(receipt_path, *extra):
    return ["--receipt", str(receipt_path), "--api-url", "http://127.0.0.1:8480/api", "--project-id", "3",
            "--release-id", "9", "--environment", "workchord-server", "--deployed-at", DEPLOYED_AT,
            "--downtime-seconds", "38", "--expected-source-revision", REVISION, *extra]


def write(tmp_path, receipt, name="latest.json"):
    reports = tmp_path / "runtime" / "autonomy" / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    path = reports / name
    path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    return path


def test_an_accepted_run_sends_only_the_allow_listed_facts(tmp_path, sent, capsys):
    receipt = accepted_receipt()
    path = write(tmp_path, receipt)

    assert recorder.main(arguments(path, "--recovery-point-reference", "pitr:2026-11-25T10:00:00Z")) == 0

    (request,) = sent.requests
    assert request.full_url == "http://127.0.0.1:8480/api/projects/3/releases/9/deployments"
    assert request.get_method() == "POST"
    assert request.get_header("X-agent-api-key") == API_KEY
    body = request.data.decode()
    assert json.loads(body) == {
        "environment": "workchord-server",
        "source_revision": REVISION,
        "deployed_at": DEPLOYED_AT,
        "downtime_seconds": 38,
        "recovery_point_reference": "pitr:2026-11-25T10:00:00Z",
        "acceptance_decision": "accepted",
        "receipt_digest": receipt["receipt_digest"],
    }
    # No credential, raw receipt content or host path leaves the host.
    for forbidden in (API_KEY, str(tmp_path), "reports", "vault:", "evidence-store", "signed.json", "AAAA", "/"):
        assert forbidden not in body
    assert "Recorded deployment 7 of release 9" in capsys.readouterr().out


def test_a_repeated_run_reports_the_already_recorded_deployment(tmp_path, sent, capsys):
    sent.status = 200
    assert recorder.main(arguments(write(tmp_path, accepted_receipt()))) == 0
    assert "Already recorded deployment 7" in capsys.readouterr().out


@pytest.mark.parametrize("receipt", [
    blocked_receipt(),
    {**accepted_receipt(), "receipt_digest": "0" * 64},
    {**accepted_receipt(), "decision": "SELF-HOSTED-SERVER-ACCEPTED", "production_program_decision": "SHIP"},
    accepted_receipt(revision="e" * 40),
])
def test_an_unsuccessful_or_unverifiable_run_sends_nothing(tmp_path, sent, receipt, capsys):
    assert recorder.main(arguments(write(tmp_path, receipt))) == 3
    assert sent.requests == []
    assert "Deployment not recorded" in capsys.readouterr().err


@pytest.mark.parametrize("reference", [
    "/var/lib/workchord/backups/latest.dump",
    "s3://workchord-backups/latest",
    "postgresql://workchord_backup:secret@postgres:5432/workchord",
    "backup:token-abc",
    "operator verified backup",
])
def test_an_unsafe_recovery_reference_is_refused_before_deploying_and_never_sent(tmp_path, sent, reference):
    preflight = ["--api-url", "http://127.0.0.1:8480/api", "--project-id", "3", "--release-id", "9",
                 "--environment", "workchord-server", "--recovery-point-reference", reference, "--preflight"]
    assert recorder.main(preflight) == 3
    assert recorder.main(arguments(write(tmp_path, accepted_receipt()), "--recovery-point-reference", reference)) == 3
    assert sent.requests == []


def test_recording_needs_the_key_in_the_environment(tmp_path, sent, monkeypatch):
    monkeypatch.delenv(recorder.API_KEY_ENV)
    preflight = ["--api-url", "http://127.0.0.1:8480/api", "--project-id", "3", "--release-id", "9",
                 "--environment", "workchord-server", "--preflight"]
    assert recorder.main(preflight) == 3
    assert recorder.main(arguments(write(tmp_path, accepted_receipt()))) == 3
    assert sent.requests == []


def test_a_dry_run_prints_the_payload_without_a_key(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv(recorder.API_KEY_ENV, raising=False)
    assert recorder.main(arguments(write(tmp_path, accepted_receipt()), "--dry-run")) == 0
    assert set(json.loads(capsys.readouterr().out)) == set(recorder.PAYLOAD_FIELDS)


async def test_a_rehearsed_acceptance_records_one_event_on_the_release(tmp_path, managed_store):
    """The helper's payload, sent twice, gives one event; a later deployment adds a second."""
    _, scenario, tokens, _ = managed_store
    project_id = scenario.projects[0]
    headers = {"X-CSRF-Token": "csrf-0", "Origin": "https://test"}
    receipt = accepted_receipt()
    payload = recorder.build_payload(receipt, environment="workchord-server", deployed_at=DEPLOYED_AT,
                                     downtime_seconds=38, recovery_point_reference="backup:nightly-20261125",
                                     expected_source_revision=REVISION)
    later = recorder.build_payload(receipt, environment="workchord-server", deployed_at="2026-11-26T08:00:00+00:00")
    async with client(tokens[0], **headers) as editor:
        release = await editor.post(f"/api/projects/{project_id}/releases", json={"name": "Rehearsal"})
        path = f"/api/projects/{project_id}/releases/{release.json()['id']}/deployments"
        first = await editor.post(path, json=payload)
        replay = await editor.post(path, json=payload)
        second = await editor.post(path, json=later)
        history = (await editor.get(path)).json()
    assert (first.status_code, replay.status_code, second.status_code) == (201, 200, 201)
    assert replay.json()["id"] == first.json()["id"]
    assert [item["deployed_at"] for item in history] == ["2026-11-26T08:00:00Z", DEPLOYED_AT]
    assert history[1]["receipt_digest"] == receipt["receipt_digest"]
    assert history[1]["recovery_point_reference"] == "backup:nightly-20261125"


def test_the_acceptance_entrypoint_checks_before_deploying_and_records_after_acceptance():
    from pathlib import Path

    script = (Path(recorder.__file__).parent / "accept_self_hosted.sh").read_text()
    preflight = script.index("record_release_deployment.py\" \"$@\" --preflight")
    first_compose = script.index("compose config --quiet")
    accepted = script.index('mv "$pending_host_path" "$report_dir/latest.json"')
    recorded = script.index('record_release_deployment.py" \\\n        --receipt "$report_dir/latest.json"')
    assert preflight < first_compose < accepted < recorded
    # The key reaches the helper only through its environment.
    assert "$WORKCHORD_DEPLOYMENT_RECORD_API_KEY" not in script
    assert "{WORKCHORD_DEPLOYMENT_RECORD_API_KEY" not in script


@pytest.mark.parametrize("api_url", [
    "http://operator:hunter2@127.0.0.1:8480/api",
    "https://operator@workchord.example/api",
])
def test_an_api_url_with_credentials_is_refused_before_deploying(tmp_path, sent, api_url, capsys):
    preflight = ["--api-url", api_url, "--project-id", "3", "--release-id", "9",
                 "--environment", "workchord-server", "--preflight"]
    assert recorder.main(preflight) == 3
    receipt = write(tmp_path, accepted_receipt())
    recording = arguments(receipt)
    recording[recording.index("--api-url") + 1] = api_url
    assert recorder.main(recording) == 3
    assert sent.requests == []
    assert "hunter2" not in capsys.readouterr().err


def test_an_accepted_but_unrecorded_deployment_exits_with_its_own_status():
    from pathlib import Path

    script = (Path(recorder.__file__).parent / "accept_self_hosted.sh").read_text()
    assert "deployment_not_recorded_status=75" in script
    recording_failure = script[script.index('record_release_deployment.py" \\\n        --receipt "$report_dir/latest.json"'):]
    assert 'exit "$deployment_not_recorded_status"' in recording_failure.split("\nfi\n", 1)[0]


def test_a_failed_deployment_record_write_exits_with_the_same_status():
    from pathlib import Path

    script = (Path(recorder.__file__).parent / "accept_self_hosted.sh").read_text()
    accepted = script.index('mv "$pending_host_path" "$report_dir/latest.json"')
    written = script.index('write_deployment_record.py" "$@"')
    failed = script.index('deployment_record_failed=true')
    final = script.index('if [ "$deployment_record_failed" = "true" ]')
    assert accepted < written < failed < final
    assert 'exit "$deployment_not_recorded_status"' in script[final:].split("\nfi\n", 1)[0]
    assert '--receipt "$report_dir/latest.json"' in script[:written]
    # The rerun hint prints every argument the writer was given.
    assert 'echo "  $*" >&2' in script[failed:final]


def test_the_record_writer_arguments_keep_paths_with_spaces_whole():
    from pathlib import Path

    script = (Path(recorder.__file__).parent / "accept_self_hosted.sh").read_text()
    assert "record_compose_files" not in script
    assert '--compose-file "$runtime_dir/ownership.compose.json"' in script
