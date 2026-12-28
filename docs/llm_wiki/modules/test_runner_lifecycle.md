# test_runner_lifecycle Module

**Path:** `backend/tests/test_runner_lifecycle.py`

## Description

The shared runner lifecycle reference matches merged code and is built identically into every role.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.agent_contract` | `AGENT_CONTRACT_FEATURES` |
| `app.cli` | `iteration_publish`, `iteration_review` |
| `app.main` | `app` |
| `app.mcp_server` | `mcp` |
| `app.schemas.agent` | `AgentMergeClose`, `AgentWorkSubmit`, `AgentWorkTerminalResponse` |
| `app.server_features` | `SERVER_FEATURES` |
| `app.services` | `delivery_merge_gate` |
| `copy` | `copy` |
| `importlib.util` | `importlib.util` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `scripts` | `build_agent_skills` |
| `shutil` | `shutil` |
| `sys` | `sys` |
| `tarfile` | `tarfile` |
| `urllib.error` | `urllib.error` |
| `zipfile` | `ZipFile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/agent_contract.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/iteration_review.py"]
    n3["backend/app/main.py"]
    n4["backend/app/mcp_server.py"]
    n5["backend/app/schemas/agent.py"]
    n6["backend/app/server_features.py"]
    n7["backend/app/services/delivery_merge_gate.py"]
    n8["backend/tests/test_runner_lifecycle.py"]
    n1 --> n2
    n1 --> n5
    n2 --> n1
    n2 --> n5
    n3 --> n4
    n4 --> n5
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n7
    click n0 "../modules/agent_contract.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_review.md"
    click n3 "../modules/app_main.md"
    click n4 "../modules/mcp_server.md"
    click n5 "../modules/schemas_agent.md"
    click n6 "../modules/server_features.md"
    click n7 "../modules/delivery_merge_gate.md"
    click n8 "../modules/test_runner_lifecycle.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [agent_contract](../modules/agent_contract.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_review](../modules/iteration_review.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [server_features](../modules/server_features.md) |
| Outbound | [delivery_merge_gate](../modules/delivery_merge_gate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_load_example` | `()` | — | — |
| `staged` | `(tmp_path: Path) -> tuple[Path, Path]` | `@pytest.fixture()` | A disposable copy of the sources with the lifecycle adopted and a fresh baseline. |
| `_capabilities` | `(role: str, features, scopes = None) -> dict` | — | — |
| `_states` | `(plan: dict) -> dict[str, str]` | — | — |
| `test_contract_names_only_merged_routes_tools_and_features` | *(async)* `() -> None` | `@pytest.mark.contract`, `@pytest.mark.asyncio` | — |
| `test_reference_documents_the_codes_the_server_returns` | `() -> None` | — | — |
| `test_the_example_follows_the_review_path_the_runner_chooses` | `() -> None` | — | — |
| `test_supported_set_succeeds_for_every_role` | `() -> None` | — | — |
| `test_older_set_falls_back_without_calling_an_unadvertised_operation` | `() -> None` | — | — |
| `test_rejection_names_the_reason_and_stops` | `(role, caps, reason) -> None` | `@pytest.mark.parametrize(('role', 'caps', 'reason'), [('verifier', lambda: _capabilities('worker', SUPPORTED), 'role_mismatch'), ('verifier', lambda: _capabilities('verifier', SUPPORTED, scopes=['verification:read']), 'required_operation_missing'), ('verifier', lambda: _capabilities('verifier', [f for f in OLDER if f != 'verification-v1']), 'required_operation_missing'), ('worker', lambda: {**_capabilities('worker', SUPPORTED), 'api_contract': 'workchord-agent/v2'}, 'api_contract_mismatch'), ('worker', lambda: {**_capabilities('worker', SUPPORTED), 'actor': {'role': 'worker', 'enabled': False, 'lifecycle_state': 'disabled'}}, 'actor_not_active')])` | — |
| `test_unreadable_capabilities_are_unavailable` | `(tmp_path: Path, monkeypatch, capsys) -> None` | — | — |
| `test_the_repository_validates_whether_or_not_the_lifecycle_is_adopted` | `() -> None` | — | — |
| `test_built_archives_carry_one_identical_reference_for_every_role` | `(staged, tmp_path: Path) -> None` | — | — |
| `test_roles_must_adopt_together_and_stay_identical` | `(staged) -> None` | — | — |
| `test_contract_checks_reject_unsupported_declarations` | `(tmp_path: Path, mutate, message) -> None` | `@pytest.mark.parametrize(('mutate', 'message'), [(lambda c: c['operations'][2].update(scope_any=['not:declared']), 'scope the worker role package does not declare'), (lambda c: c['operations'][2].update(requires=['unrequired-feature-v1']), 'does not require'), (lambda c: next((o for o in c['operations'] if o['id'] == 'merge-close')).update(requires=['verification-v1']), 'already requires'), (lambda c: c['operations'][2].update(roles=['auditor']), 'unknown role'), (lambda c: c['operations'].append(copy.deepcopy(c['operations'][2])), 'invalid or repeated')])` | — |
| `test_reference_reply_fields_match_the_schemas` | `() -> None` | — | — |
| `test_unreadable_server_features_are_reported_as_skipped` | `() -> None` | — | — |
| `test_contract_rejects_bad_advertisements_and_methods` | `(tmp_path: Path) -> None` | — | — |
| `test_estimate_needs_both_write_scopes` | `(missing)` | `@pytest.mark.parametrize('missing', ['planning:write', 'recovery:write'])` | — |
