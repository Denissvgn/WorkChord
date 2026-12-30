# runtime_peer

**Entry point:** `__main__` (`process`)
**Source:** [runtime_peer](../modules/runtime_peer.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_model_catalog_service](../modules/agent_model_catalog_service.md), [agent_routing_policy](../modules/agent_routing_policy.md), and 51 more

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
- [database_config](../modules/database_config.md)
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
- [support_database](../modules/support_database.md)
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

**Related modules:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [schemas_agent](../modules/schemas_agent.md), and 1 more

**Complete related modules:**

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [schemas_agent](../modules/schemas_agent.md)
- [support_database](../modules/support_database.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as __main__
    participant p1 as execute
    participant p2 as server_sqlite_connect_args
    participant p3 as command_transaction
    participant p4 as AgentService.authenticate
    participant p5 as AgentWorkService.get_work
    participant p6 as AgentWorkService.get_task_context
    participant p7 as AgentWorkService.get_reviews
    participant p8 as AgentWorkService.get_merge_approval
    participant p9 as AgentWorkService._require_any_scope
    participant p10 as authenticate_pm_harness
    participant p11 as parse_database_configuration
    participant p12 as receipt
    participant p13 as process_reactivation_checks
    participant p14 as DeliveryDependencyService.reconcile
    participant p15 as check_pending_prerequisites
    participant p16 as closure_assignments
    participant p17 as AgentService._runtime_instance_refused
    participant p18 as DiscussionService.enqueue
    participant p19 as AgentWorkService._current_recovery_codes
    participant p20 as AgentWorkService._work_item
    participant p21 as AgentWorkService._paginate_single_collection
    participant p22 as AgentWorkService._paginate_work_collections
    participant p23 as AgentWorkService._read_actor_queue_revision
    participant p24 as AgentWorkService.actor_response
    participant p25 as AgentWorkService._healthy_execution
    participant p26 as AgentWorkService._live_claim
    participant p27 as AgentWorkService._execution_assignment_view
    participant p28 as AgentWorkService._definition_blockers
    participant p29 as print
    participant p30 as url.startswith
    p0->>p1: execute
    p1->>p2: server_sqlite_connect_args
    p1->>p3: command_transaction
    p1->>p4: AgentService.authenticate
    p1->>p5: AgentWorkService.get_work
    p1->>p6: AgentWorkService.get_task_context
    p1->>p7: AgentWorkService.get_reviews
    p1->>p8: AgentWorkService.get_merge_approval
    p5->>p9: AgentWorkService._require_any_scope
    p4->>p10: authenticate_pm_harness
    p2->>p11: parse_database_configuration
    p8->>p12: receipt
    p3->>p13: process_reactivation_checks
    p3->>p14: DeliveryDependencyService.reconcile
    p3->>p15: check_pending_prerequisites
    p7->>p16: closure_assignments
    p4->>p17: AgentService._runtime_instance_refused
    p3->>p18: DiscussionService.enqueue
    p5->>p19: AgentWorkService._current_recovery_codes
    p5->>p20: AgentWorkService._work_item
    p7->>p21: AgentWorkService._paginate_single_collection
    p5->>p22: AgentWorkService._paginate_work_collections
    p5->>p23: AgentWorkService._read_actor_queue_revision
    p5->>p24: AgentWorkService.actor_response
    p6->>p25: AgentWorkService._healthy_execution
    p6->>p26: AgentWorkService._live_claim
    p6->>p27: AgentWorkService._execution_assignment_view
    p6->>p28: AgentWorkService._definition_blockers
    p0-->>p29: print(json.dumps(...))
    p1-->>p30: url.startswith('sqlite')
```

> Call sequence diagram shows 30 of 1578 interactions; 1548 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 373 (372 omitted); unresolved 1 of 694 (693 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/tests/support/runtime_peer.py:__main__` | 1 | - | external | 3 |
| `backend/tests/support/runtime_peer.py:execute` | 5 | - | external | 10 |
| `backend/tests/support/database.py:server_sqlite_connect_args` | 8 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/tests/support/database.py:server_sqlite_connect_args` | 8 | - | external | 1 |
| `backend/app/database_config.py:parse_database_configuration` | 11 | - | external | 25 |
| `backend/app/database_config.py:parse_database_configuration` | 11 | [backend/app/database_config.py](../modules/database_config.md) | internal | 45 |
| `backend/app/database_config.py:_settings_value` | 14 | - | external | 1 |
| `backend/app/database_config.py:_settings_value` | 14 | [backend/app/database_config.py](../modules/database_config.md) | internal | 1 |
> Omission summary shows 8 of 419 groups; 411 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 512; effect analysis evaluated: 417, partial: 8, unavailable: 87. Counts include steps omitted from the displayed trace.

Collector observations for 425 source steps with known totals: observed: 2410, emitted: 2314, omitted: 96. Unavailable totals are excluded.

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
| `url.startswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `server_sqlite_connect_args` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `dict (backend/tests/support/dat…erver_sqlite_connect_args)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parse_database_configuration` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `make_url (backend/app/database_conf…se_database_configuration)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. __main__"]
    s2["2. print"]
    s3["3. json.dumps (backend/tests/support/runtime_peer.py:__main__)"]
    s4["4. asyncio.run"]
    s5["5. execute"]
    s6["6. create_async_engine"]
    s7["7. url.startswith"]
    s8["8. server_sqlite_connect_args"]
    s9["9. Settings"]
    s10["10. dict (backend/tests/support/dat…erver_sqlite_connect_args)"]
    s11["11. parse_database_configuration"]
    s12["12. make_url (backend/app/database_conf…se_database_configuration)"]
    s1 -. "print(json.dumps(...))" .-> s2
    s1 -. "json.dumps (backend/tests/support/runtime_peer.py:__main__)(asyncio.run(...))" .-> s3
    s1 -. "asyncio.run(execute(...))" .-> s4
    s1 -->|"execute(json.load(...))"| s5
    s5 -. "create_async_engine(url, connect_args=...)" .-> s6
    s5 -. "url.startswith('sqlite')" .-> s7
    s5 -->|"server_sqlite_connect_args(url)"| s8
    s8 -->|"Settings(database_url=database_url, deployment_environment='test')"| s9
    s8 -. "dict (backend/tests/support/dat…erver_sqlite_connect_args)(...)" .-> s10
    s8 -->|"parse_database_configuration(settings)"| s11
    s11 -. "make_url (backend/app/database_conf…se_database_configuration)(str(...))" .-> s12
    click s1 "../modules/runtime_peer.md"
    click s5 "../modules/runtime_peer.md"
    click s8 "../modules/support_database.md"
    click s9 "../modules/config.md"
    click s11 "../modules/database_config.md"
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
| `url.startswith` | - | - | - | - |
| `server_sqlite_connect_args` | `database_url: str` | - | - | `dict(...)` |
| `Settings` | - | - | - | - |
| `dict (backend/tests/support/dat…erver_sqlite_connect_args)` | - | - | - | - |
| `parse_database_configuration` | `settings: Any` | `_PROCESS_CONNECTION_BUDGETS`, `SQLITE_ASYNC_DRIVER`, `SQLITE_ASYNC_DRIVER`, `SQLITE_SYNC_DRIVER`, `POSTGRESQL_DRIVER` | `connect_args[...]`, `connect_args[...]`, `connect_args[...]` | `DatabaseConfiguration(...)`, `DatabaseConfiguration(...)` |
| `make_url (backend/app/database_conf…se_database_configuration)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| __main__ | print | 70 | `print(json.dumps(...))` |
| __main__ | json.dumps (backend/tests/support/runtime_peer.py:__main__) | 70 | `json.dumps(asyncio.run(...))` |
| __main__ | asyncio.run | 70 | `asyncio.run(execute(...))` |
| __main__ | execute | 70 | `execute(json.load(...))` |
| execute | create_async_engine | 24 | `create_async_engine(url, connect_args=...)` |
| execute | url.startswith | 25 | `url.startswith('sqlite')` |
| execute | server_sqlite_connect_args | 25 | `server_sqlite_connect_args(url)` |
| server_sqlite_connect_args | Settings | 36 | `Settings(database_url=database_url, deployment_environment='test')` |
| server_sqlite_connect_args | dict (backend/tests/support/dat…erver_sqlite_connect_args) | 37 | `dict(...)` |
| server_sqlite_connect_args | parse_database_configuration | 37 | `parse_database_configuration(settings)` |
| parse_database_configuration | make_url (backend/app/database_conf…se_database_configuration) | 144 | `make_url(str(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `__main__` | `print` | 70 |
| external_call | `__main__` | `json.dumps` | 70 |
| external_call | `__main__` | `asyncio.run` | 70 |
| external_call | `execute` | `create_async_engine` | 24 |
| unresolved_call | `execute` | `url.startswith` | 25 |
| external_call | `parse_database_configuration` | `make_url` | 144 |
| step_limit | `__main__` | `first 12 steps` | 0 |
| truncated_flow | `__main__` | `depth limit` | 0 |

## Behavior

This flow starts at `__main__` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
