# AgentTeamTopologyMember

**Location:** `backend/app/models/agent.py:406`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_agent](../modules/models_agent.md)

## Description

Installation-local mapping from a portable actor key to one actor.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `topology_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('agent_team_topologies.id', ondelete='RESTRICT'), nullable=False)` | — |
| `actor_key` | `Mapped[str]` | `mapped_column(String(100), nullable=False)` | — |
| `actor_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('agent_actors.id', ondelete='RESTRICT'), nullable=True)` | — |
| `actor_name` | `Mapped[str]` | `mapped_column(String(100), nullable=False)` | — |
| `role` | `Mapped[str]` | `mapped_column(String(30), nullable=False)` | — |
| `object_revision` | `Mapped[int]` | `mapped_column(Integer, default=1, nullable=False)` | — |
| `lifecycle_state` | `Mapped[str]` | `mapped_column(String(40), default='desired', nullable=False)` | — |
| `desired_member_digest` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `desired_member_payload` | `Mapped[str]` | `mapped_column(Text, nullable=False)` | — |
| `scope_preset` | `Mapped[str]` | `mapped_column(String(40), nullable=False)` | — |
| `profile_key` | `Mapped[str]` | `mapped_column(String(120), nullable=False)` | — |
| `skill_package_name` | `Mapped[str]` | `mapped_column(String(120), nullable=False)` | — |
| `skill_package_version` | `Mapped[str]` | `mapped_column(String(40), nullable=False)` | — |
| `skill_package_checksum` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `model_binding_keys` | `Mapped[str]` | `mapped_column(Text, nullable=False)` | — |
| `default_model_binding_key` | `Mapped[str]` | `mapped_column(String(120), nullable=False)` | — |
| `assignment_modes` | `Mapped[str]` | `mapped_column(Text, nullable=False)` | — |
| `runtime_ref` | `Mapped[str]` | `mapped_column(String(1024), nullable=False)` | — |
| `credential_ref` | `Mapped[str]` | `mapped_column(String(1024), nullable=False)` | — |
| `credential_delivery_state` | `Mapped[str]` | `mapped_column(String(30), default='pending', nullable=False)` | — |
| `credential_delivery_receipt_digest` | `Mapped[Optional[str]]` | `mapped_column(String(64), nullable=True)` | — |
| `handoff_digest` | `Mapped[Optional[str]]` | `mapped_column(String(64), nullable=True)` | — |
| `runtime_acknowledgement_digest` | `Mapped[Optional[str]]` | `mapped_column(String(64), nullable=True)` | — |
| `runtime_acknowledgement_payload` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `runtime_acknowledged_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `issued_runtime_instance_id` | `Mapped[Optional[str]]` | `mapped_column(String(64), default=new_runtime_instance_id, nullable=True)` | — |
| `acknowledged_runtime_instance_id` | `Mapped[Optional[str]]` | `mapped_column(String(64), nullable=True)` | — |
| `previous_runtime_instance_id` | `Mapped[Optional[str]]` | `mapped_column(String(64), nullable=True)` | — |
| `runtime_identity_changed_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `rejected_runtime_instance_id` | `Mapped[Optional[str]]` | `mapped_column(String(64), nullable=True)` | — |
| `rejected_runtime_instance_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `ack_attempt_count` | `Mapped[int]` | `mapped_column(Integer, default=0, nullable=False)` | — |
| `ack_window_started_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `confirmed_privileged_scopes` | `Mapped[str]` | `mapped_column(Text, default='[]', server_default='[]', nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |
| `topology` | `Mapped['AgentTeamTopology']` | `relationship('AgentTeamTopology', back_populates='members')` | — |
| `actor` | `Mapped[Optional['AgentActor']]` | `relationship('AgentActor', foreign_keys=[actor_id])` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamTopologyMember (backend/app/models/agent.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/cli/demo_workspace.py"]
    n3["backend/app/models/__init__.py"]
    n4["backend/app/services/agent_dispatchability.py"]
    n5["backend/app/services/agent_service.py"]
    n6["_member_contract_outdated (backend/app/services/agent_team_setup_service.py)"]
    n7["AgentTeamSetupService._apply_create_or_update (backend/app/services/agent_team_setup_service.py)"]
    n8["AgentTeamSetupService._count_ack_attempt (backend/app/services/agent_team_setup_service.py)"]
    n9["AgentTeamSetupService._handoff (backend/app/services/agent_team_setup_service.py)"]
    n10["AgentTeamSetupService._member_record (backend/app/services/agent_team_setup_service.py)"]
    n11["AgentTeamSetupService._runtime_identity_status (backend/app/services/agent_team_setup_service.py)"]
    n12["AgentTeamSetupService._set_member_contract (backend/app/services/agent_team_setup_service.py)"]
    n13["stored_privileged_confirmations (backend/app/services/agent_team_setup_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/models_agent.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/agent_dispatchability.md"
    click n5 "../modules/agent_service.md"
    click n6 "../modules/agent_team_setup_service.md"
    click n7 "../modules/agent_team_setup_service.md"
    click n8 "../modules/agent_team_setup_service.md"
    click n9 "../modules/agent_team_setup_service.md"
    click n10 "../modules/agent_team_setup_service.md"
    click n11 "../modules/agent_team_setup_service.md"
    click n12 "../modules/agent_team_setup_service.md"
    click n13 "../modules/agent_team_setup_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_agent](../modules/models_agent.md) | 0 | `ack_attempt_count`, `ack_window_started_at`, `acknowledged_runtime_instance_id`, `actor`, `actor_id`, `actor_key`, `actor_name`, `assignment_modes`, `confirmed_privileged_scopes`, `created_at`, `credential_delivery_receipt_digest`, `credential_delivery_state` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `demo_workspace` | import | [demo_workspace](../modules/demo_workspace.md) | — |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `agent_dispatchability` | import | [agent_dispatchability](../modules/agent_dispatchability.md) | — |
| `agent_service` | import | [agent_service](../modules/agent_service.md) | — |
| `_member_contract_outdated` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._apply_create_or_update` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 2 |
| `AgentTeamSetupService._count_ack_attempt` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._handoff` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._member_record` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._runtime_identity_status` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._set_member_contract` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `stored_privileged_confirmations` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |

> References: showing 12 of 28 logical references; 16 omitted by the 12-row generated summary limit.
