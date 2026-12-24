# reconcile_task_planning_window

**Entry point:** `reconcile_task_planning_window` (`http`)
**Source:** [agent_catalog](../modules/agent_catalog.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_catalog](../modules/agent_catalog.md), [agent_model_catalog_service](../modules/agent_model_catalog_service.md), and 33 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_catalog](../modules/agent_catalog.md)
- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_planning_service](../modules/agent_planning_service.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [execution_reconciliation](../modules/execution_reconciliation.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [model_identity](../modules/model_identity.md)
- [models_agent](../modules/models_agent.md)
- [models_identity](../modules/models_identity.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [mutation_versions](../modules/mutation_versions.md)
- [not_found](../modules/not_found.md)
- [planning_window_reconciliation](../modules/planning_window_reconciliation.md)
- [query_limits](../modules/query_limits.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_agent_planning](../modules/routers_agent_planning.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
- [snapshot_service](../modules/snapshot_service.md)
- [sql_semantics](../modules/sql_semantics.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
- [task_hierarchy_service](../modules/task_hierarchy_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as reconcile_task_planning_window
    participant p1 as reconcile_window
    participant p2 as _handle_model_error
    participant p3 as require_operator
    participant p4 as acts_as_authenticated_operator
    participant p5 as actor_has_scope
    participant p6 as _handle_agent_error
    participant p7 as command_transaction
    participant p8 as source_receipt_id
    participant p9 as TaskService.get_by_id
    participant p10 as _planning_proof
    participant p11 as original_ownership
    participant p12 as make_window
    participant p13 as seal_authority
    participant p14 as require_workspace_admin_authority
    participant p15 as assignment_context
    participant p16 as authority_stamp
    participant p17 as TaskService._load_iteration_tree
    participant p18 as task_context
    participant p19 as process_reactivation_checks
    participant p20 as authority_matches
    participant p21 as DeliveryDependencyService.reconcile
    participant p22 as check_pending_prerequisites
    participant p23 as DiscussionService.enqueue
    participant p24 as SnapshotService._task_to_export
    participant p25 as actor_provenance
    participant p26 as _json_value
    participant p27 as _snapshot_task
    participant p28 as TaskHierarchyService._load_iteration_tree
    participant p29 as HTTPException (backend/app/routers/agent…cile_task_planning_window)
    participant p30 as _EVIDENCE_DIGEST.fullmatch
    p0->>p1: reconcile_window
    p0->>p2: _handle_model_error
    p1->>p3: require_operator
    p1->>p4: acts_as_authenticated_operator
    p1->>p5: actor_has_scope
    p2->>p6: _handle_agent_error
    p1->>p7: command_transaction
    p1->>p8: source_receipt_id
    p1->>p9: TaskService.get_by_id
    p1->>p10: _planning_proof
    p1->>p11: original_ownership
    p1->>p12: make_window
    p1->>p13: seal_authority
    p3->>p14: require_workspace_admin_authority
    p12->>p15: assignment_context
    p13->>p16: authority_stamp
    p9->>p17: TaskService._load_iteration_tree
    p12->>p18: task_context
    p7->>p19: process_reactivation_checks
    p13->>p20: authority_matches
    p7->>p21: DeliveryDependencyService.reconcile
    p7->>p22: check_pending_prerequisites
    p7->>p23: DiscussionService.enqueue
    p10->>p24: SnapshotService._task_to_export
    p11->>p25: actor_provenance
    p11->>p26: _json_value
    p10->>p27: _snapshot_task
    p17->>p28: TaskHierarchyService._load_iteration_tree
    p0-->>p29: HTTPException (backend/app/routers/agent…cile_task_planning_window)(status_code=422, detail=str(...))
    p1-->>p30: _EVIDENCE_DIGEST.fullmatch(expected_evidence_digest)
```

> Call sequence diagram shows 30 of 834 interactions; 804 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 258 (257 omitted); unresolved 1 of 416 (415 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/planning_window_reconciliation.py:reconcile_window` | 2 | - | external | 21 |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 7 | [backend/app/http_authority.py](../modules/http_authority.md) | internal | 2 |
| `backend/app/http_authority.py:local_integrity_refusal` | 9 | [backend/app/http_authority.py](../modules/http_authority.md) | internal | 1 |
| `backend/app/http_authority.py:request_integrity_refusal` | 10 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 7 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:require_operator` | 6 | - | unresolved | 1 |
| `backend/app/services/agent_service.py:acts_as_authenticated_operator` | 15 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 2 |
| `backend/app/services/agent_service.py:is_operator_principal` | 16 | - | unresolved | 1 |
> Omission summary shows 8 of 190 groups; 182 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 161; effect analysis evaluated: 119, partial: 10, unavailable: 32. Counts include steps omitted from the displayed trace.

Collector observations for 129 source steps with known totals: observed: 768, emitted: 695, omitted: 73. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `reconcile_task_planning_window` | `available` | `partial` | `available` | `13` | `10` | `3` |
| `reconcile_window` | `available` | `partial` | `available` | `28` | `24` | `4` |
| `isinstance (backend/app/services/plan…ation.py:reconcile_window)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_EVIDENCE_DIGEST.fullmatch` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ValueError (backend/app/services/plan…ation.py:reconcile_window)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_operator` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. reconcile_task_planning_window"]
    s2["2. reconcile_window"]
    s3["3. isinstance (backend/app/services/plan…ation.py:reconcile_window)"]
    s4["4. _EVIDENCE_DIGEST.fullmatch"]
    s5["5. ValueError (backend/app/services/plan…ation.py:reconcile_window)"]
    s6["6. require_operator"]
    s7["7. require_workspace_admin_authority"]
    s8["8. is_workspace_admin"]
    s9["9. local_integrity_refusal"]
    s10["10. request_integrity_refusal"]
    s11["11. AuthorityError"]
    s12["12. AuthorityError"]
    s1 -->|"reconcile_window(…)"| s2
    s2 -. "isinstance (backend/app/services/plan…ation.py:reconcile_window)(expected_evidence_digest, str)" .-> s3
    s2 -. "_EVIDENCE_DIGEST.fullmatch(expected_evidence_digest)" .-> s4
    s2 -. "ValueError (backend/app/services/plan…ation.py:reconcile_window)(INVALID_EVIDENCE_DIGEST_MESSAGE)" .-> s5
    s2 -->|"require_operator(db)"| s6
    s6 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s7
    s7 -->|"is_workspace_admin(authority, write=write)"| s8
    s7 -->|"local_integrity_refusal(authority)"| s9
    s9 -->|"request_integrity_refusal(reason, origin, own_origin=True)"| s10
    s10 -->|"AuthorityError('request_integrity_required', ..., extra={...})"| s11
    s10 -->|"AuthorityError('request_integrity_required', #34;This change did not carry your session's request token. Reload your session before submitting it.#34;, extra={...})"| s12
    b0["mutation db.add"]
    s2 -. "mutation db.add" .-> b0
    b1["mutation result.update"]
    s2 -. "mutation result.update" .-> b1
    b2["mutation db.add"]
    s2 -. "mutation db.add" .-> b2
    click s1 "../modules/agent_catalog.md"
    click s2 "../modules/planning_window_reconciliation.md"
    click s6 "../modules/app_authority.md"
    click s7 "../modules/http_authority.md"
    click s8 "../modules/http_authority.md"
    click s9 "../modules/http_authority.md"
    click s10 "../modules/http_authority.md"
    click s11 "../modules/app_authority.md"
    click s12 "../modules/app_authority.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `reconcile_task_planning_window` | `task_id: int`, `actor: Annotated[AgentActor, Depends(get_model_catalog_principal)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `planning_receipt_id: Annotated[int \| None, Query(gt=0)]`, `planning_actor_id: Annotated[int \| None, Query(gt=0)]`, `planning_command_key: Annotated[str \| None, Query(min_length=1, max_length=255)]`, `apply: bool`, `expected_evidence_digest: Annotated[str \| None, Query(pattern='^[a-f0-9]{64}$')]` | `AgentModelConflictError` | - | `...` |
| `reconcile_window` | `db`, `actor`, `task_id`, `receipt_id`, `planning_actor_id`, `planning_command_key`, `apply`, `expected_evidence_digest` | `INVALID_EVIDENCE_DIGEST_MESSAGE`, `Task`, `Task`, `Iteration`, `CommandAudit`, `ACTION`, `CommandAudit`, `ACTION` | `result[...]`, `task.execution_planning_window` | `previous.details[...]`, `result`, `result` |
| `isinstance (backend/app/services/plan…ation.py:reconcile_window)` | - | - | - | - |
| `_EVIDENCE_DIGEST.fullmatch` | - | - | - | - |
| `ValueError (backend/app/services/plan…ation.py:reconcile_window)` | - | - | - | - |
| `require_operator` | `db` | - | - | `require_workspace_admin_authority(...)` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| reconcile_task_planning_window | reconcile_window | 188 | `reconcile_window(db, actor, task_id, planning_receipt_id, apply=apply, planning_actor_id=planning_actor_id, planning_command_key=planning_command_key, expected_evidence_digest=expected_evidence_digest, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)` |
| reconcile_window | isinstance (backend/app/services/plan…ation.py:reconcile_window) | 318 | `isinstance(expected_evidence_digest, str)` |
| reconcile_window | _EVIDENCE_DIGEST.fullmatch | 319 | `_EVIDENCE_DIGEST.fullmatch(expected_evidence_digest)` |
| reconcile_window | ValueError (backend/app/services/plan…ation.py:reconcile_window) | 321 | `ValueError(INVALID_EVIDENCE_DIGEST_MESSAGE)` |
| reconcile_window | require_operator | 322 | `require_operator(db)` |
| require_operator | require_workspace_admin_authority | 165 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 294 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 281 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 286 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `reconcile_window` | 458 |
| mutation | `result.update` | `reconcile_window` | 460 |
| mutation | `db.add` | `reconcile_window` | 461 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `reconcile_window` | `isinstance` | 318 |
| unresolved_call | `reconcile_window` | `_EVIDENCE_DIGEST.fullmatch` | 319 |
| external_call | `reconcile_window` | `ValueError` | 321 |
| step_limit | `reconcile_task_planning_window` | `first 12 steps` | 0 |
| truncated_flow | `reconcile_task_planning_window` | `depth limit` | 0 |

## Behavior

This flow starts at `reconcile_task_planning_window` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
