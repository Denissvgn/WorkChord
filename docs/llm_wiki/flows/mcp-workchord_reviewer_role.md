# workchord_reviewer_role

**Entry point:** `workchord_reviewer_role` (`mcp`)
**Source:** [mcp_server](../modules/mcp_server.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), and 18 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [identity_service](../modules/identity_service.md)
- [mcp_server](../modules/mcp_server.md)
- [models_identity](../modules/models_identity.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [not_found](../modules/not_found.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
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
    participant p0 as workchord_reviewer_role
    participant p1 as _skill_bundle_prompt
    participant p2 as _agent_context
    participant p3 as _skill_bundle_scope_requirement
    participant p4 as command_transaction
    participant p5 as _authenticate_agent_key
    participant p6 as _require_scope_requirement
    participant p7 as IdentityService.actor_context
    participant p8 as begin_pm_command
    participant p9 as observe_pm_harness
    participant p10 as get_settings
    participant p11 as require_scope
    participant p12 as lock_planning
    participant p13 as AgentService.authenticate
    participant p14 as require_quota_report_scope
    participant p15 as lock_pm_team
    participant p16 as process_reactivation_checks
    participant p17 as require_identity_writes
    participant p18 as DeliveryDependencyService.reconcile
    participant p19 as check_pending_prerequisites
    participant p20 as DiscussionService.enqueue
    participant p21 as PMHarnessService.require_writer
    participant p22 as project_ownership
    participant p23 as actor_has_scope
    participant p24 as authenticate_pm_harness
    participant p25 as quota_report_scope_refusal
    participant p26 as ReactivationService.evaluate_waiting
    participant p27 as _refuse_open_prerequisites
    participant p28 as PMHarnessService._writer_conflict
    participant p29 as isinstance (backend/app/mcp_server.py…require_scope_requirement)
    participant p30 as _current_agent_key
    participant p31 as _http_agent_key.get
    p0->>p1: _skill_bundle_prompt
    p1->>p2: _agent_context
    p1->>p3: _skill_bundle_scope_requirement
    p2->>p4: command_transaction
    p2->>p5: _authenticate_agent_key
    p2->>p6: _require_scope_requirement
    p2->>p7: IdentityService.actor_context
    p2->>p8: begin_pm_command
    p2->>p9: observe_pm_harness
    p5->>p10: get_settings
    p6->>p11: require_scope
    p8->>p12: lock_planning
    p5->>p13: AgentService.authenticate
    p6->>p14: require_quota_report_scope
    p8->>p15: lock_pm_team
    p4->>p16: process_reactivation_checks
    p7->>p17: require_identity_writes
    p4->>p18: DeliveryDependencyService.reconcile
    p4->>p19: check_pending_prerequisites
    p4->>p20: DiscussionService.enqueue
    p8->>p21: PMHarnessService.require_writer
    p8->>p22: project_ownership
    p11->>p23: actor_has_scope
    p13->>p24: authenticate_pm_harness
    p14->>p25: quota_report_scope_refusal
    p16->>p26: ReactivationService.evaluate_waiting
    p19->>p27: _refuse_open_prerequisites
    p21->>p28: PMHarnessService._writer_conflict
    p6-->>p29: isinstance (backend/app/mcp_server.py…require_scope_requirement)(required, str)
    p30-->>p31: _http_agent_key.get
```

> Call sequence diagram shows 30 of 407 interactions; 377 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 77 (76 omitted); unresolved 1 of 187 (186 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/mcp_server.py:_agent_context` | 3 | [backend/app/mcp_server.py](../modules/mcp_server.md) | internal | 4 |
| `backend/app/mcp_server.py:_current_agent_key` | 4 | - | external | 1 |
| `backend/app/mcp_server.py:_open_db_session` | 8 | - | unresolved | 1 |
| `backend/app/mcp_server.py:_open_db_session` | 8 | - | external | 1 |
| `backend/app/commands.py:command_transaction` | 11 | [backend/app/commands.py](../modules/commands.md) | internal | 2 |
| `backend/app/commands.py:current_command` | 12 | - | external | 2 |
| `backend/app/commands.py:current_command` | 12 | - | unresolved | 1 |
| `backend/app/commands.py:command_transaction` | 11 | - | external | 4 |
> Omission summary shows 8 of 139 groups; 131 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 144; effect analysis evaluated: 110, partial: 0, unavailable: 34. Counts include steps omitted from the displayed trace.

Collector observations for 110 source steps with known totals: observed: 422, emitted: 422, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `workchord_reviewer_role` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `_skill_bundle_prompt` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_agent_context` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `_current_agent_key` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_http_agent_key.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.getenv` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `MCPAuthError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_open_db_session` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `_session_factory` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `hasattr (backend/app/mcp_server.py:_open_db_session)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `command_transaction` | `available` | `evaluated` | `available` | `12` | `12` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |

```mermaid
flowchart LR
    s1["1. workchord_reviewer_role"]
    s2["2. _skill_bundle_prompt"]
    s3["3. _agent_context"]
    s4["4. _current_agent_key"]
    s5["5. _http_agent_key.get"]
    s6["6. os.getenv"]
    s7["7. MCPAuthError"]
    s8["8. _open_db_session"]
    s9["9. _session_factory"]
    s10["10. hasattr (backend/app/mcp_server.py:_open_db_session)"]
    s11["11. command_transaction"]
    s12["12. current_command"]
    s1 -->|"_skill_bundle_prompt(…)"| s2
    s2 -->|"_agent_context(_skill_bundle_scope_requirement(...))"| s3
    s3 -->|"_current_agent_key(data not statically known)"| s4
    s4 -. "_http_agent_key.get(data not statically known)" .-> s5
    s4 -. "os.getenv(MCP_AGENT_API_KEY_ENV)" .-> s6
    s3 -->|"MCPAuthError(...)"| s7
    s3 -->|"_open_db_session(data not statically known)"| s8
    s8 -. "_session_factory(data not statically known)" .-> s9
    s8 -. "hasattr (backend/app/mcp_server.py:_open_db_session)(session_context, '__aenter__')" .-> s10
    s3 -->|"command_transaction(db, mode=...)"| s11
    s11 -->|"current_command(db)"| s12
    b0["environment_read os.getenv"]
    s4 -. "environment_read os.getenv" .-> b0
    b1["mutation db.info.pop"]
    s11 -. "mutation db.info.pop" .-> b1
    b2["mutation db.info.pop"]
    s11 -. "mutation db.info.pop" .-> b2
    b3["mutation db.info.pop"]
    s11 -. "mutation db.info.pop" .-> b3
    b4["mutation db.info.pop"]
    s11 -. "mutation db.info.pop" .-> b4
    b5["mutation db.info.pop"]
    s11 -. "mutation db.info.pop" .-> b5
    b6["mutation db.info.pop"]
    s11 -. "mutation db.info.pop" .-> b6
    click s1 "../modules/mcp_server.md"
    click s2 "../modules/mcp_server.md"
    click s3 "../modules/mcp_server.md"
    click s4 "../modules/mcp_server.md"
    click s7 "../modules/mcp_server.md"
    click s8 "../modules/mcp_server.md"
    click s11 "../modules/commands.md"
    click s12 "../modules/commands.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
    class b6 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `workchord_reviewer_role` | - | - | - | `...` |
| `_skill_bundle_prompt` | `value: str` | - | - | `value` |
| `_agent_context` | `required_scope: ScopeRequirement`, `preview`, `observe` | `MCP_AGENT_API_KEY_ENV` | `db.info[...]` | - |
| `_current_agent_key` | - | `MCP_AGENT_API_KEY_ENV`, `_stdio_file_agent_key` | - | `...` |
| `_http_agent_key.get` | - | - | - | - |
| `os.getenv` | - | - | - | - |
| `MCPAuthError` | - | - | - | - |
| `_open_db_session` | - | - | - | `none` |
| `_session_factory` | - | - | - | - |
| `hasattr (backend/app/mcp_server.py:_open_db_session)` | - | - | - | - |
| `command_transaction` | `db: AsyncSession`, `mode`, `commit` | - | `previous.failed`, `db.info[...]` | `none` |
| `current_command` | `db` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| workchord_reviewer_role | _skill_bundle_prompt | 3454 | `_skill_bundle_prompt('Read workchord://agent/capabilities, resolve its recommended verifier skill version, then read workchord://skill-bundles/workchord-reviewer/{version}/SKILL.md. Follow that skill, read your review queue, and record a verdict only for the exact review assignment it returns.')` |
| _skill_bundle_prompt | _agent_context | 493 | `_agent_context(_skill_bundle_scope_requirement(...))` |
| _agent_context | _current_agent_key | 318 | `_current_agent_key(data not statically known)` |
| _current_agent_key | _http_agent_key.get | 216 | `_http_agent_key.get(data not statically known)` |
| _current_agent_key | os.getenv | 216 | `os.getenv(MCP_AGENT_API_KEY_ENV)` |
| _agent_context | MCPAuthError | 320 | `MCPAuthError(...)` |
| _agent_context | _open_db_session | 321 | `_open_db_session(data not statically known)` |
| _open_db_session | _session_factory | 197 | `_session_factory(data not statically known)` |
| _open_db_session | hasattr (backend/app/mcp_server.py:_open_db_session) | 198 | `hasattr(session_context, '__aenter__')` |
| _agent_context | command_transaction | 322 | `command_transaction(db, mode=...)` |
| command_transaction | current_command | 122 | `current_command(db)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| environment_read | `os.getenv` | `_current_agent_key` | 216 |
| mutation | `db.info.pop` | `command_transaction` | 150 |
| mutation | `db.info.pop` | `command_transaction` | 169 |
| mutation | `db.info.pop` | `command_transaction` | 170 |
| mutation | `db.info.pop` | `command_transaction` | 171 |
| mutation | `db.info.pop` | `command_transaction` | 172 |
| mutation | `db.info.pop` | `command_transaction` | 174 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_open_db_session` | `_session_factory` | 197 |
| external_call | `_open_db_session` | `hasattr` | 198 |
| step_limit | `workchord_reviewer_role` | `first 12 steps` | 0 |
| truncated_flow | `workchord_reviewer_role` | `depth limit` | 0 |

## Behavior

This flow starts at `workchord_reviewer_role` and is classified as `mcp`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
