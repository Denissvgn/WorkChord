# preview_team_member_profile_merge

**Entry point:** `preview_team_member_profile_merge` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [profile_merge_service](../modules/profile_merge_service.md), [routers_team](../modules/routers_team.md), [schemas_team](../modules/schemas_team.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as preview_team_member_profile_merge
    participant p1 as ProfileMergeService.preview
    participant p2 as ProfileMergeService
    participant p3 as ProfileMergeService._require_operator
    participant p4 as ProfileMergeService._profiles
    participant p5 as ProfileMergeService._facts
    participant p6 as refuse_merged_profile
    participant p7 as TeamMemberProfileMergePreview
    participant p8 as ProfileMergeRefused
    participant p9 as internal_authority
    participant p10 as AuthorityError
    participant p11 as _calendar_key
    participant p12 as preview_digest
    participant p13 as MergeFacts
    participant p14 as HTTPException
    participant p15 as self.db.info.get
    participant p16 as str
    participant p17 as sorted (backend/app/services/prof…ileMergeService._profiles)
    participant p18 as list
    participant p19 as select(…).where(…).order_by (backend/app/services/prof…ileMergeService._profiles)
    participant p20 as (…).all (backend/app/services/prof…leMergeService._facts, 13)
    participant p21 as select(…).where (backend/app/services/prof…ileMergeService._profiles)
    participant p22 as db.scalars
    participant p23 as select (backend/app/services/prof…ileMergeService._profiles)
    participant p24 as select(…).where(…).order_by (backend/app/services/prof…ileMergeService._facts, 8)
    participant p25 as TeamMemberProfile.id.in_
    participant p26 as select(…).where (backend/app/services/prof…ileMergeService._facts, 9)
    participant p27 as query.with_for_update
    participant p28 as select (backend/app/services/prof…rofileMergeService._facts)
    participant p29 as TeamMember.profile_id.in_
    participant p30 as (…).all (backend/app/services/prof…ileMergeService._profiles)
    p0->>p1: ProfileMergeService.preview
    p0->>p2: ProfileMergeService
    p1->>p3: ProfileMergeService._require_operator
    p1->>p4: ProfileMergeService._profiles
    p1->>p5: ProfileMergeService._facts
    p4->>p6: refuse_merged_profile
    p1->>p7: TeamMemberProfileMergePreview
    p4->>p8: ProfileMergeRefused
    p5->>p9: internal_authority
    p3->>p10: AuthorityError
    p5->>p11: _calendar_key
    p5->>p12: preview_digest
    p5->>p13: MergeFacts
    p0-->>p14: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))
    p3-->>p15: self.db.info.get('authority')
    p0-->>p16: str(error)
    p4-->>p17: sorted (backend/app/services/prof…ileMergeService._profiles)({...})
    p5-->>p18: list(...)
    p4-->>p19: select(…).where(…).order_by (backend/app/services/prof…ileMergeService._profiles)(TeamMemberProfile.id)
    p5-->>p20: (…).all (backend/app/services/prof…leMergeService._facts, 13)
    p4-->>p21: select(…).where (backend/app/services/prof…ileMergeService._profiles)(TeamMemberProfile.id.in_(...))
    p5-->>p22: db.scalars(...)
    p4-->>p23: select (backend/app/services/prof…ileMergeService._profiles)(TeamMemberProfile)
    p5-->>p24: select(…).where(…).order_by (backend/app/services/prof…ileMergeService._facts, 8)(TeamMember.id)
    p4-->>p25: TeamMemberProfile.id.in_(ids)
    p5-->>p26: select(…).where (backend/app/services/prof…ileMergeService._facts, 9)(TeamMember.profile_id.in_(...))
    p4-->>p27: query.with_for_update
    p5-->>p28: select (backend/app/services/prof…rofileMergeService._facts)(TeamMember)
    p5-->>p29: TeamMember.profile_id.in_(pair)
    p4-->>p30: (…).all (backend/app/services/prof…ileMergeService._profiles)
```

> Call sequence diagram shows 30 of 188 interactions; 158 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 60 (54 omitted); unresolved 11 of 110 (99 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._profiles` | 6 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 14 | - | unresolved | 1 |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._profiles` | 6 | - | unresolved | 2 |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._profiles` | 6 | - | external | 1 |
| `backend/app/services/profile_merge_service.py:refuse_merged_profile` | 20 | [backend/app/services/profile_merge_service.py](../modules/profile_merge_service.md) | internal | 1 |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._facts` | 22 | - | external | 49 |
| `backend/app/services/profile_merge_service.py:ProfileMergeService._facts` | 22 | - | unresolved | 93 |
| `backend/app/services/profile_merge_service.py:_calendar_key` | 149 | - | external | 2 |
> Omission summary shows 8 of 11 groups; 3 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 19; effect analysis evaluated: 13, partial: 0, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 13 source steps with known totals: observed: 47, emitted: 47, omitted: 0. Unavailable totals are excluded.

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
| preview_team_member_profile_merge | ProfileMergeService.preview | 145 | `ProfileMergeService(db).preview(profile_id, source_profile_id)` |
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
