"""Agent integration and tracing models."""
import secrets
from datetime import datetime
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    and_,
    event,
    exists,
    false,
    text,
)
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, column_property, mapped_column, relationship

from app.database import Base
from app.models.team_member import TeamMemberProfile
from app.utils.time import UTCDateTime, utc_now

def new_runtime_instance_id() -> str:
    """A server-random runtime identity: opaque, and not reproducible from anything a runtime holds."""
    return "rti-" + secrets.token_hex(16)


if TYPE_CHECKING:
    from app.models.project import ProjectUpdateEntry
    from app.models.task import Task
    from app.models.team_member import TeamMember, TeamMemberProfile


class AgentActor(Base):
    """Automated agent identity authorized to operate on tasks."""
    __tablename__ = "agent_actors"
    __table_args__ = (
        CheckConstraint(
            "work_policy = 'assigned_only'",
            name="ck_agent_actors_supported_work_policy",
        ),
        CheckConstraint(
            "max_parallel_work = 1",
            name="ck_agent_actors_supported_parallel_work",
        ),
        CheckConstraint(
            "lifecycle_state IN ('active', 'onboarding', 'disabled')",
            name="ck_agent_actors_lifecycle_state",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    api_key_hash: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    scopes: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    enabled: Mapped[bool] = mapped_column(default=True, nullable=False)
    lifecycle_state: Mapped[str] = mapped_column(
        String(30),
        default="active",
        server_default="active",
        nullable=False,
    )
    role: Mapped[str] = mapped_column(String(30), default="worker", nullable=False)
    profile_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("team_member_profiles.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    work_policy: Mapped[str] = mapped_column(
        String(40), default="assigned_only", nullable=False
    )
    max_parallel_work: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    # A subsequent queue revision (including reactivation) needs its own directory review.
    directory_archived_revision: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    queue_revision: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False
    )
    last_seen_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    # NULL retains the single-harness credential contract. Activation is irreversible
    # for the actor, including across key rotation.
    pm_write_generation: Mapped[int | None]
    # Free execution requires explicit operator approval, independent of the paid account.
    quota_free_local: Mapped[bool] = mapped_column(Boolean, server_default=false(), nullable=False)
    quota_revision: Mapped[int] = mapped_column(Integer, server_default="0", nullable=False)
    # Existing supplier identities, measurements and allocations remain on the same account.
    supplier_account_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("supplier_accounts.id", ondelete="SET NULL", name="fk_agent_actors_supplier_account_id"),
        nullable=True,
        index=True,
    )
    # Distinguishes an intentional unlink from an agent awaiting assignment.
    # Server default only, so inserts written for earlier schema revisions stay valid.
    supplier_account_opt_out: Mapped[bool] = mapped_column(
        Boolean, server_default=false(), nullable=False
    )
    supplier_account_assignment_source: Mapped[Optional[str]] = mapped_column(String(12), nullable=True)
    # Observations from before an assignment must stay out of the new account.
    supplier_account_assigned_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    # The harness reported a session limit until this time. Until then it holds automatic work of the agent on its
    # supplier account. On a subscription it does so afterwards too, until the field is cleared. It refuses no start.
    session_limited_until: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    session_limit_observed_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)

    @hybrid_property
    def directory_archived(self) -> bool:
        return (
            self.directory_archived_revision is not None
            and self.directory_archived_revision == self.queue_revision
            and not self.enabled
            and self.profile_id is None
            and self.lifecycle_state == "disabled"
        )

    @directory_archived.inplace.expression
    @classmethod
    def _directory_archived_expression(cls):
        return and_(
            cls.directory_archived_revision.is_not_distinct_from(cls.queue_revision),
            cls.enabled.is_(False),
            cls.profile_id.is_(None),
            cls.lifecycle_state == "disabled",
        )

    claimed_tasks: Mapped[list["Task"]] = relationship(
        "Task", back_populates="claimed_agent", foreign_keys="Task.claimed_by"
    )
    task_events: Mapped[list["TaskEvent"]] = relationship(
        "TaskEvent", back_populates="actor"
    )
    runs: Mapped[list["AgentRun"]] = relationship(
        "AgentRun", back_populates="actor"
    )
    project_updates_authored: Mapped[list["ProjectUpdateEntry"]] = relationship(
        "ProjectUpdateEntry", back_populates="created_by_actor"
    )
    profile: Mapped[Optional["TeamMemberProfile"]] = relationship(
        "TeamMemberProfile", back_populates="agent_actors"
    )
    assignments: Mapped[list["AgentTaskAssignment"]] = relationship(
        "AgentTaskAssignment",
        foreign_keys="AgentTaskAssignment.actor_id",
        back_populates="actor",
    )
    assignments_created: Mapped[list["AgentTaskAssignment"]] = relationship(
        "AgentTaskAssignment",
        foreign_keys="AgentTaskAssignment.assigned_by_actor_id",
        back_populates="assigned_by_actor",
    )
    model_bindings: Mapped[list["AgentModelBinding"]] = relationship(
        "AgentModelBinding",
        back_populates="actor",
        passive_deletes=True,
    )
    routing_assessments_created: Mapped[list["TaskRoutingAssessment"]] = relationship(
        "TaskRoutingAssessment",
        back_populates="assessor_actor",
        passive_deletes=True,
    )


# Whether an enabled agent actor is bound to the profile: the same actors that can authenticate.
# It is read with the profile row, so a team-member response can tell every reader whether the
# agent is connected without naming the actor or exposing anything about its key.
TeamMemberProfile.agent_connected = column_property(
    exists().where(
        AgentActor.profile_id == TeamMemberProfile.id,
        AgentActor.enabled.is_(True),
        AgentActor.lifecycle_state == "active",
    )
)


class AgentModelCatalogEntry(Base):
    """Secret-free provider-neutral model capability declaration."""

    __tablename__ = "agent_model_catalog_entries"
    __table_args__ = (
        CheckConstraint(
            "reasoning_tier >= 1 AND reasoning_tier <= 3",
            name="ck_agent_model_catalog_reasoning_tier",
        ),
        CheckConstraint(
            "effort IN ('unknown', 'low', 'medium', 'high', 'xhigh', 'max')",
            name="ck_agent_model_catalog_effort",
        ),
        CheckConstraint(
            "context_tier IN ('small', 'medium', 'large')",
            name="ck_agent_model_catalog_context_tier",
        ),
        CheckConstraint(
            "cost_tier IN ('low', 'medium', 'high')",
            name="ck_agent_model_catalog_cost_tier",
        ),
        CheckConstraint(
            "latency_tier IN ('fast', 'balanced', 'slow')",
            name="ck_agent_model_catalog_latency_tier",
        ),
        CheckConstraint(
            "revision >= 1",
            name="ck_agent_model_catalog_revision",
        ),
        CheckConstraint(
            "length(trim(key)) > 0",
            name="ck_agent_model_catalog_key_not_blank",
        ),
        CheckConstraint(
            "key = lower(trim(key))",
            name="ck_agent_model_catalog_key_canonical",
        ),
        CheckConstraint(
            "length(trim(provider)) > 0",
            name="ck_agent_model_catalog_provider_not_blank",
        ),
        CheckConstraint(
            "length(trim(configured_model_alias)) > 0",
            name="ck_agent_model_catalog_alias_not_blank",
        ),
        CheckConstraint("archived_at IS NULL OR NOT enabled", name="ck_model_catalog_archive_disabled"),
        Index("ix_agent_model_catalog_enabled", "enabled"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(120), nullable=False)
    publisher_key: Mapped[Optional[str]] = mapped_column(String(120))
    configured_model_alias: Mapped[str] = mapped_column(String(255), nullable=False)
    reasoning_tier: Mapped[int] = mapped_column(Integer, nullable=False)
    effort: Mapped[str] = mapped_column(
        String(20), default="unknown", server_default="unknown", nullable=False
    )
    context_tier: Mapped[str] = mapped_column(String(20), nullable=False)
    modality_tags: Mapped[list[Any]] = mapped_column(
        JSON, default=lambda: ["text"], nullable=False
    )
    cost_tier: Mapped[str] = mapped_column(String(20), nullable=False)
    local_first: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false(), nullable=False
    )
    latency_tier: Mapped[str] = mapped_column(String(20), nullable=False)
    archived_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    # Built-in or declared qualification keys this entry holds at its effort setting.
    qualification_keys: Mapped[list[Any]] = mapped_column(
        JSON, default=list, server_default=text("'[]'"), nullable=False
    )
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    revision: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    last_verified_at: Mapped[Optional[datetime]] = mapped_column(
        UTCDateTime(), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False
    )

    bindings: Mapped[list["AgentModelBinding"]] = relationship(
        "AgentModelBinding",
        back_populates="model_catalog",
        passive_deletes=True,
    )


class AgentModelBinding(Base):
    """Versioned runtime capability binding owned by one exact actor."""

    __tablename__ = "agent_model_bindings"
    archived_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    __table_args__ = (
        CheckConstraint("archived_at IS NULL OR NOT enabled", name="ck_model_binding_archive_disabled"),
        CheckConstraint(
            "revision >= 1",
            name="ck_agent_model_bindings_revision",
        ),
        CheckConstraint(
            "(NOT is_default) OR enabled",
            name="ck_agent_model_bindings_default_enabled",
        ),
        UniqueConstraint(
            "actor_id",
            "model_catalog_id",
            name="uq_agent_model_bindings_actor_catalog",
        ),
        Index(
            "ix_agent_model_bindings_actor_enabled",
            "actor_id",
            "enabled",
        ),
        Index(
            "ix_agent_model_bindings_catalog_enabled",
            "model_catalog_id",
            "enabled",
        ),
        Index(
            "uq_agent_model_bindings_default_enabled",
            "actor_id",
            unique=True,
            sqlite_where=text("is_default AND enabled"),
            postgresql_where=text("is_default AND enabled"),
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    actor_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("agent_actors.id", ondelete="CASCADE"),
        nullable=False,
    )
    model_catalog_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("agent_model_catalog_entries.id", ondelete="RESTRICT"),
        nullable=False,
    )
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    tool_tags: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    data_policy_tags: Mapped[list[Any]] = mapped_column(
        JSON, default=list, nullable=False
    )
    revision: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False
    )

    actor: Mapped["AgentActor"] = relationship(
        "AgentActor", back_populates="model_bindings"
    )
    model_catalog: Mapped["AgentModelCatalogEntry"] = relationship(
        "AgentModelCatalogEntry", back_populates="bindings"
    )
    assignments: Mapped[list["AgentTaskAssignment"]] = relationship(
        "AgentTaskAssignment",
        back_populates="model_binding",
        passive_deletes=True,
    )
    runs: Mapped[list["AgentRun"]] = relationship(
        "AgentRun",
        back_populates="model_binding",
        passive_deletes=True,
    )

    @property
    def model_catalog_key(self) -> Optional[str]:
        """Expose the stable catalog key without duplicating it in the binding."""

        return self.model_catalog.key if self.model_catalog is not None else None

    @property
    def selectable(self) -> bool:
        """Return whether current metadata permits this binding to be selected."""

        return bool(
            self.enabled
            and self.model_catalog is not None
            and self.model_catalog.enabled
        )


class AgentTeamTopology(Base):
    """Applied portable agent-team manifest and authoritative readiness state."""

    __tablename__ = "agent_team_topologies"
    __table_args__ = (
        CheckConstraint(
            "revision >= 1",
            name="ck_agent_team_topologies_revision",
        ),
        CheckConstraint(
            "state IN ('configured', 'onboarding', 'runtime_ready', "
            "'blocked', 'disabled')",
            name="ck_agent_team_topologies_state",
        ),
        Index("ix_agent_team_topologies_state", "state"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topology_key: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )
    display_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    name_revision: Mapped[int] = mapped_column(Integer, server_default="1", nullable=False)
    revision: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    manifest_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    manifest_payload: Mapped[str] = mapped_column(Text, nullable=False)
    primary_actor_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("agent_actors.id", ondelete="RESTRICT"),
        unique=True,
        nullable=True,
    )
    state: Mapped[str] = mapped_column(
        String(30),
        default="configured",
        nullable=False,
    )
    blocker_codes: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    primary_actor: Mapped[Optional["AgentActor"]] = relationship(
        "AgentActor",
        foreign_keys=[primary_actor_id],
    )
    members: Mapped[list["AgentTeamTopologyMember"]] = relationship(
        "AgentTeamTopologyMember",
        back_populates="topology",
        passive_deletes=True,
        order_by="AgentTeamTopologyMember.actor_key",
    )
    managed_objects: Mapped[list["AgentTeamManagedObject"]] = relationship(
        "AgentTeamManagedObject",
        back_populates="topology",
        passive_deletes=True,
    )
    apply_runs: Mapped[list["AgentTeamApplyRun"]] = relationship(
        "AgentTeamApplyRun",
        back_populates="topology",
        passive_deletes=True,
    )


class AgentTeamTopologyMember(Base):
    """Installation-local mapping from a portable actor key to one actor."""

    __tablename__ = "agent_team_topology_members"
    __table_args__ = (
        CheckConstraint(
            "object_revision >= 1",
            name="ck_agent_team_members_object_revision",
        ),
        CheckConstraint(
            "role IN ('pm', 'worker', 'verifier')",
            name="ck_agent_team_members_role",
        ),
        CheckConstraint(
            "lifecycle_state IN ('desired', 'configured', "
            "'credential_delivered', 'onboarding', 'connected', "
            "'runtime_ready', 'disabled')",
            name="ck_agent_team_members_lifecycle",
        ),
        CheckConstraint(
            "credential_delivery_state IN "
            "('pending', 'delivered', 'uncertain', 'not_required')",
            name="ck_agent_team_members_credential_state",
        ),
        CheckConstraint(
            "ack_attempt_count >= 0",
            name="ck_agent_team_members_ack_attempts",
        ),
        UniqueConstraint(
            "topology_id",
            "actor_key",
            name="uq_agent_team_members_actor_key",
        ),
        UniqueConstraint(
            "actor_id",
            name="uq_agent_team_members_actor",
        ),
        UniqueConstraint(
            "runtime_ref",
            name="uq_agent_team_members_runtime_ref",
        ),
        UniqueConstraint(
            "credential_ref",
            name="uq_agent_team_members_credential_ref",
        ),
        Index(
            "ix_agent_team_members_topology_lifecycle",
            "topology_id",
            "lifecycle_state",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topology_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("agent_team_topologies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    actor_key: Mapped[str] = mapped_column(String(100), nullable=False)
    actor_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("agent_actors.id", ondelete="RESTRICT"),
        nullable=True,
    )
    actor_name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(30), nullable=False)
    object_revision: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    lifecycle_state: Mapped[str] = mapped_column(
        String(40),
        default="desired",
        nullable=False,
    )
    desired_member_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    desired_member_payload: Mapped[str] = mapped_column(Text, nullable=False)
    scope_preset: Mapped[str] = mapped_column(String(40), nullable=False)
    profile_key: Mapped[str] = mapped_column(String(120), nullable=False)
    skill_package_name: Mapped[str] = mapped_column(String(120), nullable=False)
    skill_package_version: Mapped[str] = mapped_column(String(40), nullable=False)
    skill_package_checksum: Mapped[str] = mapped_column(String(64), nullable=False)
    model_binding_keys: Mapped[str] = mapped_column(Text, nullable=False)
    default_model_binding_key: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )
    assignment_modes: Mapped[str] = mapped_column(Text, nullable=False)
    runtime_ref: Mapped[str] = mapped_column(String(1024), nullable=False)
    credential_ref: Mapped[str] = mapped_column(String(1024), nullable=False)
    credential_delivery_state: Mapped[str] = mapped_column(
        String(30),
        default="pending",
        nullable=False,
    )
    credential_delivery_receipt_digest: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
    )
    handoff_digest: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
    )
    runtime_acknowledgement_digest: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
    )
    runtime_acknowledgement_payload: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    runtime_acknowledged_at: Mapped[Optional[datetime]] = mapped_column(
        UTCDateTime(),
        nullable=True,
    )
    # Random per issuance: set again whenever a credential delivery succeeds, so a replacement
    # actor or a recovered credential hands the runtime a new identity.
    issued_runtime_instance_id: Mapped[Optional[str]] = mapped_column(
        String(64),
        default=new_runtime_instance_id,
        nullable=True,
    )
    acknowledged_runtime_instance_id: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
    )
    previous_runtime_instance_id: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
    )
    runtime_identity_changed_at: Mapped[Optional[datetime]] = mapped_column(
        UTCDateTime(),
        nullable=True,
    )
    rejected_runtime_instance_id: Mapped[Optional[str]] = mapped_column(
        String(64),
        nullable=True,
    )
    rejected_runtime_instance_at: Mapped[Optional[datetime]] = mapped_column(
        UTCDateTime(),
        nullable=True,
    )
    ack_attempt_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    ack_window_started_at: Mapped[Optional[datetime]] = mapped_column(
        UTCDateTime(),
        nullable=True,
    )
    # JSON list: the privileged scopes beyond the preset (admin, write or execute scopes) that the
    # operator confirmed keeping for this member's actor. A re-apply keeps these without asking again.
    confirmed_privileged_scopes: Mapped[str] = mapped_column(
        Text,
        default="[]",
        server_default="[]",
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    topology: Mapped["AgentTeamTopology"] = relationship(
        "AgentTeamTopology",
        back_populates="members",
    )
    actor: Mapped[Optional["AgentActor"]] = relationship(
        "AgentActor",
        foreign_keys=[actor_id],
    )


class AgentTeamManagedObject(Base):
    """Topology-local mapping for reusable profiles, catalogs, and bindings."""

    __tablename__ = "agent_team_managed_objects"
    __table_args__ = (
        CheckConstraint(
            "object_revision >= 1",
            name="ck_agent_team_managed_objects_revision",
        ),
        CheckConstraint(
            "object_type IN ('profile', 'model_catalog', 'model_binding')",
            name="ck_agent_team_managed_objects_type",
        ),
        UniqueConstraint(
            "topology_id",
            "object_type",
            "logical_key",
            name="uq_agent_team_managed_objects_logical",
        ),
        UniqueConstraint(
            "topology_id",
            "object_type",
            "object_id",
            name="uq_agent_team_managed_objects_reference",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topology_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("agent_team_topologies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    object_type: Mapped[str] = mapped_column(String(30), nullable=False)
    logical_key: Mapped[str] = mapped_column(String(160), nullable=False)
    object_id: Mapped[int] = mapped_column(Integer, nullable=False)
    object_revision: Mapped[int] = mapped_column(Integer, nullable=False)
    desired_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    topology: Mapped["AgentTeamTopology"] = relationship(
        "AgentTeamTopology",
        back_populates="managed_objects",
    )


class AgentTeamApplyRun(Base):
    """Replay-safe setup command receipt with a resumable action plan."""

    __tablename__ = "agent_team_apply_runs"
    __table_args__ = (
        CheckConstraint(
            "expected_topology_revision >= 0",
            name="ck_agent_team_apply_runs_expected_revision",
        ),
        CheckConstraint(
            "resulting_topology_revision >= 0",
            name="ck_agent_team_apply_runs_resulting_revision",
        ),
        CheckConstraint(
            "status IN ('running', 'completed', 'partial', 'blocked')",
            name="ck_agent_team_apply_runs_status",
        ),
        UniqueConstraint(
            "principal_key",
            "idempotency_key",
            name="uq_agent_team_apply_runs_idempotency",
        ),
        Index(
            "ix_agent_team_apply_runs_topology_created",
            "topology_key",
            "created_at",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    apply_id: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    topology_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("agent_team_topologies.id", ondelete="SET NULL"),
        nullable=True,
    )
    topology_key: Mapped[str] = mapped_column(String(100), nullable=False)
    principal_key: Mapped[str] = mapped_column(String(160), nullable=False)
    principal_actor_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("agent_actors.id", ondelete="SET NULL"),
        nullable=True,
    )
    idempotency_key: Mapped[str] = mapped_column(String(255), nullable=False)
    request_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    manifest_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    plan_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    expected_topology_revision: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    resulting_topology_revision: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    approved_action_ids: Mapped[str] = mapped_column(Text, nullable=False)
    confirmed_action_ids: Mapped[str] = mapped_column(Text, nullable=False)
    plan_payload: Mapped[str] = mapped_column(Text, nullable=False)
    rationale: Mapped[str] = mapped_column(String(2000), nullable=False)
    correlation_id: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(
        String(30),
        default="running",
        nullable=False,
    )
    blocker_codes: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    response_payload: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    topology: Mapped[Optional["AgentTeamTopology"]] = relationship(
        "AgentTeamTopology",
        back_populates="apply_runs",
    )
    principal_actor: Mapped[Optional["AgentActor"]] = relationship(
        "AgentActor",
        foreign_keys=[principal_actor_id],
    )
    action_receipts: Mapped[list["AgentTeamActionReceipt"]] = relationship(
        "AgentTeamActionReceipt",
        back_populates="apply_run",
        passive_deletes=True,
        order_by="AgentTeamActionReceipt.id",
    )


class AgentTeamActionReceipt(Base):
    """Durable redacted result for one explicitly approved setup action."""

    __tablename__ = "agent_team_action_receipts"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'applied', 'no_change', 'blocked')",
            name="ck_agent_team_action_receipts_status",
        ),
        CheckConstraint(
            "(before_revision IS NULL OR before_revision >= 1) AND "
            "(after_revision IS NULL OR after_revision >= 1)",
            name="ck_agent_team_action_receipts_revisions",
        ),
        UniqueConstraint(
            "apply_run_id",
            "action_id",
            name="uq_agent_team_action_receipts_action",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    apply_run_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("agent_team_apply_runs.id", ondelete="RESTRICT"),
        nullable=False,
    )
    action_id: Mapped[str] = mapped_column(String(128), nullable=False)
    action_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    reconciliation_class: Mapped[str] = mapped_column(String(40), nullable=False)
    operation: Mapped[str] = mapped_column(String(80), nullable=False)
    actor_key: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    target_actor_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    before_revision: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    after_revision: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    blocker_code: Mapped[Optional[str]] = mapped_column(
        String(128),
        nullable=True,
    )
    next_action: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
    )
    result_payload: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        nullable=False,
    )

    apply_run: Mapped["AgentTeamApplyRun"] = relationship(
        "AgentTeamApplyRun",
        back_populates="action_receipts",
    )


class TaskRoutingAssessment(Base):
    """Append-only routing assessment for one concrete task version."""

    __tablename__ = "task_routing_assessments"
    __table_args__ = (
        CheckConstraint(
            "task_version >= 1",
            name="ck_task_routing_assessments_task_version",
        ),
        CheckConstraint(
            "policy_version = 'model-aware-routing-v1'",
            name="ck_task_routing_assessments_policy_version",
        ),
        CheckConstraint(
            "band IN ('routine', 'standard', 'advanced')",
            name="ck_task_routing_assessments_band",
        ),
        CheckConstraint(
            "reasoning_axis BETWEEN 1 AND 3 "
            "AND ambiguity_axis BETWEEN 1 AND 3 "
            "AND context_breadth_axis BETWEEN 1 AND 3 "
            "AND risk_axis BETWEEN 1 AND 3 "
            "AND verification_burden_axis BETWEEN 1 AND 3",
            name="ck_task_routing_assessments_axes",
        ),
        CheckConstraint(
            "band <> 'routine' OR (reasoning_axis = 1 "
            "AND ambiguity_axis = 1 AND context_breadth_axis = 1 "
            "AND risk_axis = 1 AND verification_burden_axis = 1)",
            name="ck_task_routing_assessments_routine_band",
        ),
        CheckConstraint(
            "band <> 'standard' OR (reasoning_axis < 3 "
            "AND ambiguity_axis < 3 AND context_breadth_axis < 3 "
            "AND risk_axis < 3 AND verification_burden_axis < 3)",
            name="ck_task_routing_assessments_standard_band",
        ),
        CheckConstraint(
            "review_mode IN ('none', 'standard', 'independent', "
            "'specialist-independent')",
            name="ck_task_routing_assessments_review_mode",
        ),
        CheckConstraint(
            "risk_axis < 3 OR review_mode IN "
            "('independent', 'specialist-independent')",
            name="ck_task_routing_assessments_risk_review",
        ),
        CheckConstraint(
            "confidence >= 0.0 AND confidence <= 1.0",
            name="ck_task_routing_assessments_confidence",
        ),
        UniqueConstraint(
            "task_id",
            "task_version",
            "policy_version",
            name="uq_task_routing_assessments_task_version_policy",
        ),
        Index(
            "ix_task_routing_assessments_task_version",
            "task_id",
            "task_version",
        ),
        Index(
            "ix_task_routing_assessments_policy_band",
            "policy_version",
            "band",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("tasks.id", ondelete="CASCADE"),
        nullable=False,
    )
    task_version: Mapped[int] = mapped_column(Integer, nullable=False)
    policy_version: Mapped[str] = mapped_column(
        String(80), default="model-aware-routing-v1", nullable=False
    )
    band: Mapped[str] = mapped_column(String(20), nullable=False)
    reasoning_axis: Mapped[int] = mapped_column(Integer, nullable=False)
    ambiguity_axis: Mapped[int] = mapped_column(Integer, nullable=False)
    context_breadth_axis: Mapped[int] = mapped_column(Integer, nullable=False)
    risk_axis: Mapped[int] = mapped_column(Integer, nullable=False)
    verification_burden_axis: Mapped[int] = mapped_column(Integer, nullable=False)
    required_skill_levels: Mapped[dict[str, Any]] = mapped_column(
        JSON, default=dict, nullable=False
    )
    required_model: Mapped[dict[str, Any]] = mapped_column(
        JSON, default=dict, nullable=False
    )
    review_mode: Mapped[str] = mapped_column(String(40), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    reason_codes: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    assessor: Mapped[str] = mapped_column(String(255), nullable=False)
    assessor_actor_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("agent_actors.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False
    )

    task: Mapped["Task"] = relationship(
        "Task", back_populates="routing_assessments"
    )
    assessor_actor: Mapped[Optional["AgentActor"]] = relationship(
        "AgentActor", back_populates="routing_assessments_created"
    )

    @property
    def axes(self) -> dict[str, int]:
        """Return the normalized contract shape for the five stored axes."""

        return {
            "reasoning": self.reasoning_axis,
            "ambiguity": self.ambiguity_axis,
            "context_breadth": self.context_breadth_axis,
            "risk": self.risk_axis,
            "verification_burden": self.verification_burden_axis,
        }

    def is_current_for(self, task_version: int) -> bool:
        """Determine staleness without mutable flags or timestamps."""

        return self.task_version == task_version


class ImmutableRoutingAssessmentError(RuntimeError):
    """Raised when application code attempts to mutate append-only evidence."""


@event.listens_for(TaskRoutingAssessment, "before_update")
@event.listens_for(TaskRoutingAssessment, "before_delete")
def _reject_routing_assessment_mutation(*_args: Any, **_kwargs: Any) -> None:
    raise ImmutableRoutingAssessmentError(
        "Task routing assessments are immutable; append a new task-version assessment"
    )


class AgentTaskAssignment(Base):
    """Durable delegation of task execution or verification to one actor."""

    __tablename__ = "agent_task_assignments"
    __table_args__ = (
        CheckConstraint(
            "purpose IN ('execution', 'verification')",
            name="ck_agent_task_assignments_purpose",
        ),
        CheckConstraint(
            "queue_class IN ('normal', 'rework', 'recovery')",
            name="ck_agent_task_assignments_queue_class",
        ),
        CheckConstraint(
            "state IN ('queued', 'accepted', 'fulfilled', 'cancelled')",
            name="ck_agent_task_assignments_state",
        ),
        CheckConstraint(
            "(model_binding_id IS NULL AND model_binding_revision IS NULL) OR "
            "(model_binding_id IS NOT NULL AND model_binding_revision IS NOT NULL "
            "AND model_binding_revision >= 1)",
            name="ck_agent_task_assignments_model_binding_pair",
        ),
        Index(
            "ix_agent_task_assignments_actor_queue",
            "actor_id",
            "purpose",
            "state",
            "queue_rank",
        ),
        Index(
            "ix_agent_task_assignments_task_state",
            "task_id",
            "purpose",
            "state",
        ),
        Index(
            "uq_agent_task_assignments_live_purpose",
            "task_id",
            "purpose",
            unique=True,
            sqlite_where=text("state IN ('queued', 'accepted')"),
            postgresql_where=text("state IN ('queued', 'accepted')"),
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True
    )
    actor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("agent_actors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    team_member_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("team_members.id", ondelete="SET NULL"), nullable=True
    )
    purpose: Mapped[str] = mapped_column(String(30), default="execution", nullable=False)
    queue_class: Mapped[str] = mapped_column(String(30), default="normal", nullable=False)
    state: Mapped[str] = mapped_column(String(30), default="queued", nullable=False)
    queue_rank: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    not_before: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    assigned_by_actor_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("agent_actors.id", ondelete="SET NULL"), nullable=True
    )
    reviewer_profile_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("team_member_profiles.id", ondelete="SET NULL"), nullable=True
    )
    task_version: Mapped[int] = mapped_column(Integer, nullable=False)
    model_binding_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("agent_model_bindings.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    model_binding_revision: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )
    routing_snapshot: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    review_selection: Mapped[Optional[dict]] = mapped_column(JSON(none_as_null=True))
    pm_authority: Mapped[Optional[dict]] = mapped_column(JSON(none_as_null=True))
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False
    )

    task: Mapped["Task"] = relationship("Task", back_populates="agent_assignments")
    actor: Mapped["AgentActor"] = relationship(
        "AgentActor", foreign_keys=[actor_id], back_populates="assignments"
    )
    assigned_by_actor: Mapped[Optional["AgentActor"]] = relationship(
        "AgentActor", foreign_keys=[assigned_by_actor_id], back_populates="assignments_created"
    )
    team_member: Mapped[Optional["TeamMember"]] = relationship("TeamMember")
    reviewer_profile: Mapped[Optional["TeamMemberProfile"]] = relationship(
        "TeamMemberProfile", foreign_keys=[reviewer_profile_id]
    )
    model_binding: Mapped[Optional["AgentModelBinding"]] = relationship(
        "AgentModelBinding", back_populates="assignments"
    )
    runs: Mapped[list["AgentRun"]] = relationship(
        "AgentRun", back_populates="assignment"
    )


class AgentHarnessSession(Base):
    """A runtime session an actor declared for its work, in declaration order.

    The actor's own declaration of ``{kind, session_id}``: WorkChord checks the
    shape and stores it, and does not verify it. A row names either the
    verification assignment or the run it was declared for, never both.

    For an assignment, ``position`` counts from 1, so the first row is the
    primary session and later rows are resumed sessions. For a run, the first
    declared session stays in the run's own ``harness_kind`` and
    ``harness_session_id`` columns (declared at begin or later), and rows hold
    the sessions declared after it, from ``position`` 2. task_id makes reads
    follow the task read scope.
    """

    __tablename__ = "agent_harness_sessions"
    __table_args__ = (
        UniqueConstraint(
            "assignment_id", "harness_kind", "harness_session_id",
            name="uq_agent_harness_sessions_assignment_pair",
        ),
        UniqueConstraint("assignment_id", "position", name="uq_agent_harness_sessions_assignment_position"),
        UniqueConstraint(
            "run_id", "harness_kind", "harness_session_id",
            name="uq_agent_harness_sessions_run_pair",
        ),
        UniqueConstraint("run_id", "position", name="uq_agent_harness_sessions_run_position"),
        CheckConstraint("position >= 1", name="ck_agent_harness_sessions_position"),
        CheckConstraint(
            "(assignment_id IS NULL AND run_id IS NOT NULL) OR (assignment_id IS NOT NULL AND run_id IS NULL)",
            name="ck_agent_harness_sessions_owner",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=True, index=True
    )
    assignment_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("agent_task_assignments.id", ondelete="CASCADE"), nullable=True, index=True
    )
    run_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("agent_runs.id", ondelete="CASCADE", name="fk_agent_harness_sessions_run_id"),
        nullable=True, index=True,
    )
    actor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("agent_actors.id", ondelete="CASCADE"), nullable=False
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    harness_kind: Mapped[str] = mapped_column(String(40), nullable=False)
    harness_session_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)


class AgentIdempotencyRecord(Base):
    """Replay-safe record for agent and PM mutations."""

    __tablename__ = "agent_idempotency_records"
    __table_args__ = (
        UniqueConstraint(
            "actor_id",
            "operation",
            "target_type",
            "target_id",
            "idempotency_key",
            name="uq_agent_idempotency_operation",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    actor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("agent_actors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    operation: Mapped[str] = mapped_column(String(100), nullable=False)
    target_type: Mapped[str] = mapped_column(String(50), nullable=False)
    target_id: Mapped[int] = mapped_column(Integer, nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(255), nullable=False)
    request_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    response_payload: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False, index=True
    )


class TaskEvent(Base):
    """Append-only ledger entry for task mutations and agent checkpoints."""
    __tablename__ = "task_events"
    __table_args__ = (
        Index(
            "uq_task_events_agent_idempotency_key",
            "task_id",
            "actor_id",
            "event_type",
            "idempotency_key",
            unique=True,
            sqlite_where=text(
                "idempotency_key IS NOT NULL AND actor_id IS NOT NULL "
                "AND task_id IS NOT NULL"
            ),
            postgresql_where=text(
                "idempotency_key IS NOT NULL AND actor_id IS NOT NULL "
                "AND task_id IS NOT NULL"
            ),
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True, index=True
    )
    actor_type: Mapped[str] = mapped_column(String(50), default="user", nullable=False)
    actor_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("agent_actors.id"), nullable=True, index=True
    )
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    payload: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    trace_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    span_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    correlation_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    idempotency_key: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False, index=True
    )

    task: Mapped[Optional["Task"]] = relationship("Task", back_populates="events")
    actor: Mapped[Optional["AgentActor"]] = relationship(
        "AgentActor", back_populates="task_events"
    )


class AgentRun(Base):
    """Trace record for one automated agent execution."""
    __tablename__ = "agent_runs"
    __table_args__ = (
        CheckConstraint(
            "(model_binding_id IS NULL AND model_binding_revision IS NULL) OR "
            "(model_binding_id IS NOT NULL AND model_binding_revision IS NOT NULL "
            "AND model_binding_revision >= 1)",
            name="ck_agent_runs_model_binding_pair",
        ),
        CheckConstraint(
            "model_trust_state IN "
            "('matched', 'mismatch', 'unreported', 'unverifiable')",
            name="ck_agent_runs_model_trust_state",
        ),
        CheckConstraint(
            "(model_trust_state = 'matched' AND "
            "model_match_basis IS NOT NULL AND "
            "model_match_basis IN ('configured_alias', 'catalog_key')) OR "
            "(model_trust_state <> 'matched' AND model_match_basis IS NULL)",
            name="ck_agent_runs_model_match_basis",
        ),
        Index(
            "uq_agent_runs_running_assignment",
            "assignment_id",
            unique=True,
            sqlite_where=text("assignment_id IS NOT NULL AND status = 'running'"),
            postgresql_where=text("assignment_id IS NOT NULL AND status = 'running'"),
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True, index=True
    )
    actor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("agent_actors.id"), nullable=False, index=True
    )
    assignment_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("agent_task_assignments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    claim_generation: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="running", nullable=False, index=True)
    trace_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    execution_provenance: Mapped[Optional[dict]] = mapped_column(JSON(none_as_null=True))
    # Frozen at start. Historical runs without evidence remain unknown.
    quota_mode: Mapped[Optional[str]] = mapped_column(String(12), nullable=True)
    model_binding_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("agent_model_bindings.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    model_binding_revision: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True
    )
    configured_model_alias: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    resolved_model_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    model_trust_state: Mapped[str] = mapped_column(
        String(30),
        default="unreported",
        server_default="unreported",
        nullable=False,
    )
    model_match_basis: Mapped[Optional[str]] = mapped_column(
        String(40), nullable=True
    )
    model: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    tool_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    run_metadata: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    # The first harness session the actor declared, at begin (metadata.harness)
    # or later, kept in columns so a reader can find a run by session. Later
    # sessions are in agent_harness_sessions. A declaration, never verified.
    harness_kind: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    harness_session_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    artifact_links: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    commit_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    pr_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    idempotency_key: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    started_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False, index=True
    )
    ended_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    heartbeat_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)

    task: Mapped[Optional["Task"]] = relationship("Task", back_populates="agent_runs")
    actor: Mapped["AgentActor"] = relationship("AgentActor", back_populates="runs")
    assignment: Mapped[Optional["AgentTaskAssignment"]] = relationship(
        "AgentTaskAssignment", back_populates="runs"
    )
    model_binding: Mapped[Optional["AgentModelBinding"]] = relationship(
        "AgentModelBinding", back_populates="runs"
    )
    events: Mapped[list["AgentRunEvent"]] = relationship(
        "AgentRunEvent",
        back_populates="run",
        cascade="all, delete-orphan",
        order_by="AgentRunEvent.created_at"
    )


class AgentRunEvent(Base):
    """Append-only event emitted during an agent run."""
    __tablename__ = "agent_run_events"
    __table_args__ = (
        Index(
            "uq_agent_run_events_run_id_idempotency_key",
            "run_id",
            "idempotency_key",
            unique=True,
            sqlite_where=text("idempotency_key IS NOT NULL"),
            postgresql_where=text("idempotency_key IS NOT NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("agent_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    payload: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    trace_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    span_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    correlation_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    idempotency_key: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, nullable=False, index=True
    )

    run: Mapped["AgentRun"] = relationship("AgentRun", back_populates="events")
