# preview_team_cleanup

**Entry point:** `preview_team_cleanup` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [agent_model_catalog_service](../modules/agent_model_catalog_service.md), [agent_routing](../modules/agent_routing.md), [agent_service](../modules/agent_service.md), and 18 more

**Complete modules touched:**

- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_routing](../modules/agent_routing.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [app_project_access](../modules/app_project_access.md)
- [config](../modules/config.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [query_limits](../modules/query_limits.md)
- [review_workload](../modules/review_workload.md)
- [routers_team](../modules/routers_team.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_pm](../modules/schemas_pm.md)
- [schemas_team](../modules/schemas_team.md)
- [services_network_access](../modules/services_network_access.md)
- [team_cleanup](../modules/team_cleanup.md)
- [team_service](../modules/team_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as preview_team_cleanup
    participant p1 as observe_team_cleanup
    participant p2 as TeamService.list_profiles
    participant p3 as AgentWorkService.list_actor_roster
    participant p4 as AgentWorkService._require_any_scope
    participant p5 as AgentTeamSetupService.membership_boundary
    participant p6 as actor_project_access
    participant p7 as AgentWorkService._profile_roster_response
    participant p8 as AgentModelCatalogService.binding_response
    participant p9 as AgentWorkService.actor_response
    participant p10 as actor_has_scope
    participant p11 as get_settings
    participant p12 as project_ownership
    participant p13 as AgentTeamSetupService._status_for_topology
    participant p14 as _iso_or_none
    participant p15 as workload_counts
    participant p16 as _member_contract_outdated
    participant p17 as AgentTeamSetupService._handoff
    participant p18 as preset_scopes_missing
    participant p19 as unconfirmed_privileged_scopes
    participant p20 as stored_privileged_confirmations
    participant p21 as AgentTeamSetupService._runtime_identity_status
    participant p22 as PMHarnessService.status_for_member
    participant p23 as _canonical_json
    participant p24 as TeamService
    participant p25 as AgentWorkService
    participant p26 as TeamCleanupPreview
    participant p27 as TeamService._profile_options
    participant p28 as CollectionLimitExceededError
    participant p29 as select (backend/app/services/team…p.py:observe_team_cleanup)
    participant p30 as db.execute (backend/app/services/team…p.py:observe_team_cleanup)
    p0->>p1: observe_team_cleanup
    p1->>p2: TeamService.list_profiles
    p1->>p3: AgentWorkService.list_actor_roster
    p3->>p4: AgentWorkService._require_any_scope
    p3->>p5: AgentTeamSetupService.membership_boundary
    p3->>p6: actor_project_access
    p3->>p7: AgentWorkService._profile_roster_response
    p3->>p8: AgentModelCatalogService.binding_response
    p3->>p9: AgentWorkService.actor_response
    p4->>p10: actor_has_scope
    p6->>p11: get_settings
    p5->>p12: project_ownership
    p5->>p13: AgentTeamSetupService._status_for_topology
    p5->>p14: _iso_or_none
    p13->>p15: workload_counts
    p13->>p16: _member_contract_outdated
    p13->>p17: AgentTeamSetupService._handoff
    p13->>p18: preset_scopes_missing
    p13->>p19: unconfirmed_privileged_scopes
    p13->>p20: stored_privileged_confirmations
    p13->>p21: AgentTeamSetupService._runtime_identity_status
    p13->>p22: PMHarnessService.status_for_member
    p13->>p23: _canonical_json
    p1->>p24: TeamService
    p1->>p25: AgentWorkService
    p1->>p26: TeamCleanupPreview
    p2->>p27: TeamService._profile_options
    p2->>p28: CollectionLimitExceededError
    p1-->>p29: select (backend/app/services/team…p.py:observe_team_cleanup)(TeamMember.profile_id, Iteration.id, Iteration.revision)
    p1-->>p30: db.execute (backend/app/services/team…p.py:observe_team_cleanup)(...)
```

> Call sequence diagram shows 30 of 384 interactions; 354 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 118 (117 omitted); unresolved 1 of 168 (167 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/team_service.py:TeamService.list_profiles` | 3 | - | unresolved | 9 |
| `backend/app/services/team_service.py:TeamService.list_profiles` | 3 | - | external | 3 |
| `backend/app/services/team_service.py:TeamService._profile_options` | 10 | - | external | 1 |
| `backend/app/services/team_cleanup.py:observe_team_cleanup` | 2 | - | unresolved | 7 |
| `backend/app/services/agent_work_service.py:AgentWorkService._require_any_scope` | 27 | - | external | 1 |
| `backend/app/services/agent_service.py:actor_has_scope` | 29 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/services/agent_service.py:actor_scopes` | 30 | - | external | 2 |
| `backend/app/services/agent_work_service.py:AgentWorkService._require_any_scope` | 27 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
> Omission summary shows 8 of 82 groups; 74 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 99; effect analysis evaluated: 67, partial: 2, unavailable: 30. Counts include steps omitted from the displayed trace.

Collector observations for 69 source steps with known totals: observed: 315, emitted: 295, omitted: 20. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `preview_team_cleanup` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `observe_team_cleanup` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `TeamService.list_profiles` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `self.db.execute (backend/app/services/team…TeamService.list_profiles)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).order_by(…).limit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).order_by` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where (backend/app/services/team…TeamService.list_profiles)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options (backend/app/services/team…TeamService.list_profiles)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/team…TeamService.list_profiles)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TeamService._profile_options` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `selectinload (backend/app/services/team…mService._profile_options)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TeamMemberProfile.merged_into_profile_id.is_` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. preview_team_cleanup"]
    s2["2. observe_team_cleanup"]
    s3["3. TeamService.list_profiles"]
    s4["4. self.db.execute (backend/app/services/team…TeamService.list_profiles)"]
    s5["5. select(…).options(…).where(…).order_by(…).limit"]
    s6["6. select(…).options(…).where(…).order_by"]
    s7["7. select(…).options(…).where (backend/app/services/team…TeamService.list_profiles)"]
    s8["8. select(…).options (backend/app/services/team…TeamService.list_profiles)"]
    s9["9. select (backend/app/services/team…TeamService.list_profiles)"]
    s10["10. TeamService._profile_options"]
    s11["11. selectinload (backend/app/services/team…mService._profile_options)"]
    s12["12. TeamMemberProfile.merged_into_profile_id.is_"]
    s1 -->|"observe_team_cleanup(db, operator)"| s2
    s2 -->|"TeamService.list_profiles(data not statically known)"| s3
    s3 -. "self.db.execute (backend/app/services/team…TeamService.list_profiles)(...)" .-> s4
    s3 -. "select(…).options(…).where(…).order_by(…).limit(...)" .-> s5
    s3 -. "select(…).options(…).where(…).order_by(TeamMemberProfile.display_name, TeamMemberProfile.id)" .-> s6
    s3 -. "select(…).options(…).where (backend/app/services/team…TeamService.list_profiles)(TeamMemberProfile.merged_into_profile_id.is_(...))" .-> s7
    s3 -. "select(…).options (backend/app/services/team…TeamService.list_profiles)(self._profile_options(...))" .-> s8
    s3 -. "select (backend/app/services/team…TeamService.list_profiles)(TeamMemberProfile)" .-> s9
    s3 -->|"TeamService._profile_options(data not statically known)"| s10
    s10 -. "selectinload (backend/app/services/team…mService._profile_options)(TeamMemberProfile.skills)" .-> s11
    s3 -. "TeamMemberProfile.merged_into_profile_id.is_(None)" .-> s12
    click s1 "../modules/routers_team.md"
    click s2 "../modules/team_cleanup.md"
    click s3 "../modules/team_service.md"
    click s10 "../modules/team_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `preview_team_cleanup` | `operator: Annotated[object, Depends(cleanup_operator)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | - | - | `preview` |
| `observe_team_cleanup` | `db`, `operator` | - | - | `(...)` |
| `TeamService.list_profiles` | - | `MAX_BOUNDED_LIST_ITEMS`, `MAX_BOUNDED_LIST_ITEMS`, `MAX_BOUNDED_LIST_ITEMS` | - | `profiles` |
| `self.db.execute (backend/app/services/team…TeamService.list_profiles)` | - | - | - | - |
| `select(…).options(…).where(…).order_by(…).limit` | - | - | - | - |
| `select(…).options(…).where(…).order_by` | - | - | - | - |
| `select(…).options(…).where (backend/app/services/team…TeamService.list_profiles)` | - | - | - | - |
| `select(…).options (backend/app/services/team…TeamService.list_profiles)` | - | - | - | - |
| `select (backend/app/services/team…TeamService.list_profiles)` | - | - | - | - |
| `TeamService._profile_options` | - | `TeamMemberProfile` | - | `selectinload(...)` |
| `selectinload (backend/app/services/team…mService._profile_options)` | - | - | - | - |
| `TeamMemberProfile.merged_into_profile_id.is_` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preview_team_cleanup | observe_team_cleanup | 75 | `observe_team_cleanup(db, operator)` |
| observe_team_cleanup | TeamService.list_profiles | 18 | `TeamService(db).list_profiles(data not statically known)` |
| TeamService.list_profiles | self.db.execute (backend/app/services/team…TeamService.list_profiles) | 196 | `self.db.execute(...)` |
| TeamService.list_profiles | select(…).options(…).where(…).order_by(…).limit | 197 | `select(TeamMemberProfile).options(self._profile_options()).where(TeamMemberProfile.merged_into_profile_id.is_(None)).order_by(TeamMemberProfile.display_name, TeamMemberProfile.id).limit(...)` |
| TeamService.list_profiles | select(…).options(…).where(…).order_by | 197 | `select(TeamMemberProfile).options(self._profile_options()).where(TeamMemberProfile.merged_into_profile_id.is_(None)).order_by(TeamMemberProfile.display_name, TeamMemberProfile.id)` |
| TeamService.list_profiles | select(…).options(…).where (backend/app/services/team…TeamService.list_profiles) | 197 | `select(TeamMemberProfile).options(self._profile_options()).where(TeamMemberProfile.merged_into_profile_id.is_(...))` |
| TeamService.list_profiles | select(…).options (backend/app/services/team…TeamService.list_profiles) | 197 | `select(TeamMemberProfile).options(self._profile_options(...))` |
| TeamService.list_profiles | select (backend/app/services/team…TeamService.list_profiles) | 197 | `select(TeamMemberProfile)` |
| TeamService.list_profiles | TeamService._profile_options | 198 | `self._profile_options(data not statically known)` |
| TeamService._profile_options | selectinload (backend/app/services/team…mService._profile_options) | 56 | `selectinload(TeamMemberProfile.skills)` |
| TeamService.list_profiles | TeamMemberProfile.merged_into_profile_id.is_ | 199 | `TeamMemberProfile.merged_into_profile_id.is_(None)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `TeamService.list_profiles` | `self.db.execute` | 196 |
| unresolved_call | `TeamService.list_profiles` | `select(TeamMemberProfile).options(self._profile_options()).where(TeamMemberProfile.merged_into_profile_id.is_(None)).order_by(TeamMemberProfile.display_name, TeamMemberProfile.id).limit` | 197 |
| unresolved_call | `TeamService.list_profiles` | `select(TeamMemberProfile).options(self._profile_options()).where(TeamMemberProfile.merged_into_profile_id.is_(None)).order_by` | 197 |
| unresolved_call | `TeamService.list_profiles` | `select(TeamMemberProfile).options(self._profile_options()).where` | 197 |
| unresolved_call | `TeamService.list_profiles` | `select(TeamMemberProfile).options` | 197 |
| external_call | `TeamService.list_profiles` | `select` | 197 |
| external_call | `TeamService._profile_options` | `selectinload` | 56 |
| unresolved_call | `TeamService.list_profiles` | `TeamMemberProfile.merged_into_profile_id.is_` | 199 |
| step_limit | `preview_team_cleanup` | `first 12 steps` | 0 |
| truncated_flow | `preview_team_cleanup` | `depth limit` | 0 |

## Behavior

This flow starts at `preview_team_cleanup` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
