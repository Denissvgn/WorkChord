# agent_catalog Module

**Path:** `backend/app/routers/agent_catalog.py`

## Description

Agent capability, profile, and operator-owned model catalog API.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `CATALOG_WRITE_SCOPE`, `AuthorityError` |
| `app.database` | `get_db` |
| `app.models.agent` | `AgentActor` |
| `app.routers.agent` | `_admin_header_actor`, `get_agent_actor`, `get_agent_service`, `refuse_person_without_role`, `require_agent_scopes`, `workspace_admin_actor` |
| `app.routers.agent_planning` | `_handle_agent_error`, `get_agent_planning_command_context` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.agent_routing` | `AgentModelBindingCreate`, `AgentModelBindingDisable`, `AgentModelBindingResponse`, `AgentModelBindingUpdate`, `AgentModelCatalogCreate`, `AgentModelCatalogDisable`, `AgentModelCatalogResponse`, `AgentModelCatalogUpdate`, `AgentModelMutationReceipt` |
| `app.schemas.agent_team_setup` | `AgentTeamRuntimeAcknowledgement` |
| `app.schemas.model_card` | `ModelCardCreate`, `ModelCardImportReport`, `ModelCardImportRequest`, `ModelCardResponse`, `ModelCardRetire`, `ModelCardUpdate` |
| `app.schemas.review_evidence` | `ReviewEvidenceCommand` |
| `app.schemas.routing_calibration` | `RoutingCalibrationContractApprove`, `RoutingCalibrationContractDetail`, `RoutingCalibrationContractListResponse`, `RoutingCalibrationContractRevise`, `RoutingCalibrationContractSubmit` |
| `app.schemas.routing_qualification` | `RoutingQualificationKeyDeclare`, `RoutingQualificationKeyDetail`, `RoutingQualificationKeyRegistryResponse`, `RoutingQualificationKeyRetire`, `RoutingQualificationKeyRevise` |
| `app.schemas.team` | `TeamMemberProfileResponse` |
| `app.security` | `ADMIN_API_KEY_HEADER`, `admin_api_key_is_valid` |
| `app.services.agent_model_catalog_service` | `AgentModelCatalogService`, `AgentModelConflictError` |
| `app.services.agent_planning_service` | `AgentPlanningService` |
| `app.services.agent_profile_catalog_service` | `AgentProfileCatalogService` |
| `app.services.agent_service` | `AgentService`, `actor_has_scope` |
| `app.services.execution_reconciliation` | `reconcile_execution_request` |
| `app.services.model_card_service` | `ModelCardRefusedError`, `ModelCardService` |
| `app.services.planning_window_reconciliation` | `reconcile_window` |
| `app.services.review_evidence` | `record_review_evidence` |
| `app.services.routing_calibration_contract_service` | `RoutingCalibrationContractService` |
| `app.services.routing_qualification_key_service` | `RoutingQualificationKeyService` |
| `app.utils.agent_rationale` | `OptionalEncodedAgentRationale` |
| `app.utils.not_found` | `is_plain_lookup_error` |
| `decimal` | `Decimal` |
| `fastapi` | `APIRouter`, `Depends`, `Header`, `HTTPException`, `Query`, `status` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Annotated`, `Any`, `NoReturn`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/routers/agent_catalog.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/agent_catalog.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (26) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 29 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [CardService](../entities/CardService.md) | Type alias | 823 | `Annotated[ModelCardService, Depends(get_model_card_service)]` | — |
| [CardActor](../entities/CardActor.md) | Type alias | 824 | `Annotated[AgentActor, Depends(get_model_catalog_principal)]` | — |
| [CardCommand](../entities/CardCommand.md) | Type alias | 825 | `Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `get_agent_model_catalog_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> AgentModelCatalogService` | — | Return the request-scoped model control service. |
| `get_model_catalog_principal` | *(async)* `(service: Annotated[AgentService, Depends(get_agent_service)], agent_api_key: Annotated[Optional[str], Header(alias='X-Agent-API-Key')] = None, admin_api_key: Annotated[Optional[str], Header(alias=ADMIN_API_KEY_HEADER)] = None) -> AgentActor` | — | Use the catalog with an agent key, or as a workspace admin. |
| `_refuse_operator_attestation` | `(_exc: Exception) -> NoReturn` | — | An agent without admin is no operator: refuse it with the code the operator check gives. |
| `attest_review_evidence` | *(async)* `(task_id: int, data: ReviewEvidenceCommand, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], db: Annotated[AsyncSession, Depends(get_db, scope='function')], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/tasks/{task_id}/review-evidence', dependencies=[OPERATOR_ATTESTATION])` | Issue or revoke candidate-bound review evidence as the authenticated operator. |
| `reconcile_run_provenance` | *(async)* `(run_id: int, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], db: Annotated[AsyncSession, Depends(get_db, scope='function')], apply: bool = False, expected_evidence_digest: Annotated[str \| None, Query(pattern='^[a-f0-9]{64}$')] = None, archived_acknowledgement: AgentTeamRuntimeAcknowledgement \| None = None, idempotency_key: Annotated[str \| None, Header(alias='Idempotency-Key')] = None, rationale: Annotated[str \| None, Header(alias='X-Agent-Rationale')] = None, correlation_id: Annotated[str \| None, Header(alias='X-Correlation-ID')] = None, encoded_rationale: OptionalEncodedAgentRationale = None)` | `@router.post('/agent/model-catalog/execution-provenance/{run_id}/reconcile', dependencies=[OPERATOR_ATTESTATION])` | Preview historical evidence or atomically apply that preview as a workspace operator. |
| `reconcile_task_planning_window` | *(async)* `(task_id: int, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], db: Annotated[AsyncSession, Depends(get_db, scope='function')], planning_receipt_id: Annotated[int \| None, Query(gt=0)] = None, planning_actor_id: Annotated[int \| None, Query(gt=0)] = None, planning_command_key: Annotated[str \| None, Query(min_length=1, max_length=255)] = None, apply: bool = False, expected_evidence_digest: Annotated[str \| None, Query(pattern='^[a-f0-9]{64}$')] = None, idempotency_key: Annotated[str \| None, Header(alias='Idempotency-Key')] = None, rationale: Annotated[str \| None, Header(alias='X-Agent-Rationale')] = None, correlation_id: Annotated[str \| None, Header(alias='X-Correlation-ID')] = None, encoded_rationale: OptionalEncodedAgentRationale = None)` | `@router.post('/agent/tasks/{task_id}/reconcile-planning-window', dependencies=[OPERATOR_ATTESTATION])` | Inspect or reconcile one task after an independently proved planning cutoff extension. |
| `_handle_model_error` | `(exc: Exception) -> NoReturn` | — | Map stable model-control errors without losing conflict context. |
| `_require_catalog_read` | `(actor: AgentActor) -> None` | — | — |
| `get_profile_skill_catalog` | *(async)* `(actor: Annotated[AgentActor, Depends(get_agent_actor)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/agent/profile-skill-catalog', response_model=list[dict[str, Any]])` | Return code-owned advisory capability definitions. |
| `get_agent_profile_presets` | *(async)* `(actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/agent/profile-presets', response_model=list[dict[str, Any]])` | Return reusable human-reviewable agent profile presets. |
| `get_agent_route_index` | *(async)* `(actor: Annotated[AgentActor, Depends(get_agent_actor)], db: Annotated[AsyncSession, Depends(get_db, scope='function')])` | `@router.get('/agent/routes', response_model=list[dict[str, Any]])` | Return the explainable, non-authorizing agent route index. |
| `apply_agent_profile_preset` | *(async)* `(preset_key: str, actor: Annotated[AgentActor, Depends(get_agent_actor)], db: Annotated[AsyncSession, Depends(get_db, scope='function')], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/profile-presets/{preset_key}/apply', response_model=TeamMemberProfileResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_agent_scopes('team:write'))])` | Materialize a preset through an actor-attributed exact command receipt. |
| `list_agent_model_catalog` | *(async)* `(actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)], include_disabled: Annotated[bool, Query()] = False)` | `@router.get('/agent/model-catalog', response_model=list[AgentModelCatalogResponse])` | Return bounded secret-free provider-neutral model declarations. |
| `get_agent_model_catalog_entry` | *(async)* `(catalog_key: str, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)])` | `@router.get('/agent/model-catalog/{catalog_key}', response_model=AgentModelCatalogResponse)` | Return one catalog declaration by its stable WorkChord key. |
| `create_agent_model_catalog_entry` | *(async)* `(data: AgentModelCatalogCreate, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/model-catalog', response_model=AgentModelMutationReceipt, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_agent_scopes('admin'))])` | Create a model declaration as an admin actor or the operator. |
| `update_agent_model_catalog_entry` | *(async)* `(catalog_id: int, data: AgentModelCatalogUpdate, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.patch('/agent/model-catalog/{catalog_id}', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes('admin'))])` | Optimistically update a model declaration. |
| `disable_agent_model_catalog_entry` | *(async)* `(catalog_id: int, data: AgentModelCatalogDisable, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/model-catalog/{catalog_id}/disable', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes('admin'))])` | Soft-disable a declaration after explicit live-work reconciliation. |
| `list_agent_model_bindings` | *(async)* `(actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)], actor_id: Annotated[int \| None, Query(ge=1)] = None, include_disabled: Annotated[bool, Query()] = False)` | `@router.get('/agent/model-bindings', response_model=list[AgentModelBindingResponse])` | Return actor binding evidence without credentials or runtime logs. |
| `get_agent_model_binding` | *(async)* `(binding_id: int, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)])` | `@router.get('/agent/model-bindings/{binding_id}', response_model=AgentModelBindingResponse)` | Return one binding, including disabled historical evidence. |
| `create_agent_model_binding` | *(async)* `(data: AgentModelBindingCreate, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/model-bindings', response_model=AgentModelMutationReceipt, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_agent_scopes('admin'))])` | Bind an existing actor to one existing catalog entry. |
| `update_agent_model_binding` | *(async)* `(binding_id: int, data: AgentModelBindingUpdate, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.patch('/agent/model-bindings/{binding_id}', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes('admin'))])` | Optimistically update one actor model binding. |
| `disable_agent_model_binding` | *(async)* `(binding_id: int, data: AgentModelBindingDisable, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[AgentModelCatalogService, Depends(get_agent_model_catalog_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/model-bindings/{binding_id}/disable', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes('admin'))])` | Soft-disable a binding without deleting assignment or run evidence. |
| `get_routing_qualification_key_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> RoutingQualificationKeyService` | — | Return the request-scoped qualification key registry. |
| `list_routing_qualification_keys` | *(async)* `(actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingQualificationKeyService, Depends(get_routing_qualification_key_service)], include_retired: Annotated[bool, Query()] = False)` | `@router.get('/agent/routing-qualification-keys', response_model=RoutingQualificationKeyRegistryResponse)` | Return the built-in routing keys and the deployment's declared keys. |
| `get_routing_qualification_key` | *(async)* `(key: str, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingQualificationKeyService, Depends(get_routing_qualification_key_service)])` | `@router.get('/agent/routing-qualification-keys/{key}', response_model=RoutingQualificationKeyDetail)` | Return one declared key with its revisions and the entries and tasks naming it. |
| `declare_routing_qualification_key` | *(async)* `(data: RoutingQualificationKeyDeclare, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingQualificationKeyService, Depends(get_routing_qualification_key_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/routing-qualification-keys', response_model=AgentModelMutationReceipt, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_agent_scopes('admin'))])` | Declare a qualification key, or declare a retired one again, as the operator. |
| `revise_routing_qualification_key` | *(async)* `(key: str, data: RoutingQualificationKeyRevise, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingQualificationKeyService, Depends(get_routing_qualification_key_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.patch('/agent/routing-qualification-keys/{key}', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes('admin'))])` | Optimistically revise an active key's label or description. |
| `retire_routing_qualification_key` | *(async)* `(key: str, data: RoutingQualificationKeyRetire, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingQualificationKeyService, Depends(get_routing_qualification_key_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/routing-qualification-keys/{key}/retire', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes('admin'))])` | Retire a key; refused while a catalog entry or open task requirement names it. |
| `get_routing_calibration_contract_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> RoutingCalibrationContractService` | — | Return the request-scoped calibration contract service. |
| `list_routing_calibration_contracts` | *(async)* `(actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingCalibrationContractService, Depends(get_routing_calibration_contract_service)])` | `@router.get('/agent/routing-calibration-contracts', response_model=RoutingCalibrationContractListResponse)` | Return every calibration contract and whether any is approved. |
| `get_routing_calibration_contract` | *(async)* `(key: str, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingCalibrationContractService, Depends(get_routing_calibration_contract_service)])` | `@router.get('/agent/routing-calibration-contracts/{key}', response_model=RoutingCalibrationContractDetail)` | Return one calibration contract with every revision it has had. |
| `submit_routing_calibration_contract` | *(async)* `(data: RoutingCalibrationContractSubmit, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingCalibrationContractService, Depends(get_routing_calibration_contract_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/routing-calibration-contracts', response_model=AgentModelMutationReceipt, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_agent_scopes('admin'))])` | Submit a new calibration contract as the operator; it starts unapproved. |
| `revise_routing_calibration_contract` | *(async)* `(key: str, data: RoutingCalibrationContractRevise, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingCalibrationContractService, Depends(get_routing_calibration_contract_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.put('/agent/routing-calibration-contracts/{key}', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes('admin'))])` | Submit complete new terms as the next revision; an earlier approval lapses. |
| `approve_routing_calibration_contract` | *(async)* `(key: str, data: RoutingCalibrationContractApprove, actor: Annotated[AgentActor, Depends(get_model_catalog_principal)], service: Annotated[RoutingCalibrationContractService, Depends(get_routing_calibration_contract_service)], command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)])` | `@router.post('/agent/routing-calibration-contracts/{key}/approve', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes('admin'))])` | Approve the submitted terms by revision and digest, as a principal other than the submitter. |
| `get_model_card_service` | *(async)* `(db: Annotated[AsyncSession, Depends(get_db, scope='function')]) -> ModelCardService` | — | Return the request-scoped model card service. |
| `_handle_card_error` | `(exc: Exception) -> NoReturn` | — | Name the offending field for a refused link, as request validation does. |
| `list_model_cards` | *(async)* `(actor: CardActor, service: CardService, provider: Annotated[str \| None, Query(max_length=120)] = None, domain: Annotated[str \| None, Query(max_length=80)] = None, modality: Annotated[str \| None, Query(max_length=120)] = None, max_input_price: Annotated[Decimal \| None, Query(ge=0, max_digits=24, decimal_places=12)] = None, max_output_price: Annotated[Decimal \| None, Query(ge=0, max_digits=24, decimal_places=12)] = None, catalog_key: Annotated[str \| None, Query(max_length=120)] = None, include_retired: Annotated[bool, Query()] = False)` | `@router.get('/agent/model-cards', response_model=list[ModelCardResponse])` | List model cards; every filter given must match. Retired cards only on request. |
| `import_model_cards` | *(async)* `(data: ModelCardImportRequest, actor: CardActor, service: CardService, command: CardCommand)` | `@router.post('/agent/model-cards/import', response_model=ModelCardImportReport, dependencies=[Depends(require_agent_scopes(CATALOG_WRITE_SCOPE))])` | Create or replace cards from a batch; a dry run reports the outcome and writes nothing. |
| `get_model_card` | *(async)* `(card_key: str, actor: CardActor, service: CardService)` | `@router.get('/agent/model-cards/{card_key}', response_model=ModelCardResponse)` | Return one card by key, retired or not. |
| `create_model_card` | *(async)* `(data: ModelCardCreate, actor: CardActor, service: CardService, command: CardCommand)` | `@router.post('/agent/model-cards', response_model=AgentModelMutationReceipt, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_agent_scopes(CATALOG_WRITE_SCOPE))])` | Add a card at revision 1; a key already in use is refused with 409. |
| `update_model_card` | *(async)* `(card_key: str, data: ModelCardUpdate, actor: CardActor, service: CardService, command: CardCommand)` | `@router.patch('/agent/model-cards/{card_key}', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes(CATALOG_WRITE_SCOPE))])` | Replace the named fields of a card at its expected revision. |
| `retire_model_card` | *(async)* `(card_key: str, data: ModelCardRetire, actor: CardActor, service: CardService, command: CardCommand)` | `@router.post('/agent/model-cards/{card_key}/retire', response_model=AgentModelMutationReceipt, dependencies=[Depends(require_agent_scopes(CATALOG_WRITE_SCOPE))])` | Retire a card; it stays readable and marked retired. |
