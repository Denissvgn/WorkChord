# AgentTeamTopology

**Location:** `backend/app/models/agent.py:368`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_agent](../modules/models_agent.md)

## Description

Applied portable agent-team manifest and authoritative readiness state.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `topology_key` | `Mapped[str]` | `mapped_column(String(100), unique=True, nullable=False)` | — |
| `display_name` | `Mapped[Optional[str]]` | `mapped_column(String(255), nullable=True)` | — |
| `name_revision` | `Mapped[int]` | `mapped_column(Integer, server_default='1', nullable=False)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, default=1, nullable=False)` | — |
| `manifest_digest` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `manifest_payload` | `Mapped[str]` | `mapped_column(Text, nullable=False)` | — |
| `primary_actor_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('agent_actors.id', ondelete='RESTRICT'), unique=True, nullable=True)` | — |
| `state` | `Mapped[str]` | `mapped_column(String(30), default='configured', nullable=False)` | — |
| `blocker_codes` | `Mapped[str]` | `mapped_column(Text, default='[]', nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |
| `primary_actor` | `Mapped[Optional['AgentActor']]` | `relationship('AgentActor', foreign_keys=[primary_actor_id])` | — |
| `members` | `Mapped[list['AgentTeamTopologyMember']]` | `relationship('AgentTeamTopologyMember', back_populates='topology', passive_deletes=True, order_by='AgentTeamTopologyMember.actor_key')` | — |
| `managed_objects` | `Mapped[list['AgentTeamManagedObject']]` | `relationship('AgentTeamManagedObject', back_populates='topology', passive_deletes=True)` | — |
| `apply_runs` | `Mapped[list['AgentTeamApplyRun']]` | `relationship('AgentTeamApplyRun', back_populates='topology', passive_deletes=True)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamTopology (backend/app/models/agent.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/agent_deletion.py"]
    n4["backend/app/services/agent_dispatchability.py"]
    n5["_member_contract_outdated (backend/app/services/agent_team_setup_service.py)"]
    n6["AgentTeamSetupService._apply_create_or_update (backend/app/services/agent_team_setup_service.py)"]
    n7["AgentTeamSetupService._apply_disable (backend/app/services/agent_team_setup_service.py)"]
    n8["AgentTeamSetupService._apply_extra_scopes (backend/app/services/agent_team_setup_service.py)"]
    n9["AgentTeamSetupService._apply_identity_replacement (backend/app/services/agent_team_setup_service.py)"]
    n10["AgentTeamSetupService._apply_replace_recovery (backend/app/services/agent_team_setup_service.py)"]
    n11["AgentTeamSetupService._archive_cleanup_draft (backend/app/services/agent_team_setup_service.py)"]
    n12["AgentTeamSetupService._archive_removal_acknowledgement (backend/app/services/agent_team_setup_service.py)"]
    n13["AgentTeamSetupService._connection_manifest (backend/app/services/agent_team_setup_service.py)"]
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
    click n2 "../modules/models___init__.md"
    click n3 "../modules/agent_deletion.md"
    click n4 "../modules/agent_dispatchability.md"
    click n5 "../modules/agent_team_setup_service.md"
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
| [models_agent](../modules/models_agent.md) | 0 | `apply_runs`, `blocker_codes`, `created_at`, `display_name`, `id`, `managed_objects`, `manifest_digest`, `manifest_payload`, `members`, `name_revision`, `primary_actor`, `primary_actor_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `agent_deletion` | import | [agent_deletion](../modules/agent_deletion.md) | — |
| `agent_dispatchability` | import | [agent_dispatchability](../modules/agent_dispatchability.md) | — |
| `_member_contract_outdated` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._apply_create_or_update` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._apply_disable` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._apply_extra_scopes` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._apply_identity_replacement` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._apply_replace_recovery` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._archive_cleanup_draft` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._archive_removal_acknowledgement` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._connection_manifest` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |

> References: showing 12 of 53 logical references; 41 omitted by the 12-row generated summary limit.
