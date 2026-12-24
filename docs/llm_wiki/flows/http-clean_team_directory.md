# clean_team_directory

**Entry point:** `clean_team_directory` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [agent_model_catalog_service](../modules/agent_model_catalog_service.md), [agent_routing](../modules/agent_routing.md), [agent_service](../modules/agent_service.md), and 17 more

**Complete modules touched:**

- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_routing](../modules/agent_routing.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [app_project_access](../modules/app_project_access.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [query_limits](../modules/query_limits.md)
- [review_workload](../modules/review_workload.md)
- [routers_team](../modules/routers_team.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_team](../modules/schemas_team.md)
- [team_cleanup](../modules/team_cleanup.md)
- [team_service](../modules/team_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as clean_team_directory
    participant p1 as apply_team_cleanup
    participant p2 as lock_planning
    participant p3 as observe_team_cleanup
    participant p4 as TeamService.list_profiles
    participant p5 as AgentWorkService.list_actor_roster
    participant p6 as AgentWorkService._require_any_scope
    participant p7 as AgentTeamSetupService.membership_boundary
    participant p8 as actor_project_access
    participant p9 as AgentWorkService._profile_roster_response
    participant p10 as AgentModelCatalogService.binding_response
    participant p11 as AgentWorkService.actor_response
    participant p12 as actor_has_scope
    participant p13 as get_settings
    participant p14 as project_ownership
    participant p15 as AgentTeamSetupService._status_for_topology
    participant p16 as _iso_or_none
    participant p17 as PlanningConflict
    participant p18 as AgentWorkService
    participant p19 as AgentActorUpdate
    participant p20 as TeamService
    participant p21 as current_command
    participant p22 as internal_authority
    participant p23 as TeamCleanupPreview
    participant p24 as TeamService._profile_options
    participant p25 as CollectionLimitExceededError
    participant p26 as AgentTeamSetupService
    participant p27 as workload_counts
    participant p28 as AgentModelCatalogService
    participant p29 as sorted (backend/app/services/team…nup.py:apply_team_cleanup)
    participant p30 as work.update_actor
    p0->>p1: apply_team_cleanup
    p1->>p2: lock_planning
    p1->>p3: observe_team_cleanup
    p3->>p4: TeamService.list_profiles
    p3->>p5: AgentWorkService.list_actor_roster
    p5->>p6: AgentWorkService._require_any_scope
    p5->>p7: AgentTeamSetupService.membership_boundary
    p5->>p8: actor_project_access
    p5->>p9: AgentWorkService._profile_roster_response
    p5->>p10: AgentModelCatalogService.binding_response
    p5->>p11: AgentWorkService.actor_response
    p6->>p12: actor_has_scope
    p8->>p13: get_settings
    p7->>p14: project_ownership
    p7->>p15: AgentTeamSetupService._status_for_topology
    p7->>p16: _iso_or_none
    p1->>p17: PlanningConflict
    p1->>p18: AgentWorkService
    p1->>p19: AgentActorUpdate
    p1->>p20: TeamService
    p2->>p21: current_command
    p2->>p22: internal_authority
    p3->>p23: TeamCleanupPreview
    p4->>p24: TeamService._profile_options
    p4->>p25: CollectionLimitExceededError
    p5->>p26: AgentTeamSetupService
    p5->>p27: workload_counts
    p5->>p28: AgentModelCatalogService
    p1-->>p29: sorted (backend/app/services/team…nup.py:apply_team_cleanup)(profiles.items(...))
    p1-->>p30: work.update_actor(…)
```

> Call sequence diagram shows 30 of 336 interactions; 306 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 98 (97 omitted); unresolved 1 of 152 (151 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/commands.py:current_command` | 4 | - | external | 2 |
| `backend/app/commands.py:current_command` | 4 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 3 | - | external | 2 |
| `backend/app/authority.py:internal_authority` | 9 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 3 | - | unresolved | 8 |
| `backend/app/commands.py:lock_planning` | 3 | [backend/app/commands.py](../modules/commands.md) | internal | 1 |
| `backend/app/services/team_service.py:TeamService.list_profiles` | 22 | - | unresolved | 9 |
| `backend/app/services/team_service.py:TeamService.list_profiles` | 22 | - | external | 3 |
> Omission summary shows 8 of 54 groups; 46 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 87; effect analysis evaluated: 55, partial: 2, unavailable: 30. Counts include steps omitted from the displayed trace.

Collector observations for 57 source steps with known totals: observed: 262, emitted: 242, omitted: 20. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `clean_team_directory` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `apply_team_cleanup` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `lock_planning` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `RuntimeError` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.execute (backend/app/commands.py:lock_planning)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `insert(…).values(…).on_conflict_do_nothing` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. clean_team_directory"]
    s2["2. apply_team_cleanup"]
    s3["3. lock_planning"]
    s4["4. current_command"]
    s5["5. getattr"]
    s6["6. isinstance (backend/app/commands.py:current_command)"]
    s7["7. info.get"]
    s8["8. RuntimeError"]
    s9["9. internal_authority"]
    s10["10. db.info.get"]
    s11["11. db.execute (backend/app/commands.py:lock_planning)"]
    s12["12. insert(…).values(…).on_conflict_do_nothing"]
    s1 -->|"apply_team_cleanup(db, operator, confirmation)"| s2
    s2 -->|"lock_planning(db, observe_only=True)"| s3
    s3 -->|"current_command(db)"| s4
    s4 -. "getattr(db, 'info', None)" .-> s5
    s4 -. "isinstance (backend/app/commands.py:current_command)(info, dict)" .-> s6
    s4 -. "info.get('command')" .-> s7
    s3 -. "RuntimeError('Shared planning requires a command transaction')" .-> s8
    s3 -->|"internal_authority(db)"| s9
    s9 -. "db.info.get('authority_internal', False)" .-> s10
    s3 -. "db.execute (backend/app/commands.py:lock_planning)(...)" .-> s11
    s3 -. "insert(…).values(…).on_conflict_do_nothing(data not statically known)" .-> s12
    click s1 "../modules/routers_team.md"
    click s2 "../modules/team_cleanup.md"
    click s3 "../modules/commands.md"
    click s4 "../modules/commands.md"
    click s9 "../modules/app_authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `clean_team_directory` | `confirmation: TeamCleanupConfirmation`, `operator: Annotated[object, Depends(cleanup_operator)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | - | - | `...` |
| `apply_team_cleanup` | `db`, `operator`, `confirmation` | - | - | `preview` |
| `lock_planning` | `db`, `expected`, `observe_only` | - | `state.planning_revision` | `revision` |
| `current_command` | `db` | - | - | `...` |
| `getattr` | - | - | - | - |
| `isinstance (backend/app/commands.py:current_command)` | - | - | - | - |
| `info.get` | - | - | - | - |
| `RuntimeError` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `db.execute (backend/app/commands.py:lock_planning)` | - | - | - | - |
| `insert(…).values(…).on_conflict_do_nothing` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| clean_team_directory | apply_team_cleanup | 82 | `apply_team_cleanup(db, operator, confirmation)` |
| apply_team_cleanup | lock_planning | 51 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 80 | `current_command(db)` |
| current_command | getattr | 104 | `getattr(db, 'info', None)` |
| current_command | isinstance (backend/app/commands.py:current_command) | 105 | `isinstance(info, dict)` |
| current_command | info.get | 105 | `info.get('command')` |
| lock_planning | RuntimeError | 82 | `RuntimeError('Shared planning requires a command transaction')` |
| lock_planning | internal_authority | 89 | `internal_authority(db)` |
| internal_authority | db.info.get | 185 | `db.info.get('authority_internal', False)` |
| lock_planning | db.execute (backend/app/commands.py:lock_planning) | 90 | `db.execute(...)` |
| lock_planning | insert(…).values(…).on_conflict_do_nothing | 90 | `insert(PlanningState).values(id=1, revision=0).on_conflict_do_nothing(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `current_command` | `getattr` | 104 |
| external_call | `current_command` | `isinstance` | 105 |
| unresolved_call | `current_command` | `info.get` | 105 |
| external_call | `lock_planning` | `RuntimeError` | 82 |
| unresolved_call | `internal_authority` | `db.info.get` | 185 |
| unresolved_call | `lock_planning` | `db.execute` | 90 |
| unresolved_call | `lock_planning` | `insert(PlanningState).values(id=1, revision=0).on_conflict_do_nothing` | 90 |
| step_limit | `clean_team_directory` | `first 12 steps` | 0 |
| truncated_flow | `clean_team_directory` | `depth limit` | 0 |

## Behavior

This flow starts at `clean_team_directory` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
