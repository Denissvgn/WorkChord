# test_agent_team_setup Module

**Path:** `backend/tests/test_agent_team_setup.py`

## Description

Contract and service coverage for portable agent-team setup.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `mcp_agent_tools`, `database` |
| `app.authority` | `internal_authority`, `internal_authority` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.mcp_server` | `mcp` |
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry`, `AgentModelBinding`, `AgentTeamTopologyMember`, `AgentTeamApplyRun`, `AgentTeamTopology`, `AgentTeamApplyRun` |
| `app.models.identity` | `Principal`, `Principal`, `WorkspaceMembership` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.agent_team_setup` | `MAX_AGENT_TEAM_MANIFEST_BYTES`, `AgentTeamApplyRequest`, `AgentTeamCurrentMember`, `AgentTeamCurrentSnapshot`, `AgentTeamManifestRequest`, `AgentTeamMaster`, `AgentTeamPlanRequest`, `AgentTeamReconciliationClass`, `AgentTeamRuntimeAcknowledgement`, `parse_agent_team_master`, `reconcile_agent_team_master` |
| `app.services.agent_routing_policy` | `evaluate_model_envelope` |
| `app.services.agent_service` | `AgentService`, `hash_api_key` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupConflictError`, `AgentTeamSetupService`, `_digest` |
| `app.services.identity_service` | `initialize_control_plane`, `initialize_control_plane`, `initialize_control_plane` |
| `app.utils.time` | `utc_now` |
| `copy` | `deepcopy` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession`, `async_sessionmaker`, `create_async_engine` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_agent_team_setup.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_agent_team_setup.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (8) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 25 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [CapturingCredentialSink](../entities/CapturingCredentialSink.md) | 73 | — | — |
| [FailingOnceCredentialSink](../entities/FailingOnceCredentialSink.md) | 94 | `CapturingCredentialSink` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `example_payload` | `() -> dict[str, Any]` | — | — |
| `operator` | `() -> AgentActor` | — | — |
| `test_master_is_canonical_secret_free_and_forward_versioned` | `() -> None` | `@pytest.mark.contract` | — |
| `test_master_rejects_role_identity_binding_and_size_mutations` | `() -> None` | `@pytest.mark.contract` | — |
| `test_reconciliation_is_stable_and_never_hard_deletes` | `() -> None` | `@pytest.mark.contract` | — |
| `onboarding_access_mode` | `(request, monkeypatch)` | `@pytest.fixture(params=['trusted_local', 'managed'])` | — |
| `test_fresh_apply_replay_onboarding_and_runtime_readiness` | *(async)* `(db_session: AsyncSession, onboarding_access_mode) -> None` | `@pytest.mark.asyncio` | — |
| `test_confirmed_identity_replacement_disables_old_actor` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.asyncio` | — |
| `test_uncertain_delivery_requires_explicit_new_reference_recovery` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.asyncio` | — |
| `test_mcp_registers_secret_free_setup_status_read_only` | *(async)* `() -> None` | `@pytest.mark.asyncio` | — |
| `test_topologies_share_catalog_and_profile_references_not_identities` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.asyncio` | — |
| `test_revision_bound_acknowledgement_with_database_scenarios` | *(async)* `(delivery_store, onboarding_access_mode)` | — | — |
| `test_starting_points_offer_a_valid_catalog_filled_template_and_the_applied_manifest` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `_named_team` | *(async)* `(db_session: AsyncSession, key: str)` | — | Apply the example as a team whose topology is not named like the template. |
| `_assert_dry_run_changed_nothing` | *(async)* `(db_session: AsyncSession, topology, runs: int) -> None` | — | — |
| `test_plan_for_the_configured_team_key_uses_its_current_revision` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_plan_for_another_topology_key_is_an_identity_mismatch_not_a_stale_revision` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_plan_after_a_real_revision_change_is_a_revision_conflict` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_template_on_a_configured_team_names_that_team` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `db_session_factory` | *(async)* `(request, db_session_factory)` | `@pytest.fixture` | — |
| `_apply_example` | *(async)* `(db_session: AsyncSession, payload: dict[str, Any], key: str)` | — | — |
| `test_declared_tool_tags_are_optional_validated_and_digest_neutral` | `() -> None` | `@pytest.mark.contract` | — |
| `test_declared_tool_tags_stay_unverified_until_the_binding_carries_them` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_reconciliation_without_declarations_records_no_tool_capabilities` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_largest_declaration_keeps_apply_status_and_handoff_valid` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `team_with_unconfirmed_delivery` | *(async)* `(db_session: AsyncSession) -> tuple[AgentTeamSetupService, FailingOnceCredentialSink, int, str]` | — | Apply the example team with one member's key delivery left uncertain. |
| `payload_members` | `(payload: dict[str, Any]) -> list[dict[str, Any]]` | — | — |
| `added_worker` | `(payload: dict[str, Any], key: str) -> dict[str, Any]` | — | — |
| `test_unrelated_unconfirmed_delivery_warns_without_blocking` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_plan_without_warnings_keeps_its_digest_without_the_warnings_key` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_plan_changing_unconfirmed_member_stays_blocked` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_plan_depending_on_unconfirmed_member_reference_is_blocked` | *(async)* `(db_session: AsyncSession, reference: str) -> None` | `@both_databases`, `@pytest.mark.asyncio`, `@pytest.mark.parametrize('reference', ['credential_ref', 'runtime_ref'])` | — |
