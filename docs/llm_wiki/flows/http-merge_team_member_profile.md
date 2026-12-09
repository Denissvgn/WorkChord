# merge_team_member_profile

**Entry point:** `merge_team_member_profile` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [profile_merge_service](../modules/profile_merge_service.md), [routers_team](../modules/routers_team.md), [schemas_team](../modules/schemas_team.md), [team_service](../modules/team_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as merge_team_member_profile
    participant p1 as ProfileMergeService(…).merge
    participant p2 as ProfileMergeService
    participant p3 as HTTPException
    participant p4 as str
    participant p5 as TeamService.get_profile
    participant p6 as TeamService
    participant p7 as TeamMemberProfileMergeResult
    participant p8 as TeamService._get_profile_by_id
    participant p9 as self.db.execute
    participant p10 as select(…).options(…).where
    participant p11 as select(…).options
    participant p12 as select
    participant p13 as TeamService._profile_options
    participant p14 as result.scalar_one_or_none
    participant p15 as selectinload
    p0-->>p1: ProfileMergeService(…).merge(profile_id, data)
    p0->>p2: ProfileMergeService
    p0-->>p3: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))
    p0-->>p4: str(error)
    p0->>p5: TeamService.get_profile
    p0->>p6: TeamService
    p0->>p7: TeamMemberProfileMergeResult
    p5->>p8: TeamService._get_profile_by_id
    p8-->>p9: self.db.execute(...)
    p8-->>p10: select(…).options(…).where(...)
    p8-->>p11: select(…).options(self._profile_options(...))
    p8-->>p12: select(TeamMemberProfile)
    p8->>p13: TeamService._profile_options
    p8-->>p14: result.scalar_one_or_none
    p13-->>p15: selectinload(TeamMemberProfile.skills)
```

> Call sequence diagram shows 15 of 15 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 5 of 5 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 7; effect analysis evaluated: 4, partial: 0, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 12, emitted: 12, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `merge_team_member_profile` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `ProfileMergeService(…).merge` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ProfileMergeService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TeamService.get_profile` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `TeamService._get_profile_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TeamService._profile_options` | `available` | `evaluated` | `available` | `2` | `2` | `0` |

```mermaid
flowchart LR
    s1["1. merge_team_member_profile"]
    s2["2. ProfileMergeService(…).merge"]
    s3["3. ProfileMergeService"]
    s4["4. HTTPException"]
    s5["5. str"]
    s6["6. TeamService.get_profile"]
    s7["7. TeamService._get_profile_by_id"]
    s8["8. self.db.execute"]
    s9["9. select(…).options(…).where"]
    s10["10. select(…).options"]
    s11["11. select"]
    s12["12. TeamService._profile_options"]
    s1 -. "ProfileMergeService(…).merge(profile_id, data)" .-> s2
    s1 -->|"ProfileMergeService(db)"| s3
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))" .-> s4
    s1 -. "str(error)" .-> s5
    s1 -->|"TeamService.get_profile(result[...])"| s6
    s6 -->|"TeamService._get_profile_by_id(profile_id)"| s7
    s7 -. "self.db.execute(...)" .-> s8
    s7 -. "select(…).options(…).where(...)" .-> s9
    s7 -. "select(…).options(self._profile_options(...))" .-> s10
    s7 -. "select(TeamMemberProfile)" .-> s11
    s7 -->|"TeamService._profile_options(data not statically known)"| s12
    click s1 "../modules/routers_team.md"
    click s3 "../modules/profile_merge_service.md"
    click s6 "../modules/team_service.md"
    click s7 "../modules/team_service.md"
    click s12 "../modules/team_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `merge_team_member_profile` | `profile_id: int`, `data: TeamMemberProfileMerge`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status` | - | `TeamMemberProfileMergeResult(...)` |
| `ProfileMergeService(…).merge` | - | - | - | - |
| `ProfileMergeService` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `TeamService.get_profile` | `profile_id: int` | - | - | `...` |
| `TeamService._get_profile_by_id` | `profile_id: int` | `TeamMemberProfile` | - | `result.scalar_one_or_none(...)` |
| `self.db.execute` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select` | - | - | - | - |
| `TeamService._profile_options` | - | `TeamMemberProfile` | - | `selectinload(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| merge_team_member_profile | ProfileMergeService(…).merge | 162 | `ProfileMergeService(db).merge(profile_id, data)` |
| merge_team_member_profile | ProfileMergeService | 162 | `ProfileMergeService(db)` |
| merge_team_member_profile | HTTPException | 164 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))` |
| merge_team_member_profile | str | 164 | `str(error)` |
| merge_team_member_profile | TeamService.get_profile | 165 | `TeamService(db).get_profile(result[...])` |
| TeamService.get_profile | TeamService._get_profile_by_id | 207 | `self._get_profile_by_id(profile_id)` |
| TeamService._get_profile_by_id | self.db.execute | 96 | `self.db.execute(...)` |
| TeamService._get_profile_by_id | select(…).options(…).where | 97 | `select(TeamMemberProfile).options(self._profile_options()).where(...)` |
| TeamService._get_profile_by_id | select(…).options | 97 | `select(TeamMemberProfile).options(self._profile_options(...))` |
| TeamService._get_profile_by_id | select | 97 | `select(TeamMemberProfile)` |
| TeamService._get_profile_by_id | TeamService._profile_options | 98 | `self._profile_options(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `merge_team_member_profile` | `ProfileMergeService(db).merge` | 162 |
| external_call | `merge_team_member_profile` | `HTTPException` | 164 |
| unresolved_call | `TeamService._get_profile_by_id` | `self.db.execute` | 96 |
| unresolved_call | `TeamService._get_profile_by_id` | `select(TeamMemberProfile).options(self._profile_options()).where` | 97 |
| unresolved_call | `TeamService._get_profile_by_id` | `select(TeamMemberProfile).options` | 97 |
| external_call | `TeamService._get_profile_by_id` | `select` | 97 |
| step_limit | `merge_team_member_profile` | `first 12 steps` | 0 |

## Behavior

Operator-only. Applies a previewed merge under planning locks. The apply reads everything again and is refused, changing nothing, if the digest differs from the preview or a blocking conflict remains. The source profile stays as a tombstone pointing to the survivor.
