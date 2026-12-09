# WorkspacePrincipal

**Location:** `frontend/src/features/identity/identityService.ts:34`
**Kind:** Interface
**Bases:** —
**Module:** [identityService](../modules/identityService.md)

## Description

A person known to the workspace, as an admin sees them.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `kind` | `'human' \| 'agent' \| 'system'` | Yes | — | — |
| `display_name` | `string` | Yes | — | — |
| `enabled` | `boolean` | Yes | — | — |
| `agent_actor_id` | `number \| null` | Yes | — | — |
| `workspace_role` | `'owner' \| 'operator' \| 'member' \| null` | Yes | — | — |
| `granted_by_principal_id` | `number \| null` | Yes | — | — |
| `granted_at` | `string \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkspacePrincipal (frontend/src/features/identity/identityService.ts)"]
    n1["frontend/src/components/settings/AdminMembersPanel.tsx"]
    n1 --> n0
    click n0 "../modules/identityService.md"
    click n1 "../modules/AdminMembersPanel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [identityService](../modules/identityService.md) | 0 | `agent_actor_id`, `display_name`, `enabled`, `granted_at`, `granted_by_principal_id`, `id`, `kind`, `workspace_role` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AdminMembersPanel` | import | [AdminMembersPanel](../modules/AdminMembersPanel.md) | — |
