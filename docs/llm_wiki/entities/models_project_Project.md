# Project

**Location:** `backend/app/models/project.py:118`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_project](../modules/models_project.md)

## Description

Outcome-oriented planning container above tasks and iterations. SQLite allocates project identifiers without reusing deleted identities; the forward upgrade preserves dependent records and raises the allocation floor above retained historical scope identifiers.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `name` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `timezone` | `Mapped[str]` | `mapped_column(String(64), default='UTC', server_default='UTC', nullable=False)` | — |
| `require_different_review_publisher` | `Mapped[bool]` | `mapped_column(Boolean, default=False, server_default=false(), nullable=False)` | — |
| `routing_conflict_mode` | `Mapped[str]` | `mapped_column(String(16), server_default='refuse', nullable=False)` | — |
| `description` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `status` | `Mapped[str]` | `mapped_column(String(50), default=ProjectStatus.PLANNED.value, nullable=False, index=True)` | — |
| `health` | `Mapped[str]` | `mapped_column(String(50), default=ProjectHealth.UNKNOWN.value, nullable=False, index=True)` | — |
| `start_date` | `Mapped[Optional[date]]` | `mapped_column(Date, nullable=True)` | — |
| `target_date` | `Mapped[Optional[date]]` | `mapped_column(Date, nullable=True, index=True)` | — |
| `completed_at` | `Mapped[Optional[datetime]]` | `mapped_column(UTCDateTime(), nullable=True)` | — |
| `sort_order` | `Mapped[int]` | `mapped_column(Integer, default=0, nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `updated_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False)` | — |
| `owner_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('team_members.id', ondelete='SET NULL'), nullable=True, index=True)` | — |
| `owner_profile_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('team_member_profiles.id', ondelete='SET NULL'), nullable=True, index=True)` | — |
| `initiative_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('initiatives.id', ondelete='SET NULL'), nullable=True, index=True)` | — |
| `team_override_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('operating_teams.id', ondelete='RESTRICT'), index=True)` | — |
| `team_version` | `Mapped[int]` | `mapped_column(server_default='1')` | — |
| `owner` | `Mapped[Optional['TeamMember']]` | `relationship('TeamMember', back_populates='owned_projects')` | — |
| `owner_profile` | `Mapped[Optional['TeamMemberProfile']]` | `relationship('TeamMemberProfile', back_populates='owned_projects')` | — |
| `initiative` | `Mapped[Optional['Initiative']]` | `relationship('Initiative', back_populates='projects')` | — |
| `iterations` | `Mapped[list['Iteration']]` | `relationship('Iteration', back_populates='project', passive_deletes=True)` | — |
| `tasks` | `Mapped[list['Task']]` | `relationship('Task', back_populates='project')` | — |
| `updates` | `Mapped[list['ProjectUpdateEntry']]` | `relationship('ProjectUpdateEntry', back_populates='project', cascade='all, delete-orphan', passive_deletes=True)` | — |
| `milestones` | `Mapped[list['ProjectMilestone']]` | `relationship('ProjectMilestone', back_populates='project', cascade='all, delete-orphan', passive_deletes=True, order_by='ProjectMilestone.sort_order, ProjectMilestone.target_date, ProjectMilestone.id')` | — |
| `releases` | `Mapped[list['Release']]` | `relationship('Release', back_populates='project', cascade='all, delete-orphan', passive_deletes=True, order_by=lambda: [Release.target_date.is_(None), Release.target_date, Release.id])` | — |
| `request_source_links` | `Mapped[list['RequestSourceLink']]` | `relationship('RequestSourceLink', back_populates='project', passive_deletes=True, order_by='RequestSourceLink.created_at, RequestSourceLink.id')` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `effective_team_source` | `() -> str` | `@property` | — |
| `team_revision` | `() -> str` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Project (backend/app/models/project.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/authority.py"]
    n3["_seed_planning (backend/app/cli/demo_workspace.py)"]
    n4["backend/app/commands.py"]
    n5["backend/app/models/__init__.py"]
    n6["backend/app/models/iteration.py"]
    n7["_default_routing_conflict_mode (backend/app/models/project.py)"]
    n8["backend/app/models/release.py"]
    n9["backend/app/models/request_source.py"]
    n10["backend/app/models/task.py"]
    n11["backend/app/models/team_member.py"]
    n12["backend/app/models/triage.py"]
    n13["backend/app/routers/identity.py"]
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
    click n0 "../modules/models_project.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/app_authority.md"
    click n3 "../modules/demo_workspace.md"
    click n4 "../modules/commands.md"
    click n5 "../modules/models___init__.md"
    click n6 "../modules/models_iteration.md"
    click n7 "../modules/models_project.md"
    click n8 "../modules/models_release.md"
    click n9 "../modules/models_request_source.md"
    click n10 "../modules/models_task.md"
    click n11 "../modules/team_member.md"
    click n12 "../modules/models_triage.md"
    click n13 "../modules/routers_identity.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_project](../modules/models_project.md) | 2 | `completed_at`, `created_at`, `description`, `health`, `id`, `initiative`, `initiative_id`, `iterations`, `milestones`, `name`, `owner`, `owner_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `authority` | import | [app_authority](../modules/app_authority.md) | — |
| `_seed_planning` | call | [demo_workspace](../modules/demo_workspace.md) | 2 |
| `commands` | import | [commands](../modules/commands.md) | — |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `iteration` | import | [models_iteration](../modules/models_iteration.md) | — |
| `_default_routing_conflict_mode` | type_reference | [models_project](../modules/models_project.md) | — |
| `release` | import | [models_release](../modules/models_release.md) | — |
| `request_source` | import | [models_request_source](../modules/models_request_source.md) | — |
| `task` | import | [models_task](../modules/models_task.md) | — |
| `team_member` | import | [team_member](../modules/team_member.md) | — |
| `triage` | import | [models_triage](../modules/models_triage.md) | — |
| `identity` | import | [routers_identity](../modules/routers_identity.md) | — |

> References: showing 12 of 173 logical references; 161 omitted by the 12-row generated summary limit.
