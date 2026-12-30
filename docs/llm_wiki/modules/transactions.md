# transactions Module

**Path:** `backend/tests/support/transactions.py`

## Description

Explicit persisted-state reads after rollback in multi-command scenarios.

## Imports

| Source | Symbols |
|--------|---------|
| `sqlalchemy` | `inspect` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/support/delivery_time_world.py"]
    n1["backend/tests/support/transactions.py"]
    n2["backend/tests/test_agent_routing_service.py"]
    n3["backend/tests/test_agent_routing_wave6_qualification.py"]
    n4["backend/tests/test_agent_team_setup_qualification.py"]
    n5["backend/tests/test_delivery_time_records.py"]
    n6["backend/tests/test_review_provenance.py"]
    n7["backend/tests/test_routing_preview_focus.py"]
    n8["backend/tests/test_routing_preview_team_scope.py"]
    n9["backend/tests/test_scoped_review_evidence.py"]
    n10["backend/tests/test_verifier_presence.py"]
    n0 --> n1
    n2 --> n1
    n3 --> n1
    n4 --> n1
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n6 --> n1
    n6 --> n2
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n6
    n7 --> n9
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n6
    n8 --> n9
    n9 --> n1
    n9 --> n2
    n9 --> n4
    n9 --> n6
    n10 --> n1
    n10 --> n2
    n10 --> n3
    n10 --> n4
    n10 --> n6
    click n0 "../modules/delivery_time_world.md"
    click n1 "../modules/transactions.md"
    click n2 "../modules/test_agent_routing_service.md"
    click n3 "../modules/test_agent_routing_wave6_qualification.md"
    click n4 "../modules/test_agent_team_setup_qualification.md"
    click n5 "../modules/test_delivery_time_records.md"
    click n6 "../modules/test_review_provenance.md"
    click n7 "../modules/test_routing_preview_focus.md"
    click n8 "../modules/test_routing_preview_team_scope.md"
    click n9 "../modules/test_scoped_review_evidence.md"
    click n10 "../modules/test_verifier_presence.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [delivery_time_world](../modules/delivery_time_world.md) |
| Inbound | [test_agent_routing_service](../modules/test_agent_routing_service.md) |
| Inbound | [test_agent_routing_wave6_qualification](../modules/test_agent_routing_wave6_qualification.md) |
| Inbound | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) |
| Inbound | [test_delivery_time_records](../modules/test_delivery_time_records.md) |
| Inbound | [test_review_provenance](../modules/test_review_provenance.md) |
| Inbound | [test_routing_preview_focus](../modules/test_routing_preview_focus.md) |
| Inbound | [test_routing_preview_team_scope](../modules/test_routing_preview_team_scope.md) |
| Inbound | [test_scoped_review_evidence](../modules/test_scoped_review_evidence.md) |
| Inbound | [test_verifier_presence](../modules/test_verifier_presence.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `reload_session_fixture` | *(async)* `(db)` | — | Reload retained fixture objects instead of triggering async lazy I/O in assertions. |
