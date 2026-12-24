# merge_team_member_profile

**Entry point:** `merge_team_member_profile` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [not_found](../modules/not_found.md), [profile_merge_service](../modules/profile_merge_service.md), [routers_team](../modules/routers_team.md), [schemas_team](../modules/schemas_team.md), and 1 more

**Complete modules touched:**

- [not_found](../modules/not_found.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [routers_team](../modules/routers_team.md)
- [schemas_team](../modules/schemas_team.md)
- [team_service](../modules/team_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as merge_team_member_profile
    participant p1 as ProfileMergeService(…).merge
    participant p2 as ProfileMergeService
    participant p3 as is_plain_lookup_error
    participant p4 as HTTPException
    participant p5 as str
    participant p6 as TeamService.get_profile
    participant p7 as TeamService
    participant p8 as TeamMemberProfileMergeResult
    participant p9 as isinstance
    participant p10 as TeamService._get_profile_by_id
    participant p11 as self.db.execute
    participant p12 as select(…).options(…).where
    participant p13 as select(…).options
    participant p14 as select
    participant p15 as TeamService._profile_options
    participant p16 as result.scalar_one_or_none
    participant p17 as selectinload
    p0-->>p1: ProfileMergeService(…).merge(profile_id, data)
    p0->>p2: ProfileMergeService
    p0->>p3: is_plain_lookup_error
    p0-->>p4: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))
    p0-->>p5: str(error)
    p0->>p6: TeamService.get_profile
    p0->>p7: TeamService
    p0->>p8: TeamMemberProfileMergeResult
    p3-->>p9: isinstance(exc, LookupError)
    p6->>p10: TeamService._get_profile_by_id
    p3-->>p9: isinstance(exc, NotFoundError)
    p10-->>p11: self.db.execute(...)
    p10-->>p12: select(…).options(…).where(...)
    p10-->>p13: select(…).options(self._profile_options(...))
    p10-->>p14: select(TeamMemberProfile)
    p10->>p15: TeamService._profile_options
    p10-->>p16: result.scalar_one_or_none
    p15-->>p17: selectinload(TeamMemberProfile.skills)
```

> Call sequence diagram shows 18 of 18 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 6 (0 omitted); unresolved 5 of 5 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 7, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 7 source steps with known totals: observed: 19, emitted: 19, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `merge_team_member_profile` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `ProfileMergeService(…).merge` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ProfileMergeService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `is_plain_lookup_error` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TeamService.get_profile` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `TeamService._get_profile_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. merge_team_member_profile"]
    s2["2. ProfileMergeService(…).merge"]
    s3["3. ProfileMergeService"]
    s4["4. is_plain_lookup_error"]
    s5["5. isinstance"]
    s6["6. isinstance"]
    s7["7. HTTPException"]
    s8["8. str"]
    s9["9. TeamService.get_profile"]
    s10["10. TeamService._get_profile_by_id"]
    s11["11. self.db.execute"]
    s12["12. select(…).options(…).where"]
    s1 -. "ProfileMergeService(…).merge(profile_id, data)" .-> s2
    s1 -->|"ProfileMergeService(db)"| s3
    s1 -->|"is_plain_lookup_error(error)"| s4
    s4 -. "isinstance(exc, LookupError)" .-> s5
    s4 -. "isinstance(exc, NotFoundError)" .-> s6
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))" .-> s7
    s1 -. "str(error)" .-> s8
    s1 -->|"TeamService.get_profile(result[...])"| s9
    s9 -->|"TeamService._get_profile_by_id(profile_id)"| s10
    s10 -. "self.db.execute(...)" .-> s11
    s10 -. "select(…).options(…).where(...)" .-> s12
    click s1 "../modules/routers_team.md"
    click s3 "../modules/profile_merge_service.md"
    click s4 "../modules/not_found.md"
    click s9 "../modules/team_service.md"
    click s10 "../modules/team_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `merge_team_member_profile` | `profile_id: int`, `data: TeamMemberProfileMerge`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status` | - | `TeamMemberProfileMergeResult(...)` |
| `ProfileMergeService(…).merge` | - | - | - | - |
| `ProfileMergeService` | `db` | - | `self.db` | - |
| `is_plain_lookup_error` | `exc: BaseException` | `NotFoundError` | - | `...` |
| `isinstance` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `TeamService.get_profile` | `profile_id: int` | - | - | `...` |
| `TeamService._get_profile_by_id` | `profile_id: int` | `TeamMemberProfile` | - | `result.scalar_one_or_none(...)` |
| `self.db.execute` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| merge_team_member_profile | ProfileMergeService(…).merge | 270 | `ProfileMergeService(db).merge(profile_id, data)` |
| merge_team_member_profile | ProfileMergeService | 270 | `ProfileMergeService(db)` |
| merge_team_member_profile | is_plain_lookup_error | 272 | `is_plain_lookup_error(error)` |
| is_plain_lookup_error | isinstance | 22 | `isinstance(exc, LookupError)` |
| is_plain_lookup_error | isinstance | 22 | `isinstance(exc, NotFoundError)` |
| merge_team_member_profile | HTTPException | 274 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))` |
| merge_team_member_profile | str | 274 | `str(error)` |
| merge_team_member_profile | TeamService.get_profile | 275 | `TeamService(db).get_profile(result[...])` |
| TeamService.get_profile | TeamService._get_profile_by_id | 213 | `self._get_profile_by_id(profile_id)` |
| TeamService._get_profile_by_id | self.db.execute | 98 | `self.db.execute(...)` |
| TeamService._get_profile_by_id | select(…).options(…).where | 99 | `select(TeamMemberProfile).options(self._profile_options()).where(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `merge_team_member_profile` | `ProfileMergeService(db).merge` | 270 |
| external_call | `is_plain_lookup_error` | `isinstance` | 22 |
| external_call | `merge_team_member_profile` | `HTTPException` | 274 |
| unresolved_call | `TeamService._get_profile_by_id` | `self.db.execute` | 98 |
| unresolved_call | `TeamService._get_profile_by_id` | `select(TeamMemberProfile).options(self._profile_options()).where` | 99 |
| step_limit | `merge_team_member_profile` | `first 12 steps` | 0 |

## Behavior

Operator-only. Applies a previewed merge under planning locks. The apply reads everything again and is refused, changing nothing, if the digest differs from the preview or a blocking conflict remains. The source profile stays as a tombstone pointing to the survivor.
