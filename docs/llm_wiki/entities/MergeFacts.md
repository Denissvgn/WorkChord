# MergeFacts

**Location:** `backend/app/services/profile_merge_service.py:82`
**Kind:** Class
**Bases:** —
**Module:** [profile_merge_service](../modules/profile_merge_service.md)

**Decorators:** `@dataclass`

## Description

What a merge of ``source`` into ``survivor`` would move, read in one transaction.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `preview` | `dict[str, Any]` | *required* | — |
| `source_rows` | `list[TeamMember]` | `field(default_factory=list)` | — |
| `source_actors` | `list[AgentActor]` | `field(default_factory=list)` | — |
| `owned_tasks` | `list[Task]` | `field(default_factory=list)` | — |
| `referenced_tasks` | `dict[int, list[str]]` | `field(default_factory=dict)` | — |
| `reviewer_assignments` | `list[AgentTaskAssignment]` | `field(default_factory=list)` | — |
| `projects` | `list[Project]` | `field(default_factory=list)` | — |
| `initiatives` | `list[Initiative]` | `field(default_factory=list)` | — |
| `absences` | `list[ProfileAbsence]` | `field(default_factory=list)` | — |
| `skills_added` | `list[TeamMemberProfileSkill]` | `field(default_factory=list)` | — |
| `backlog_project_ids` | `list[int]` | `field(default_factory=list)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `blocking` | `() -> list[dict[str, Any]]` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MergeFacts (backend/app/services/profile_merge_service.py)"]
    n1["ProfileMergeService._facts (backend/app/services/profile_merge_service.py)"]
    n1 --> n0
    click n0 "../modules/profile_merge_service.md"
    click n1 "../modules/profile_merge_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [profile_merge_service](../modules/profile_merge_service.md) | 1 | `absences`, `backlog_project_ids`, `initiatives`, `owned_tasks`, `preview`, `projects`, `referenced_tasks`, `reviewer_assignments`, `skills_added`, `source_actors`, `source_rows` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ProfileMergeService._facts` | call | [profile_merge_service](../modules/profile_merge_service.md) | 1 |
| `ProfileMergeService._facts` | type_reference | [profile_merge_service](../modules/profile_merge_service.md) | — |
