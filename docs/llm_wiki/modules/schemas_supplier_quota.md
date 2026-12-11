# supplier_quota Module

**Path:** `backend/app/schemas/supplier_quota.py`

## Description

Supplier accounts, their quota windows, agent measurements and the quota ledger.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.task_domain` | `RefusalNextStep` |
| `datetime` | `datetime` |
| `decimal` | `Decimal` |
| `pydantic` | `AwareDatetime`, `BaseModel`, `ConfigDict`, `Field`, `field_validator`, `model_validator` |
| `typing` | `Annotated`, `Any`, `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/schemas/supplier_quota.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/schemas_supplier_quota.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (13) |
| Outbound | `backend` (1) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Amount](../entities/schemas_supplier_quota_Amount.md) | Type alias | 12 | `Annotated[Decimal, Field(ge=0, max_digits=15, decimal_places=6, allow_inf_nan=False)]` | — |
| [SignedAmount](../entities/SignedAmount.md) | Type alias | 13 | `Annotated[Decimal, Field(max_digits=15, decimal_places=6, allow_inf_nan=False)]` | — |
| [Percent](../entities/Percent.md) | Type alias | 14 | `Annotated[Decimal, Field(ge=0, le=100, max_digits=9, decimal_places=6, allow_inf_nan=False)]` | — |
| [PositiveAmount](../entities/PositiveAmount.md) | Type alias | 15 | `Annotated[Decimal, Field(gt=0, max_digits=15, decimal_places=6, allow_inf_nan=False)]` | — |
| [AccountKey](../entities/AccountKey.md) | Type alias | 16 | `Annotated[str, Field(min_length=1, max_length=120, pattern='^[a-z0-9][a-z0-9._-]*$')]` | — |
| [WindowKey](../entities/WindowKey.md) | Type alias | 17 | `Annotated[str, Field(min_length=1, max_length=60, pattern='^[a-z0-9][a-z0-9._-]*$')]` | — |
| [Slug](../entities/Slug.md) | Type alias | 18 | `Annotated[str, Field(min_length=1, max_length=120, pattern='^[a-z0-9][a-z0-9._-]*$')]` | — |
| [HarnessKind](../entities/HarnessKind.md) | Type alias | 19 | `Annotated[str, Field(min_length=1, max_length=40, pattern='^[a-z0-9][a-z0-9._-]{0,39}$')]` | — |
| [Currency](../entities/Currency.md) | Type alias | 20 | `Annotated[str, Field(pattern='^[A-Z]{3}$')]` | — |
| [Reason](../entities/Reason.md) | Type alias | 21 | `Annotated[str, Field(min_length=1, max_length=2000)]` | — |
| [CatalogKeys](../entities/CatalogKeys.md) | Type alias | 22 | `Annotated[list[Annotated[str, Field(min_length=1, max_length=120)]], Field(max_length=50)]` | — |
| [MeasuredWindow](../entities/MeasuredWindow.md) | Pydantic model | 25 | `BaseModel` | One weekly window as the harness shows it: percent used and when it resets. |
| [SupplierQuotaMeasurement](../entities/SupplierQuotaMeasurement.md) | Pydantic model | 35 | `BaseModel` | What the connected agent read from its harness usage display. |
| [SupplierAccountCreate](../entities/schemas_supplier_quota_SupplierAccountCreate.md) | Pydantic model | 53 | `BaseModel` | — |
| [SupplierAccountUpdate](../entities/SupplierAccountUpdate.md) | Pydantic model | 85 | `BaseModel` | — |
| [SupplierAllocationSet](../entities/SupplierAllocationSet.md) | Pydantic model | 100 | `BaseModel` | An API agent's share of the account's month total, in the account currency; raising it needs a reason. |
| [SupplierWindowUpdate](../entities/SupplierWindowUpdate.md) | Pydantic model | 109 | `BaseModel` | — |
| [SupplierObservationCreate](../entities/schemas_supplier_quota_SupplierObservationCreate.md) | Pydantic model | 117 | `BaseModel` | A person's observation of a window: exactly one of used or remaining. |
| [SupplierCorrectionCreate](../entities/SupplierCorrectionCreate.md) | Pydantic model | 135 | `BaseModel` | — |
| [SupplierActorLink](../entities/SupplierActorLink.md) | Pydantic model | 150 | `BaseModel` | — |
| [SupplierAccountMerge](../entities/SupplierAccountMerge.md) | Pydantic model | 160 | `BaseModel` | — |
| [SupplierWindowStateResponse](../entities/SupplierWindowStateResponse.md) | Pydantic model | 167 | `BaseModel` | — |
| [SupplierWindowResponse](../entities/SupplierWindowResponse.md) | Pydantic model | 185 | `BaseModel` | — |
| [SupplierActorSummary](../entities/schemas_supplier_quota_SupplierActorSummary.md) | Pydantic model | 193 | `BaseModel` | — |
| [SupplierAccountResponse](../entities/SupplierAccountResponse.md) | Pydantic model | 202 | `BaseModel` | — |
| [SupplierAllocationResponse](../entities/SupplierAllocationResponse.md) | Pydantic model | 235 | `BaseModel` | — |
| [SupplierCostLimits](../entities/schemas_supplier_quota_SupplierCostLimits.md) | Pydantic model | 251 | `BaseModel` | — |
| [SupplierDispatchHoldResponse](../entities/SupplierDispatchHoldResponse.md) | Pydantic model | 270 | `BaseModel` | — |
| [SupplierLimitNoticeResponse](../entities/SupplierLimitNoticeResponse.md) | Pydantic model | 280 | `BaseModel` | — |
| [SupplierLedgerEntryResponse](../entities/SupplierLedgerEntryResponse.md) | Pydantic model | 290 | `BaseModel` | — |
| [SupplierLedgerPage](../entities/schemas_supplier_quota_SupplierLedgerPage.md) | Pydantic model | 310 | `BaseModel` | — |
| [SupplierMeasurementResponse](../entities/SupplierMeasurementResponse.md) | Pydantic model | 317 | `BaseModel` | — |
| [SupplierResolution](../entities/SupplierResolution.md) | Pydantic model | 328 | `BaseModel` | Which account an actor or a catalog model draws on: set, none, or ambiguous. |
| [SupplierRunMeasurement](../entities/SupplierRunMeasurement.md) | Pydantic model | 341 | `BaseModel` | — |
| [SupplierWeightSampleResponse](../entities/SupplierWeightSampleResponse.md) | Pydantic model | 347 | `BaseModel` | — |
| [SupplierRunChargeResponse](../entities/SupplierRunChargeResponse.md) | Pydantic model | 356 | `BaseModel` | What one run charged to its account: open while its estimate counts, provisional or settled after. |
| [SupplierRunPage](../entities/SupplierRunPage.md) | Pydantic model | 385 | `BaseModel` | — |
| [SupplierModelSettingUpdate](../entities/SupplierModelSettingUpdate.md) | Pydantic model | 392 | `BaseModel` | Set or clear a model's person weight and target; a field left out keeps its value, null clears it. |
| [SupplierCapacityWindow](../entities/schemas_supplier_quota_SupplierCapacityWindow.md) | Pydantic model | 408 | `BaseModel` | A window that applies to the model, with what is left of its current instance. |
| [SupplierCapacityWeight](../entities/schemas_supplier_quota_SupplierCapacityWeight.md) | Pydantic model | 426 | `BaseModel` | Quota units per hour of planned work: the weight in use, the person's entry and the measured suggestion. |
| [SupplierCapacity](../entities/schemas_supplier_quota_SupplierCapacity.md) | Pydantic model | 438 | `BaseModel` | What a model, or an agent bound to it, can still take from its supplier account, with every input used. |
| [SupplierCapacityRead](../entities/schemas_supplier_quota_SupplierCapacityRead.md) | Pydantic model | 471 | `BaseModel` | — |
| [QuotaUtilization](../entities/schemas_supplier_quota_QuotaUtilization.md) | Pydantic model | 477 | `BaseModel` | One supplier model's planned utilization in an iteration whose agent rows plan by quota. |
| [SupplierQuotaIssueIteration](../entities/SupplierQuotaIssueIteration.md) | Pydantic model | 519 | `BaseModel` | An open iteration sharing the over-committed window instance (named only when the reader may read it). |
| [SupplierQuotaTaskAtRisk](../entities/SupplierQuotaTaskAtRisk.md) | Pydantic model | 530 | `BaseModel` | Work dated before the window resets that the window's remainder no longer covers. |
| [SupplierQuotaIssue](../entities/schemas_supplier_quota_SupplierQuotaIssue.md) | Pydantic model | 540 | `BaseModel` | A supplier quota planning finding. |
| [IterationModelTargetUpdate](../entities/schemas_supplier_quota_IterationModelTargetUpdate.md) | Pydantic model | 584 | `BaseModel` | Set the iteration's target for one model (its share of the account's projected quota); null clears it. |
| [IterationModelTarget](../entities/schemas_supplier_quota_IterationModelTarget.md) | Pydantic model | 595 | `BaseModel` | — |
| [IterationModelTargetList](../entities/IterationModelTargetList.md) | Pydantic model | 610 | `BaseModel` | — |
