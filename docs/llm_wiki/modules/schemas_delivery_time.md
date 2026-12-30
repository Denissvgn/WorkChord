# delivery_time Module

**Path:** `backend/app/schemas/delivery_time.py`

## Description

Elapsed delivery time of a task or an iteration, and the reports that add to it.

Elapsed seconds count overlapping work once, job seconds count every job in full. A value
that is not known is null, and ``missing`` names what a history lacks. Nothing here
measures effort, and nothing changes a schedule, an estimate or a status.

## Imports

| Source | Symbols |
|--------|---------|
| `app.admin_read` | `redact_text` |
| `app.utils.time` | `as_utc` |
| `app.utils.url_policy` | `normalize_stored_display_url` |
| `datetime` | `datetime` |
| `pydantic` | `AwareDatetime`, `BaseModel`, `BeforeValidator`, `ConfigDict`, `Field`, `field_validator`, `model_validator` |
| `re` | `re` |
| `typing` | `Annotated`, `Any`, `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/admin_read.py"]
    n1["backend/app/mcp_agent_tools.py"]
    n2["backend/app/routers/task_domain.py"]
    n3["backend/app/schemas/delivery_time.py"]
    n4["backend/app/services/delivery_time_service.py"]
    n5["backend/app/utils/time.py"]
    n6["backend/app/utils/url_policy.py"]
    n7["backend/tests/support/delivery_time_world.py"]
    n8["backend/tests/test_delivery_time_records.py"]
    n9["backend/tests/test_delivery_time_routes.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n2 --> n3
    n2 --> n4
    n3 --> n0
    n3 --> n5
    n3 --> n6
    n4 --> n3
    n4 --> n5
    n7 --> n3
    n7 --> n4
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n7
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n7
    click n0 "../modules/admin_read.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/schemas_delivery_time.md"
    click n4 "../modules/delivery_time_service.md"
    click n5 "../modules/time.md"
    click n6 "../modules/url_policy.md"
    click n7 "../modules/delivery_time_world.md"
    click n8 "../modules/test_delivery_time_records.md"
    click n9 "../modules/test_delivery_time_routes.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [routers_task_domain](../modules/routers_task_domain.md) |
| Inbound | [delivery_time_service](../modules/delivery_time_service.md) |
| Inbound | [delivery_time_world](../modules/delivery_time_world.md) |
| Inbound | [test_delivery_time_records](../modules/test_delivery_time_records.md) |
| Inbound | [test_delivery_time_routes](../modules/test_delivery_time_routes.md) |
| Outbound | [admin_read](../modules/admin_read.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [url_policy](../modules/url_policy.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Label](../entities/schemas_delivery_time_Label.md) | Type alias | 21 | `Annotated[str, Field(min_length=1, max_length=64, pattern='^[a-z0-9][a-z0-9._-]*$')]` | — |
| [ExternalId](../entities/ExternalId.md) | Type alias | 22 | `Annotated[str, Field(min_length=1, max_length=128, pattern='^[A-Za-z0-9][A-Za-z0-9._:/#-]*$')]` | — |
| [ReportedTime](../entities/ReportedTime.md) | Type alias | 33 | `Annotated[AwareDatetime, BeforeValidator(_written_time)]` | — |
| [WaitReason](../entities/WaitReason.md) | Type alias | 34 | `Literal['authorization', 'reviewer_availability', 'quota', 'failed_dependency', 'publication_hold']` | — |
| [DeliveryStageKey](../entities/DeliveryStageKey.md) | Pydantic model | 43 | `BaseModel` | The identity of one reported stage: the system that did the work, not the client that reports it. |
| [DeliveryStageReport](../entities/DeliveryStageReport.md) | Pydantic model | 70 | `DeliveryStageKey` | What one stage reports. Start and end may arrive in separate reports, in any order. |
| [DeliveryStagesWrite](../entities/DeliveryStagesWrite.md) | Pydantic model | 121 | `BaseModel` | — |
| [DeliveryStagesReceipt](../entities/DeliveryStagesReceipt.md) | Pydantic model | 135 | `BaseModel` | — |
| [DeliveryParty](../entities/DeliveryParty.md) | Pydantic model | 142 | `BaseModel` | Who reported or voided an entry; an id only, because names are read elsewhere. |
| [DeliveryTimeEntry](../entities/DeliveryTimeEntry.md) | Pydantic model | 149 | `BaseModel` | One interval, moment or wait. A field that does not apply is null. |
| [DeliveryStageTime](../entities/DeliveryStageTime.md) | Pydantic model | 187 | `BaseModel` | — |
| [DeliverySpan](../entities/DeliverySpan.md) | Pydantic model | 205 | `BaseModel` | working + waiting only + unexplained is always the whole span. |
| [DeliveryMissing](../entities/DeliveryMissing.md) | Pydantic model | 219 | `BaseModel` | — |
| [DeliveryTimeResponse](../entities/DeliveryTimeResponse.md) | Pydantic model | 225 | `BaseModel` | — |
| [DeliverySample](../entities/DeliverySample.md) | Pydantic model | 240 | `BaseModel` | — |
| [DeliverySpanSample](../entities/DeliverySpanSample.md) | Pydantic model | 246 | `DeliverySample` | — |
| [DeliveryWaitSample](../entities/DeliveryWaitSample.md) | Pydantic model | 251 | `DeliverySample` | — |
| [DeliveryIterationStage](../entities/DeliveryIterationStage.md) | Pydantic model | 256 | `DeliveryStageTime` | — |
| [DeliveryTimeTask](../entities/DeliveryTimeTask.md) | Pydantic model | 261 | `BaseModel` | — |
| [IterationDeliveryTimeResponse](../entities/IterationDeliveryTimeResponse.md) | Pydantic model | 269 | `BaseModel` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_written_time` | `(value: Any) -> Any` | — | — |
| `_harmless` | `(value: str) -> str` | — | — |
| `entry_response` | `(entry: Any) -> DeliveryTimeEntry` | — | — |
