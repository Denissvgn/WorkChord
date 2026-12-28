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
| `app.schemas.agent` | `AgentActorDrain`, `AgentHarnessSession`, `AgentMergeClose`, `AgentRecoveryRelease`, `AgentRetainedEstimate`, `AgentWorkSubmit`, `ModelAwareAgentTaskAssignmentCreate`, `ModelAwareAgentTaskAssignmentUpdate`, `ModelAwareAgentWorkBegin`, `MAX_ASSIGNMENT_HARNESS_SESSIONS`, `MAX_RUN_HARNESS_SESSIONS` |
| `app.schemas.agent_routing` | `AgentRoutingPreviewCreate`, `TaskRoutingAssessmentCommand` |
| `app.schemas.agent_team_setup` | `ROLE_PACKAGE_COMPATIBILITY`, `ROLE_SCOPE_PRESETS` |
| `app.schemas.execution_usage` | `ExecutionUsageWrite` |
| `app.schemas.task` | `TaskBatchUpdateRequest`, `TaskUpdate` |
| `app.schemas.task_domain` | `RootBlocker`, `TaskAction`, `TaskActionBlocker`, `TaskActionRequest` |
| `app.schemas.task_model_choice` | `SetTaskModel` |
| `app.server_features` | `SERVER_FEATURES` |
| `app.services` | `delivery_merge_gate` |
| `app.services.delivery_dependency_service` | `reopen_step` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `scripts` | `build_agent_skills` |
| `sys` | `sys` |
| `typing` | `get_args` |
| `zipfile` | `ZipFile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_agent_skill_routing_guidance.py"]
    n1 --> n0
    click n1 "../modules/test_agent_skill_routing_guidance.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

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
| `test_close_out_and_refusal_guidance_matches_the_server` | *(async)* `() -> None` | `@pytest.mark.contract`, `@pytest.mark.asyncio` | The reopen command, the root blocker and the capacity refusal fields are what the PM guidance names. |
