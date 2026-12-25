# Schema

**Location:** `frontend/src/test/apiContract.ts:17`
**Kind:** Type alias
**Bases:** —
**Module:** [apiContract](../modules/apiContract.md)
**Target:**

```typescript
{
    $ref?: string;
    type?: string;
    enum?: unknown[];
    const?: unknown;
    anyOf?: Schema[];
    allOf?: Schema[];
    properties?: Record<string, Schema>;
    required?: string[];
    additionalProperties?: boolean | Schema;
    items?: Schema;
    format?: string;
    pattern?: string;
    minLength?: number;
    maxLength?: number;
    minimum?: number;
    maximum?: number;
    exclusiveMinimum?: number;
    exclusiveMaximum?: number;
    minItems?: number;
    maxItems?: number;
    minProperties?: number;
    maxProperties?: number;
}
```

## Description

Checks a request the API client sends against a client contract that the backend exports
(`scripts/generate_client_contract.py`): the route and method exist, path and query parameters are
declared, every header the route requires is sent, and the body names every required field and no field
the route does not accept. A body field the server does not declare is reported, so a misspelt revision
such as `revision` in place of `expected_revision` fails instead of being dropped or refused at run time.

Every value is also held to the limits its schema declares. A schema that uses a construct this check
does not know is reported by name and place, so a limit is never skipped without notice. Rules the server
applies outside its schema, such as trimming or refusing a blank text, are not visible here.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [apiContract](../modules/apiContract.md) | 0 | — |
