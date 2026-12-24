# test_agent_team_setup Module

**Path:** `backend/tests/test_agent_team_setup.py`

## Description

Contract and service coverage for portable agent-team setup.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `mcp_agent_tools` |
| `app.authority` | `internal_authority`, `internal_authority` |
| `app.commands` | `command_transaction` |
| `app.config` | `get_settings`, `get_settings` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `app.mcp_server` | `mcp` |
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry`, `AgentModelBinding`, `AgentTeamTopology`, `AgentTeamTopologyMember`, `AgentTeamApplyRun`, `AgentTeamTopology`, `AgentTeamApplyRun`, `TaskEvent`, `TaskEvent`, `AgentTeamTopologyMember`, `AgentTeamTopologyMember`, `TaskEvent`, `AgentModelBinding` |
| `app.models.identity` | `Principal`, `Principal`, `WorkspaceMembership`, `CommandAudit`, `CommandAudit` |
| `app.models.team_member` | `TeamMemberProfile`, `TeamMemberProfile` |
| `app.routers.agent` | `get_agent_team_setup_service` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.agent_team_setup` | `MAX_AGENT_TEAM_MANIFEST_BYTES`, `AgentTeamApplyRequest`, `AgentTeamConnectApplyRequest`, `AgentTeamConnectPlanRequest`, `AgentTeamCurrentMember`, `AgentTeamCurrentSnapshot`, `AgentTeamManifestRequest`, `AgentTeamMaster`, `AgentTeamPlanRequest`, `AgentTeamReconciliationClass`, `AgentTeamRename`, `AgentTeamRuntimeAcknowledgement`, `parse_agent_team_master`, `reconcile_agent_team_master`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS`, `ROLE_SCOPE_PRESETS` |
| `app.services.agent_profile_catalog_service` | `AgentProfileCatalogService` |
| `app.services.agent_routing_policy` | `evaluate_model_envelope` |
| `app.services.agent_service` | `AgentService`, `hash_api_key`, `actor_scopes`, `actor_scopes`, `actor_scopes`, `actor_scopes`, `actor_scopes`, `actor_scopes`, `actor_scopes`, `actor_scopes`, `actor_scopes` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupConflictError`, `AgentTeamSetupService`, `_digest` |
| `app.services.identity_service` | `initialize_control_plane`, `initialize_control_plane`, `initialize_control_plane`, `initialize_control_plane` |
| `app.services.operating_teams` | `initialize_team_policy` |
| `app.utils.time` | `utc_now` |
| `copy` | `deepcopy` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `tests.support.both_databases` | `both_databases`, `both_databases_session_factory` |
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
| Inbound | `backend` (12) |
| Outbound | `backend` (22) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 34 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [CapturingCredentialSink](../entities/CapturingCredentialSink.md) | 81 | — | — |
| [FailingOnceCredentialSink](../entities/FailingOnceCredentialSink.md) | 102 | `CapturingCredentialSink` | — |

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
| `test_starting_points_offer_a_neutral_catalog_filled_template` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases` | — |
| `_named_team` | *(async)* `(db_session: AsyncSession, key: str, *, payload: dict[str, Any] \| None = None)` | — | Apply the example as a team whose topology is not named like the template. |
| `_assert_dry_run_changed_nothing` | *(async)* `(db_session: AsyncSession, topology, runs: int) -> None` | — | — |
| `test_plan_for_the_configured_team_key_uses_its_current_revision` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_plan_for_another_topology_key_is_an_identity_mismatch_not_a_stale_revision` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_plan_after_a_real_revision_change_is_a_revision_conflict` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_template_on_a_configured_team_preserves_its_member_identities` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases` | — |
| `_apply_example` | *(async)* `(db_session: AsyncSession, payload: dict[str, Any], key: str)` | — | — |
| `test_declared_tool_tags_are_optional_validated_and_digest_neutral` | `() -> None` | `@pytest.mark.contract` | — |
| `test_declared_tool_tags_stay_unverified_until_the_binding_carries_them` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_reconciliation_without_declarations_records_no_tool_capabilities` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_largest_declaration_keeps_apply_status_and_handoff_valid` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `team_with_unconfirmed_delivery` | *(async)* `(db_session: AsyncSession) -> tuple[AgentTeamSetupService, FailingOnceCredentialSink, int, str]` | — | Apply the example team with one member's key delivery left uncertain. |
| `payload_members` | `(payload: dict[str, Any]) -> list[dict[str, Any]]` | — | — |
| `added_worker` | `(payload: dict[str, Any], key: str) -> dict[str, Any]` | — | — |
| `test_connect_adds_only_the_reviewed_agent_even_with_an_unavailable_saved_pin` | *(async)* `(db_session: AsyncSession, monkeypatch: pytest.MonkeyPatch) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_connect_bootstraps_one_pm_and_then_adds_a_worker` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_named_teams_keep_their_handoffs_and_remove_only_the_reviewed_waiting_member` | *(async)* `(db_session)` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_team_settings_are_independently_reviewed_and_applied` | *(async)* `(db_session)` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_connect_refuses_stored_payload_for_a_different_team` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.asyncio` | — |
| `test_unrelated_unconfirmed_delivery_warns_without_blocking` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_plan_without_warnings_keeps_its_digest_without_the_warnings_key` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_plan_changing_unconfirmed_member_stays_blocked` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_plan_depending_on_unconfirmed_member_reference_is_blocked` | *(async)* `(db_session: AsyncSession, reference: str) -> None` | `@both_databases`, `@pytest.mark.asyncio`, `@pytest.mark.parametrize('reference', ['credential_ref', 'runtime_ref'])` | — |
| `_catalog_for` | *(async)* `(db_session: AsyncSession, manifest: AgentTeamMaster) -> None` | — | — |
| `test_a_member_on_a_persons_profile_is_refused_by_validation_plan_and_apply` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_an_existing_link_to_a_persons_profile_is_kept_and_named_in_a_plan_warning` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `_worker_actor` | *(async)* `(db_session: AsyncSession, manifest: AgentTeamMaster) -> AgentActor` | — | — |
| `_grant_extras` | *(async)* `(db_session: AsyncSession, actor: AgentActor, *extras: str) -> None` | — | — |
| `_renamed_worker` | `(manifest: AgentTeamMaster, name: str) -> AgentTeamMaster` | — | — |
| `_apply_plan` | *(async)* `(service: AgentTeamSetupService, manifest: AgentTeamMaster, revision: int, key: str, approve: tuple[str, ...], confirm: tuple[str, ...] = ())` | — | — |
| `_extra_scope_audits` | *(async)* `(db_session: AsyncSession) -> list[tuple[str, list[str], str]]` | — | — |
| `test_reapply_keeps_non_privileged_extras_and_reports_them_in_the_plan` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_privileged_extras_are_dropped_and_audited_unless_the_plan_confirms_keeping_them` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_extras_are_removed_only_by_the_confirmed_revoke_action` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_keeping_and_revoking_the_same_extras_together_is_refused` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_adoption_keeps_read_extras_and_drops_unconfirmed_privileged_ones` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `_member_status_blockers` | *(async)* `(service: AgentTeamSetupService, admin: AgentActor, manifest: AgentTeamMaster, actor_key: str) -> tuple[str, ...]` | — | — |
| `test_an_unchanged_members_unconfirmed_privileged_extras_are_dropped_by_its_confirmed_update` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `by_operation` | `(plan, actor_key: str) -> set[str]` | — | — |
| `test_a_confirmed_keep_of_an_unchanged_members_privileged_extras_is_remembered_until_revoked` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_a_confirmation_is_forgotten_once_its_scope_is_removed_outside_team_setup` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `_controller_with_extras` | *(async)* `(db_session: AsyncSession, manifest: AgentTeamMaster, *extras: str) -> AgentActor` | — | — |
| `_renamed_controller` | `(manifest: AgentTeamMaster, name: str) -> AgentTeamMaster` | — | — |
| `test_a_pm_members_work_execute_is_reported_never_offered_for_keeping_and_dropped` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_a_confirmed_keep_of_a_pm_members_work_execute_is_refused` | *(async)* `(db_session: AsyncSession, monkeypatch: pytest.MonkeyPatch) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_an_unchanged_pm_member_holding_work_execute_is_reported_and_recovered_by_revoke` | *(async)* `(db_session: AsyncSession) -> None` | `@both_databases`, `@pytest.mark.asyncio` | — |
| `test_connect_existing_directory_identity_and_never_provision_from_a_roster` | *(async)* `(db_session)` | `@both_databases`, `@pytest.mark.asyncio` | — |
