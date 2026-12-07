# reconcile_run_provenance

**Entry point:** `reconcile_run_provenance` (`http`)
**Source:** [agent_catalog](../modules/agent_catalog.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_catalog](../modules/agent_catalog.md), [agent_model_catalog_service](../modules/agent_model_catalog_service.md), and 22 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_catalog](../modules/agent_catalog.md)
- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [authority](../modules/authority.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [commands](../modules/commands.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [execution_reconciliation](../modules/execution_reconciliation.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_agent](../modules/models_agent.md)
- [models_identity](../modules/models_identity.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_agent_planning](../modules/routers_agent_planning.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
- [sql_semantics](../modules/sql_semantics.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as reconcile_run_provenance
    participant p1 as reconcile_execution_request
    participant p2 as _handle_model_error
    participant p3 as require_operator
    participant p4 as acts_as_authenticated_operator
    participant p5 as actor_has_scope
    participant p6 as reconcile_execution
    participant p7 as require_workspace_admin_authority
    participant p8 as command_transaction
    participant p9 as _digest
    participant p10 as _observations
    participant p11 as _canonical_json
    participant p12 as process_reactivation_checks
    participant p13 as _json_value
    participant p14 as DeliveryDependencyService.reconcile
    participant p15 as check_pending_prerequisites
    participant p16 as DiscussionService.enqueue
    participant p17 as _ack_at_begin
    participant p18 as _model_at_begin
    participant p19 as recover_terminal_observation
    participant p20 as ensure_agent_team_secret_free
    participant p21 as json_text_field
    participant p22 as ReactivationService.evaluate_waiting
    participant p23 as _refuse_open_prerequisites
    participant p24 as _actor_binding_ids
    participant p25 as _latest_configuration
    participant p26 as DeliveryDependencyService.validate_cycles
    participant p27 as DiscussionService.recipient_authorized
    participant p28 as no_output_corroborated
    participant p29 as HTTPException (backend/app/routers/agent…:reconcile_run_provenance)
    participant p30 as exc.detail (backend/app/routers/agent…og.py:_handle_model_error)
    p0->>p1: reconcile_execution_request
    p0->>p2: _handle_model_error
    p1->>p3: require_operator
    p1->>p4: acts_as_authenticated_operator
    p1->>p5: actor_has_scope
    p1->>p6: reconcile_execution
    p3->>p7: require_workspace_admin_authority
    p6->>p8: command_transaction
    p6->>p9: _digest
    p6->>p10: _observations
    p9->>p11: _canonical_json
    p8->>p12: process_reactivation_checks
    p10->>p13: _json_value
    p8->>p14: DeliveryDependencyService.reconcile
    p8->>p15: check_pending_prerequisites
    p8->>p16: DiscussionService.enqueue
    p10->>p17: _ack_at_begin
    p10->>p18: _model_at_begin
    p10->>p19: recover_terminal_observation
    p11->>p20: ensure_agent_team_secret_free
    p13->>p21: json_text_field
    p12->>p22: ReactivationService.evaluate_waiting
    p15->>p23: _refuse_open_prerequisites
    p18->>p24: _actor_binding_ids
    p18->>p25: _latest_configuration
    p14->>p26: DeliveryDependencyService.validate_cycles
    p16->>p27: DiscussionService.recipient_authorized
    p19->>p28: no_output_corroborated
    p0-->>p29: HTTPException (backend/app/routers/agent…:reconcile_run_provenance)(status_code=422, detail=str(...))
    p2-->>p30: exc.detail (backend/app/routers/agent…og.py:_handle_model_error)
```

> Call sequence diagram shows 30 of 515 interactions; 485 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 128 (127 omitted); unresolved 1 of 287 (286 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 4 | [backend/app/http_authority.py](../modules/http_authority.md) | internal | 1 |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 4 | [backend/app/authority.py](../modules/authority.md) | internal | 2 |
| `backend/app/authority.py:require_operator` | 3 | - | unresolved | 1 |
| `backend/app/services/agent_service.py:acts_as_authenticated_operator` | 9 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 2 |
| `backend/app/services/agent_service.py:is_operator_principal` | 10 | - | unresolved | 1 |
| `backend/app/services/agent_service.py:actor_has_scope` | 13 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/services/agent_service.py:actor_scopes` | 14 | - | external | 2 |
| `backend/app/services/execution_reconciliation.py:reconcile_execution_request` | 2 | [backend/app/authority.py](../modules/authority.md) | internal | 1 |
> Omission summary shows 8 of 99 groups; 91 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 101; effect analysis evaluated: 75, partial: 3, unavailable: 23. Counts include steps omitted from the displayed trace.

Collector observations for 78 source steps with known totals: observed: 439, emitted: 429, omitted: 10. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `reconcile_run_provenance` | `available` | `partial` | `available` | `11` | `10` | `1` |
| `reconcile_execution_request` | `available` | `partial` | `available` | `10` | `9` | `1` |
| `require_operator` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/authority.py:require_operator)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `acts_as_authenticated_operator` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `is_operator_principal` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `actor.name.startswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `person_operator_name` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. reconcile_run_provenance"]
    s2["2. reconcile_execution_request"]
    s3["3. require_operator"]
    s4["4. require_workspace_admin_authority"]
    s5["5. is_workspace_admin"]
    s6["6. AuthorityError"]
    s7["7. AuthorityError"]
    s8["8. db.info.get (backend/app/authority.py:require_operator)"]
    s9["9. acts_as_authenticated_operator"]
    s10["10. is_operator_principal"]
    s11["11. actor.name.startswith"]
    s12["12. person_operator_name"]
    s1 -->|"reconcile_execution_request(…)"| s2
    s2 -->|"require_operator(db)"| s3
    s3 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s4
    s4 -->|"is_workspace_admin(authority, write=write)"| s5
    s4 -->|"AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')"| s6
    s4 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s7
    s3 -. "db.info.get (backend/app/authority.py:require_operator)('authority')" .-> s8
    s2 -->|"acts_as_authenticated_operator(actor, authority)"| s9
    s9 -->|"is_operator_principal(actor)"| s10
    s10 -. "actor.name.startswith(PERSON_OPERATOR_NAME_PREFIX)" .-> s11
    s9 -->|"person_operator_name(authority.principal_id)"| s12
    click s1 "../modules/agent_catalog.md"
    click s2 "../modules/execution_reconciliation.md"
    click s3 "../modules/authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/authority.md"
    click s7 "../modules/authority.md"
    click s9 "../modules/agent_service.md"
    click s10 "../modules/agent_service.md"
    click s12 "../modules/agent_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `reconcile_run_provenance` | `run_id: int`, `actor: Annotated[AgentActor, Depends(get_model_catalog_principal)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `apply: bool`, `expected_evidence_digest: Annotated[str \| None, Query(pattern='^[a-f0-9]{64}$')]`, `archived_acknowledgement: AgentTeamRuntimeAcknowledgement \| None`, `idempotency_key: Annotated[str \| None, Header(alias='Idempotency-Key')]`, `rationale: Annotated[str \| None, Header(alias='X-Agent-Rationale')]` | `AgentModelConflictError` | - | `...` |
| `reconcile_execution_request` | `db`, `actor`, `run_id`, `apply`, `expected_evidence_digest`, `archived_acknowledgement`, `idempotency_key`, `rationale` | - | - | `...` |
| `require_operator` | `db` | - | - | `require_workspace_admin_authority(...)` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/authority.py:require_operator)` | - | - | - | - |
| `acts_as_authenticated_operator` | `actor: AgentActor`, `authority` | `ADMIN_KEY_PRINCIPAL_NAME` | - | `False`, `...`, `...` |
| `is_operator_principal` | `actor: AgentActor` | `ADMIN_KEY_PRINCIPAL_NAME`, `PERSON_OPERATOR_NAME_PREFIX` | - | `...` |
| `actor.name.startswith` | - | - | - | - |
| `person_operator_name` | `principal_id: int` | `PERSON_OPERATOR_NAME_PREFIX` | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| reconcile_run_provenance | reconcile_execution_request | 138 | `reconcile_execution_request(db, actor, run_id, apply=apply, expected_evidence_digest=expected_evidence_digest, archived_acknowledgement=archived_acknowledgement, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)` |
| reconcile_execution_request | require_operator | 462 | `require_operator(db)` |
| require_operator | require_workspace_admin_authority | 114 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 121 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | AuthorityError | 124 | `AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')` |
| require_workspace_admin_authority | AuthorityError | 125 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| require_operator | db.info.get (backend/app/authority.py:require_operator) | 114 | `db.info.get('authority')` |
| reconcile_execution_request | acts_as_authenticated_operator | 465 | `acts_as_authenticated_operator(actor, authority)` |
| acts_as_authenticated_operator | is_operator_principal | 149 | `is_operator_principal(actor)` |
| is_operator_principal | actor.name.startswith | 134 | `actor.name.startswith(PERSON_OPERATOR_NAME_PREFIX)` |
| acts_as_authenticated_operator | person_operator_name | 156 | `person_operator_name(authority.principal_id)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `require_operator` | `db.info.get` | 114 |
| unresolved_call | `is_operator_principal` | `actor.name.startswith` | 134 |
| step_limit | `reconcile_run_provenance` | `first 12 steps` | 0 |
| truncated_flow | `reconcile_run_provenance` | `depth limit` | 0 |

## Behavior

An authenticated workspace operator can inspect the server evidence for a historical run. An apply request includes the preview digest, a rationale, a correlation ID and an idempotency key. The response distinguishes fields actually applied from facts that remain missing.
