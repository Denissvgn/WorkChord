# intake Module

**Path:** `backend/app/schemas/intake.py`

## Description

Schemas for controlled external intake endpoints.

## Imports

| Source | Symbols |
|--------|---------|
| `datetime` | `datetime` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `field_validator`, `model_validator` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/routers/intake.py"]
    n1["backend/app/schemas/__init__.py"]
    n2["backend/app/schemas/intake.py"]
    n3["backend/app/services/web_intake_service.py"]
    n4["backend/tests/test_triage_required_fields.py"]
    n0 --> n2
    n0 --> n3
    n1 --> n2
    n3 --> n2
    n4 --> n2
    n4 --> n3
    click n0 "../modules/routers_intake.md"
    click n1 "../modules/schemas___init__.md"
    click n2 "../modules/schemas_intake.md"
    click n3 "../modules/web_intake_service.md"
    click n4 "../modules/test_triage_required_fields.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_intake](../modules/routers_intake.md) |
| Inbound | [schemas___init__](../modules/schemas___init__.md) |
| Inbound | [web_intake_service](../modules/web_intake_service.md) |
| Inbound | [test_triage_required_fields](../modules/test_triage_required_fields.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [WebIntakeRequest](../entities/WebIntakeRequest.md) | 8 | `BaseModel` | External web/form intake payload. |
| [WebIntakeRateLimitInfo](../entities/WebIntakeRateLimitInfo.md) | 73 | `BaseModel` | Rate-limit details returned on rejection. |
