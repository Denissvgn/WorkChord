# attest_review_evidence

**Entry point:** `attest_review_evidence` (`http`)
**Source:** [agent_catalog](../modules/agent_catalog.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_catalog](../modules/agent_catalog.md), [agent_routing_policy](../modules/agent_routing_policy.md), and 30 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_catalog](../modules/agent_catalog.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [github_links](../modules/github_links.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [model_identity](../modules/model_identity.md)
- [models_agent](../modules/models_agent.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [mutation_versions](../modules/mutation_versions.md)
- [not_found](../modules/not_found.md)
- [query_limits](../modules/query_limits.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [retained_planning_output](../modules/retained_planning_output.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_agent_planning](../modules/routers_agent_planning.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
- [services_review_evidence](../modules/services_review_evidence.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)
- [url_policy](../modules/url_policy.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as attest_review_evidence
    participant p1 as record_review_evidence
    participant p2 as _handle_agent_error
    participant p3 as require_operator
    participant p4 as acts_as_authenticated_operator
    participant p5 as actor_has_scope
    participant p6 as digest
    participant p7 as command_transaction
    participant p8 as AgentRoutingService._lock_task
    participant p9 as _conflict (backend/app/services/review_evidence.py)
    participant p10 as select_reviewer
    participant p11 as require_workspace_admin_authority
    participant p12 as _conflict (backend/app/services/review_provenance.py)
    participant p13 as AgentRoutingService.lock_selection_inputs
    participant p14 as different_publisher_required
    participant p15 as canonical_routing_json_bytes
    participant p16 as review_history
    participant p17 as process_reactivation_checks
    participant p18 as actor_provenance
    participant p19 as DeliveryDependencyService.reconcile
    participant p20 as _carries_unattributed_run
    participant p21 as check_pending_prerequisites
    participant p22 as DiscussionService.enqueue
    participant p23 as _publisher_step
    participant p24 as resolve
    participant p25 as next_step_for
    participant p26 as _attempt_history
    participant p27 as _event
    participant p28 as local_integrity_refusal
    participant p29 as isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)
    participant p30 as TypeAdapter(…).validate_python
    p0->>p1: record_review_evidence
    p0->>p2: _handle_agent_error
    p1->>p3: require_operator
    p1->>p4: acts_as_authenticated_operator
    p1->>p5: actor_has_scope
    p1->>p6: digest
    p1->>p7: command_transaction
    p1->>p8: AgentRoutingService._lock_task
    p1->>p9: _conflict (backend/app/services/review_evidence.py)
    p1->>p10: select_reviewer
    p3->>p11: require_workspace_admin_authority
    p10->>p12: _conflict (backend/app/services/review_provenance.py)
    p8->>p13: AgentRoutingService.lock_selection_inputs
    p10->>p14: different_publisher_required
    p6->>p15: canonical_routing_json_bytes
    p10->>p16: review_history
    p7->>p17: process_reactivation_checks
    p10->>p18: actor_provenance
    p7->>p19: DeliveryDependencyService.reconcile
    p10->>p20: _carries_unattributed_run
    p7->>p21: check_pending_prerequisites
    p7->>p22: DiscussionService.enqueue
    p10->>p23: _publisher_step
    p10->>p24: resolve
    p12->>p25: next_step_for
    p16->>p26: _attempt_history
    p24->>p27: _event
    p11->>p28: local_integrity_refusal
    p2-->>p29: isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)(exc, AgentPermissionError)
    p1-->>p30: TypeAdapter(…).validate_python(payload)
```

> Call sequence diagram shows 30 of 849 interactions; 819 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 212 (211 omitted); unresolved 1 of 382 (381 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 4 | [backend/app/http_authority.py](../modules/http_authority.md) | internal | 1 |
| `backend/app/http_authority.py:local_integrity_refusal` | 6 | [backend/app/http_authority.py](../modules/http_authority.md) | internal | 1 |
| `backend/app/http_authority.py:request_integrity_refusal` | 7 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 4 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:require_operator` | 3 | - | unresolved | 1 |
| `backend/app/services/agent_service.py:acts_as_authenticated_operator` | 12 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 2 |
| `backend/app/services/agent_service.py:is_operator_principal` | 13 | - | unresolved | 1 |
| `backend/app/services/agent_service.py:actor_has_scope` | 16 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
> Omission summary shows 8 of 208 groups; 200 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 256; effect analysis evaluated: 201, partial: 6, unavailable: 49. Counts include steps omitted from the displayed trace.

Collector observations for 207 source steps with known totals: observed: 1131, emitted: 1098, omitted: 33. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `attest_review_evidence` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `record_review_evidence` | `available` | `partial` | `available` | `23` | `18` | `5` |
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
    s1["1. attest_review_evidence"]
    s2["2. record_review_evidence"]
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
    s1 -->|"record_review_evidence(db, actor, task_id, data, idempotency_key=command.idempotency_key, rationale=command.rationale, correlation_id=command.correlation_id)"| s2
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
    b0["mutation db.add"]
    s2 -. "mutation db.add" .-> b0
    click s1 "../modules/agent_catalog.md"
    click s2 "../modules/services_review_evidence.md"
    click s3 "../modules/app_authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/http_authority.md"
    click s7 "../modules/http_authority.md"
    click s8 "../modules/app_authority.md"
    click s9 "../modules/app_authority.md"
    click s10 "../modules/app_authority.md"
    click s12 "../modules/agent_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `attest_review_evidence` | `task_id: int`, `data: ReviewEvidenceCommand`, `actor: Annotated[AgentActor, Depends(get_model_catalog_principal)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)]` | - | - | `...` |
| `record_review_evidence` | `db`, `actor`, `task_id`, `payload`, `idempotency_key`, `rationale`, `correlation_id` | `ReviewEvidenceIssue`, `ISSUED`, `REVOKED`, `TaskEvent`, `TaskEvent`, `TaskEvent`, `TaskEvent`, `TaskEvent` | - | `{...}`, `{...}` |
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
| attest_review_evidence | record_review_evidence | 136 | `record_review_evidence(db, actor, task_id, data, idempotency_key=command.idempotency_key, rationale=command.rationale, correlation_id=command.correlation_id)` |
| record_review_evidence | require_operator | 325 | `require_operator(db)` |
| require_operator | require_workspace_admin_authority | 165 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 294 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 281 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 286 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| require_operator | db.info.get (backend/app/authority.py:require_operator) | 165 | `db.info.get('authority')` |
| record_review_evidence | acts_as_authenticated_operator | 328 | `acts_as_authenticated_operator(actor, authority)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `record_review_evidence` | 456 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `require_operator` | `db.info.get` | 165 |
| step_limit | `attest_review_evidence` | `first 12 steps` | 0 |
| truncated_flow | `attest_review_evidence` | `depth limit` | 0 |

## Behavior

This flow starts at `attest_review_evidence` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
