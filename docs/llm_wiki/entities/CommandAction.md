# CommandAction

**Location:** `frontend/src/components/layout/CommandMenu.tsx:45`
**Kind:** Interface
**Bases:** —
**Module:** [CommandMenu](../modules/CommandMenu.md)

## Description

_Auto-generated from `CommandAction` in `frontend/src/components/layout/CommandMenu.tsx`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `string` | Yes | — | — |
| `group` | `CommandGroup` | Yes | — | — |
| `label` | `string` | Yes | — | — |
| `description` | `string` | Yes | — | — |
| `keywords` | `string[]` | No | — | — |
| `icon` | `LucideIcon` | Yes | — | — |
| `shortcut` | `string` | No | — | — |
| `ariaShortcut` | `string` | No | — | — |
| `to` | `string` | Yes | — | — |
| `change` | `TaskChange` | No | — | — |
| `picker` | `'project' \| 'iteration'` | No | — | — |
| `project` | `ScopeProject` | No | — | — |
| `iteration` | `ScopeIteration` | No | — | — |
| `disabledReason` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [CommandMenu](../modules/CommandMenu.md) | 0 | `ariaShortcut`, `change`, `description`, `disabledReason`, `group`, `icon`, `id`, `iteration`, `keywords`, `label`, `picker`, `project` |
