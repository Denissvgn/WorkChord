# OverflowMenuItem

**Location:** `frontend/src/components/ui/OverflowMenu.tsx:9`
**Kind:** Type alias
**Bases:** —
**Module:** [OverflowMenu](../modules/OverflowMenu.md)
**Target:**

```typescript
{
    label: ReactNode;
    icon?: ReactNode;
    onSelect: () => void;
    tone?: 'default' | 'danger';
    disabled?: boolean;
    /** Why the action is unavailable, such as a read-only session: it disables the item and becomes its tooltip and description. */
    disabledReason?: string | null;
}
```

## Description

_Auto-generated from `OverflowMenuItem` in `frontend/src/components/ui/OverflowMenu.tsx`._

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OverflowMenuItem (frontend/src/components/ui/OverflowMenu.tsx)"]
    n1["frontend/src/components/gantt/GanttChart.tsx"]
    n2["frontend/src/components/tasks/TaskRow.tsx"]
    n3["frontend/src/components/team/AgentModelAdministration.tsx"]
    n4["OverflowMenu (frontend/src/components/ui/OverflowMenu.tsx)"]
    n5["frontend/src/components/ui/PageLayout.tsx"]
    n6["frontend/src/pages/GanttPage.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/OverflowMenu.md"
    click n1 "../modules/GanttChart.md"
    click n2 "../modules/TaskRow.md"
    click n3 "../modules/AgentModelAdministration.md"
    click n4 "../modules/OverflowMenu.md"
    click n5 "../modules/PageLayout.md"
    click n6 "../modules/GanttPage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [OverflowMenu](../modules/OverflowMenu.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `GanttChart` | import | [GanttChart](../modules/GanttChart.md) | — |
| `TaskRow` | import | [TaskRow](../modules/TaskRow.md) | — |
| `AgentModelAdministration` | import | [AgentModelAdministration](../modules/AgentModelAdministration.md) | — |
| `OverflowMenu` | type_reference | [OverflowMenu](../modules/OverflowMenu.md) | — |
| `PageLayout` | import | [PageLayout](../modules/PageLayout.md) | — |
| `GanttPage` | import | [GanttPage](../modules/GanttPage.md) | — |
