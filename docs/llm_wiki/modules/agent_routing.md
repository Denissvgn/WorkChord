# agent_routing Module

**Path:** `backend/app/schemas/agent_routing.py`

## Description

Provider-neutral model-routing boundary contracts.

These schemas deliberately contain no credentials, provider endpoints, prompts,
or runtime logs. They normalize the same bounded vocabulary for persistence,
REST, MCP, and deterministic policy tests.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.schemas.review_evidence` | `ScopedReviewEvidence` |
| `app.schemas.supplier_quota` | `SupplierCapacity` |
| `app.services.agent_routing_policy` | `ASSESSMENT_REASON_CODES`, `MAX_ROUTING_CANDIDATES`, `MAX_ROUTING_EXCLUSIONS`, `MAX_ROUTING_PACKET_BYTES`, `MIN_ROUTING_ASSESSMENT_CONFIDENCE`, `ROUTING_PREVIEW_TTL_SECONDS`, `AssessmentReasonCode`, `ContextTier`, `CostTier`, `DifficultyBand`, `LatencyTier`, `ROUTING_POLICY_VERSION`, `ROUTING_SKILL_KEYS`, `ModelEffort`, `ReasoningTier`, `ReviewMode`, `RoutingBlockerCode`, `assessment_confidence_meets_minimum`, `canonical_routing_json_bytes`, `derive_difficulty_band`, `minimum_review_mode`, `review_mode_meets`, `validate_routing_packet_size` |
| `collections.abc` | `Mapping` |
| `datetime` | `datetime` |
| `math` | `math` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `StringConstraints`, `ValidationError`, `field_validator`, `model_validator` |
| `re` | `re` |
| `typing` | `Annotated`, `Any`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/schemas/agent_routing.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/agent_routing.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (35) |
| Outbound | `backend` (3) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 38 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [RoutingKey](../entities/RoutingKey.md) | Type alias | 61 | `Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=1, max_length=120, pattern='^[a-z0-9](?:[a-z0-9._-]*[a-z0-9])?$')]` | — |
| [DifficultyScore](../entities/DifficultyScore.md) | Type alias | 71 | `Annotated[int, Field(strict=True, ge=1, le=3)]` | — |
| [SkillLevel](../entities/SkillLevel.md) | Type alias | 72 | `Annotated[int, Field(strict=True, ge=1, le=5)]` | — |
| [PositiveRevision](../entities/PositiveRevision.md) | Type alias | 73 | `Annotated[int, Field(strict=True, ge=1)]` | — |
| [RoutingDigest](../entities/RoutingDigest.md) | Type alias | 74 | `Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=64, max_length=64, pattern='^[0-9a-f]{64}$')]` | — |
| [RoutingContractModel](../entities/RoutingContractModel.md) | Pydantic model | 224 | `BaseModel` | Strict deterministic base for data crossing a routing boundary. |
| [AgentModelCatalogFields](../entities/AgentModelCatalogFields.md) | Pydantic model | 248 | `RoutingContractModel` | Secret-free provider-neutral model catalog fields. |
| [AgentModelCatalogCreate](../entities/agent_routing_AgentModelCatalogCreate.md) | Pydantic model | 310 | `AgentModelCatalogFields` | Create payload for a catalog entry. |
| [AgentModelCatalogUpdate](../entities/agent_routing_AgentModelCatalogUpdate.md) | Pydantic model | 316 | `RoutingContractModel` | Optimistic partial update for one catalog entry. |
| [AgentModelCatalogDisable](../entities/agent_routing_AgentModelCatalogDisable.md) | Pydantic model | 411 | `RoutingContractModel` | Optimistic soft-disable command for a catalog entry. |
| [AgentModelCardReference](../entities/AgentModelCardReference.md) | Pydantic model | 418 | `RoutingContractModel` | A model card that describes a catalog entry, as named from the catalog read. |
| [AgentModelCatalogResponse](../entities/AgentModelCatalogResponse.md) | Pydantic model | 428 | `AgentModelCatalogFields` | Persisted catalog projection. |
| [AgentModelBindingFields](../entities/AgentModelBindingFields.md) | Pydantic model | 442 | `RoutingContractModel` | Versioned runtime binding owned by one exact actor. |
| [AgentModelBindingCreate](../entities/agent_routing_AgentModelBindingCreate.md) | Pydantic model | 470 | `AgentModelBindingFields` | Create payload for an actor-model binding. |
| [AgentModelBindingUpdate](../entities/agent_routing_AgentModelBindingUpdate.md) | Pydantic model | 476 | `RoutingContractModel` | Optimistic partial update for one actor-model binding. |
| [AgentModelBindingDisable](../entities/agent_routing_AgentModelBindingDisable.md) | Pydantic model | 535 | `RoutingContractModel` | Optimistic soft-disable command for an actor-model binding. |
| [AgentModelBindingResponse](../entities/AgentModelBindingResponse.md) | Pydantic model | 542 | `AgentModelBindingFields` | Persisted binding projection. |
| [AgentModelMutationReceipt](../entities/agent_routing_AgentModelMutationReceipt.md) | Pydantic model | 558 | `RoutingContractModel` | Durable, replay-safe receipt for an operator model mutation. |
| [TaskDifficultyAxes](../entities/agent_routing_TaskDifficultyAxes.md) | Pydantic model | 580 | `RoutingContractModel` | Five governed task-difficulty axes on a closed 1..3 scale. |
| [RequiredModelEnvelope](../entities/agent_routing_RequiredModelEnvelope.md) | Pydantic model | 599 | `RoutingContractModel` | Minimum provider-neutral runtime capabilities required by a task. |
| [TaskRoutingAssessmentFields](../entities/TaskRoutingAssessmentFields.md) | Pydantic model | 647 | `RoutingContractModel` | Immutable assessment bound to one concrete task version. |
| [TaskRoutingAssessmentCreate](../entities/TaskRoutingAssessmentCreate.md) | Pydantic model | 706 | `TaskRoutingAssessmentFields` | Create payload for one append-only assessment. |
| [TaskRoutingAssessmentCommand](../entities/agent_routing_TaskRoutingAssessmentCommand.md) | Pydantic model | 710 | `RoutingContractModel` | Authorized client input; identity and policy fields are server-owned. |
| [PersistedTaskRoutingAssessmentFields](../entities/PersistedTaskRoutingAssessmentFields.md) | Pydantic model | 758 | `BaseModel` | Backward-compatible decoder for rows written under the original v1 schema. |
| [TaskRoutingAssessmentResponse](../entities/TaskRoutingAssessmentResponse.md) | Pydantic model | 853 | `PersistedTaskRoutingAssessmentFields` | Audit-readable assessment projection with fail-closed routeability. |
| [TaskRoutingAssessmentState](../entities/agent_routing_TaskRoutingAssessmentState.md) | Pydantic model | 901 | `RoutingContractModel` | Explicit current, stale, or absent assessment state for one task. |
| [TaskRoutingAssessmentListResponse](../entities/TaskRoutingAssessmentListResponse.md) | Pydantic model | 933 | `RoutingContractModel` | Bounded newest-first assessment history for one task. |
| [TaskRoutingAssessmentMutationReceipt](../entities/agent_routing_TaskRoutingAssessmentMutationReceipt.md) | Pydantic model | 969 | `RoutingContractModel` | Durable replay-safe receipt for an authoritative assessment write. |
| [ReviewerFeasibilityRequest](../entities/agent_routing_ReviewerFeasibilityRequest.md) | Pydantic model | 1017 | `RoutingContractModel` | Proposed delivery identities, never a dispatch request. |
| [ReviewerFeasibility](../entities/agent_routing_ReviewerFeasibility.md) | Pydantic model | 1028 | `RoutingContractModel` | Visible facts for the requested reviewer. No preview token or candidate approval. |
| [AgentRoutingPreviewCreate](../entities/agent_routing_AgentRoutingPreviewCreate.md) | Pydantic model | 1050 | `RoutingContractModel` | Non-dispatching exact-actor preview bound to current task state. |
| [AgentRoutingCandidate](../entities/agent_routing_AgentRoutingCandidate.md) | Pydantic model | 1076 | `RoutingContractModel` | One eligible actor plus exact model-binding candidate. |
| [AgentRoutingExclusion](../entities/agent_routing_AgentRoutingExclusion.md) | Pydantic model | 1167 | `RoutingContractModel` | Bounded reason evidence for one ineligible actor/binding pair. |
| [AgentRoutingPreviewResponse](../entities/agent_routing_AgentRoutingPreviewResponse.md) | Pydantic model | 1300 | `RoutingContractModel` | Expiring non-dispatch result over a digest-bound routing input snapshot. |
| [RoutingCandidateSummary](../entities/RoutingCandidateSummary.md) | Pydantic model | 1437 | `RoutingContractModel` | Compact ordered eligible-candidate evidence retained on assignment. |
| [RoutingExclusionSummary](../entities/RoutingExclusionSummary.md) | Pydantic model | 1451 | `RoutingContractModel` | Compact actionable exclusion evidence retained on assignment. |
| [RoutingTrustLineage](../entities/RoutingTrustLineage.md) | Pydantic model | 1482 | `RoutingContractModel` | Secret-free identities responsible for each routing evidence boundary. |
| [RoutingDecisionSnapshot](../entities/RoutingDecisionSnapshot.md) | Pydantic model | 1517 | `RoutingContractModel` | Immutable server-generated evidence for one exact routing selection. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_normalize_tags` | `(values: list[Any], *, label: str) -> list[str]` | — | — |
| `_normalize_routing_keys` | `(values: list[Any], *, label: str, maximum_entries: int = MAX_REQUIRED_SKILLS) -> list[str]` | — | — |
| `_normalize_qualification_keys` | `(value: Any, *, label: str) -> Any` | — | Normalize qualification key names; whether each is known is checked later. |
| `_normalize_required_skill_levels` | `(value: Any) -> Any` | — | — |
| `_normalize_assessment_reason_codes` | `(value: Any) -> Any` | — | — |
| `_strip_nonempty_assessment_text` | `(value: str) -> str` | — | — |
| `_validate_assessment_band_and_review` | `(value: Any) -> None` | — | — |
