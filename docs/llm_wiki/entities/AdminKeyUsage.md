# AdminKeyUsage

**Location:** `frontend/src/features/identity/identityService.ts:43`
**Kind:** Interface
**Bases:** —
**Module:** [identityService](../modules/identityService.md)

## Description

Whether the static admin key (kept for scripts) is set, and its last use.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `configured` | `boolean` | Yes | — | — |
| `last_used_at` | `string \| null` | Yes | — | — |
| `last_client` | `'cli' \| 'script' \| 'browser' \| 'other' \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [identityService](../modules/identityService.md) | 0 | `configured`, `last_client`, `last_used_at` |
