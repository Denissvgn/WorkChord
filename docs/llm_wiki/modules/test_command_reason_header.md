# test_command_reason_header Module

**Path:** `backend/tests/test_command_reason_header.py`

## Description

A command reason in any script reaches the server as percent-encoded UTF-8 in X-Command-Reason.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_release` |
| `app.models.identity` | `CommandAudit` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.utils.command_reason` | `MalformedCommandReason`, `decode_command_reason`, `encode_command_reason` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_owner_override_acceptance` | `acceptance_body`, `owner_client`, `policy_scope` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_release.py"]
    n1["backend/app/models/identity.py"]
    n2["backend/app/models/task.py"]
    n3["backend/app/models/task_brief.py"]
    n4["backend/app/utils/command_reason.py"]
    n5["backend/tests/test_command_reason_header.py"]
    n6["backend/tests/test_delivery_scenarios.py"]
    n7["backend/tests/test_managed_authority.py"]
    n8["backend/tests/test_owner_override_acceptance.py"]
    n0 --> n4
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n6 --> n2
    n7 --> n1
    n7 --> n2
    n7 --> n6
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n6
    n8 --> n7
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/models_identity.md"
    click n2 "../modules/models_task.md"
    click n3 "../modules/models_task_brief.md"
    click n4 "../modules/command_reason.md"
    click n5 "../modules/test_command_reason_header.md"
    click n6 "../modules/test_delivery_scenarios.md"
    click n7 "../modules/test_managed_authority.md"
    click n8 "../modules/test_owner_override_acceptance.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [models_task_brief](../modules/models_task_brief.md) |
| Outbound | [command_reason](../modules/command_reason.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |
| Outbound | [test_owner_override_acceptance](../modules/test_owner_override_acceptance.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_the_encoded_value_is_latin1_safe_and_decodes_to_the_reason` | `()` | — | — |
| `test_a_plain_reason_must_be_one_line_of_printable_text` | `()` | — | — |
| `test_a_malformed_encoded_value_is_refused` | `(value)` | `@pytest.mark.parametrize('value', ["utf-8''%D0", "utf-8''%ZZ", "utf-8''has space", "utf-8''%C3%28", "utf-8''тест", *UNPRINTABLE])` | — |
| `_audit_reasons` | *(async)* `(factory, correlation_id)` | — | — |
| `test_a_review_override_keeps_a_cyrillic_reason_in_the_record_and_the_audit` | *(async)* `(managed_store)` | — | — |
| `test_a_system_close_with_an_override_accepts_a_cyrillic_reason_and_a_plain_one` | *(async)* `(managed_store)` | — | — |
| `test_a_malformed_encoded_reason_is_refused_with_a_stated_error` | *(async)* `(managed_store)` | — | — |
| `test_a_reason_with_a_control_character_is_refused_on_the_review_override_route` | *(async)* `(managed_store, encoded)` | `@pytest.mark.parametrize('encoded', ['%00', '%0A', '%0D', '%1B', '%C2%85', '%E2%80%AE'])` | — |
| `test_a_plain_reason_with_a_control_byte_is_refused_on_the_review_override_route` | *(async)* `(managed_store, raw)` | `@pytest.mark.parametrize('raw', [b'Owner checked\x85FAKE line', b'Owner checked\x9b31m', b'Owner\x7fchecked'])` | — |
| `test_a_plain_printable_latin1_reason_is_kept_unchanged` | *(async)* `(managed_store)` | — | — |
| `test_the_release_client_sends_an_encoded_latin1_safe_reason` | `()` | — | — |
