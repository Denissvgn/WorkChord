# reconcile_run_provenance

**Entry point:** `reconcile_run_provenance` (`http`)
**Source:** [agent_catalog](../modules/agent_catalog.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_catalog](../modules/agent_catalog.md), [agent_model_catalog_service](../modules/agent_model_catalog_service.md), and 25 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_catalog](../modules/agent_catalog.md)
- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [commands](../modules/commands.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [execution_reconciliation](../modules/execution_reconciliation.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [model_identity](../modules/model_identity.md)
- [models_agent](../modules/models_agent.md)
- [models_identity](../modules/models_identity.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [not_found](../modules/not_found.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_agent_planning](../modules/routers_agent_planning.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
- [sql_semantics](../modules/sql_semantics.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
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
    participant p6 as _handle_agent_error
    participant p7 as reconcile_execution
    participant p8 as require_workspace_admin_authority
    participant p9 as command_transaction
    participant p10 as _digest
    participant p11 as _observations
    participant p12 as local_integrity_refusal
    participant p13 as _canonical_json
    participant p14 as process_reactivation_checks
    participant p15 as _json_value
    participant p16 as DeliveryDependencyService.reconcile
    participant p17 as check_pending_prerequisites
    participant p18 as DiscussionService.enqueue
    participant p19 as _ack_at_begin
    participant p20 as _model_at_begin
    participant p21 as recover_terminal_observation
    participant p22 as request_integrity_refusal
    participant p23 as ensure_agent_team_secret_free
    participant p24 as json_text_field
    participant p25 as ReactivationService.evaluate_waiting
    participant p26 as _refuse_open_prerequisites
    participant p27 as _actor_binding_ids
    participant p28 as _latest_configuration
    participant p29 as HTTPException (backend/app/routers/agent…:reconcile_run_provenance)
    participant p30 as exc.detail (backend/app/routers/agent…og.py:_handle_model_error)
    p0->>p1: reconcile_execution_request
    p0->>p2: _handle_model_error
    p1->>p3: require_operator
    p1->>p4: acts_as_authenticated_operator
    p1->>p5: actor_has_scope
    p2->>p6: _handle_agent_error
    p1->>p7: reconcile_execution
    p3->>p8: require_workspace_admin_authority
    p7->>p9: command_transaction
    p7->>p10: _digest
    p7->>p11: _observations
    p8->>p12: local_integrity_refusal
    p10->>p13: _canonical_json
    p9->>p14: process_reactivation_checks
    p11->>p15: _json_value
    p9->>p16: DeliveryDependencyService.reconcile
    p9->>p17: check_pending_prerequisites
    p9->>p18: DiscussionService.enqueue
    p11->>p19: _ack_at_begin
    p11->>p20: _model_at_begin
    p11->>p21: recover_terminal_observation
    p12->>p22: request_integrity_refusal
    p13->>p23: ensure_agent_team_secret_free
    p15->>p24: json_text_field
    p14->>p25: ReactivationService.evaluate_waiting
    p17->>p26: _refuse_open_prerequisites
    p20->>p27: _actor_binding_ids
    p20->>p28: _latest_configuration
    p0-->>p29: HTTPException (backend/app/routers/agent…:reconcile_run_provenance)(status_code=422, detail=str(...))
    p2-->>p30: exc.detail (backend/app/routers/agent…og.py:_handle_model_error)
```

> Call sequence diagram shows 30 of 543 interactions; 513 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 130 (129 omitted); unresolved 1 of 298 (297 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 4 | [backend/app/http_authority.py](../modules/http_authority.md) | internal | 1 |
| `backend/app/http_authority.py:request_integrity_refusal` | 7 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 4 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:require_operator` | 3 | - | unresolved | 1 |
| `backend/app/services/agent_service.py:acts_as_authenticated_operator` | 12 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 2 |
| `backend/app/services/agent_service.py:is_operator_principal` | 13 | - | unresolved | 1 |
| `backend/app/services/agent_service.py:actor_has_scope` | 16 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/services/agent_service.py:actor_scopes` | 17 | - | external | 2 |
> Omission summary shows 8 of 114 groups; 106 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 116; effect analysis evaluated: 92, partial: 3, unavailable: 21. Counts include steps omitted from the displayed trace.

Collector observations for 95 source steps with known totals: observed: 503, emitted: 493, omitted: 10. Unavailable totals are excluded.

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
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/authority.py:require_operator)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `acts_as_authenticated_operator` | `available` | `evaluated` | `available` | `6` | `6` | `0` |

```mermaid
flowchart LR
    s1["1. reconcile_run_provenance"]
    s2["2. reconcile_execution_request"]
    s3["3. require_operator"]
    s4["4. require_workspace_admin_authority"]
    s5["5. is_workspace_admin"]
    s6["6. local_integrity_refusal"]
    s7["7. request_integrity_refusal"]
    s8["8. AuthorityError"]
    s9["9. AuthorityError"]
    s10["10. AuthorityError"]
    s11["11. db.info.get (backend/app/authority.py:require_operator)"]
    s12["12. acts_as_authenticated_operator"]
    s1 -->|"reconcile_execution_request(…)"| s2
    s2 -->|"require_operator(db)"| s3
    s3 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s4
    s4 -->|"is_workspace_admin(authority, write=write)"| s5
    s4 -->|"local_integrity_refusal(authority)"| s6
    s6 -->|"request_integrity_refusal(reason, origin, own_origin=True)"| s7
    s7 -->|"AuthorityError('request_integrity_required', ..., extra={...})"| s8
    s7 -->|"AuthorityError('request_integrity_required', #34;This change did not carry your session's request token. Reload your session before submitting it.#34;, extra={...})"| s9
    s4 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s10
    s3 -. "db.info.get (backend/app/authority.py:require_operator)('authority')" .-> s11
    s2 -->|"acts_as_authenticated_operator(actor, authority)"| s12
    click s1 "../modules/agent_catalog.md"
    click s2 "../modules/execution_reconciliation.md"
    click s3 "../modules/app_authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/http_authority.md"
    click s7 "../modules/http_authority.md"
    click s8 "../modules/app_authority.md"
    click s9 "../modules/app_authority.md"
    click s10 "../modules/app_authority.md"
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
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/authority.py:require_operator)` | - | - | - | - |
| `acts_as_authenticated_operator` | `actor: AgentActor`, `authority` | `ADMIN_KEY_PRINCIPAL_NAME` | - | `False`, `...`, `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| reconcile_run_provenance | reconcile_execution_request | 160 | `reconcile_execution_request(db, actor, run_id, apply=apply, expected_evidence_digest=expected_evidence_digest, archived_acknowledgement=archived_acknowledgement, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)` |
| reconcile_execution_request | require_operator | 479 | `require_operator(db)` |
| require_operator | require_workspace_admin_authority | 165 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 294 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 281 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 286 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| require_operator | db.info.get (backend/app/authority.py:require_operator) | 165 | `db.info.get('authority')` |
| reconcile_execution_request | acts_as_authenticated_operator | 482 | `acts_as_authenticated_operator(actor, authority)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `require_operator` | `db.info.get` | 165 |
| step_limit | `reconcile_run_provenance` | `first 12 steps` | 0 |
| truncated_flow | `reconcile_run_provenance` | `depth limit` | 0 |

## Behavior

An authenticated workspace operator can inspect the server evidence for a historical run. An apply request includes the preview digest, a rationale, a correlation ID and an idempotency key. The response distinguishes fields actually applied from facts that remain missing.
