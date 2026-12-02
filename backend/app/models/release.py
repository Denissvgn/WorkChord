"""Release model for shipped-work tracking."""
from datetime import date, datetime
from enum import Enum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    JSON,
    CheckConstraint,
    Column,
    Date,
    ForeignKey,
    Index,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
    and_,
)
from sqlalchemy.orm import Mapped, foreign, mapped_column, relationship

from app.database import Base
from app.models.external_link import ExternalLink
from app.utils.time import UTCDateTime, utc_now

if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.task import Task


class ReleaseStatus(str, Enum):
    """Release lifecycle independent of task status."""

    PLANNED = "planned"
    BUILDING = "building"
    SHIPPED = "shipped"
    CANCELED = "canceled"


release_tasks = Table(
    "release_tasks",
    Base.metadata,
    Column(
        "release_id",
        Integer,
        ForeignKey("releases.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    ),
    Column(
        "task_id",
        Integer,
        ForeignKey("tasks.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    ),
    Column("created_at", UTCDateTime(), default=utc_now, nullable=False),
    Index("ix_release_tasks_task_id", "task_id"),
)


class Release(Base):
    """Lightweight shipping record scoped to one project."""

    __tablename__ = "releases"
    __table_args__ = (
        CheckConstraint(
            "status IN ('planned', 'building', 'shipped', 'canceled')",
            name="ck_releases_status",
        ),
        # An archived record always says why; a live record carries no archive provenance.
        CheckConstraint(
            "(archived_at IS NULL AND archive_reason IS NULL AND superseded_by_release_id IS NULL)"
            " OR (archived_at IS NOT NULL AND archive_reason IS NOT NULL)",
            name="ck_releases_archive_provenance",
        ),
        CheckConstraint(
            "superseded_by_release_id IS NULL OR superseded_by_release_id <> id",
            name="ck_releases_not_self_superseded",
        ),
        Index("ix_releases_project_status_date", "project_id", "status", "target_date", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    project_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(50),
        default=ReleaseStatus.PLANNED.value,
        nullable=False,
        index=True,
    )
    target_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True, index=True)
    shipped_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    version: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    environment: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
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
    # An archived release is a historical record: it keeps its status, links and
    # history, but is never the eligible release for its project and version.
    archived_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    archive_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    archived_by_principal_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("principals.id", ondelete="SET NULL"), nullable=True,
    )
    superseded_by_release_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("releases.id", ondelete="SET NULL"), nullable=True,
    )

    project: Mapped["Project"] = relationship("Project", back_populates="releases")
    tasks: Mapped[list["Task"]] = relationship(
        "Task",
        secondary=release_tasks,
        order_by="Task.sort_order, Task.id",
    )
    external_links: Mapped[list["ExternalLink"]] = relationship(
        "ExternalLink",
        primaryjoin=lambda: and_(
            Release.id == foreign(ExternalLink.entity_id),
            ExternalLink.entity_type == "release",
        ),
        order_by="ExternalLink.created_at, ExternalLink.id",
        viewonly=True,
    )
    deployments: Mapped[list["ReleaseDeployment"]] = relationship(
        "ReleaseDeployment",
        back_populates="release",
        order_by="(ReleaseDeployment.deployed_at.desc(), ReleaseDeployment.id.desc())",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    history: Mapped[list["ReleaseHistoryEntry"]] = relationship(
        "ReleaseHistoryEntry",
        order_by="ReleaseHistoryEntry.created_at, ReleaseHistoryEntry.id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    @property
    def is_eligible(self) -> bool:
        """Whether automation may select this release by its project and version."""
        return self.archived_at is None and self.status != ReleaseStatus.CANCELED.value

    @property
    def task_ids(self) -> list[int]:
        """Return linked task IDs for response schemas and future service code."""
        return [task.id for task in self.tasks]


class ReleaseDeployment(Base):
    """One deployment of a release to one environment, with its acceptance summary.

    The row holds safe facts only: an environment name, the deployed source
    revision, times, an opaque recovery-point reference and the digest of the
    acceptance receipt. Raw receipts, files and credentials never reach it.
    ``deployment_key`` is derived from the environment, revision and deployed
    time, so a retried submission of one deployment finds the same row.
    """

    __tablename__ = "release_deployments"
    __table_args__ = (
        UniqueConstraint("release_id", "deployment_key", name="uq_release_deployments_key"),
        CheckConstraint(
            "acceptance_decision IN ('accepted', 'blocked', 'not_run')",
            name="ck_release_deployments_decision",
        ),
        CheckConstraint(
            "(acceptance_decision = 'not_run' AND receipt_digest IS NULL)"
            " OR (acceptance_decision <> 'not_run' AND receipt_digest IS NOT NULL)",
            name="ck_release_deployments_receipt",
        ),
        CheckConstraint(
            "downtime_seconds IS NULL OR downtime_seconds >= 0",
            name="ck_release_deployments_downtime",
        ),
        Index("ix_release_deployments_release_time", "release_id", "deployed_at", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    release_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("releases.id", ondelete="CASCADE"),
        nullable=False,
    )
    project_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    deployment_key: Mapped[str] = mapped_column(String(64), nullable=False)
    environment: Mapped[str] = mapped_column(String(100), nullable=False)
    source_revision: Mapped[str] = mapped_column(String(64), nullable=False)
    deployed_at: Mapped[datetime] = mapped_column(UTCDateTime(), nullable=False)
    downtime_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    recovery_point_reference: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    acceptance_decision: Mapped[str] = mapped_column(String(20), nullable=False)
    receipt_digest: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    recorded_via: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime(),
        default=utc_now,
        nullable=False,
    )

    release: Mapped["Release"] = relationship("Release", back_populates="deployments")


RELEASE_HISTORY_KINDS = ("moved", "archived")


class ReleaseHistoryEntry(Base):
    """One recorded change to where a release lives or whether it is still eligible.

    The entry names the projects involved and who recorded it, so a moved or
    archived release can always be traced back to the decision.
    """

    __tablename__ = "release_history_entries"
    __table_args__ = (
        CheckConstraint("kind IN ('moved', 'archived')", name="ck_release_history_entries_kind"),
        Index("ix_release_history_entries_release_id", "release_id", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    release_id: Mapped[int] = mapped_column(
        ForeignKey("releases.id", ondelete="CASCADE"), nullable=False,
    )
    kind: Mapped[str] = mapped_column(String(32), nullable=False)
    # Project identities as they were when recorded; no foreign key so the
    # entry keeps naming a project that is later deleted.
    from_project_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    to_project_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    details: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    recorded_by_principal_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("principals.id", ondelete="SET NULL"), nullable=True,
    )
    recorded_by_actor_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("agent_actors.id", ondelete="SET NULL"), nullable=True,
    )
    source: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
