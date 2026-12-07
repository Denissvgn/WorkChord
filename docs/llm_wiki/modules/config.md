# config Module

**Path:** `backend/app/config.py`

## Description

Strict mutation revision enforcement defaults to compatibility false. Base and production Compose web/worker environments forward the configured value; server and replica overlays inherit it. Recreating those services applies activation or rollback without relaxing authorization or supplied-version conflict checks.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database_config` | `parse_database_configuration` |
| `app.demo_mode` | `is_demo_admin_key` |
| `functools` | `lru_cache` |
| `ipaddress` | `ip_network` |
| `pydantic` | `field_validator`, `model_validator` |
| `pydantic_settings` | `BaseSettings`, `SettingsConfigDict` |
| `re` | `re` |
| `typing` | `Any`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/config.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/config.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (141) |
| Inbound | `scripts` (2) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 145 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Settings](../entities/Settings.md) | 13 | `BaseSettings` | Application settings. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `get_settings` | `() -> Settings` | `@lru_cache` | Get cached settings instance. |
