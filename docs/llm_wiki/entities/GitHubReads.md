# GitHubReads

**Location:** `backend/app/schemas/system_settings.py:10`
**Kind:** Type alias
**Bases:** —
**Module:** [schemas_system_settings](../modules/schemas_system_settings.md)
**Target:** `Literal['token', 'anonymous', 'off', 'demo']`

## Description

_Auto-generated from `GitHubReads` in `backend/app/schemas/system_settings.py`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubReads (backend/app/schemas/system_settings.py)"]
    n1["_refusal (backend/app/services/github_status_service.py)"]
    n2["github_reads_refusal (backend/app/services/github_status_service.py)"]
    n3["GitHubReadsDisabled.__init__ (backend/app/services/github_status_service.py)"]
    n4["github_reads_state (backend/app/services/system_settings_service.py)"]
    n5["RuntimeSettingsService.github_reads (backend/app/services/system_settings_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_system_settings.md"
    click n1 "../modules/github_status_service.md"
    click n2 "../modules/github_status_service.md"
    click n3 "../modules/github_status_service.md"
    click n4 "../modules/system_settings_service.md"
    click n5 "../modules/system_settings_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_system_settings](../modules/schemas_system_settings.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_refusal` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `github_reads_refusal` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `GitHubReadsDisabled.__init__` | type_reference | [github_status_service](../modules/github_status_service.md) | — |
| `github_reads_state` | type_reference | [system_settings_service](../modules/system_settings_service.md) | — |
| `RuntimeSettingsService.github_reads` | type_reference | [system_settings_service](../modules/system_settings_service.md) | — |
