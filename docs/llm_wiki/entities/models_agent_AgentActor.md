# AgentActor

**Location:** `backend/app/models/agent.py:41`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_agent](../modules/models_agent.md)

## Description

Automated agent identity authorized to operate on tasks.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `name` | `Mapped[str]` | `mapped_column(String(100), unique=True, nullable=False)` | — |
| `display_name` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `api_key_hash` | `Mapped[str]` | `mapped_column(String(128), unique=True, nullable=False)` | — |
| `scopes` | `Mapped[str]` | `mapped_column(Text, default='[]', nullable=False)` | — |
| `enabled` | `Mapped[bool]` | `mapped_column(default=True, nullable=False)` | — |
| `lifecycle_state` | `Mapped[str]` | `mapped_column(String(30), default='active', server_default='active', nullable=False)` | — |
| `role` | `Mapped[str]` | `mapped_column(String(30), default='worker', nullable=False)` | — |
| `profile_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('team_member_profiles.id', ondelete='SET NULL'), nullable=True, index=True)` | — |
| `work_policy` | `Mapped[str]` | `mapped_column(String(40), default='assigned_only', nullable=False)` | — |
| `max_parallel_work` | `Mapped[int]` | `mapped_column(Integer, default=1, nullable=False)` | — |
| `directory_archived_revision` | `Mapped[Optional[int]]` | `mapped_column(Integer, nullable=True)` | — |
| `queue_revision` | `Mapped[int]` | `mapped_column(Integer, default=1, nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `last_seen_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `pm_write_generation` | `Mapped[int \| None]` | *required* | — |
| `quota_free_local` | `Mapped[bool]` | `mapped_column(Boolean, server_default=false(), nullable=False)` | — |
| `quota_revision` | `Mapped[int]` | `mapped_column(Integer, server_default='0', nullable=False)` | — |
| `supplier_account_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('supplier_accounts.id', ondelete='SET NULL', name='fk_agent_actors_supplier_account_id'), nullable=True, index=True)` | — |
| `supplier_account_opt_out` | `Mapped[bool]` | `mapped_column(Boolean, server_default=false(), nullable=False)` | — |
| `supplier_account_assignment_source` | `Mapped[Optional[str]]` | `mapped_column(String(12), nullable=True)` | — |
| `supplier_account_assigned_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `session_limited_until` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `session_limit_observed_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `claimed_tasks` | `Mapped[list['Task']]` | `relationship('Task', back_populates='claimed_agent', foreign_keys='Task.claimed_by')` | — |
| `task_events` | `Mapped[list['TaskEvent']]` | `relationship('TaskEvent', back_populates='actor')` | — |
| `runs` | `Mapped[list['AgentRun']]` | `relationship('AgentRun', back_populates='actor')` | — |
| `project_updates_authored` | `Mapped[list['ProjectUpdateEntry']]` | `relationship('ProjectUpdateEntry', back_populates='created_by_actor')` | — |
| `profile` | `Mapped[Optional['TeamMemberProfile']]` | `relationship('TeamMemberProfile', back_populates='agent_actors')` | — |
| `assignments` | `Mapped[list['AgentTaskAssignment']]` | `relationship('AgentTaskAssignment', foreign_keys='AgentTaskAssignment.actor_id', back_populates='actor')` | — |
| `assignments_created` | `Mapped[list['AgentTaskAssignment']]` | `relationship('AgentTaskAssignment', foreign_keys='AgentTaskAssignment.assigned_by_actor_id', back_populates='assigned_by_actor')` | — |
| `model_bindings` | `Mapped[list['AgentModelBinding']]` | `relationship('AgentModelBinding', back_populates='actor', passive_deletes=True)` | — |
| `routing_assessments_created` | `Mapped[list['TaskRoutingAssessment']]` | `relationship('TaskRoutingAssessment', back_populates='assessor_actor', passive_deletes=True)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `directory_archived` | `() -> bool` | `@hybrid_property` | — |
| `_directory_archived_expression` | `()` | `@directory_archived.inplace.expression`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentActor (backend/app/models/agent.py)"]
    n1["Base (backend/app/database.py)"]
    n2["_operator (backend/app/cli/demo_workspace.py)"]
    n3["backend/app/http_authority.py"]
    n4["_mutate_triage_item (backend/app/mcp_agent_tools.py)"]
    n5["_release_command (backend/app/mcp_agent_tools.py)"]
    n6["_stage_context_command_audit_event (backend/app/mcp_agent_tools.py)"]
    n7["_stage_triage_command_audit_event (backend/app/mcp_agent_tools.py)"]
    n8["accept_triage_item (backend/app/mcp_agent_tools.py)"]
    n9["add_delivery_dependency (backend/app/mcp_agent_tools.py)"]
    n10["admin_read_model_catalog (backend/app/mcp_agent_tools.py)"]
    n11["admin_read_settings (backend/app/mcp_agent_tools.py)"]
    n12["admin_read_team_setup_status (backend/app/mcp_agent_tools.py)"]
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
    click n0 "../modules/models_agent.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/http_authority.md"
    click n4 "../modules/mcp_agent_tools.md"
    click n5 "../modules/mcp_agent_tools.md"
    click n6 "../modules/mcp_agent_tools.md"
    click n7 "../modules/mcp_agent_tools.md"
    click n8 "../modules/mcp_agent_tools.md"
    click n9 "../modules/mcp_agent_tools.md"
    click n10 "../modules/mcp_agent_tools.md"
    click n11 "../modules/mcp_agent_tools.md"
    click n12 "../modules/mcp_agent_tools.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_agent](../modules/models_agent.md) | 2 | `api_key_hash`, `assignments`, `assignments_created`, `claimed_tasks`, `created_at`, `directory_archived_revision`, `display_name`, `enabled`, `id`, `last_seen_at`, `lifecycle_state`, `max_parallel_work` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_operator` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `_operator` | type_reference | [demo_workspace](../modules/demo_workspace.md) | — |
| `http_authority` | import | [http_authority](../modules/http_authority.md) | — |
| `_mutate_triage_item` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `_release_command` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `_stage_context_command_audit_event` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `_stage_triage_command_audit_event` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `accept_triage_item` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `add_delivery_dependency` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `admin_read_model_catalog` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `admin_read_settings` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `admin_read_team_setup_status` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |

> References: showing 12 of 718 logical references; 706 omitted by the 12-row generated summary limit.
