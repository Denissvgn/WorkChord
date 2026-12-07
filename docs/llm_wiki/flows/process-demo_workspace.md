# demo_workspace

**Entry point:** `main` (`process`)
**Source:** [demo_workspace](../modules/demo_workspace.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), and 19 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_database](../modules/app_database.md)
- [app_maintenance](../modules/app_maintenance.md)
- [authority](../modules/authority.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [demo_mode](../modules/demo_mode.md)
- [demo_workspace](../modules/demo_workspace.md)
- [identity_service](../modules/identity_service.md)
- [models_agent](../modules/models_agent.md)
- [models_calendar](../modules/models_calendar.md)
- [models_identity](../modules/models_identity.md)
- [models_iteration](../modules/models_iteration.md)
- [models_project](../modules/models_project.md)
- [models_system_settings](../modules/models_system_settings.md)
- [models_task](../modules/models_task.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
- [team_member](../modules/team_member.md)
- [time](../modules/time.md)

**Related modules:** [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), [app_database](../modules/app_database.md), [config](../modules/config.md), and 11 more

**Complete related modules:**

- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_database](../modules/app_database.md)
- [config](../modules/config.md)
- [demo_mode](../modules/demo_mode.md)
- [identity_service](../modules/identity_service.md)
- [models_agent](../modules/models_agent.md)
- [models_calendar](../modules/models_calendar.md)
- [models_iteration](../modules/models_iteration.md)
- [models_project](../modules/models_project.md)
- [models_system_settings](../modules/models_system_settings.md)
- [models_task](../modules/models_task.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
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
    participant p9 as database_state
    participant p10 as initialize_control_plane
    participant p11 as AgentTeamSetupService.starting_points
    participant p12 as _operator
    participant p13 as AgentTeamSetupService.plan
    participant p14 as AgentTeamSetupService.apply
    participant p15 as AgentTeamSetupService.status
    participant p16 as AgentTeamSetupService.acknowledge_runtime
    participant p17 as _shape_connection_states
    participant p18 as require_identity_writes
    participant p19 as AgentTeamSetupService._select_status_topology
    participant p20 as AgentTeamSetupService._require_operator
    participant p21 as parse_agent_team_master
    participant p22 as AgentTeamSetupService._account_ack_attempt
    participant p23 as AgentTeamSetupService._skill_catalog
    participant p24 as AgentTeamSetupService._topology_identity_mismatch
    participant p25 as AgentTeamSetupService._current_snapshot
    participant p26 as AgentTeamSetupService._absent_steps
    participant p27 as AgentTeamSetupService._apply_request_digest
    participant p28 as reconcile_agent_team_master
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
    p4->>p9: database_state
    p8->>p10: initialize_control_plane
    p8->>p11: AgentTeamSetupService.starting_points
    p8->>p12: _operator
    p8->>p13: AgentTeamSetupService.plan
    p8->>p14: AgentTeamSetupService.apply
    p8->>p15: AgentTeamSetupService.status
    p8->>p16: AgentTeamSetupService.acknowledge_runtime
    p8->>p17: _shape_connection_states
    p10->>p18: require_identity_writes
    p11->>p19: AgentTeamSetupService._select_status_topology
    p13->>p20: AgentTeamSetupService._require_operator
    p13->>p21: parse_agent_team_master
    p16->>p22: AgentTeamSetupService._account_ack_attempt
    p11->>p23: AgentTeamSetupService._skill_catalog
    p13->>p24: AgentTeamSetupService._topology_identity_mismatch
    p13->>p25: AgentTeamSetupService._current_snapshot
    p15->>p26: AgentTeamSetupService._absent_steps
    p14->>p27: AgentTeamSetupService._apply_request_digest
    p13->>p28: reconcile_agent_team_master
    p0-->>p29: SystemExit(asyncio.run(...))
    p1-->>p30: parser.add_argument('command', choices=[...])
```

> Call sequence diagram shows 30 of 775 interactions; 745 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 191 (190 omitted); unresolved 1 of 307 (306 omitted). These counts cover the captured static trace.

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
| `backend/app/cli/demo_workspace.py:database_state` | 15 | - | unresolved | 2 |
> Omission summary shows 8 of 148 groups; 140 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 278; effect analysis evaluated: 158, partial: 19, unavailable: 101. Counts include steps omitted from the displayed trace.

Collector observations for 177 source steps with known totals: observed: 1161, emitted: 980, omitted: 181. Unavailable totals are excluded.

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
| main | SystemExit | 365 | `SystemExit(asyncio.run(...))` |
| main | asyncio.run | 365 | `asyncio.run(_main(...))` |
| main | _main | 365 | `_main(...)` |
| _main | argparse.ArgumentParser | 342 | `argparse.ArgumentParser(description=...)` |
| _main | __doc__.splitlines | 342 | `__doc__.splitlines(data not statically known)` |
| _main | parser.add_argument | 343 | `parser.add_argument('command', choices=[...])` |
| _main | parser.parse_args | 344 | `parser.parse_args(argv)` |
| _main | get_settings | 348 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| _main | print | 350 | `print('Refused: set WORKCHORD_DEMO_MODE=true to seed a demo workspace.', file=sys.stderr)` |
| _main | async_session_maker | 353 | `async_session_maker(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `_main` | 350 |
| output | `print` | `_main` | 356 |
| output | `print` | `_main` | 360 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `SystemExit` | 365 |
| external_call | `main` | `asyncio.run` | 365 |
| external_call | `_main` | `argparse.ArgumentParser` | 342 |
| external_call | `_main` | `__doc__.splitlines` | 342 |
| unresolved_call | `_main` | `parser.add_argument` | 343 |
| unresolved_call | `_main` | `parser.parse_args` | 344 |
| unresolved_call | `_main` | `async_session_maker` | 353 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

`python -m app.cli.demo_workspace seed` fills a freshly migrated, empty database for the demo workspace; it requires `WORKCHORD_DEMO_MODE=true` and the published demo admin key. It refuses a database that already holds data or already carries the demo marker. It writes projects, an iteration with tasks, people and a hybrid profile, a model catalog with bindings, and an agent team with one member in each connection state, then records the demo marker (a `system_settings` row only this seed writes). Agent keys it creates are not kept, so the members can be looked at but not driven. A demo-mode server refuses to start on a database without the marker, and a non-demo server refuses the demo key.
