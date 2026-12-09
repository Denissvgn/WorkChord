# commandReason Module

**Path:** `frontend/src/utils/commandReason.ts`

## Description

/** The prefix that marks a percent-encoded UTF-8 command reason (an RFC 8187 extended value). */

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `COMMAND_REASON_ENCODED_PREFIX`, `encodeCommandReason` |
| Constants | `COMMAND_REASON_ENCODED_PREFIX` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/utils/commandReason.test.ts"]
    n1["frontend/src/utils/commandReason.ts"]
    n0 --> n1
    click n0 "../modules/commandReason.test.md"
    click n1 "../modules/commandReason.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [commandReason.test](../modules/commandReason.test.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `encodeCommandReason` | `(reason: string) -> string` | — | The X-Command-Reason header value for a reason in any script. Header values travel as Latin-1, so the |
