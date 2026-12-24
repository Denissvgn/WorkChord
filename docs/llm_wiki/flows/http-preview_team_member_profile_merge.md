# preview_team_member_profile_merge

**Entry point:** `preview_team_member_profile_merge` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [not_found](../modules/not_found.md), [profile_merge_service](../modules/profile_merge_service.md), [routers_team](../modules/routers_team.md), and 2 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [not_found](../modules/not_found.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [routers_team](../modules/routers_team.md)
- [schemas_team](../modules/schemas_team.md)
- [services_operating_teams](../modules/services_operating_teams.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as preview_team_member_profile_merge
    participant p1 as ProfileMergeService.preview
    participant p2 as ProfileMergeService
    participant p3 as is_plain_lookup_error
    participant p4 as ProfileMergeService._require_operator
    participant p5 as ProfileMergeService._profiles
    participant p6 as ProfileMergeService._facts
    participant p7 as refuse_merged_profile
    participant p8 as profile_referenced
    participant p9 as TeamMemberProfileMergePreview
    participant p10 as ProfileMergeRefused
    participant p11 as internal_authority
    participant p12 as AuthorityError
    participant p13 as _calendar_key
    participant p14 as preview_digest
    participant p15 as MergeFacts
    participant p16 as HTTPException
    participant p17 as self.db.info.get
    participant p18 as str
    participant p19 as isinstance
    participant p20 as sorted (backend/app/services/prof…ileMergeService._profiles)
    participant p21 as list
    participant p22 as select(…).where(…).order_by (backend/app/services/prof…ileMergeService._profiles)
    participant p23 as (…).all (backend/app/services/prof…leMergeService._facts, 13)
    participant p24 as select(…).where (backend/app/services/prof…ileMergeService._profiles)
    participant p25 as db.scalars
    participant p26 as select (backend/app/services/prof…ileMergeService._profiles)
    participant p27 as select(…).where(…).order_by (backend/app/services/prof…ileMergeService._facts, 8)
    participant p28 as TeamMemberProfile.id.in_
    participant p29 as select(…).where (backend/app/services/prof…ileMergeService._facts, 9)
    p0->>p1: ProfileMergeService.preview
    p0->>p2: ProfileMergeService
    p0->>p3: is_plain_lookup_error
    p1->>p4: ProfileMergeService._require_operator
    p1->>p5: ProfileMergeService._profiles
    p1->>p6: ProfileMergeService._facts
    p5->>p7: refuse_merged_profile
    p6->>p8: profile_referenced
    p1->>p9: TeamMemberProfileMergePreview
    p5->>p10: ProfileMergeRefused
    p6->>p11: internal_authority
    p4->>p12: AuthorityError
    p6->>p13: _calendar_key
    p6->>p14: preview_digest
    p6->>p15: MergeFacts
    p0-->>p16: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))
    p4-->>p17: self.db.info.get('authority')
    p0-->>p18: str(error)
    p3-->>p19: isinstance(exc, LookupError)
    p3-->>p19: isinstance(exc, NotFoundError)
    p5-->>p20: sorted (backend/app/services/prof…ileMergeService._profiles)({...})
    p6-->>p21: list(...)
    p5-->>p22: select(…).where(…).order_by (backend/app/services/prof…ileMergeService._profiles)(TeamMemberProfile.id)
    p6-->>p23: (…).all (backend/app/services/prof…leMergeService._facts, 13)
    p5-->>p24: select(…).where (backend/app/services/prof…ileMergeService._profiles)(TeamMemberProfile.id.in_(...))
    p6-->>p25: db.scalars(...)
    p5-->>p26: select (backend/app/services/prof…ileMergeService._profiles)(TeamMemberProfile)
    p6-->>p27: select(…).where(…).order_by (backend/app/services/prof…ileMergeService._facts, 8)(TeamMember.id)
    p5-->>p28: TeamMemberProfile.id.in_(ids)
    p6-->>p29: select(…).where (backend/app/services/prof…ileMergeService._facts, 9)(TeamMember.profile_id.in_(...))
```

> Call sequence diagram shows 30 of 204 interactions; 174 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 67 (60 omitted); unresolved 8 of 116 (108 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._profiles` | 6 | - | unresolved | 4 |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._profiles` | 6 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 14 | - | unresolved | 1 |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._profiles` | 6 | - | external | 1 |
| `backend/app/services/profile_merge_service.py:refuse_merged_profile` | 20 | [backend/app/services/profile_merge_service.py](../modules/profile_merge_service.md) | internal | 1 |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._facts` | 22 | - | external | 50 |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._facts` | 22 | - | unresolved | 95 |
| `backend/app/services/operating_teams.py:profile_referenced` | 144 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
> Omission summary shows 8 of 14 groups; 6 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 22; effect analysis evaluated: 17, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 17 source steps with known totals: observed: 59, emitted: 59, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `preview_team_member_profile_merge` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `ProfileMergeService.preview` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `ProfileMergeService._require_operator` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `self.db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `ProfileMergeService._profiles` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `ProfileMergeRefused` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `sorted (backend/app/services/prof…ileMergeService._profiles)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where(…).order_by (backend/app/services/prof…ileMergeService._profiles)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/prof…ileMergeService._profiles)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/prof…ileMergeService._profiles)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TeamMemberProfile.id.in_` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. preview_team_member_profile_merge"]
    s2["2. ProfileMergeService.preview"]
    s3["3. ProfileMergeService._require_operator"]
    s4["4. self.db.info.get"]
    s5["5. AuthorityError"]
    s6["6. ProfileMergeService._profiles"]
    s7["7. ProfileMergeRefused"]
    s8["8. sorted (backend/app/services/prof…ileMergeService._profiles)"]
    s9["9. select(…).where(…).order_by (backend/app/services/prof…ileMergeService._profiles)"]
    s10["10. select(…).where (backend/app/services/prof…ileMergeService._profiles)"]
    s11["11. select (backend/app/services/prof…ileMergeService._profiles)"]
    s12["12. TeamMemberProfile.id.in_"]
    s1 -->|"ProfileMergeService.preview(profile_id, source_profile_id)"| s2
    s2 -->|"ProfileMergeService._require_operator(write=False)"| s3
    s3 -. "self.db.info.get('authority')" .-> s4
    s3 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s5
    s2 -->|"ProfileMergeService._profiles(survivor_id, source_profile_id)"| s6
    s6 -->|"ProfileMergeRefused('profile_merge_same_profile', 'A profile cannot be merged into itself.')"| s7
    s6 -. "sorted (backend/app/services/prof…ileMergeService._profiles)({...})" .-> s8
    s6 -. "select(…).where(…).order_by (backend/app/services/prof…ileMergeService._profiles)(TeamMemberProfile.id)" .-> s9
    s6 -. "select(…).where (backend/app/services/prof…ileMergeService._profiles)(TeamMemberProfile.id.in_(...))" .-> s10
    s6 -. "select (backend/app/services/prof…ileMergeService._profiles)(TeamMemberProfile)" .-> s11
    s6 -. "TeamMemberProfile.id.in_(ids)" .-> s12
    click s1 "../modules/routers_team.md"
    click s2 "../modules/profile_merge_service.md"
    click s3 "../modules/profile_merge_service.md"
    click s5 "../modules/app_authority.md"
    click s6 "../modules/profile_merge_service.md"
    click s7 "../modules/profile_merge_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `preview_team_member_profile_merge` | `profile_id: int`, `source_profile_id: Annotated[int, Query(gt=0)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status` | - | `...` |
| `ProfileMergeService.preview` | `survivor_id: int`, `source_profile_id: int` | - | - | `TeamMemberProfileMergePreview(...)` |
| `ProfileMergeService._require_operator` | `write: bool` | - | - | `none` |
| `self.db.info.get` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `ProfileMergeService._profiles` | `survivor_id: int`, `source_id: int`, `lock: bool` | `TeamMemberProfile`, `self.db` | - | `(...)` |
| `ProfileMergeRefused` | - | - | - | - |
| `sorted (backend/app/services/prof…ileMergeService._profiles)` | - | - | - | - |
| `select(…).where(…).order_by (backend/app/services/prof…ileMergeService._profiles)` | - | - | - | - |
| `select(…).where (backend/app/services/prof…ileMergeService._profiles)` | - | - | - | - |
| `select (backend/app/services/prof…ileMergeService._profiles)` | - | - | - | - |
| `TeamMemberProfile.id.in_` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preview_team_member_profile_merge | ProfileMergeService.preview | 261 | `ProfileMergeService(db).preview(profile_id, source_profile_id)` |
| ProfileMergeService.preview | ProfileMergeService._require_operator | 142 | `self._require_operator(write=False)` |
| ProfileMergeService._require_operator | self.db.info.get | 117 | `self.db.info.get('authority')` |
| ProfileMergeService._require_operator | AuthorityError | 121 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| ProfileMergeService.preview | ProfileMergeService._profiles | 143 | `self._profiles(survivor_id, source_profile_id)` |
| ProfileMergeService._profiles | ProfileMergeRefused | 125 | `ProfileMergeRefused('profile_merge_same_profile', 'A profile cannot be merged into itself.')` |
| ProfileMergeService._profiles | sorted (backend/app/services/prof…ileMergeService._profiles) | 126 | `sorted({...})` |
| ProfileMergeService._profiles | select(…).where(…).order_by (backend/app/services/prof…ileMergeService._profiles) | 127 | `select(TeamMemberProfile).where(TeamMemberProfile.id.in_(ids)).order_by(TeamMemberProfile.id)` |
| ProfileMergeService._profiles | select(…).where (backend/app/services/prof…ileMergeService._profiles) | 127 | `select(TeamMemberProfile).where(TeamMemberProfile.id.in_(...))` |
| ProfileMergeService._profiles | select (backend/app/services/prof…ileMergeService._profiles) | 127 | `select(TeamMemberProfile)` |
| ProfileMergeService._profiles | TeamMemberProfile.id.in_ | 127 | `TeamMemberProfile.id.in_(ids)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `ProfileMergeService._require_operator` | `self.db.info.get` | 117 |
| external_call | `ProfileMergeService._profiles` | `sorted` | 126 |
| unresolved_call | `ProfileMergeService._profiles` | `select(TeamMemberProfile).where(TeamMemberProfile.id.in_(ids)).order_by` | 127 |
| unresolved_call | `ProfileMergeService._profiles` | `select(TeamMemberProfile).where` | 127 |
| external_call | `ProfileMergeService._profiles` | `select` | 127 |
| unresolved_call | `ProfileMergeService._profiles` | `TeamMemberProfile.id.in_` | 127 |
| step_limit | `preview_team_member_profile_merge` | `first 12 steps` | 0 |

## Behavior

Operator-only, read-only. Lists what merging the source profile into this one would move (capacity rows, agent actors, tasks), every conflict, the iteration revisions read, and a digest of the listing. Nothing is changed.
