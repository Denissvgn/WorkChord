# ProfileMergeService

**Location:** `backend/app/services/profile_merge_service.py:109`
**Kind:** Class
**Bases:** —
**Module:** [profile_merge_service](../modules/profile_merge_service.md)

## Description

Preview and apply the merge of one profile into another.

An operator action; agent credentials are refused. `preview` reads, in one transaction, every capacity row, agent actor and task that would move and every conflict, with the iteration revisions and a digest of the listing. `merge` takes planning locks, reads again, and applies only when the digest is unchanged and no blocking conflict remains. The merged profile is kept as a tombstone pointing to the survivor, so existing references still resolve and it accepts no new work or links.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `_require_operator` | `(*, write: bool) -> None` | — | An operator action: a workspace operator or a trusted-local person, never an agent credential. |
| `_profiles` | *(async)* `(survivor_id: int, source_id: int, *, lock: bool = False)` | — | — |
| `preview` | *(async)* `(survivor_id: int, source_profile_id: int) -> TeamMemberProfileMergePreview` | — | Everything the merge would move and every conflict, without changing anything. |
| `_facts` | *(async)* `(survivor: TeamMemberProfile, source: TeamMemberProfile) -> MergeFacts` | — | — |
| `merge` | *(async)* `(survivor_id: int, data: TeamMemberProfileMerge) -> dict[str, Any]` | `@atomic_command` | Apply a previewed merge under planning locks, or refuse without changing anything. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProfileMergeService (backend/app/services/profile_merge_service.py)"]
    n1["merge_team_member_profile (backend/app/routers/team.py)"]
    n2["preview_team_member_profile_merge (backend/app/routers/team.py)"]
    n3["_merged_person (backend/tests/test_profile_merge.py)"]
    n4["test_a_stale_preview_is_refused_and_changes_nothing (backend/tests/test_profile_merge.py)"]
    n5["test_conflicting_rows_block_the_merge_and_change_nothing (backend/tests/test_profile_merge.py)"]
    n6["test_preview_lists_moves_and_clean_merge_applies_atomically (backend/tests/test_profile_merge.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/profile_merge_service.md"
    click n1 "../modules/routers_team.md"
    click n2 "../modules/routers_team.md"
    click n3 "../modules/test_profile_merge.md"
    click n4 "../modules/test_profile_merge.md"
    click n5 "../modules/test_profile_merge.md"
    click n6 "../modules/test_profile_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [profile_merge_service](../modules/profile_merge_service.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `merge_team_member_profile` | call | [routers_team](../modules/routers_team.md) | 1 |
| `preview_team_member_profile_merge` | call | [routers_team](../modules/routers_team.md) | 1 |
| `_merged_person` | call | [test_profile_merge](../modules/test_profile_merge.md) | 1 |
| `test_a_stale_preview_is_refused_and_changes_nothing` | call | [test_profile_merge](../modules/test_profile_merge.md) | 7 |
| `test_conflicting_rows_block_the_merge_and_change_nothing` | call | [test_profile_merge](../modules/test_profile_merge.md) | 1 |
| `test_preview_lists_moves_and_clean_merge_applies_atomically` | call | [test_profile_merge](../modules/test_profile_merge.md) | 1 |
