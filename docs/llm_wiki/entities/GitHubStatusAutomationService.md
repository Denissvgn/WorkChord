# GitHubStatusAutomationService

**Location:** `backend/app/services/github_status_automation_service.py:87`
**Kind:** Class
**Bases:** —
**Module:** [github_status_automation_service](../modules/github_status_automation_service.md)

## Description

Manage and apply GitHub status automation rules.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession)` | — | — |
| `list_rules` | *(async)* `() -> list[GitHubStatusAutomationRule]` | — | List all automation rules in execution order. |
| `list_enabled_for_event` | *(async)* `(github_event_type: str, project_id: Optional[int] = None) -> list[GitHubStatusAutomationRule]` | — | List enabled rules for one GitHub task event type. |
| `get_rule` | *(async)* `(rule_id: int) -> Optional[GitHubStatusAutomationRule]` | — | Fetch one automation rule by ID. |
| `create_rule` | *(async)* `(data: GitHubStatusAutomationRuleCreate) -> GitHubStatusAutomationRule` | — | Create an automation rule. |
| `update_rule` | *(async)* `(rule_id: int, data: GitHubStatusAutomationRuleUpdate) -> Optional[GitHubStatusAutomationRule]` | — | Update an automation rule. |
| `_validate_scope` | *(async)* `(values: dict[str, Any]) -> None` | — | — |
| `delete_rule` | *(async)* `(rule_id: int) -> bool` | — | Delete an automation rule. |
| `seed_default_rules` | *(async)* `() -> None` | — | Seed disabled default automation rules without overwriting user edits. |
| `_event_exists` | *(async)* `(idempotency_key: Optional[str]) -> bool` | — | — |
| `_automation_key` | `(delivery_id: Optional[str], rule_id: int) -> Optional[str]` | — | — |
| `_render_reason` | `(rule: GitHubStatusAutomationRule, context: dict[str, Any], ui_language: LanguageCode = 'en') -> str` | — | — |
| `_record_failure_event` | *(async)* `(*, task_id: int, rule: GitHubStatusAutomationRule, from_status: str, reason: str, error: str, context: dict[str, Any], idempotency_key: Optional[str], ui_language: LanguageCode) -> None` | — | — |
| `apply_rules` | *(async)* `(*, task_id: int, github_event_type: str, delivery_id: Optional[str], context: dict[str, Any], commit: bool = True) -> list[GitHubStatusAutomationResult]` | — | Apply enabled rules for a matched GitHub webhook event. |
| `apply_merge_rules` | *(async)* `(*, task_id: int, link_id: int, context: dict[str, Any], commit: bool = True) -> list[GitHubStatusAutomationResult]` | `@atomic_command` | Apply a matching project rule to the task's complete set of recorded PR merges. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubStatusAutomationService (backend/app/services/github_status_automation_service.py)"]
    n1["create_github_status_automation_rule (backend/app/routers/github.py)"]
    n2["delete_github_status_automation_rule (backend/app/routers/github.py)"]
    n3["get_github_status_automation_service (backend/app/routers/github.py)"]
    n4["list_github_status_automation_rules (backend/app/routers/github.py)"]
    n5["update_github_status_automation_rule (backend/app/routers/github.py)"]
    n6["GitHubStatusService._apply_refreshed_merge_rule (backend/app/services/github_status_service.py)"]
    n7["GitHubWebhookService.__init__ (backend/app/services/github_webhook_service.py)"]
    n8["run_post_migration_repairs (backend/app/services/upgrade_service.py)"]
    n9["_seed (backend/tests/database/test_github_closure_concurrency.py)"]
    n10["test_a_stored_rule_targeting_closed_loads_and_reports_why_it_cannot_apply (backend/tests/test_closed_acceptance_record.py)"]
    n11["_merge_rule (backend/tests/test_github_reconciliation.py)"]
    n1 --> n0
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
    click n0 "../modules/github_status_automation_service.md"
    click n1 "../modules/routers_github.md"
    click n2 "../modules/routers_github.md"
    click n3 "../modules/routers_github.md"
    click n4 "../modules/routers_github.md"
    click n5 "../modules/routers_github.md"
    click n6 "../modules/github_status_service.md"
    click n7 "../modules/github_webhook_service.md"
    click n8 "../modules/upgrade_service.md"
    click n9 "../modules/test_github_closure_concurrency.md"
    click n10 "../modules/test_closed_acceptance_record.md"
    click n11 "../modules/test_github_reconciliation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [github_status_automation_service](../modules/github_status_automation_service.md) | 15 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `create_github_status_automation_rule` | type_reference | [routers_github](../modules/routers_github.md) | — |
| `delete_github_status_automation_rule` | type_reference | [routers_github](../modules/routers_github.md) | — |
| `get_github_status_automation_service` | call | [routers_github](../modules/routers_github.md) | 1 |
| `get_github_status_automation_service` | type_reference | [routers_github](../modules/routers_github.md) | — |
| `list_github_status_automation_rules` | type_reference | [routers_github](../modules/routers_github.md) | — |
| `update_github_status_automation_rule` | type_reference | [routers_github](../modules/routers_github.md) | — |
| `GitHubStatusService._apply_refreshed_merge_rule` | call | [github_status_service](../modules/github_status_service.md) | 1 |
| `GitHubWebhookService.__init__` | call | [github_webhook_service](../modules/github_webhook_service.md) | 1 |
| `run_post_migration_repairs` | call | [upgrade_service](../modules/upgrade_service.md) | 1 |
| `_seed` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `test_a_stored_rule_targeting_closed_loads_and_reports_why_it_cannot_apply` | call | [test_closed_acceptance_record](../modules/test_closed_acceptance_record.md) | 1 |
| `_merge_rule` | call | [test_github_reconciliation](../modules/test_github_reconciliation.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
