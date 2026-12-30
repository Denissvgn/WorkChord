# demo_workspace

**Entry point:** `main` (`process`)
**Source:** [demo_workspace](../modules/demo_workspace.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_profile_catalog_service](../modules/agent_profile_catalog_service.md), [agent_service](../modules/agent_service.md), and 45 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_profile_catalog_service](../modules/agent_profile_catalog_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [app_database](../modules/app_database.md)
- [app_maintenance](../modules/app_maintenance.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [demo_mode](../modules/demo_mode.md)
- [demo_workspace](../modules/demo_workspace.md)
- [discussion_service](../modules/discussion_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [identity_service](../modules/identity_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [models_agent](../modules/models_agent.md)
- [models_calendar](../modules/models_calendar.md)
- [models_external_link](../modules/models_external_link.md)
- [models_identity](../modules/models_identity.md)
- [models_iteration](../modules/models_iteration.md)
- [models_operating_teams](../modules/models_operating_teams.md)
- [models_project](../modules/models_project.md)
- [models_system_settings](../modules/models_system_settings.md)
- [models_task](../modules/models_task.md)
- [models_task_brief](../modules/models_task_brief.md)
- [models_triage](../modules/models_triage.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [quota_coverage](../modules/quota_coverage.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_workload](../modules/review_workload.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
- [schemas_supplier_quota](../modules/schemas_supplier_quota.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_merge_approval](../modules/task_merge_approval.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [team_member](../modules/team_member.md)
- [time](../modules/time.md)

**Related modules:** [agent_profile_catalog_service](../modules/agent_profile_catalog_service.md), [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), and 26 more

**Complete related modules:**

- [agent_profile_catalog_service](../modules/agent_profile_catalog_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_database](../modules/app_database.md)
- [config](../modules/config.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [demo_mode](../modules/demo_mode.md)
- [github_links](../modules/github_links.md)
- [identity_service](../modules/identity_service.md)
- [models_agent](../modules/models_agent.md)
- [models_calendar](../modules/models_calendar.md)
- [models_external_link](../modules/models_external_link.md)
- [models_iteration](../modules/models_iteration.md)
- [models_operating_teams](../modules/models_operating_teams.md)
- [models_project](../modules/models_project.md)
- [models_system_settings](../modules/models_system_settings.md)
- [models_task](../modules/models_task.md)
- [models_task_brief](../modules/models_task_brief.md)
- [models_triage](../modules/models_triage.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
- [schemas_supplier_quota](../modules/schemas_supplier_quota.md)
- [schemas_task_brief](../modules/schemas_task_brief.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [team_member](../modules/team_member.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as _main
    participant p2 as get_settings
    participant p3 as seed_demo_workspace
    participant p4 as refuse_unless_empty
    participant p5 as _record_marker
    participant p6 as _seed_models
    participant p7 as _seed_planning
    participant p8 as _seed_team
    participant p9 as _seed_operating_team
    participant p10 as _seed_delivery
    participant p11 as _seed_triage
    participant p12 as database_state
    participant p13 as initialize_control_plane
    participant p14 as AgentTeamSetupService.starting_points
    participant p15 as _operator
    participant p16 as AgentProfileCatalogService.apply_preset
    participant p17 as AgentTeamSetupService.plan
    participant p18 as AgentTeamSetupService.apply
    participant p19 as parse_github_url
    participant p20 as AgentTeamSetupService.status
    participant p21 as merge_hold
    participant p22 as IdentityService.actor_context
    participant p23 as AgentTeamSetupService.acknowledge_runtime
    participant p24 as record_approval
    participant p25 as _shape_connection_states
    participant p26 as render_brief
    participant p27 as require_identity_writes
    participant p28 as AgentTeamSetupService._select_status_topology
    participant p29 as SystemExit
    participant p30 as parser.add_argument
    p0->>p1: _main
    p1->>p2: get_settings
    p1->>p3: seed_demo_workspace
    p3->>p4: refuse_unless_empty
    p3->>p5: _record_marker
    p3->>p6: _seed_models
    p3->>p7: _seed_planning
    p3->>p8: _seed_team
    p3->>p9: _seed_operating_team
    p3->>p10: _seed_delivery
    p3->>p11: _seed_triage
    p4->>p12: database_state
    p8->>p13: initialize_control_plane
    p8->>p14: AgentTeamSetupService.starting_points
    p8->>p15: _operator
    p8->>p16: AgentProfileCatalogService.apply_preset
    p8->>p17: AgentTeamSetupService.plan
    p8->>p18: AgentTeamSetupService.apply
    p10->>p19: parse_github_url
    p8->>p20: AgentTeamSetupService.status
    p10->>p21: merge_hold
    p10->>p22: IdentityService.actor_context
    p8->>p23: AgentTeamSetupService.acknowledge_runtime
    p10->>p24: record_approval
    p8->>p25: _shape_connection_states
    p9->>p26: render_brief
    p13->>p27: require_identity_writes
    p14->>p28: AgentTeamSetupService._select_status_topology
    p0-->>p29: SystemExit(asyncio.run(...))
    p1-->>p30: parser.add_argument('command', choices=[...])
```

> Call sequence diagram shows 30 of 1256 interactions; 1226 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 282 (281 omitted); unresolved 1 of 547 (546 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/demo_workspace.py:main` | 1 | - | external | 1 |
| `backend/app/cli/demo_workspace.py:_main` | 4 | - | external | 6 |
| `backend/app/cli/demo_workspace.py:_main` | 4 | - | unresolved | 2 |
| `backend/app/config.py:get_settings` | 9 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/cli/demo_workspace.py:database_state` | 15 | [backend/app/demo_mode.py](../modules/demo_mode.md) | internal | 1 |
| `backend/app/demo_mode.py:has_demo_marker` | 16 | - | unresolved | 2 |
| `backend/app/demo_mode.py:has_demo_marker` | 16 | - | external | 1 |
| `backend/app/cli/demo_workspace.py:database_state` | 15 | - | unresolved | 5 |
> Omission summary shows 8 of 250 groups; 242 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 428; effect analysis evaluated: 268, partial: 17, unavailable: 143. Counts include steps omitted from the displayed trace.

Collector observations for 285 source steps with known totals: observed: 1683, emitted: 1531, omitted: 152. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `SystemExit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `asyncio.run` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_main` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `__doc__.splitlines` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `print` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `async_session_maker` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. SystemExit"]
    s3["3. asyncio.run"]
    s4["4. _main"]
    s5["5. argparse.ArgumentParser"]
    s6["6. __doc__.splitlines"]
    s7["7. parser.add_argument"]
    s8["8. parser.parse_args"]
    s9["9. get_settings"]
    s10["10. Settings"]
    s11["11. print"]
    s12["12. async_session_maker"]
    s1 -. "SystemExit(asyncio.run(...))" .-> s2
    s1 -. "asyncio.run(_main(...))" .-> s3
    s1 -->|"_main(...)"| s4
    s4 -. "argparse.ArgumentParser(description=...)" .-> s5
    s4 -. "__doc__.splitlines(data not statically known)" .-> s6
    s4 -. "parser.add_argument('command', choices=[...])" .-> s7
    s4 -. "parser.parse_args(argv)" .-> s8
    s4 -->|"get_settings(data not statically known)"| s9
    s9 -->|"Settings(data not statically known)"| s10
    s4 -. "print('Refused: set WORKCHORD_DEMO_MODE=true to seed a demo workspace.', file=sys.stderr)" .-> s11
    s4 -. "async_session_maker(data not statically known)" .-> s12
    b0["output print"]
    s4 -. "output print" .-> b0
    b1["output print"]
    s4 -. "output print" .-> b1
    b2["output print"]
    s4 -. "output print" .-> b2
    click s1 "../modules/demo_workspace.md"
    click s4 "../modules/demo_workspace.md"
    click s9 "../modules/config.md"
    click s10 "../modules/config.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `sys` | - | - |
| `SystemExit` | - | - | - | - |
| `asyncio.run` | - | - | - | - |
| `_main` | `argv: list[str]` | `sys`, `DemoWorkspaceRefusal`, `sys`, `DEMO_ADMIN_API_KEY` | - | `2`, `3`, `0` |
| `argparse.ArgumentParser` | - | - | - | - |
| `__doc__.splitlines` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `print` | - | - | - | - |
| `async_session_maker` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | SystemExit | 541 | `SystemExit(asyncio.run(...))` |
| main | asyncio.run | 541 | `asyncio.run(_main(...))` |
| main | _main | 541 | `_main(...)` |
| _main | argparse.ArgumentParser | 518 | `argparse.ArgumentParser(description=...)` |
| _main | __doc__.splitlines | 518 | `__doc__.splitlines(data not statically known)` |
| _main | parser.add_argument | 519 | `parser.add_argument('command', choices=[...])` |
| _main | parser.parse_args | 520 | `parser.parse_args(argv)` |
| _main | get_settings | 524 | `get_settings(data not statically known)` |
| get_settings | Settings | 574 | `Settings(data not statically known)` |
| _main | print | 526 | `print('Refused: set WORKCHORD_DEMO_MODE=true to seed a demo workspace.', file=sys.stderr)` |
| _main | async_session_maker | 529 | `async_session_maker(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `_main` | 526 |
| output | `print` | `_main` | 532 |
| output | `print` | `_main` | 536 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `SystemExit` | 541 |
| external_call | `main` | `asyncio.run` | 541 |
| external_call | `_main` | `argparse.ArgumentParser` | 518 |
| external_call | `_main` | `__doc__.splitlines` | 518 |
| unresolved_call | `_main` | `parser.add_argument` | 519 |
| unresolved_call | `_main` | `parser.parse_args` | 520 |
| unresolved_call | `_main` | `async_session_maker` | 529 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
