# GitHubStatusAutomationRule

**Location:** `backend/app/models/github.py:23`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_github](../modules/models_github.md)

## Description

Opt-in rule that maps GitHub PR activity to task status changes.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `project_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('projects.id', name='fk_github_status_rules_project', ondelete='CASCADE'))` | — |
| `target_branch` | `Mapped[str \| None]` | `mapped_column(String(255))` | — |
| `name` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `description` | `Mapped[str \| None]` | `mapped_column(Text, nullable=True)` | — |
| `enabled` | `Mapped[bool]` | `mapped_column(Boolean, default=False, nullable=False)` | — |
| `github_event_type` | `Mapped[str]` | `mapped_column(String(100), nullable=False)` | — |
| `from_status` | `Mapped[str \| None]` | `mapped_column(String(50), nullable=True)` | — |
| `target_status` | `Mapped[str]` | `mapped_column(String(50), nullable=False)` | — |
| `reason_template` | `Mapped[str \| None]` | `mapped_column(Text, nullable=True)` | — |
| `sort_order` | `Mapped[int]` | `mapped_column(Integer, default=0, nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubStatusAutomationRule (backend/app/models/github.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/delivery_merge_gate.py"]
    n4["GitHubStatusAutomationService._record_failure_event (backend/app/services/github_status_automation_service.py)"]
    n5["GitHubStatusAutomationService._render_reason (backend/app/services/github_status_automation_service.py)"]
    n6["GitHubStatusAutomationService.create_rule (backend/app/services/github_status_automation_service.py)"]
    n7["GitHubStatusAutomationService.get_rule (backend/app/services/github_status_automation_service.py)"]
    n8["GitHubStatusAutomationService.list_enabled_for_event (backend/app/services/github_status_automation_service.py)"]
    n9["GitHubStatusAutomationService.list_rules (backend/app/services/github_status_automation_service.py)"]
    n10["GitHubStatusAutomationService.seed_default_rules (backend/app/services/github_status_automation_service.py)"]
    n11["GitHubStatusAutomationService.update_rule (backend/app/services/github_status_automation_service.py)"]
    n12["test_a_stored_rule_targeting_closed_loads_and_reports_why_it_cannot_apply (backend/tests/test_closed_acceptance_record.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/models_github.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/delivery_merge_gate.md"
    click n4 "../modules/github_status_automation_service.md"
    click n5 "../modules/github_status_automation_service.md"
    click n6 "../modules/github_status_automation_service.md"
    click n7 "../modules/github_status_automation_service.md"
    click n8 "../modules/github_status_automation_service.md"
    click n9 "../modules/github_status_automation_service.md"
    click n10 "../modules/github_status_automation_service.md"
    click n11 "../modules/github_status_automation_service.md"
    click n12 "../modules/test_closed_acceptance_record.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_github](../modules/models_github.md) | 0 | `created_at`, `description`, `enabled`, `from_status`, `github_event_type`, `id`, `name`, `project_id`, `reason_template`, `sort_order`, `target_branch`, `target_status` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `delivery_merge_gate` | import | [delivery_merge_gate](../modules/delivery_merge_gate.md) | — |
| `GitHubStatusAutomationService._record_failure_event` | type_reference | [github_status_automation_service](../modules/github_status_automation_service.md) | — |
| `GitHubStatusAutomationService._render_reason` | type_reference | [github_status_automation_service](../modules/github_status_automation_service.md) | — |
| `GitHubStatusAutomationService.create_rule` | call | [github_status_automation_service](../modules/github_status_automation_service.md) | 1 |
| `GitHubStatusAutomationService.create_rule` | type_reference | [github_status_automation_service](../modules/github_status_automation_service.md) | — |
| `GitHubStatusAutomationService.get_rule` | type_reference | [github_status_automation_service](../modules/github_status_automation_service.md) | — |
| `GitHubStatusAutomationService.list_enabled_for_event` | type_reference | [github_status_automation_service](../modules/github_status_automation_service.md) | — |
| `GitHubStatusAutomationService.list_rules` | type_reference | [github_status_automation_service](../modules/github_status_automation_service.md) | — |
| `GitHubStatusAutomationService.seed_default_rules` | call | [github_status_automation_service](../modules/github_status_automation_service.md) | 1 |
| `GitHubStatusAutomationService.update_rule` | type_reference | [github_status_automation_service](../modules/github_status_automation_service.md) | — |
| `test_a_stored_rule_targeting_closed_loads_and_reports_why_it_cannot_apply` | call | [test_closed_acceptance_record](../modules/test_closed_acceptance_record.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
