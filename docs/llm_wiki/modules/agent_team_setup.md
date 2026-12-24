# agent_team_setup Module

**Path:** `backend/app/schemas/agent_team_setup.py`

## Description

Portable agent-team setup, reconciliation, and readiness contracts.

Each role must declare its own immutable role package: the controller `workchord-pm`, workers `workchord-worker`, and verifiers `workchord-reviewer`. Validation rejects any other pairing, so a verifier still declaring the PM package fails before planning.

Those role rules apply to contracts coming in. `load_stored_agent_team_member` and `load_stored_agent_team_master` read what an earlier apply stored with every shape check but tolerate a member that breaks today's role rules: it is marked while read, stays readable wherever it is embedded, and `role_rule_violation()` names the broken rule. A dict round trip drops the mark, so plain data is again checked against today's rules.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.autonomy.canonical` | `ContractRuleError`, `StrictContractModel`, `canonical_json_bytes`, `ensure_secret_free`, `sha256_hex` |
| `app.schemas.network_access` | `NetworkAccess` |
| `app.schemas.pm` | `PMProjectOwnerRead` |
| `app.schemas.project_access` | `ProjectAccessNotice` |
| `datetime` | `datetime` |
| `enum` | `StrEnum` |
| `pydantic` | `ConfigDict`, `Field`, `PrivateAttr`, `ValidationInfo`, `field_validator`, `model_validator` |
| `re` | `re`, `re` |
| `typing` | `Any`, `Literal`, `Mapping` |
| `urllib.parse` | `parse_qsl`, `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/schemas/agent_team_setup.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/agent_team_setup.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (30) |
| Inbound | `scripts` (3) |
| Outbound | `backend` (4) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 37 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ManifestRuleError](../entities/ManifestRuleError.md) | Class | 125 | `ValueError` | A manifest or request rule broken, with a stable ``code`` so a client can word it in the reader's language. |
| [UnsupportedAgentTeamMasterVersion](../entities/UnsupportedAgentTeamMasterVersion.md) | Class | 185 | `ValueError` | Raised when a caller submits an unknown manifest schema version. |
| [AgentTeamReconciliationClass](../entities/agent_team_setup_AgentTeamReconciliationClass.md) | Enum | 189 | `StrEnum` | — |
| [AgentTeamMemberLifecycle](../entities/AgentTeamMemberLifecycle.md) | Enum | 199 | `StrEnum` | — |
| [AgentTeamActionStatus](../entities/AgentTeamActionStatus.md) | Enum | 209 | `StrEnum` | — |
| [AgentTeamSetupModel](../entities/AgentTeamSetupModel.md) | Pydantic model | 255 | `StrictContractModel` | Strict base with JSON-schema metadata shared by setup contracts. |
| [AgentTeamSkillPackage](../entities/agent_team_setup_AgentTeamSkillPackage.md) | Pydantic model | 268 | `AgentTeamSetupModel` | Exact immutable role-package identity expected by one runtime. |
| [AgentTeamMemberSpec](../entities/agent_team_setup_AgentTeamMemberSpec.md) | Pydantic model | 276 | `AgentTeamSetupModel` | Portable desired state for one logical actor/runtime membership. |
| [AgentTeamReadinessPolicy](../entities/AgentTeamReadinessPolicy.md) | Pydantic model | 429 | `AgentTeamSetupModel` | Backend-owned minimum topology needed before runtime readiness. |
| [AgentTeamMaster](../entities/agent_team_setup_AgentTeamMaster.md) | Pydantic model | 441 | `AgentTeamSetupModel` | Canonical portable desired-state document for one agent team. |
| [AgentTeamCurrentMember](../entities/AgentTeamCurrentMember.md) | Pydantic model | 648 | `AgentTeamSetupModel` | Redacted authoritative member projection used by reconciliation. |
| [AgentTeamCurrentSnapshot](../entities/AgentTeamCurrentSnapshot.md) | Pydantic model | 661 | `AgentTeamSetupModel` | Current topology state with installation-local IDs kept separate. |
| [AgentTeamPlanAction](../entities/agent_team_setup_AgentTeamPlanAction.md) | Pydantic model | 673 | `AgentTeamSetupModel` | One stable, redacted reconciliation decision. |
| [AgentTeamPlanWarning](../entities/agent_team_setup_AgentTeamPlanWarning.md) | Pydantic model | 713 | `AgentTeamSetupModel` | A condition the plan leaves in place without being blocked by it. |
| [AgentTeamReconciliationPlan](../entities/agent_team_setup_AgentTeamReconciliationPlan.md) | Pydantic model | 731 | `AgentTeamSetupModel` | Digest-bound dry-run output applied only by exact action ID. |
| [AgentTeamManifestRequest](../entities/AgentTeamManifestRequest.md) | Pydantic model | 979 | `AgentTeamSetupModel` | — |
| [AgentTeamRolePackage](../entities/AgentTeamRolePackage.md) | Pydantic model | 983 | `AgentTeamSkillPackage` | — |
| [AgentTeamArchiveCleanup](../entities/AgentTeamArchiveCleanup.md) | Pydantic model | 987 | `AgentTeamSetupModel` | — |
| [AgentTeamStartingPoints](../entities/agent_team_setup_AgentTeamStartingPoints.md) | Pydantic model | 994 | `AgentTeamSetupModel` | — |
| [AgentTeamValidateResponse](../entities/AgentTeamValidateResponse.md) | Pydantic model | 1006 | `AgentTeamSetupModel` | — |
| [AgentTeamPlanRequest](../entities/AgentTeamPlanRequest.md) | Pydantic model | 1017 | `AgentTeamSetupModel` | — |
| [AgentTeamConnectPlanRequest](../entities/AgentTeamConnectPlanRequest.md) | Pydantic model | 1031 | `AgentTeamSetupModel` | Review one connection against the saved topology. |
| [AgentTeamConnectApplyRequest](../entities/AgentTeamConnectApplyRequest.md) | Pydantic model | 1055 | `AgentTeamConnectPlanRequest` | Confirm the one action returned by Connect. |
| [AgentTeamSetupTarget](../entities/agent_team_setup_AgentTeamSetupTarget.md) | Pydantic model | 1062 | `AgentTeamSetupModel` | — |
| [AgentTeamDirectoryEntry](../entities/AgentTeamDirectoryEntry.md) | Pydantic model | 1076 | `AgentTeamSetupTarget` | — |
| [AgentTeamDirectoryMember](../entities/AgentTeamDirectoryMember.md) | Pydantic model | 1081 | `AgentTeamSetupModel` | — |
| [AgentTeamDirectoryTeam](../entities/AgentTeamDirectoryTeam.md) | Pydantic model | 1086 | `AgentTeamDirectoryEntry` | — |
| [AgentTeamRename](../entities/AgentTeamRename.md) | Pydantic model | 1090 | `AgentTeamSetupModel` | — |
| [AgentTeamRemovalAgent](../entities/AgentTeamRemovalAgent.md) | Pydantic model | 1097 | `AgentTeamSetupModel` | — |
| [AgentTeamRemovalPreview](../entities/agent_team_setup_AgentTeamRemovalPreview.md) | Pydantic model | 1103 | `AgentTeamSetupTarget` | — |
| [AgentTeamRemovalConfirmation](../entities/AgentTeamRemovalConfirmation.md) | Pydantic model | 1111 | `AgentTeamSetupModel` | — |
| [AgentTeamWaitingRemovalPreview](../entities/agent_team_setup_AgentTeamWaitingRemovalPreview.md) | Pydantic model | 1115 | `AgentTeamSetupModel` | — |
| [AgentTeamApplyRequest](../entities/AgentTeamApplyRequest.md) | Pydantic model | 1121 | `AgentTeamSetupModel` | — |
| [AgentTeamActionReceipt](../entities/agent_team_setup_AgentTeamActionReceipt.md) | Pydantic model | 1156 | `AgentTeamSetupModel` | — |
| [AgentTeamApplyResponse](../entities/agent_team_setup_AgentTeamApplyResponse.md) | Pydantic model | 1170 | `AgentTeamSetupModel` | — |
| [AgentTeamRuntimeAcknowledgement](../entities/AgentTeamRuntimeAcknowledgement.md) | Pydantic model | 1195 | `AgentTeamSetupModel` | — |
| [AgentTeamRuntimeAcknowledgementResponse](../entities/AgentTeamRuntimeAcknowledgementResponse.md) | Pydantic model | 1264 | `AgentTeamSetupModel` | — |
| [AgentTeamRuntimeHandoff](../entities/agent_team_setup_AgentTeamRuntimeHandoff.md) | Pydantic model | 1281 | `AgentTeamSetupModel` | — |
| [AgentTeamRuntimeIdentityStatus](../entities/agent_team_setup_AgentTeamRuntimeIdentityStatus.md) | Pydantic model | 1314 | `AgentTeamSetupModel` | Which runtime instance acknowledged a member's handoff, and any change or refusal of it. |
| [AgentTeamRuntimeIdentityChangeAcknowledgement](../entities/AgentTeamRuntimeIdentityChangeAcknowledgement.md) | Pydantic model | 1337 | `AgentTeamSetupModel` | An operator's acknowledgement that a member's runtime identity changed, which settles the change. |
| [AgentTeamRuntimeIdentityChangeReceipt](../entities/agent_team_setup_AgentTeamRuntimeIdentityChangeReceipt.md) | Pydantic model | 1352 | `AgentTeamSetupModel` | — |
| [AgentTeamMemberStatus](../entities/agent_team_setup_AgentTeamMemberStatus.md) | Pydantic model | 1365 | `AgentTeamSetupModel` | — |
| [AgentTeamSetupStep](../entities/agent_team_setup_AgentTeamSetupStep.md) | Pydantic model | 1412 | `AgentTeamSetupModel` | — |
| [AgentTeamStatusResponse](../entities/AgentTeamStatusResponse.md) | Pydantic model | 1427 | `AgentTeamSetupModel` | — |
| [AgentTeamSetupReportCounts](../entities/AgentTeamSetupReportCounts.md) | Pydantic model | 1466 | `AgentTeamSetupModel` | Bounded lifecycle and current-work counts without member internals. |
| [AgentTeamSetupReportEvidence](../entities/AgentTeamSetupReportEvidence.md) | Pydantic model | 1503 | `AgentTeamSetupModel` | Durable reconciliation evidence summarized without action payloads. |
| [AgentTeamTopologyMemberRead](../entities/AgentTeamTopologyMemberRead.md) | Pydantic model | 1521 | `AgentTeamSetupModel` | Which actor a team member is and which runtime reference runs it. |
| [AgentTeamTopologyResponse](../entities/AgentTeamTopologyResponse.md) | Pydantic model | 1543 | `AgentTeamSetupModel` | The team as a reader sees it: members, roles, model bindings and runtime references. |
| [AgentTeamDispatchAvailability](../entities/AgentTeamDispatchAvailability.md) | Pydantic model | 1567 | `AgentTeamSetupModel` | Explicitly withhold availability claims without task-bound evidence. |
| [AgentTeamSetupReport](../entities/AgentTeamSetupReport.md) | Pydantic model | 1597 | `AgentTeamSetupModel` | Portable redacted topology report derived only from current server state. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `validation_error_item` | `(error: Mapping[str, Any]) -> dict[str, Any]` | — | One refused rule as a client reads it, without the input. |
| `_ensure_secret_free` | `(value: Any) -> None` | — | Run the shared contract checks and name the rule they refuse. |
| `_normalize_unique_keys` | `(values: tuple[str, ...], *, label: str) -> tuple[str, ...]` | — | — |
| `_validate_reference` | `(value: str, *, label: str) -> str` | — | — |
| `ensure_agent_team_secret_free` | `(value: Any) -> None` | — | Enforce setup-specific secret, prompt, environment, and log exclusions. |
| `parse_agent_team_master` | `(value: Any) -> AgentTeamMaster` | — | Validate one supported manifest and return its canonical model. |
| `load_stored_agent_team_member` | `(payload: str) -> AgentTeamMemberSpec` | — | Read a member contract an earlier apply stored. |
| `load_stored_agent_team_master` | `(payload: str) -> AgentTeamMaster` | — | Read a stored manifest the way ``load_stored_agent_team_member`` does. |
| `_member_projection` | `(member: AgentTeamMemberSpec) -> dict[str, Any]` | — | — |
| `_build_action` | `(*, desired: AgentTeamMaster, actor_key: str, classification: AgentTeamReconciliationClass, operation: str, target_actor_id: int \| None, expected_object_revision: int \| None, expected_actor_revision: int \| None, before: dict[str, Any] \| None, after: dict[str, Any] \| None, blocker_code: str \| None = None, requires_confirmation: bool = False, authority_change: bool = False) -> AgentTeamPlanAction` | — | — |
| `build_agent_team_create_action` | `(desired: AgentTeamMaster, member: AgentTeamMemberSpec) -> AgentTeamPlanAction` | — | — |
| `reconcile_agent_team_master` | `(desired: AgentTeamMaster, current: AgentTeamCurrentSnapshot) -> AgentTeamReconciliationPlan` | — | Derive a deterministic, non-destructive baseline reconciliation plan. |
| `validate_team_display_name` | `(value: str) -> str` | — | — |
