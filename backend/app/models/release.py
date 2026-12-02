"""Release model for shipped-work tracking."""
from datetime import date, datetime
from enum import Enum
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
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
