# get_profile_capacity

**Entry point:** `get_profile_capacity` (`http`)
**Source:** [routers_capacity](../modules/routers_capacity.md)
**Modules touched:** [agent_dispatchability](../modules/agent_dispatchability.md), [agent_routing_policy](../modules/agent_routing_policy.md), [agent_service](../modules/agent_service.md), [authority](../modules/authority.md), and 12 more

**Complete modules touched:**

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_service](../modules/agent_service.md)
- [authority](../modules/authority.md)
- [calendar_rules](../modules/calendar_rules.md)
- [capacity_adjustments](../modules/capacity_adjustments.md)
- [capacity_service](../modules/capacity_service.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [quota_planning](../modules/quota_planning.md)
- [routers_capacity](../modules/routers_capacity.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_profile_capacity
    participant p1 as CapacityService.projection
    participant p2 as CapacityService
    participant p3 as CapacityService._projection
    participant p4 as CapacityService.capacity_basis
    participant p5 as CapacityService.require_visible
    participant p6 as resolve_quota_profiles
    participant p7 as requesting_dispatch_team
    participant p8 as read_access
    participant p9 as SupplierCapacityService.agent_capacity
    participant p10 as AnnualCalendars.for_iteration
    participant p11 as CapacityService.absence_ranges
    participant p12 as included_work_ids
    participant p13 as load_dated_availability
    participant p14 as PeriodCommitments.for_day
    participant p15 as SupplierCapacityService.agent_capacities
    participant p16 as profile_dispatchability
    participant p17 as model_binding_required
    participant p18 as SupplierCapacityService._load
    participant p19 as SupplierCapacityService._compute
    participant p20 as _actor_reason
    participant p21 as PlanningConflict
    participant p22 as internal_authority
    participant p23 as SupplierCapacityService
    participant p24 as AnnualCalendars
    participant p25 as PeriodCommitments
    participant p26 as agreed_calendar
    participant p27 as DatedAvailability
    participant p28 as AuthorityError
    participant p29 as select (backend/app/services/capa…pacityService._projection)
    participant p30 as result.update
    p0->>p1: CapacityService.projection
    p0->>p2: CapacityService
    p1->>p3: CapacityService._projection
    p1->>p4: CapacityService.capacity_basis
    p3->>p5: CapacityService.require_visible
    p4->>p6: resolve_quota_profiles
    p4->>p7: requesting_dispatch_team
    p4->>p8: read_access
    p4->>p9: SupplierCapacityService.agent_capacity
    p3->>p10: AnnualCalendars.for_iteration
    p3->>p11: CapacityService.absence_ranges
    p3->>p12: included_work_ids
    p3->>p13: load_dated_availability
    p3->>p14: PeriodCommitments.for_day
    p9->>p15: SupplierCapacityService.agent_capacities
    p6->>p16: profile_dispatchability
    p16->>p17: model_binding_required
    p15->>p18: SupplierCapacityService._load
    p15->>p19: SupplierCapacityService._compute
    p16->>p20: _actor_reason
    p1->>p21: PlanningConflict
    p3->>p22: internal_authority
    p4->>p23: SupplierCapacityService
    p3->>p24: AnnualCalendars
    p3->>p25: PeriodCommitments
    p3->>p26: agreed_calendar
    p13->>p27: DatedAvailability
    p8->>p28: AuthorityError
    p3-->>p29: select (backend/app/services/capa…pacityService._projection)(PlanningState.revision)
    p1-->>p30: result.update(...)
```

> Call sequence diagram shows 30 of 349 interactions; 319 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 91 (90 omitted); unresolved 1 of 201 (200 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/capacity_service.py:CapacityService.require_visible` | 5 | - | unresolved | 8 |
| `backend/app/services/capacity_service.py:CapacityService.require_visible` | 5 | - | external | 2 |
| `backend/app/services/capacity_service.py:CapacityService.require_visible` | 5 | [backend/app/authority.py](../modules/authority.md) | internal | 2 |
| `backend/app/authority.py:internal_authority` | 16 | - | unresolved | 1 |
| `backend/app/services/capacity_service.py:CapacityService.require_visible` | 5 | [backend/app/commands.py](../modules/commands.md) | internal | 1 |
| `backend/app/services/capacity_service.py:CapacityService._projection` | 4 | - | unresolved | 36 |
| `backend/app/services/capacity_service.py:CapacityService._projection` | 4 | - | external | 34 |
| `backend/app/services/calendar_rules.py:AnnualCalendars.for_iteration` | 37 | [backend/app/services/calendar_rules.py](../modules/calendar_rules.md) | internal | 1 |
> Omission summary shows 8 of 54 groups; 46 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 58; effect analysis evaluated: 39, partial: 1, unavailable: 18. Counts include steps omitted from the displayed trace.

Collector observations for 40 source steps with known totals: observed: 241, emitted: 240, omitted: 1. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_profile_capacity` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `CapacityService.projection` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `PlanningConflict` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `CapacityService._projection` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `CapacityService.require_visible` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.info.get (backend/app/services/capa…tyService.require_visible)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.db.scalar (backend/app/services/capa…tyService.require_visible)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where(…).limit (backend/app/services/capa…ervice.require_visible, 1)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/capa…ervice.require_visible, 1)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/capa…tyService.require_visible)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.db.scalar (backend/app/services/capa…tyService.require_visible)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where(…).limit (backend/app/services/capa…tyService.require_visible)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_profile_capacity"]
    s2["2. CapacityService.projection"]
    s3["3. PlanningConflict"]
    s4["4. CapacityService._projection"]
    s5["5. CapacityService.require_visible"]
    s6["6. self.db.info.get (backend/app/services/capa…tyService.require_visible)"]
    s7["7. self.db.scalar (backend/app/services/capa…tyService.require_visible)"]
    s8["8. select(…).where(…).limit (backend/app/services/capa…ervice.require_visible, 1)"]
    s9["9. select(…).where (backend/app/services/capa…ervice.require_visible, 1)"]
    s10["10. select (backend/app/services/capa…tyService.require_visible)"]
    s11["11. self.db.scalar (backend/app/services/capa…tyService.require_visible)"]
    s12["12. select(…).where(…).limit (backend/app/services/capa…tyService.require_visible)"]
    s1 -->|"CapacityService.projection(profile_id, start, end)"| s2
    s2 -->|"PlanningConflict('capacity_range_invalid', 'Choose an inclusive date range of at most 366 days.')"| s3
    s2 -->|"CapacityService._projection(profile_id, start, end)"| s4
    s4 -->|"CapacityService.require_visible(profile_id)"| s5
    s5 -. "self.db.info.get (backend/app/services/capa…tyService.require_visible)('authority')" .-> s6
    s5 -. "self.db.scalar (backend/app/services/capa…tyService.require_visible)(...)" .-> s7
    s5 -. "select(…).where(…).limit (backend/app/services/capa…ervice.require_visible, 1)(1)" .-> s8
    s5 -. "select(…).where (backend/app/services/capa…ervice.require_visible, 1)(...)" .-> s9
    s5 -. "select (backend/app/services/capa…tyService.require_visible)(TeamMember.id)" .-> s10
    s5 -. "self.db.scalar (backend/app/services/capa…tyService.require_visible)(...)" .-> s11
    s5 -. "select(…).where(…).limit (backend/app/services/capa…tyService.require_visible)(1)" .-> s12
    b0["mutation result.update"]
    s2 -. "mutation result.update" .-> b0
    b1["mutation missing_years.add"]
    s4 -. "mutation missing_years.add" .-> b1
    b2["mutation observed_zones.add"]
    s4 -. "mutation observed_zones.add" .-> b2
    b3["mutation observed_years.add"]
    s4 -. "mutation observed_years.add" .-> b3
    b4["mutation result.append"]
    s4 -. "mutation result.append" .-> b4
    click s1 "../modules/routers_capacity.md"
    click s2 "../modules/capacity_service.md"
    click s3 "../modules/commands.md"
    click s4 "../modules/capacity_service.md"
    click s5 "../modules/capacity_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_profile_capacity` | `profile_id: int`, `start: date`, `end: date`, `db: Database` | - | - | `...` |
| `CapacityService.projection` | `profile_id`, `start`, `end` | - | - | `result` |
| `PlanningConflict` | - | - | - | - |
| `CapacityService._projection` | `profile_id`, `start`, `end` | `self.db`, `PlanningState`, `ProfileAvailability`, `Calendar`, `self.db`, `self.db` | `resolved_calendars[...]` | `{...}` |
| `CapacityService.require_visible` | `profile_id` | `self.db`, `TeamMemberProfile` | - | - |
| `self.db.info.get (backend/app/services/capa…tyService.require_visible)` | - | - | - | - |
| `self.db.scalar (backend/app/services/capa…tyService.require_visible)` | - | - | - | - |
| `select(…).where(…).limit (backend/app/services/capa…ervice.require_visible, 1)` | - | - | - | - |
| `select(…).where (backend/app/services/capa…ervice.require_visible, 1)` | - | - | - | - |
| `select (backend/app/services/capa…tyService.require_visible)` | - | - | - | - |
| `self.db.scalar (backend/app/services/capa…tyService.require_visible)` | - | - | - | - |
| `select(…).where(…).limit (backend/app/services/capa…tyService.require_visible)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_profile_capacity | CapacityService.projection | 60 | `CapacityService(db).projection(profile_id, start, end)` |
| CapacityService.projection | PlanningConflict | 336 | `PlanningConflict('capacity_range_invalid', 'Choose an inclusive date range of at most 366 days.')` |
| CapacityService.projection | CapacityService._projection | 337 | `self._projection(profile_id, start, end)` |
| CapacityService._projection | CapacityService.require_visible | 371 | `self.require_visible(profile_id)` |
| CapacityService.require_visible | self.db.info.get (backend/app/services/capa…tyService.require_visible) | 143 | `self.db.info.get('authority')` |
| CapacityService.require_visible | self.db.scalar (backend/app/services/capa…tyService.require_visible) | 145 | `self.db.scalar(...)` |
| CapacityService.require_visible | select(…).where(…).limit (backend/app/services/capa…ervice.require_visible, 1) | 145 | `select(TeamMember.id).where(TeamMember.profile_id == profile_id).limit(1)` |
| CapacityService.require_visible | select(…).where (backend/app/services/capa…ervice.require_visible, 1) | 145 | `select(TeamMember.id).where(...)` |
| CapacityService.require_visible | select (backend/app/services/capa…tyService.require_visible) | 145 | `select(TeamMember.id)` |
| CapacityService.require_visible | self.db.scalar (backend/app/services/capa…tyService.require_visible) | 148 | `self.db.scalar(...)` |
| CapacityService.require_visible | select(…).where(…).limit (backend/app/services/capa…tyService.require_visible) | 148 | `select(Task.id).where(Task.owner_profile_id == profile_id).limit(1)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `result.update` | `CapacityService.projection` | 338 |
| mutation | `missing_years.add` | `CapacityService._projection` | 421 |
| mutation | `observed_zones.add` | `CapacityService._projection` | 424 |
| mutation | `observed_years.add` | `CapacityService._projection` | 425 |
| mutation | `result.append` | `CapacityService._projection` | 436 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `CapacityService.require_visible` | `self.db.info.get` | 143 |
| unresolved_call | `CapacityService.require_visible` | `self.db.scalar` | 145 |
| unresolved_call | `CapacityService.require_visible` | `select(TeamMember.id).where(TeamMember.profile_id == profile_id).limit` | 145 |
| unresolved_call | `CapacityService.require_visible` | `select(TeamMember.id).where` | 145 |
| external_call | `CapacityService.require_visible` | `select` | 145 |
| unresolved_call | `CapacityService.require_visible` | `self.db.scalar` | 148 |
| unresolved_call | `CapacityService.require_visible` | `select(Task.id).where(Task.owner_profile_id == profile_id).limit` | 148 |
| step_limit | `get_profile_capacity` | `first 12 steps` | 0 |
| truncated_flow | `get_profile_capacity` | `depth limit` | 0 |

## Behavior

Accepts an inclusive range of at most 366 days for a visible person. Authorized allocations expose their factors, private allocations only busy hours. Unknown effort and calendar coverage limitations remain explicit. Saved baseline effort is distributed over working dates for explanation, independently of forecast dates.
