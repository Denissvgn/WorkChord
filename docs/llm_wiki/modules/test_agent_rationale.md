# test_agent_rationale Module

**Path:** `backend/tests/test_agent_rationale.py`

## Description

A command reason in any language reaches the server in ``X-Agent-Rationale-Base64`` and is stored as typed.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `mcp_server` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentIdempotencyRecord`, `AgentTaskAssignment`, `AgentTeamApplyRun`, `TaskEvent`, `TaskRoutingAssessment` |
| `app.models.project` | `ProjectUpdateEntry` |
| `app.models.routing_qualification` | `RoutingQualificationKey`, `RoutingQualificationKeyRevision` |
| `app.models.task` | `Task` |
| `app.routers` | `agent` |
| `app.schemas.agent` | `SUPPORTED_AGENT_SCOPES` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.services.agent_routing_service` | `AgentRoutingService` |
| `app.services.agent_service` | `hash_api_key` |
| `app.utils` | `command_reason` |
| `app.utils.agent_rationale` | `decode_agent_rationale` |
| `base64` | `base64` |
| `datetime` | `date` |
| `httpx` | `httpx` |
| `json` | `json` |
| `logging` | `logging` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `sqlalchemy` | `func`, `select` |
| `sys` | `sys` |
| `tests.test_agent_rationale_replay` | `_apply_request`, `_normalized` |
| `tests.test_agent_team_setup` | `example_payload` |
| `tests.test_agent_team_setup_stored_contract` | `store_team` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_agent_rationale.py"]
    n1 --> n0
    click n1 "../modules/test_agent_rationale.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (18) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 18 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Reached](../entities/Reached.md) | 180 | `Exception` | The reason has arrived where the route gives it to its command rules. |
| [_Keyed](../entities/Keyed.md) | 301 | — | The replay helper signs with its own key; this one signs with the operator's. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `encoded` | `(text: str) -> str` | — | — |
| `b64` | `(raw: bytes) -> str` | — | — |
| `test_the_decoder_returns_the_encoded_text` | `(text)` | `@pytest.mark.parametrize('text', ['', 'п', RUSSIAN, 'Checked вручную: модель v2, ок', '«», “”, \'\' and ""', 'Approved 👍 for the run 🚀', 'plain ASCII goes through too', 'a\u200eb\u200fc\u061cd', '\ufeffx\u200dy️\ue000\U000e0001\uffff'])` | — |
| `test_a_broken_encoding_is_refused` | `(value)` | `@pytest.mark.parametrize('value', ['0J8=', '0J+/', '0J 8', '0J%8', 'Причина', '0J8\n', '0J8QQ', 'YR', '0J9', b64(b'\xff'), b64(b'ab\xd0'), b64(b'\xed\xa0\x80'), b64(b'\xc0\xaf')])` | — |
| `test_an_unprintable_character_is_refused` | `(character)` | `@pytest.mark.parametrize('character', ['\x80', '\x85', '\x9f', '\u2028', '\u2029', '\u202a', '\u202e', '\u2066', '\u2069'])` | — |
| `test_the_refused_characters_are_those_of_the_command_reason_without_the_controls_the_command_rules_refuse` | `()` | — | — |
| `_actors` | *(async)* `(factory) -> None` | — | — |
| `client` | `(**headers) -> httpx.AsyncClient` | — | — |
| `command` | `(key: str, reason: str \| None = None, *, plain: str \| bytes \| None = None) -> list[tuple[str, Any]]` | — | The command headers with a reason, encoded unless ``plain`` is given. |
| `url` | `(path: str) -> str` | — | — |
| `recorded` | `(monkeypatch)` | `@pytest.fixture` | Record the reason at the command context, or at the service for the routes that hand it on. |
| `test_the_list_of_routes_is_the_application_s_own` | `()` | — | — |
| `test_every_route_passes_the_decoded_reason_on` | *(async)* `(delivery_store, recorded, method, path)` | `@pytest.mark.parametrize('delivery_store', ['sqlite'], indirect=True)`, `@pytest.mark.parametrize(('method', 'path'), ROUTES, ids=[f'{method} {path}' for method, path in ROUTES])` | — |
| `test_access_is_checked_before_a_broken_encoding` | *(async)* `(delivery_store, monkeypatch, method, path)` | `@pytest.mark.parametrize('delivery_store', ['sqlite'], indirect=True)`, `@pytest.mark.parametrize(('method', 'path'), ROUTES, ids=[f'{method} {path}' for method, path in ROUTES])` | — |
| `_declare` | *(async)* `(http, key: str, headers)` | — | — |
| `_reasons` | *(async)* `(factory, correlation: str) -> list[str]` | — | The reason as every record of one command holds it. |
| `_written` | *(async)* `(factory) -> tuple[int, ...]` | — | — |
| `test_a_reason_is_stored_as_sent` | *(async)* `(delivery_store, reason)` | `@pytest.mark.parametrize('reason', ['п', 'я' * 2000, '水' * 2000, '🚀' * 2000, 'two  spaces,\xa0a no-break space, decomposed é and й, 👩\u200d👩\u200d👧 ❤️, inside\ufeffthis and\u200fthat', '́a leading combining mark', 'Use the «small» model, “as agreed”, \'now\' and "today"', 'Checked вручную: модель v2, ок'], ids=['one code point', '2000 Cyrillic', '2000 CJK', '2000 emoji', 'as typed', 'combining mark', 'quotes', 'mixed'])` | — |
| `test_a_team_apply_run_keeps_the_reason_whole` | *(async)* `(delivery_store, reason)` | `@pytest.mark.parametrize('reason', ['п' * 2000, '🚀' * 2000, RUSSIAN], ids=['2000 Cyrillic', '2000 emoji', 'Russian'])`, `@pytest.mark.usefixtures('deployed_agent_skill_release')` | — |
| `test_a_header_that_cannot_be_used_is_refused_and_nothing_is_written` | *(async)* `(delivery_store, headers)` | `@pytest.mark.parametrize('headers', [[(PLAIN, ''), (ENCODED, '0J8=')], [(PLAIN, ''), (ENCODED, b64(b'\xed\xa0\x80'))], [(PLAIN, 'Checked'), (ENCODED, encoded(RUSSIAN))], [(PLAIN, 'Checked'), (ENCODED, '')], [(PLAIN, ''), (PLAIN, 'Checked'), (ENCODED, encoded(RUSSIAN))], [(PLAIN, ''), (ENCODED, encoded(RUSSIAN)), (ENCODED, encoded(RUSSIAN))]], ids=['padding', 'surrogate', 'both', 'empty beside plain', 'a second plain header', 'twice'])` | — |
| `test_an_optional_route_refuses_the_new_header_alone` | *(async)* `(delivery_store, path, apply)` | `@pytest.mark.parametrize('path', ['/api/agent/model-catalog/execution-provenance/999999/reconcile', '/api/agent/tasks/999999/reconcile-planning-window'])`, `@pytest.mark.parametrize('apply', [False, True])` | — |
| `test_a_required_route_answers_the_missing_header_as_before` | *(async)* `(delivery_store, path)` | `@pytest.mark.parametrize('path', ['/api/agent/routing-qualification-keys', '/api/agent/assignments'])` | — |
| `_without_input` | `(answer) -> str` | — | The answer with the quoted input removed, so that a plain and an encoded defect can be compared. |
| `test_an_encoded_defect_is_refused_as_the_same_plain_defect` | *(async)* `(delivery_store, family)` | `@pytest.mark.parametrize('family', FAMILIES)` | — |
| `test_the_order_of_refusals_is_that_of_the_route_family` | *(async)* `(delivery_store, family)` | `@pytest.mark.parametrize('family', FAMILIES)` | A header defect comes before a wrong path value only in the planning dependency; the encoded form changes neither. |
| `test_the_two_forms_of_one_text_are_one_command` | *(async)* `(delivery_store, first_form)` | `@pytest.mark.parametrize('first_form', ['plain', 'encoded'])` | — |
| `test_a_command_recorded_before_the_change_replays_its_receipt` | *(async)* `(delivery_store)` | — | — |
| `_ready_task` | *(async)* `(factory, scenario) -> tuple[int, int]` | — | A task that can be assigned, and a worker that can take it. |
| `test_the_assessment_and_dispatch_bodies_keep_a_text_the_header_points_to` | *(async)* `(delivery_store, monkeypatch, text)` | `@pytest.mark.parametrize('text', ['б' * 2001, 'r' * 8000, 'Order \u202ereversed\u202c here'], ids=['2001 Cyrillic', '8000 letters', 'bidirectional control'])` | The page sends the sentence below in the header for such a text; the body field holds the text whole. |
| `test_an_mcp_rationale_is_stored_as_given` | *(async)* `(delivery_store, rationale)` | `@pytest.mark.parametrize('rationale', [RUSSIAN, '0J_RgNC40LzQtdGA'], ids=['Russian', 'looks like base64url'])` | — |
| `test_no_reason_reaches_a_log` | *(async)* `(delivery_store, caplog)` | — | — |
| `_marks_an_empty_reason` | `(text: str) -> bool` | — | — |
| `test_an_empty_reason_is_answered_with_the_marks_the_page_looks_for` | *(async)* `(delivery_store, family)` | `@pytest.mark.parametrize('family', FAMILIES)` | — |
