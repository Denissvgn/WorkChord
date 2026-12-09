# choose_local_profile

**Entry point:** `choose_local_profile` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), and 2 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [routers_identity](../modules/routers_identity.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as choose_local_profile
    participant p1 as get_settings
    participant p2 as AuthorityError
    participant p3 as local_work_profile
    participant p4 as refuse_merged_profile
    participant p5 as commit_or_flush
    participant p6 as Settings
    participant p7 as internal_authority
    participant p8 as ProfileMergeRefused
    participant p9 as current_command
    participant p10 as db.get
    participant p11 as db.flush
    participant p12 as db.commit
    participant p13 as db.info.get
    participant p14 as getattr
    participant p15 as isinstance
    participant p16 as info.get
    p0->>p1: get_settings
    p0->>p2: AuthorityError
    p0->>p3: local_work_profile
    p0->>p2: AuthorityError
    p0->>p4: refuse_merged_profile
    p0->>p5: commit_or_flush
    p1->>p6: Settings
    p3->>p7: internal_authority
    p4->>p8: ProfileMergeRefused
    p5->>p9: current_command
    p3-->>p10: db.get(TeamMemberProfile, profile_id)
    p5-->>p11: db.flush
    p5-->>p12: db.commit
    p7-->>p13: db.info.get('authority_internal', False)
    p9-->>p14: getattr(db, 'info', None)
    p9-->>p15: isinstance(info, dict)
    p9-->>p16: info.get('command')
```

> Call sequence diagram shows 17 of 17 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 2 (0 omitted); unresolved 5 of 5 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 11; effect analysis evaluated: 7, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 7 source steps with known totals: observed: 19, emitted: 19, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `choose_local_profile` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `local_work_profile` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `refuse_merged_profile` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `ProfileMergeRefused` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `commit_or_flush` | `available` | `evaluated` | `available` | `1` | `1` | `0` |

```mermaid
flowchart LR
    s1["1. choose_local_profile"]
    s2["2. get_settings"]
    s3["3. Settings"]
    s4["4. AuthorityError"]
    s5["5. local_work_profile"]
    s6["6. internal_authority"]
    s7["7. db.info.get"]
    s8["8. db.get"]
    s9["9. AuthorityError"]
    s10["10. refuse_merged_profile"]
    s11["11. ProfileMergeRefused"]
    s12["12. commit_or_flush"]
    s1 -->|"get_settings(data not statically known)"| s2
    s2 -->|"Settings(data not statically known)"| s3
    s1 -->|"AuthorityError('local_profile_unavailable', 'Signed-in accounts are linked to a work profile by an operator.', 409)"| s4
    s1 -->|"local_work_profile(db, data.profile_id)"| s5
    s5 -->|"internal_authority(db)"| s6
    s6 -. "db.info.get('authority_internal', False)" .-> s7
    s5 -. "db.get(TeamMemberProfile, profile_id)" .-> s8
    s1 -->|"AuthorityError('profile_not_found', 'Choose an existing person profile.', 404)"| s9
    s1 -->|"refuse_merged_profile(profile)"| s10
    s10 -->|"ProfileMergeRefused('profile_merged', ..., merged_into_profile_id=profile.merged_into_profile_id)"| s11
    s1 -->|"commit_or_flush(db)"| s12
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/config.md"
    click s3 "../modules/config.md"
    click s4 "../modules/app_authority.md"
    click s5 "../modules/identity_service.md"
    click s6 "../modules/app_authority.md"
    click s9 "../modules/app_authority.md"
    click s10 "../modules/profile_merge_service.md"
    click s11 "../modules/profile_merge_service.md"
    click s12 "../modules/commands.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `choose_local_profile` | `data: LocalProfileChoice`, `response: Response`, `db: Database`, `session: Annotated[UserSession, Depends(get_current_session)]` | - | `response.headers[...]`, `session.local_profile_id` | `{...}` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `local_work_profile` | `db`, `profile_id` | - | - | `None`, `...` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `db.get` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `refuse_merged_profile` | `profile: TeamMemberProfile \| None` | - | - | - |
| `ProfileMergeRefused` | - | - | - | - |
| `commit_or_flush` | `db` | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| choose_local_profile | get_settings | 226 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| choose_local_profile | AuthorityError | 227 | `AuthorityError('local_profile_unavailable', 'Signed-in accounts are linked to a work profile by an operator.', 409)` |
| choose_local_profile | local_work_profile | 228 | `local_work_profile(db, data.profile_id)` |
| local_work_profile | internal_authority | 63 | `internal_authority(db)` |
| internal_authority | db.info.get | 160 | `db.info.get('authority_internal', False)` |
| local_work_profile | db.get | 64 | `db.get(TeamMemberProfile, profile_id)` |
| choose_local_profile | AuthorityError | 230 | `AuthorityError('profile_not_found', 'Choose an existing person profile.', 404)` |
| choose_local_profile | refuse_merged_profile | 231 | `refuse_merged_profile(profile)` |
| refuse_merged_profile | ProfileMergeRefused | 68 | `ProfileMergeRefused('profile_merged', ..., merged_into_profile_id=profile.merged_into_profile_id)` |
| choose_local_profile | commit_or_flush | 233 | `commit_or_flush(db)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `internal_authority` | `db.info.get` | 160 |
| unresolved_call | `local_work_profile` | `db.get` | 64 |
| step_limit | `choose_local_profile` | `first 12 steps` | 0 |

## Behavior

This flow starts at `choose_local_profile` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
