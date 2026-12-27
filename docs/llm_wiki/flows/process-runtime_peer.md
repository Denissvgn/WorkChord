# runtime_peer

**Entry point:** `__main__` (`process`)
**Source:** [runtime_peer](../modules/runtime_peer.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_model_catalog_service](../modules/agent_model_catalog_service.md), [agent_routing_policy](../modules/agent_routing_policy.md), and 49 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_rollout](../modules/agent_routing_rollout.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [discussion_service](../modules/discussion_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [execution_reconciliation](../modules/execution_reconciliation.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [identity_service](../modules/identity_service.md)
- [live_attempt](../modules/live_attempt.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [merge_approval](../modules/merge_approval.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [models_agent](../modules/models_agent.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [mutation_versions](../modules/mutation_versions.md)
- [not_found](../modules/not_found.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [query_limits](../modules/query_limits.md)
- [quota_coverage](../modules/quota_coverage.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [retained_planning_output](../modules/retained_planning_output.md)
- [review_provenance](../modules/review_provenance.md)
- [review_workload](../modules/review_workload.md)
- [runtime_peer](../modules/runtime_peer.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_task_approval](../modules/schemas_task_approval.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_review_evidence](../modules/services_review_evidence.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_service](../modules/task_service.md)
- [task_timeline_service](../modules/task_timeline_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

**Related modules:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [schemas_agent](../modules/schemas_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as __main__
    participant p1 as execute
    participant p2 as command_transaction
    participant p3 as AgentService.authenticate
    participant p4 as AgentWorkService.get_work
    participant p5 as AgentWorkService.get_task_context
    participant p6 as AgentWorkService.get_reviews
    participant p7 as AgentWorkService.get_merge_approval
    participant p8 as AgentWorkService._require_any_scope
    participant p9 as authenticate_pm_harness
    participant p10 as receipt
    participant p11 as process_reactivation_checks
    participant p12 as DeliveryDependencyService.reconcile
    participant p13 as check_pending_prerequisites
    participant p14 as closure_assignments
    participant p15 as AgentService._runtime_instance_refused
    participant p16 as DiscussionService.enqueue
    participant p17 as commit_or_flush
    participant p18 as AgentWorkService._current_recovery_codes
    participant p19 as AgentWorkService._work_item
    participant p20 as AgentWorkService._paginate_single_collection
    participant p21 as AgentWorkService._paginate_work_collections
    participant p22 as AgentWorkService._read_actor_queue_revision
    participant p23 as AgentWorkService.actor_response
    participant p24 as AgentWorkService._healthy_execution
    participant p25 as AgentWorkService._live_claim
    participant p26 as AgentWorkService._execution_assignment_view
    participant p27 as AgentWorkService._definition_blockers
    participant p28 as AgentService.get_task_timeline
    participant p29 as print
    participant p30 as <dynamic>
    p0->>p1: execute
    p1->>p2: command_transaction
    p1->>p3: AgentService.authenticate
    p1->>p4: AgentWorkService.get_work
    p1->>p5: AgentWorkService.get_task_context
    p1->>p6: AgentWorkService.get_reviews
    p1->>p7: AgentWorkService.get_merge_approval
    p4->>p8: AgentWorkService._require_any_scope
    p3->>p9: authenticate_pm_harness
    p7->>p10: receipt
    p2->>p11: process_reactivation_checks
    p2->>p12: DeliveryDependencyService.reconcile
    p2->>p13: check_pending_prerequisites
    p6->>p14: closure_assignments
    p3->>p15: AgentService._runtime_instance_refused
    p2->>p16: DiscussionService.enqueue
    p3->>p17: commit_or_flush
    p4->>p18: AgentWorkService._current_recovery_codes
    p4->>p19: AgentWorkService._work_item
    p6->>p20: AgentWorkService._paginate_single_collection
    p4->>p21: AgentWorkService._paginate_work_collections
    p4->>p22: AgentWorkService._read_actor_queue_revision
    p4->>p23: AgentWorkService.actor_response
    p5->>p24: AgentWorkService._healthy_execution
    p5->>p25: AgentWorkService._live_claim
    p5->>p26: AgentWorkService._execution_assignment_view
    p5->>p27: AgentWorkService._definition_blockers
    p5->>p28: AgentService.get_task_timeline
    p0-->>p29: print(json.dumps(...))
    p1-->>p30: <dynamic>
```

> Call sequence diagram shows 30 of 1478 interactions; 1448 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 341 (340 omitted); unresolved 1 of 675 (674 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/tests/support/runtime_peer.py:__main__` | 1 | - | external | 3 |
| `backend/tests/support/runtime_peer.py:execute` | 5 | - | external | 10 |
| `backend/app/commands.py:command_transaction` | 9 | [backend/app/commands.py](../modules/commands.md) | internal | 2 |
| `backend/app/commands.py:current_command` | 10 | - | external | 2 |
| `backend/app/commands.py:current_command` | 10 | - | unresolved | 1 |
| `backend/app/commands.py:command_transaction` | 9 | - | external | 4 |
| `backend/app/commands.py:command_transaction` | 9 | - | unresolved | 17 |
| `backend/app/services/task_reactivation_service.py:process_reactivation_checks` | 19 | [backend/app/services/task_reactivation_service.py](../modules/task_reactivation_service.md) | internal | 2 |
> Omission summary shows 8 of 409 groups; 401 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 463; effect analysis evaluated: 394, partial: 8, unavailable: 61. Counts include steps omitted from the displayed trace.

Collector observations for 402 source steps with known totals: observed: 2316, emitted: 2220, omitted: 96. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `__main__` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `print` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `json.dumps (backend/tests/support/runtime_peer.py:__main__)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `asyncio.run` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `execute` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `create_async_engine` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `<dynamic>` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `async_sessionmaker` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command_transaction` | `available` | `evaluated` | `available` | `12` | `12` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `getattr (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. __main__"]
    s2["2. print"]
    s3["3. json.dumps (backend/tests/support/runtime_peer.py:__main__)"]
    s4["4. asyncio.run"]
    s5["5. execute"]
    s6["6. create_async_engine"]
    s7["7. #60;dynamic#62;"]
    s8["8. async_sessionmaker"]
    s9["9. command_transaction"]
    s10["10. current_command"]
    s11["11. getattr (backend/app/commands.py:current_command)"]
    s12["12. isinstance (backend/app/commands.py:current_command)"]
    s1 -. "print(json.dumps(...))" .-> s2
    s1 -. "json.dumps (backend/tests/support/runtime_peer.py:__main__)(asyncio.run(...))" .-> s3
    s1 -. "asyncio.run(execute(...))" .-> s4
    s1 -->|"execute(json.load(...))"| s5
    s5 -. "create_async_engine(packet[...])" .-> s6
    s5 -. "#60;dynamic#62;(data not statically known)" .-> s7
    s5 -. "async_sessionmaker(engine, expire_on_commit=False)" .-> s8
    s5 -->|"command_transaction(db)"| s9
    s9 -->|"current_command(db)"| s10
    s10 -. "getattr (backend/app/commands.py:current_command)(db, 'info', None)" .-> s11
    s10 -. "isinstance (backend/app/commands.py:current_command)(info, dict)" .-> s12
    b0["mutation db.info.pop"]
    s9 -. "mutation db.info.pop" .-> b0
    b1["mutation db.info.pop"]
    s9 -. "mutation db.info.pop" .-> b1
    b2["mutation db.info.pop"]
    s9 -. "mutation db.info.pop" .-> b2
    b3["mutation db.info.pop"]
    s9 -. "mutation db.info.pop" .-> b3
    b4["mutation db.info.pop"]
    s9 -. "mutation db.info.pop" .-> b4
    b5["mutation db.info.pop"]
    s9 -. "mutation db.info.pop" .-> b5
    click s1 "../modules/runtime_peer.md"
    click s5 "../modules/runtime_peer.md"
    click s9 "../modules/commands.md"
    click s10 "../modules/commands.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `__main__` | - | - | - | - |
| `print` | - | - | - | - |
| `json.dumps (backend/tests/support/runtime_peer.py:__main__)` | - | - | - | - |
| `asyncio.run` | - | - | - | - |
| `execute` | `packet` | `AgentWorkBegin`, `AgentWorkRenew`, `AgentWorkSubmit`, `AgentWorkTerminal` | - | `{...}`, `{...}` |
| `create_async_engine` | - | - | - | - |
| `<dynamic>` | - | - | - | - |
| `async_sessionmaker` | - | - | - | - |
| `command_transaction` | `db: AsyncSession`, `mode`, `commit` | - | `previous.failed`, `db.info[...]` | `none` |
| `current_command` | `db` | - | - | `...` |
| `getattr (backend/app/commands.py:current_command)` | - | - | - | - |
| `isinstance (backend/app/commands.py:current_command)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| __main__ | print | 67 | `print(json.dumps(...))` |
| __main__ | json.dumps (backend/tests/support/runtime_peer.py:__main__) | 67 | `json.dumps(asyncio.run(...))` |
| __main__ | asyncio.run | 67 | `asyncio.run(execute(...))` |
| __main__ | execute | 67 | `execute(json.load(...))` |
| execute | create_async_engine | 22 | `create_async_engine(packet[...])` |
| execute | <dynamic> | 28 | `<dynamic>(data not statically known)` |
| execute | async_sessionmaker | 28 | `async_sessionmaker(engine, expire_on_commit=False)` |
| execute | command_transaction | 29 | `command_transaction(db)` |
| command_transaction | current_command | 122 | `current_command(db)` |
| current_command | getattr (backend/app/commands.py:current_command) | 108 | `getattr(db, 'info', None)` |
| current_command | isinstance (backend/app/commands.py:current_command) | 109 | `isinstance(info, dict)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.info.pop` | `command_transaction` | 150 |
| mutation | `db.info.pop` | `command_transaction` | 169 |
| mutation | `db.info.pop` | `command_transaction` | 170 |
| mutation | `db.info.pop` | `command_transaction` | 171 |
| mutation | `db.info.pop` | `command_transaction` | 172 |
| mutation | `db.info.pop` | `command_transaction` | 174 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `__main__` | `print` | 67 |
| external_call | `__main__` | `json.dumps` | 67 |
| external_call | `__main__` | `asyncio.run` | 67 |
| external_call | `execute` | `create_async_engine` | 22 |
| unresolved_call | `execute` | `<dynamic>` | 28 |
| external_call | `execute` | `async_sessionmaker` | 28 |
| external_call | `current_command` | `getattr` | 108 |
| external_call | `current_command` | `isinstance` | 109 |
| step_limit | `__main__` | `first 12 steps` | 0 |
| truncated_flow | `__main__` | `depth limit` | 0 |

## Behavior

This flow starts at `__main__` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
