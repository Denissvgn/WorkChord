# SchedulingRulesService

**Location:** `backend/app/services/scheduling_rules_service.py:96`
**Kind:** Class
**Bases:** —
**Module:** [scheduling_rules_service](../modules/scheduling_rules_service.md)

## Description

Service for loading and evaluating scheduling rules.

Defaults come from the read-only YAML file. A workspace override saved through
``save_override`` lives in the database; ``refresh`` makes every worker pick up
the stored value before it schedules.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `_instance` | `'Optional[SchedulingRulesService]'` | `None` | — |
| `_rules` | `Optional[SchedulingRules]` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(config_path: Optional[Path] = None)` | — | Initialize the service. |
| `get_instance` | `(config_path: Optional[Path] = None) -> 'SchedulingRulesService'` | `@classmethod` | Get singleton instance. |
| `reset_instance` | `()` | `@classmethod` | Reset singleton (for testing). |
| `_load_rules` | `() -> None` | — | Load rules from YAML file. |
| `_parse_rules` | `(data: dict) -> SchedulingRules` | — | Parse YAML data into SchedulingRules. |
| `rules` | `() -> Optional[SchedulingRules]` | `@property` | Get loaded rules. |
| `has_rules` | `() -> bool` | `@property` | Check if rules are loaded. |
| `get_constraints` | `() -> Constraints` | — | Get constraints, with defaults if no rules loaded. |
| `get_rules_as_dict` | `() -> dict` | — | Convert current rules to API-friendly dictionary format. |
| `_get_default_rules_dict` | `() -> dict` | — | Get default rules configuration. |
| `normalize_rules_data` | `(data: dict) -> dict` | — | Convert API data to the stored rules shape and validate it. |
| `_fingerprint` | `(stored: Optional[dict]) -> Optional[str]` | `@staticmethod` | — |
| `_activate` | `(stored: Optional[dict]) -> None` | — | Make the stored override (or the defaults, for None) the active rules. |
| `is_override_active` | `() -> bool` | `@property` | True when the active rules come from the database override. |
| `source` | `() -> str` | `@property` | Where the active rules come from. |
| `_override_row` | *(async)* `(db: AsyncSession) -> Optional[SystemSetting]` | `@staticmethod` | — |
| `refresh` | *(async)* `(db: AsyncSession) -> None` | — | Align the active rules with the stored override. |
| `save_override` | *(async)* `(db: AsyncSession, data: dict) -> None` | — | Validate the rules and store them as the workspace-wide override. |
| `reset_to_defaults` | *(async)* `(db: AsyncSession) -> None` | — | Delete the override so the checked-in defaults apply again. |
| `_validate_rules` | `(rules: SchedulingRules) -> None` | — | Validate user-editable rules before persistence or activation. |
| `calculate_adjusted_effort` | `(base_effort: float, professionalism_coefficient: float = 1.0, operational_utilization: float = 0.0) -> int` | — | Calculate adjusted effort using configured modifiers. |
| `_evaluate_formula` | `(formula: str, context: dict) -> float` | — | Evaluate a formula using a compiled AST evaluator. |
| `_get_compiled_formula` | `(formula: str) -> Callable[[dict], float]` | — | Get or compile a formula to a callable function. |
| `get_sort_key_function` | `(pass_id: str, task_context_getter: Callable[[Any], dict]) -> Callable[[Any], tuple]` | — | Get a sort key function for a specific scheduling pass. |
| `matches_pass_filter` | `(pass_id: str, task_context: dict) -> bool` | — | Check if a task matches the filter for a scheduling pass. |
| `_evaluate_condition` | `(condition: str, context: dict) -> bool` | — | Evaluate a filter condition without dynamic code execution. |
| `_parse_condition` | `(condition: str) -> tuple[str, str, Any]` | — | Parse the limited filter condition grammar. |
| `_parse_condition_value` | `(raw_value: str) -> Any` | — | Parse a literal used in a scheduling filter condition. |
| `get_scheduling_passes` | `() -> list[SchedulingPass]` | — | Get all enabled scheduling passes. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SchedulingRulesService (backend/app/services/scheduling_rules_service.py)"]
    n1["get_rules_service (backend/app/routers/scheduling_rules.py)"]
    n2["backend/app/services/scheduler_service.py"]
    n3["SchedulingRulesService.get_instance (backend/app/services/scheduling_rules_service.py)"]
    n4["another_worker_stores_one_pass (backend/tests/test_scheduling_rules_storage.py)"]
    n5["test_a_stored_override_that_cannot_be_used_is_reported (backend/tests/test_scheduling_rules_storage.py)"]
    n6["test_two_workers_see_the_same_rules_after_a_write_and_after_a_reset (backend/tests/test_scheduling_rules_storage.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/scheduling_rules_service.md"
    click n1 "../modules/routers_scheduling_rules.md"
    click n2 "../modules/scheduler_service.md"
    click n3 "../modules/scheduling_rules_service.md"
    click n4 "../modules/test_scheduling_rules_storage.md"
    click n5 "../modules/test_scheduling_rules_storage.md"
    click n6 "../modules/test_scheduling_rules_storage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [scheduling_rules_service](../modules/scheduling_rules_service.md) | 29 | `_instance`, `_rules` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_rules_service` | type_reference | [routers_scheduling_rules](../modules/routers_scheduling_rules.md) | — |
| `scheduler_service` | import | [scheduler_service](../modules/scheduler_service.md) | — |
| `SchedulingRulesService.get_instance` | call | [scheduling_rules_service](../modules/scheduling_rules_service.md) | 1 |
| `SchedulingRulesService.get_instance` | type_reference | [scheduling_rules_service](../modules/scheduling_rules_service.md) | — |
| `another_worker_stores_one_pass` | call | [test_scheduling_rules_storage](../modules/test_scheduling_rules_storage.md) | 1 |
| `test_a_stored_override_that_cannot_be_used_is_reported` | call | [test_scheduling_rules_storage](../modules/test_scheduling_rules_storage.md) | 1 |
| `test_two_workers_see_the_same_rules_after_a_write_and_after_a_reset` | call | [test_scheduling_rules_storage](../modules/test_scheduling_rules_storage.md) | 2 |
