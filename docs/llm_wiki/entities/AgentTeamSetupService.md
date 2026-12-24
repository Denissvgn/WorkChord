# AgentTeamSetupService

**Location:** `backend/app/services/agent_team_setup_service.py:416`
**Kind:** Class
**Bases:** —
**Module:** [agent_team_setup_service](../modules/agent_team_setup_service.md)

## Description

Reconcile one portable topology without making the UI a control plane.

Uses the bundle service's deployed, integrity-validated catalog for role-package compatibility. An unavailable or invalid release fails closed with the existing setup conflict code, including when the application is installed as a wheel without a source checkout.

Team status for a topology (`_status_for_topology`): The stored manifest is read with the stored-contract loader. Each member's contract is judged from its member row, the same contract acknowledgement checks; a member with no row falls back to its manifest entry, and an unreadable row counts as outdated. Outdated members carry `stored_contract_outdated`, are not runtime ready and get no handoff; the topology and the `master` step then carry the same code.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession, *, credential_sink: AgentTeamCredentialSink \| None = None, skill_bundle_service: AgentSkillBundleService \| None = None)` | — | — |
| `_require_operator` | `(actor: AgentActor) -> None` | `@staticmethod` | — |
| `_require_workspace_operator_role` | `() -> None` | — | Refuse a team-setup plan or write by an agent key that is not a workspace operator. |
| `_principal_key` | `(actor: AgentActor) -> str` | `@staticmethod` | — |
| `_supported_features` | `() -> frozenset[str]` | `@staticmethod` | — |
| `_skill_catalog` | `() -> SkillBundleCatalogResponse` | — | — |
| `_role_package_blocker` | `(member: AgentTeamMemberSpec) -> str \| None` | — | Check one pin against the integrity-checked current and retained catalog. |
| `_compatibility_blockers` | *(async)* `(manifest: AgentTeamMaster, *, new_member: AgentTeamMemberSpec \| None = None) -> tuple[str, ...]` | — | — |
| `_person_profile_links` | *(async)* `(members: tuple[AgentTeamMemberSpec, ...]) -> dict[str, bool]` | — | Members whose profile is a person's, by actor key: True when their actor already has that link. |
| `validate` | *(async)* `(actor: AgentActor, request: AgentTeamManifestRequest) -> AgentTeamValidateResponse` | — | Validate canonical bytes plus current server/package compatibility. |
| `_topology` | *(async)* `(topology_key: str, *, for_update: bool = False, load_members: bool = False) -> AgentTeamTopology \| None` | — | — |
| `_current_snapshot` | *(async)* `(manifest: AgentTeamMaster) -> AgentTeamCurrentSnapshot` | — | — |
| `_action_with` | `(action: AgentTeamPlanAction, **updates: Any) -> AgentTeamPlanAction` | `@staticmethod` | — |
| `_extra_scope_plan_items` | `(*, manifest: AgentTeamMaster, member: AgentTeamMemberSpec, member_action: AgentTeamPlanAction, actor: AgentActor, confirmed: frozenset[str] = frozenset()) -> tuple[list[AgentTeamPlanAction], list[AgentTeamPlanWarning]]` | `@staticmethod` | Report the actor's scopes beyond its preset and offer what may change them. |
| `_actor_by_name` | *(async)* `(name: str) -> AgentActor \| None` | — | — |
| `_actual_member_drift` | `(actor: AgentActor, desired: AgentTeamMemberSpec, confirmed_privileged: frozenset[str] = frozenset()) -> tuple[tuple[str, ...], bool]` | `@staticmethod` | — |
| `_topology_identity_mismatch` | *(async)* `(manifest: AgentTeamMaster, *, expected_topology_key: str \| None) -> AgentTeamSetupConflictError` | — | — |
| `plan` | *(async)* `(actor: AgentActor, request: AgentTeamPlanRequest) -> AgentTeamReconciliationPlan` | — | Return the exact current redacted plan without mutating any object. |
| `_connection_manifest` | `(request: AgentTeamConnectPlanRequest, topology: AgentTeamTopology \| None, *, server_url: str, replacement: AgentTeamTopologyMember \| None) -> tuple[AgentTeamMaster, str, AgentTeamMemberSpec \| None]` | — | Save this member without projecting or reordering the other entries. |
| `_connection_member_details` | `(member: AgentTeamMemberSpec) -> dict[str, str]` | `@staticmethod` | — |
| `_registered_actor` | *(async)* `(member: AgentTeamMemberSpec, *, expected_id = None, lock = False) -> AgentActor` | — | Resolve the reviewed identity without creating a profile, actor or credential. |
| `_plan_connection` | *(async)* `(request: AgentTeamConnectPlanRequest, topology: AgentTeamTopology \| None, *, server_url: str) -> tuple[AgentTeamMaster, str, AgentTeamReconciliationPlan]` | — | — |
| `plan_connection` | *(async)* `(actor: AgentActor, request: AgentTeamConnectPlanRequest, *, server_url: str) -> AgentTeamReconciliationPlan` | — | — |
| `_latest_removal_event_id` | *(async)* `(topology_key: str) -> int \| None` | — | — |
| `_find_apply_run` | *(async)* `(*, principal_key: str, idempotency_key: str) -> AgentTeamApplyRun \| None` | — | — |
| `_apply_request_digest` | `(request: AgentTeamApplyRequest, command: AgentPlanningCommandContext) -> str` | `@staticmethod` | — |
| `_new_apply_run` | `(actor: AgentActor, command: AgentPlanningCommandContext, plan: AgentTeamReconciliationPlan, *, idempotency_key: str, request_digest: str, approved_action_ids: tuple[str, ...], confirmed_action_ids: tuple[str, ...]) -> AgentTeamApplyRun` | — | — |
| `_receipt_from_record` | `(record: AgentTeamActionReceiptRecord) -> AgentTeamActionReceipt` | `@staticmethod` | — |
| `_replay_apply` | *(async)* `(run: AgentTeamApplyRun, *, request_digest: str) -> AgentTeamApplyResponse \| None` | — | — |
| `_ensure_topology_for_apply` | *(async)* `(manifest: AgentTeamMaster, run: AgentTeamApplyRun) -> tuple[AgentTeamTopology, bool]` | — | — |
| `_resolve_profile` | *(async)* `(member: AgentTeamMemberSpec, *, linked_actor: AgentActor \| None = None) -> TeamMemberProfile` | — | The member's profile; a person's profile only for an actor that is already linked to it. |
| `_catalog_entries` | *(async)* `(member: AgentTeamMemberSpec) -> dict[str, AgentModelCatalogEntry]` | — | — |
| `_reconcile_bindings` | *(async)* `(*, topology: AgentTeamTopology, actor: AgentActor, member: AgentTeamMemberSpec, entries: dict[str, AgentModelCatalogEntry], allow_binding_replacement: bool = False) -> dict[str, int]` | — | — |
| `_upsert_managed_object` | *(async)* `(*, topology: AgentTeamTopology, object_type: str, logical_key: str, object_id: int, object_revision: int, desired_digest: str, allow_object_replacement: bool = False) -> None` | — | — |
| `_set_member_contract` | `(record: AgentTeamTopologyMember, member: AgentTeamMemberSpec) -> None` | `@staticmethod` | — |
| `_forget_confirmations_not_held` | *(async)* `(topology_key: str) -> None` | — | Drop stored privileged-scope confirmations the member's actor no longer holds. |
| `_member_record` | *(async)* `(topology_id: int, actor_key: str, *, for_update: bool = False) -> AgentTeamTopologyMember \| None` | — | — |
| `_member_has_live_work` | *(async)* `(actor_id: int, *, lock_actor: bool = True) -> bool` | — | — |
| `_stage_event` | *(async)* `(*, event_type: str, actor_id: int \| None, correlation_id: str, idempotency_key: str \| None, payload: dict[str, Any]) -> None` | — | — |
| `_require_unarchived_setup_actor` | *(async)* `(actor_id: int) -> None` | — | — |
| `_apply_create_or_update` | *(async)* `(*, topology: AgentTeamTopology, member: AgentTeamMemberSpec, action: AgentTeamPlanAction, run: AgentTeamApplyRun, is_controller: bool, kept_privileged_scopes: frozenset[str] = frozenset()) -> tuple[AgentTeamActionReceipt, bool]` | — | — |
| `_apply_identity_replacement` | *(async)* `(*, topology: AgentTeamTopology, member: AgentTeamMemberSpec, action: AgentTeamPlanAction, run: AgentTeamApplyRun, is_controller: bool) -> tuple[AgentTeamActionReceipt, bool]` | — | — |
| `_apply_replace_recovery` | *(async)* `(*, topology: AgentTeamTopology, member: AgentTeamMemberSpec, action: AgentTeamPlanAction, run: AgentTeamApplyRun) -> tuple[AgentTeamActionReceipt, bool]` | — | — |
| `_apply_disable` | *(async)* `(*, topology: AgentTeamTopology, action: AgentTeamPlanAction, run: AgentTeamApplyRun) -> tuple[AgentTeamActionReceipt, bool]` | — | — |
| `_member_owns_projects` | *(async)* `(record: AgentTeamTopologyMember) -> bool` | — | — |
| `_disable_member` | *(async)* `(topology: AgentTeamTopology, record: AgentTeamTopologyMember, *, expected_actor_revision: int \| None = None, require_archived: bool = False, **context: Any) -> None` | — | — |
| `_apply_extra_scopes` | *(async)* `(*, topology: AgentTeamTopology, member: AgentTeamMemberSpec, action: AgentTeamPlanAction, run: AgentTeamApplyRun) -> tuple[AgentTeamActionReceipt, bool]` | — | Apply a confirmed keep_extra_scopes or revoke_extra_scopes action. |
| `_record_action_receipt` | *(async)* `(run: AgentTeamApplyRun, receipt: AgentTeamActionReceipt) -> None` | — | — |
| `_execute_action` | *(async)* `(*, manifest: AgentTeamMaster, action: AgentTeamPlanAction, run: AgentTeamApplyRun, confirmed_action_ids: set[str], confirmed_privileged_scopes: dict[str, frozenset[str]] \| None = None) -> tuple[AgentTeamActionReceipt, bool, bool]` | — | — |
| `_profile_revision` | *(async)* `(actor: AgentActor) -> str` | — | — |
| `_binding_revisions` | *(async)* `(actor: AgentActor) -> dict[str, int]` | — | — |
| `_unverified_tool_tags` | *(async)* `(actor: AgentActor \| None, member: AgentTeamMemberSpec) -> dict[str, tuple[str, ...]]` | — | Declared tool tags the binding does not carry yet, per binding key. |
| `_tool_capability_action` | `(gaps: dict[str, tuple[str, ...]]) -> str \| None` | `@staticmethod` | — |
| `_runtime_identity_status` | `(record: AgentTeamTopologyMember, *, expected_instance_id: str, acknowledgement: dict[str, Any]) -> AgentTeamRuntimeIdentityStatus` | `@staticmethod` | Read the acknowledging identity from the acknowledgement, and any change or refusal from stored state. |
| `_handoff` | *(async)* `(*, topology: AgentTeamTopology, manifest: AgentTeamMaster, member_record: AgentTeamTopologyMember, member: AgentTeamMemberSpec) -> AgentTeamRuntimeHandoff \| None` | — | — |
| `_refresh_handoffs` | *(async)* `(topology: AgentTeamTopology, manifest: AgentTeamMaster) -> None` | — | — |
| `_refresh_member_handoff` | *(async)* `(topology: AgentTeamTopology, manifest: AgentTeamMaster, member: AgentTeamMemberSpec) -> None` | — | — |
| `_finish_apply_run` | *(async)* `(run: AgentTeamApplyRun, response: AgentTeamApplyResponse, topology: AgentTeamTopology \| None) -> AgentTeamApplyResponse` | — | — |
| `apply_connection` | *(async)* `(actor: AgentActor, request: AgentTeamConnectApplyRequest, *, command: AgentPlanningCommandContext, server_url: str) -> AgentTeamApplyResponse` | `@atomic_command` | Apply the one reviewed connection and preserve the rest of the team. |
| `apply` | *(async)* `(actor: AgentActor, request: AgentTeamApplyRequest, *, command: AgentPlanningCommandContext) -> AgentTeamApplyResponse` | — | Apply only exact approved action IDs and persist resumable receipts. |
| `_apply` | *(async)* `(actor: AgentActor, request: AgentTeamApplyRequest, *, command: AgentPlanningCommandContext) -> AgentTeamApplyResponse` | — | — |
| `_select_status_topology` | *(async)* `(actor: AgentActor, topology_key: str \| None) -> tuple[AgentTeamTopology \| None, bool]` | — | — |
| `_absent_steps` | `() -> tuple[AgentTeamSetupStep, ...]` | `@staticmethod` | — |
| `list_setup_targets` | *(async)* `() -> list[AgentTeamDirectoryTeam]` | — | List team identities without reading configuration or runtime readiness. |
| `_directory_entry` | `(team: AgentTeamTopology) -> AgentTeamDirectoryEntry` | `@staticmethod` | — |
| `rename_team` | *(async)* `(operator: AgentActor, topology_key: str, data: AgentTeamRename) -> AgentTeamDirectoryEntry` | `@atomic_command` | — |
| `_save_effective_manifest` | *(async)* `(topology: AgentTeamTopology, manifest: AgentTeamMaster, encoded: str) -> None` | — | — |
| `_observe_waiting_removal` | *(async)* `(topology: AgentTeamTopology, actor_key: str) -> tuple[AgentTeamWaitingRemovalPreview, AgentTeamTopologyMember, AgentTeamMaster]` | — | — |
| `preview_waiting_removal` | *(async)* `(topology_key: str, actor_key: str) -> AgentTeamWaitingRemovalPreview` | — | — |
| `remove_waiting_member` | *(async)* `(operator: AgentActor, topology_key: str, actor_key: str, revision: str) -> None` | `@atomic_command` | — |
| `_observe_removal` | *(async)* `(topology: AgentTeamTopology, *, lock_members: bool) -> tuple[AgentTeamRemovalPreview, list[tuple[AgentTeamTopologyMember, AgentActor \| None]]]` | — | — |
| `preview_removal` | *(async)* `(topology_key: str) -> AgentTeamRemovalPreview` | — | — |
| `_archive_removal_acknowledgement` | *(async)* `(topology: AgentTeamTopology, member: AgentTeamTopologyMember) -> None` | — | — |
| `remove_team` | *(async)* `(operator: AgentActor, topology_key: str, revision: str) -> None` | `@atomic_command` | Release held work and remove exactly one team's configuration and mappings. |
| `starting_points` | *(async)* `(actor: AgentActor, *, server_url: str, topology_key: str \| None = None) -> dict[str, Any]` | — | Two places to start editing: the applied manifest, and a template. |
| `_archive_cleanup_draft` | `(topology: AgentTeamTopology, saved: AgentTeamMaster) -> dict[str, Any] \| None` | `@staticmethod` | — |
| `status` | *(async)* `(actor: AgentActor, *, topology_key: str \| None = None) -> AgentTeamStatusResponse` | — | Return backend-derived secret-free setup and runtime readiness. |
| `topology` | *(async)* `(actor: AgentActor \| None, *, topology_key: str \| None = None) -> AgentTeamTopologyResponse` | — | Who is on the team, and which runtime reference runs each member. |
| `report` | *(async)* `(actor: AgentActor, *, topology_key: str \| None = None) -> AgentTeamSetupReport` | — | Return a bounded redacted report without availability overclaims. |
| `_status_for_topology` | *(async)* `(topology: AgentTeamTopology, *, can_mutate: bool, persist_state: bool, project_pm: tuple[int \| None, int] \| None = None) -> AgentTeamStatusResponse` | — | — |
| `_count_ack_attempt` | `(member: AgentTeamTopologyMember) -> None` | `@staticmethod` | — |
| `_account_ack_attempt` | *(async)* `(api_key: str, supplied_instance_id: str \| None) -> None` | — | Count this acknowledgement attempt against the limit, and turn away a foreign identity. |
| `acknowledge_runtime` | *(async)* `(api_key: str, acknowledgement: AgentTeamRuntimeAcknowledgement) -> AgentTeamRuntimeAcknowledgementResponse` | — | Accept only the exact restricted onboarding handoff acknowledgement. |
| `_acknowledge_runtime_locked` | *(async)* `(actor: AgentActor, acknowledgement: AgentTeamRuntimeAcknowledgement) -> AgentTeamRuntimeAcknowledgementResponse` | — | — |
| `acknowledge_runtime_identity_change` | *(async)* `(actor: AgentActor, actor_key: str, request: AgentTeamRuntimeIdentityChangeAcknowledgement, *, command: AgentPlanningCommandContext) -> AgentTeamRuntimeIdentityChangeReceipt` | — | Settle a member's changed runtime identity on an operator's word. |
| `membership_boundary` | *(async)* `(actor_id: int, *, project_id: int \| None = None) -> AgentTeamMembershipBoundary \| None` | — | Return the live, drift-aware topology boundary for one bound actor. |
| `require_dispatch_member` | *(async)* `(principal: AgentActor, target_actor_id: int, *, project_id: int \| None = None) -> AgentTeamMembershipBoundary \| None` | — | Fail closed when a bound caller selects outside its active roster. |
| `_project_allows` | `(project_id: int \| None, action: str) -> bool` | — | Whether the caller's authority covers the project, without raising. |
| `_whole_team_readiness` | `(boundary: AgentTeamMembershipBoundary) -> AgentRoutingTopologyReadiness` | `@staticmethod` | — |
| `readiness_gate` | *(async)* `(principal: AgentActor, *, verifier_actor_id: int \| None = None, project_id: int \| None = None, action: str = 'manage', observed_boundaries: dict[int, AgentTeamMembershipBoundary \| None] \| None = None) -> tuple[AgentRoutingTopologyReadiness, dict[str, Any]]` | — | Judge routing readiness and say who is missing when it is not met. |
| `routing_readiness` | *(async)* `(actor: AgentActor, *, project_id: int \| None = None, observed_boundaries: dict[int, AgentTeamMembershipBoundary \| None] \| None = None) -> AgentRoutingTopologyReadiness` | — | Project authoritative setup state into the rollout readiness hook. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamSetupService (backend/app/services/agent_team_setup_service.py)"]
    n1["_seed_team (backend/app/cli/demo_workspace.py)"]
    n2["admin_read_team_setup_status (backend/app/mcp_agent_tools.py)"]
    n3["get_agent_capabilities (backend/app/mcp_agent_tools.py)"]
    n4["get_agent_team_setup_status (backend/app/mcp_agent_tools.py)"]
    n5["get_agent_team_topology (backend/app/mcp_agent_tools.py)"]
    n6["acknowledge_agent_team_runtime (backend/app/routers/agent.py)"]
    n7["acknowledge_agent_team_runtime_identity_change (backend/app/routers/agent.py)"]
    n8["apply_agent_team_connection (backend/app/routers/agent.py)"]
    n9["apply_agent_team_reconciliation (backend/app/routers/agent.py)"]
    n10["get_agent_capabilities (backend/app/routers/agent.py)"]
    n11["get_agent_team_setup_report (backend/app/routers/agent.py)"]
    n12["get_agent_team_setup_service (backend/app/routers/agent.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/agent_team_setup_service.md"
    click n1 "../modules/demo_workspace.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/mcp_agent_tools.md"
    click n5 "../modules/mcp_agent_tools.md"
    click n6 "../modules/routers_agent.md"
    click n7 "../modules/routers_agent.md"
    click n8 "../modules/routers_agent.md"
    click n9 "../modules/routers_agent.md"
    click n10 "../modules/routers_agent.md"
    click n11 "../modules/routers_agent.md"
    click n12 "../modules/routers_agent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup_service](../modules/agent_team_setup_service.md) | 91 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_team` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `admin_read_team_setup_status` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_agent_capabilities` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_agent_team_setup_status` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_agent_team_topology` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `acknowledge_agent_team_runtime` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `acknowledge_agent_team_runtime_identity_change` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `apply_agent_team_connection` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `apply_agent_team_reconciliation` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `get_agent_capabilities` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `get_agent_team_setup_report` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `get_agent_team_setup_service` | call | [routers_agent](../modules/routers_agent.md) | 1 |

> References: showing 12 of 100 logical references; 88 omitted by the 12-row generated summary limit.
