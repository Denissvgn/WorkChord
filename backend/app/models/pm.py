"""Registered PM harnesses and project ownership."""

from datetime import datetime

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time import UTCDateTime


class PMHarnessInstallation(Base):
    __tablename__ = "pm_harness_installations"
    __table_args__ = (
        UniqueConstraint("actor_id", "runtime_ref", name="uq_pm_harness_runtime_reference"),
    )

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("agent_actors.id", ondelete="CASCADE"), index=True)
    label: Mapped[str] = mapped_column(String(120))
    kind: Mapped[str] = mapped_column(String(30))
    runtime_ref: Mapped[str] = mapped_column(String(1024))
    model_binding_key: Mapped[str] = mapped_column(String(120))
    # Snapshot for comparing to the actor's current account, even after removal.
    supplier_account_id: Mapped[int | None]
    key_fingerprint: Mapped[str] = mapped_column(String(64))
    contract_digest: Mapped[str] = mapped_column(String(64))
    credential_ref: Mapped[str] = mapped_column(String(1100))
    grant_hash: Mapped[str | None] = mapped_column(String(64))
    grant_expires_at: Mapped[datetime] = mapped_column(UTCDateTime())
    credential_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    last_seen_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    revoked_at: Mapped[datetime | None] = mapped_column(UTCDateTime())


class PMHarnessSession(Base):
    __tablename__ = "pm_harness_sessions"
    __table_args__ = (UniqueConstraint("actor_id", "generation", name="uq_pm_session_generation"),)

    credential_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("agent_actors.id", ondelete="CASCADE"))
    installation_id: Mapped[str] = mapped_column(
        ForeignKey("pm_harness_installations.id", ondelete="CASCADE"), index=True
    )
    generation: Mapped[int]
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime(), index=True)


class PMProjectOwner(Base):
    __tablename__ = "pm_project_owners"

    topology_id: Mapped[int] = mapped_column(
        ForeignKey("agent_team_topologies.id", ondelete="CASCADE"), primary_key=True
    )
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True)
    member_id: Mapped[int | None] = mapped_column(
        ForeignKey("agent_team_topology_members.id", ondelete="CASCADE"), index=True
    )
    revision: Mapped[int]
