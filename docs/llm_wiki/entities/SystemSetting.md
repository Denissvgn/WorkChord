# SystemSetting

**Location:** `backend/app/models/system_settings.py:12`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_system_settings](../modules/models_system_settings.md)

## Description

One catalogued runtime configuration value.

Non-secret settings store their JSON scalar/object in ``value_json``.
Secret settings store encrypted payloads in ``secret_ciphertext``.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `key` | `Mapped[str]` | `mapped_column(String(120), nullable=False, index=True)` | — |
| `category` | `Mapped[str]` | `mapped_column(String(80), nullable=False, index=True)` | — |
| `value_json` | `Mapped[Optional[Any]]` | `mapped_column(JSON, nullable=True)` | — |
| `secret_ciphertext` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `is_secret` | `Mapped[bool]` | `mapped_column(Boolean, default=False, nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SystemSetting (backend/app/models/system_settings.py)"]
    n1["Base (backend/app/database.py)"]
    n2["_record_marker (backend/app/cli/demo_workspace.py)"]
    n3["backend/app/demo_mode.py"]
    n4["backend/app/models/__init__.py"]
    n5["SchedulingRulesService._override_row (backend/app/services/scheduling_rules_service.py)"]
    n6["SchedulingRulesService.save_override (backend/app/services/scheduling_rules_service.py)"]
    n7["RuntimeSettingsService._category_rows (backend/app/services/system_settings_service.py)"]
    n8["RuntimeSettingsService._row (backend/app/services/system_settings_service.py)"]
    n9["RuntimeSettingsService.set_secret (backend/app/services/system_settings_service.py)"]
    n10["RuntimeSettingsService.set_value (backend/app/services/system_settings_service.py)"]
    n11["RuntimeSettingsService.system_response (backend/app/services/system_settings_service.py)"]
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
    click n0 "../modules/models_system_settings.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/demo_mode.md"
    click n4 "../modules/models___init__.md"
    click n5 "../modules/scheduling_rules_service.md"
    click n6 "../modules/scheduling_rules_service.md"
    click n7 "../modules/system_settings_service.md"
    click n8 "../modules/system_settings_service.md"
    click n9 "../modules/system_settings_service.md"
    click n10 "../modules/system_settings_service.md"
    click n11 "../modules/system_settings_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_system_settings](../modules/models_system_settings.md) | 0 | `category`, `created_at`, `id`, `is_secret`, `key`, `secret_ciphertext`, `updated_at`, `value_json` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_record_marker` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `demo_mode` | import | [demo_mode](../modules/demo_mode.md) | — |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `SchedulingRulesService._override_row` | type_reference | [scheduling_rules_service](../modules/scheduling_rules_service.md) | — |
| `SchedulingRulesService.save_override` | call | [scheduling_rules_service](../modules/scheduling_rules_service.md) | 1 |
| `RuntimeSettingsService._category_rows` | type_reference | [system_settings_service](../modules/system_settings_service.md) | — |
| `RuntimeSettingsService._row` | type_reference | [system_settings_service](../modules/system_settings_service.md) | — |
| `RuntimeSettingsService.set_secret` | call | [system_settings_service](../modules/system_settings_service.md) | 1 |
| `RuntimeSettingsService.set_secret` | type_reference | [system_settings_service](../modules/system_settings_service.md) | — |
| `RuntimeSettingsService.set_value` | call | [system_settings_service](../modules/system_settings_service.md) | 1 |
| `RuntimeSettingsService.set_value` | type_reference | [system_settings_service](../modules/system_settings_service.md) | — |
| `RuntimeSettingsService.system_response` | type_reference | [system_settings_service](../modules/system_settings_service.md) | — |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.
