# RoutingQualificationKeyRevision

**Location:** `backend/app/models/routing_qualification.py:54`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_routing_qualification](../modules/models_routing_qualification.md)

## Description

The state a key had after one declare, revise or retire command, and why.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `qualification_key_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('routing_qualification_keys.id', ondelete='RESTRICT'), nullable=False)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `action` | `Mapped[str]` | `mapped_column(String(20), nullable=False)` | — |
| `state` | `Mapped[str]` | `mapped_column(String(20), nullable=False)` | — |
| `label` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `description` | `Mapped[Optional[str]]` | `mapped_column(Text)` | — |
| `reason` | `Mapped[str]` | `mapped_column(Text, nullable=False)` | — |
| `actor_type` | `Mapped[str]` | `mapped_column(String(50), nullable=False)` | — |
| `actor_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('agent_actors.id'), nullable=True)` | — |
| `correlation_id` | `Mapped[Optional[str]]` | `mapped_column(String(255))` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `qualification_key` | `Mapped[RoutingQualificationKey]` | `relationship(RoutingQualificationKey, back_populates='revisions')` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RoutingQualificationKeyRevision (backend/app/models/routing_qualification.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["RoutingQualificationKeyService._record (backend/app/services/routing_qualification_key_service.py)"]
    n4["backend/tests/test_agent_rationale.py"]
    n5["backend/tests/test_model_command_audit.py"]
    n6["backend/tests/test_routing_qualification_keys.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/models_routing_qualification.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/routing_qualification_key_service.md"
    click n4 "../modules/test_agent_rationale.md"
    click n5 "../modules/test_model_command_audit.md"
    click n6 "../modules/test_routing_qualification_keys.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_routing_qualification](../modules/models_routing_qualification.md) | 0 | `action`, `actor_id`, `actor_type`, `correlation_id`, `created_at`, `description`, `id`, `label`, `qualification_key`, `qualification_key_id`, `reason`, `revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `RoutingQualificationKeyService._record` | call | [routing_qualification_key_service](../modules/routing_qualification_key_service.md) | 1 |
| `test_agent_rationale` | import | [test_agent_rationale](../modules/test_agent_rationale.md) | — |
| `test_model_command_audit` | import | [test_model_command_audit](../modules/test_model_command_audit.md) | — |
| `test_routing_qualification_keys` | import | [test_routing_qualification_keys](../modules/test_routing_qualification_keys.md) | — |
