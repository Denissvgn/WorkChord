# test_record_release_deployment Module

**Path:** `backend/tests/test_record_release_deployment.py`

## Description

The self-hosted acceptance flow records only safe facts of an accepted deployment on its release.

## Imports

| Source | Symbols |
|--------|---------|
| `hashlib` | `sha256` |
| `io` | `io` |
| `json` | `json` |
| `pathlib` | `Path`, `Path`, `Path`, `Path`, `Path` |
| `pytest` | `pytest` |
| `scripts.server` | `record_release_deployment` |
| `sys` | `sys` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/test_delivery_scenarios.py"]
    n1["backend/tests/test_managed_authority.py"]
    n2["backend/tests/test_record_release_deployment.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/test_delivery_scenarios.md"
    click n1 "../modules/test_managed_authority.md"
    click n2 "../modules/test_record_release_deployment.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Capture](../entities/test_record_release_deployment_Capture.md) | 59 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `sealed` | `(receipt)` | — | — |
| `accepted_receipt` | `(revision = REVISION)` | — | A synthetic accepted receipt carrying the kinds of fields a real one holds. |
| `blocked_receipt` | `()` | — | — |
| `sent` | `(monkeypatch)` | `@pytest.fixture` | — |
| `arguments` | `(receipt_path, *extra)` | — | — |
| `write` | `(tmp_path, receipt, name = 'latest.json')` | — | — |
| `test_an_accepted_run_sends_only_the_allow_listed_facts` | `(tmp_path, sent, capsys)` | — | — |
| `test_a_repeated_run_reports_the_already_recorded_deployment` | `(tmp_path, sent, capsys)` | — | — |
| `test_an_unsuccessful_or_unverifiable_run_sends_nothing` | `(tmp_path, sent, receipt, capsys)` | `@pytest.mark.parametrize('receipt', [blocked_receipt(), {**accepted_receipt(), 'receipt_digest': '0' * 64}, {**accepted_receipt(), 'decision': 'SELF-HOSTED-SERVER-ACCEPTED', 'production_program_decision': 'SHIP'}, accepted_receipt(revision='e' * 40)])` | — |
| `test_an_unsafe_recovery_reference_is_refused_before_deploying_and_never_sent` | `(tmp_path, sent, reference)` | `@pytest.mark.parametrize('reference', ['/var/lib/workchord/backups/latest.dump', 's3://workchord-backups/latest', 'postgresql://workchord_backup:secret@postgres:5432/workchord', 'backup:token-abc', 'operator verified backup'])` | — |
| `test_recording_needs_the_key_in_the_environment` | `(tmp_path, sent, monkeypatch)` | — | — |
| `test_a_dry_run_prints_the_payload_without_a_key` | `(tmp_path, monkeypatch, capsys)` | — | — |
| `test_a_rehearsed_acceptance_records_one_event_on_the_release` | *(async)* `(tmp_path, managed_store)` | — | The helper's payload, sent twice, gives one event; a later deployment adds a second. |
| `test_the_acceptance_entrypoint_checks_before_deploying_and_records_after_acceptance` | `()` | — | — |
| `test_an_api_url_with_credentials_is_refused_before_deploying` | `(tmp_path, sent, api_url, capsys)` | `@pytest.mark.parametrize('api_url', ['http://operator:hunter2@127.0.0.1:8480/api', 'https://operator@workchord.example/api'])` | — |
| `test_an_accepted_but_unrecorded_deployment_exits_with_its_own_status` | `()` | — | — |
| `test_a_failed_deployment_record_write_exits_with_the_same_status` | `()` | — | — |
| `test_the_record_writer_arguments_keep_paths_with_spaces_whole` | `()` | — | — |
