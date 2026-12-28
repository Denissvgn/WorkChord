# test_agent_rationale_replay Module

**Path:** `backend/tests/test_agent_rationale_replay.py`

## Description

Requests without the encoded reason header are answered and stored as they were before that header existed.

``tests/fixtures/agent-rationale-replay.json`` holds the answers, the stored reasons and the audit entries that the
code gave before ``X-Agent-Rationale-Base64`` was added. This module records it and checks it; it imports nothing of
the new code, so the recording runs on the older commit. To record, copy this file into a checkout of that commit and
run it with ``AGENT_RATIONALE_REPLAY_RECORD=<path of the fixture>`` on SQLite (``-k sqlite``).

One route of each way the reason is validated is replayed: the planning dependency, a team handler, a service command,
and a route where the header is optional. Each request has an idempotency key of its own. Times, random identifiers,
digests and the Pydantic version in an error link are replaced, as they differ between runs.

A refusal is compared byte for byte. An accepted request is compared field by field: every recorded field must still be
there with its value, and a field added later is not a difference, since the older commit cannot record it.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentIdempotencyRecord`, `AgentTeamApplyRun`, `TaskEvent` |
| `app.models.identity` | `CommandAudit` |
| `app.models.project` | `ProjectUpdateEntry` |
| `app.services.agent_service` | `hash_api_key` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `sqlalchemy` | `select` |
| `tests.test_agent_team_setup` | `example_payload` |
| `tests.test_agent_team_setup_stored_contract` | `store_team` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/app/models/agent.py"]
    n2["backend/app/models/identity.py"]
    n3["backend/app/models/project.py"]
    n4["backend/app/services/agent_service.py"]
    n5["backend/tests/test_agent_rationale.py"]
    n6["backend/tests/test_agent_rationale_replay.py"]
    n7["backend/tests/test_agent_rationale_scripts.py"]
    n8["backend/tests/test_agent_team_setup.py"]
    n9["backend/tests/test_agent_team_setup_stored_contract.py"]
    n10["backend/tests/test_delivery_scenarios.py"]
    n1 --> n3
    n3 --> n1
    n4 --> n1
    n4 --> n2
    n5 --> n0
    n5 --> n1
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n7 --> n0
    n7 --> n1
    n7 --> n4
    n7 --> n6
    n7 --> n8
    n7 --> n9
    n7 --> n10
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n4
    n8 --> n10
    n9 --> n0
    n9 --> n1
    n9 --> n8
    n10 --> n0
    n10 --> n4
    click n0 "../modules/app_main.md"
    click n1 "../modules/models_agent.md"
    click n2 "../modules/models_identity.md"
    click n3 "../modules/models_project.md"
    click n4 "../modules/agent_service.md"
    click n5 "../modules/test_agent_rationale.md"
    click n6 "../modules/test_agent_rationale_replay.md"
    click n7 "../modules/test_agent_rationale_scripts.md"
    click n8 "../modules/test_agent_team_setup.md"
    click n9 "../modules/test_agent_team_setup_stored_contract.md"
    click n10 "../modules/test_delivery_scenarios.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_agent_rationale](../modules/test_agent_rationale.md) |
| Inbound | [test_agent_rationale_scripts](../modules/test_agent_rationale_scripts.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [test_agent_team_setup](../modules/test_agent_team_setup.md) |
| Outbound | [test_agent_team_setup_stored_contract](../modules/test_agent_team_setup_stored_contract.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Replay](../entities/Replay.md) | 99 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_normalized` | `(text: str) -> str` | — | — |
| `_differences` | `(recorded: Any, current: Any, where: str = '') -> list[str]` | — | Where ``current`` lacks or changes something ``recorded`` holds; JSON texts are compared by their content. |
| `_reason_records` | `(stored: list[dict]) -> tuple[list[dict], set]` | — | The records that hold the command's text or audit entry, and the reasons the command audit rows hold. |
| `_team` | *(async)* `(factory, client: httpx.AsyncClient) -> dict[str, Any]` | — | A saved team and one of its applicable plans, so that each apply request stores a run. |
| `_apply_request` | *(async)* `(client: httpx.AsyncClient, points: dict[str, Any]) -> dict[str, Any]` | — | — |
| `_replay` | *(async)* `(factory, scenario) -> dict[str, Any]` | — | — |
| `test_requests_without_the_encoded_header_are_answered_and_stored_as_before` | *(async)* `(delivery_store)` | — | — |
