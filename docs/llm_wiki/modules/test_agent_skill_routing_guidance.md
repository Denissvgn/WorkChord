# test_agent_skill_routing_guidance Module

**Path:** `backend/tests/test_agent_skill_routing_guidance.py`

## Description

Contract coverage for MAR-SKILL-001, MAR-SKILL-002, and MAR-PKG-001.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `mcp_agent_tools` |
| `app.agent_contract` | `MODEL_AWARE_ROUTING_FEATURE`, `agent_contract_features`, `AGENT_CONTRACT_FEATURES` |
| `app.main` | `app` |
| `app.mcp_server` | `mcp` |
| `app.routers` | `agent` |
| `app.schemas.agent` | `AgentActorDrain`, `AgentHarnessSession`, `AgentMergeClose`, `AgentRecoveryRelease`, `AgentWorkSubmit`, `ModelAwareAgentTaskAssignmentCreate`, `ModelAwareAgentTaskAssignmentUpdate`, `ModelAwareAgentWorkBegin`, `MAX_ASSIGNMENT_HARNESS_SESSIONS`, `MAX_RUN_HARNESS_SESSIONS` |
| `app.schemas.agent_routing` | `AgentRoutingPreviewCreate`, `TaskRoutingAssessmentCommand` |
| `app.schemas.agent_team_setup` | `ROLE_PACKAGE_COMPATIBILITY`, `ROLE_SCOPE_PRESETS` |
| `app.schemas.execution_usage` | `ExecutionUsageWrite` |
| `app.server_features` | `SERVER_FEATURES` |
| `app.services` | `delivery_merge_gate` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `scripts` | `build_agent_skills` |
| `zipfile` | `ZipFile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/agent_contract.py"]
    n1["backend/app/main.py"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["backend/app/mcp_server.py"]
    n4["backend/app/routers/agent.py"]
    n5["backend/app/schemas/agent.py"]
    n6["backend/app/schemas/agent_routing.py"]
    n7["backend/app/schemas/agent_team_setup.py"]
    n8["backend/app/schemas/execution_usage.py"]
    n9["backend/app/server_features.py"]
    n10["backend/app/services/delivery_merge_gate.py"]
    n11["backend/tests/test_agent_skill_routing_guidance.py"]
    n1 --> n3
    n1 --> n4
    n2 --> n0
    n2 --> n5
    n2 --> n6
    n2 --> n8
    n3 --> n2
    n3 --> n5
    n4 --> n0
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n5 --> n6
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n3
    n11 --> n4
    n11 --> n5
    n11 --> n6
    n11 --> n7
    n11 --> n8
    n11 --> n9
    n11 --> n10
    click n0 "../modules/agent_contract.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_server.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/schemas_agent.md"
    click n6 "../modules/agent_routing.md"
    click n7 "../modules/agent_team_setup.md"
    click n8 "../modules/schemas_execution_usage.md"
    click n9 "../modules/server_features.md"
    click n10 "../modules/delivery_merge_gate.md"
    click n11 "../modules/test_agent_skill_routing_guidance.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [agent_contract](../modules/agent_contract.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [routers_agent](../modules/routers_agent.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [agent_routing](../modules/agent_routing.md) |
| Outbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Outbound | [schemas_execution_usage](../modules/schemas_execution_usage.md) |
| Outbound | [server_features](../modules/server_features.md) |
| Outbound | [delivery_merge_gate](../modules/delivery_merge_gate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_read` | `(relative: str) -> str` | — | — |
| `_normalized` | `(relative: str) -> str` | — | — |
| `_operation` | `(operation_id: str) -> dict` | — | — |
| `_derived_band` | `(axes: tuple[int, int, int, int, int]) -> str` | — | — |
| `_schema_refs` | `(value: object) -> set[str]` | — | — |
| `test_pm_skill_covers_governed_difficulty_scenarios` | `(label: str, axes: tuple[int, int, int, int, int], expected: str) -> None` | `@pytest.mark.contract`, `@pytest.mark.parametrize(('label', 'axes', 'expected'), [('Known one-file text correction', (1, 1, 1, 1, 1), 'routine'), ('Normal multi-module feature', (2, 2, 2, 2, 2), 'standard'), ('Novel cross-repository migration', (3, 2, 3, 3, 3), 'advanced'), ('Small authentication permission change', (1, 1, 1, 3, 3), 'advanced'), ('Large repetitive rename', (1, 1, 1, 1, 1), 'routine')])` | — |
| `test_pm_skill_hard_gates_selection_before_cost` | `() -> None` | `@pytest.mark.contract` | — |
| `test_pm_skill_distinguishes_model_and_external_blockers` | `() -> None` | `@pytest.mark.contract` | — |
| `test_worker_skill_obeys_selected_binding_without_expanding_authority` | `() -> None` | `@pytest.mark.contract` | — |
| `test_reviewer_role_has_its_own_package_within_the_verifier_preset` | `() -> None` | `@pytest.mark.contract` | — |
| `test_model_aware_operation_contract_is_feature_gated` | `() -> None` | `@pytest.mark.contract` | — |
| `test_model_aware_package_contract_matches_live_rest_and_mcp` | *(async)* `() -> None` | `@pytest.mark.contract`, `@pytest.mark.asyncio` | — |
| `test_server_advertises_complete_model_aware_feature` | `() -> None` | `@pytest.mark.contract` | — |
| `test_distributed_review_guides_identify_the_verdict_and_its_receipt` | `(tmp_path)` | `@pytest.mark.contract` | — |
| `test_role_versions_are_new_frozen_identities` | `() -> None` | `@pytest.mark.contract` | — |
| `test_generated_submission_contract_includes_canonical_progress` | `() -> None` | `@pytest.mark.contract` | — |
| `test_generated_usage_contract_matches_the_registered_schema` | `() -> None` | `@pytest.mark.contract` | — |
| `test_review_session_and_release_operations_match_live_rest_and_mcp` | *(async)* `() -> None` | `@pytest.mark.contract`, `@pytest.mark.asyncio` | — |
| `test_role_guidance_names_only_live_tools_routes_and_arguments` | *(async)* `() -> None` | `@pytest.mark.contract`, `@pytest.mark.asyncio` | — |
| `test_role_guidance_separates_a_held_approval_from_acceptance` | `() -> None` | `@pytest.mark.contract` | — |
| `test_role_guidance_states_the_session_and_recovery_limits_the_server_enforces` | `() -> None` | `@pytest.mark.contract` | — |
| `test_role_guidance_refusal_codes_and_fields_exist_in_the_server` | `() -> None` | `@pytest.mark.contract` | — |
