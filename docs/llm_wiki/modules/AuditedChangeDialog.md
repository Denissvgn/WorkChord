# AuditedChangeDialog Module

**Path:** `frontend/src/components/team/AuditedChangeDialog.tsx`

## Description

The confirmation for an audited model catalog or binding change. It names the operation and exact target (model name and stable key, and the actor for a binding) before asking for the rationale, labels the commit button with the operation, and offers reconciliation of live assignments only when the change touches some the request can reconcile. The change description is the `AuditedChange` from `auditedChange`; `AgentModelAdministration` supplies the callbacks.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../hooks/useAgentReasonRefusal` | `useAgentReasonRefusal` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Checkbox` | `Checkbox` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `./auditedChange` | `AuditedChange`, `AuditedOperation`, `AuditedScope` | Declaration | erased |
| `react` | `FormEvent` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AuditedChangeDialog` |
| Constants | `TITLE_KEYS`, `COMMIT_KEYS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Checkbox.tsx"]
    n2["frontend/src/components/common/Input.tsx"]
    n3["frontend/src/components/common/Modal.tsx"]
    n4["frontend/src/components/team/AgentModelAdministration.tsx"]
    n5["frontend/src/components/team/auditedChange.ts"]
    n6["frontend/src/components/team/AuditedChangeDialog.test.tsx"]
    n7["frontend/src/components/team/AuditedChangeDialog.tsx"]
    n8["frontend/src/hooks/useAgentReasonRefusal.ts"]
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n7
    n6 --> n7
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n5
    n7 --> n8
    click n0 "../modules/Button.md"
    click n1 "../modules/Checkbox.md"
    click n2 "../modules/Input.md"
    click n3 "../modules/Modal.md"
    click n4 "../modules/AgentModelAdministration.md"
    click n5 "../modules/auditedChange.md"
    click n6 "../modules/AuditedChangeDialog.test.md"
    click n7 "../modules/AuditedChangeDialog.md"
    click n8 "../modules/useAgentReasonRefusal.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Inbound | [AuditedChangeDialog.test](../modules/AuditedChangeDialog.test.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Checkbox](../modules/Checkbox.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [Modal](../modules/Modal.md) |
| Outbound | [auditedChange](../modules/auditedChange.md) |
| Outbound | [useAgentReasonRefusal](../modules/useAgentReasonRefusal.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AuditedChangeDialog` | <pre><code>&#40;&#123;&#10;    change&#44; rationale&#44; onRationaleChange&#44; reconcile&#44; onReconcileChange&#44; busy&#44; onCancel&#44; onConfirm&#44;&#10;&#125;&#58; &#123;&#10;    change&#58; AuditedChange &#124; null&#59;&#10;    rationale&#58; string&#59;&#10;    onRationaleChange&#58; &#40;value&#58; string&#41; &#61;&#62; void&#59;&#10;    reconcile&#58; boolean&#59;&#10;    onReconcileChange&#58; &#40;value&#58; boolean&#41; &#61;&#62; void&#59;&#10;    busy&#58; boolean&#59;&#10;    onCancel&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    onConfirm&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | The confirmation for an audited model catalog or binding change. It names the operation and its target |
