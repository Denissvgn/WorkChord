# Capacity

**Location:** `frontend/src/components/tasks/PersonCapacity.tsx:22`
**Kind:** Interface
**Bases:** —
**Module:** [PersonCapacity](../modules/PersonCapacity.md)

## Description

_Auto-generated from `Capacity` in `frontend/src/components/tasks/PersonCapacity.tsx`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `calendar_uncertain` | `boolean` | Yes | — | — |
| `outside_calendar_year` | `boolean` | Yes | — | — |
| `timezone` | `string \| null` | Yes | — | — |
| `has_unknown_effort` | `boolean` | Yes | — | — |
| `allocations` | `{ member_id: number; availability_percent: number; operational_utilization: number; professionalism_coefficient: number }[]` | Yes | — | — |
| `days` | `{ date: string; available_hours: number \| null; allocated_hours: number \| null; productive_hours: number \| null; private_busy_hours: number \| null; committed_effort_hours: number; overallocated_hours: number \| null }[]` | Yes | — | — |
| `supplier_quota` | `ProfileSupplierQuota \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [PersonCapacity](../modules/PersonCapacity.md) | 0 | `allocations`, `calendar_uncertain`, `days`, `has_unknown_effort`, `outside_calendar_year`, `supplier_quota`, `timezone` |
