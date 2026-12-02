"""Iteration model."""
from datetime import date, timedelta
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.calendar import iteration_annual_calendars

if TYPE_CHECKING:
    from app.models.calendar import Calendar
    from app.models.plan_share import PlanShare
    from app.models.project import Project
    from app.models.team_member import TeamMember
    from app.models.task import Task


class Iteration(Base):
    """Development iteration (sprint) model."""
    __tablename__ = "iterations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    revision: Mapped[int] = mapped_column(Integer, default=1, server_default="1", nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    require_merged_prerequisites: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=false())
    prerequisite_repository: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    prerequisite_branch: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    closed_on: Mapped[date | None] = mapped_column(Date)
    released_hours: Mapped[float | None]

    @property
    def working_timezone(self) -> str:
        return self.project.timezone if self.project else self.calendar.timezone

    @property
    def capacity_end_date(self) -> date:
        """Last date on which this iteration can reserve capacity."""
        if self.closed_on is None:
            return self.end_date
        return min(self.end_date, self.closed_on - timedelta(days=1))

    # Manager email for notifications (optional)
    manager_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Foreign keys
    calendar_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("calendars.id"), nullable=False
    )
    project_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("projects.id", ondelete="SET NULL", use_alter=True),
        nullable=True,
        index=True,
    )

    # Relationships
    calendar: Mapped["Calendar"] = relationship("Calendar", back_populates="iterations")
    additional_calendars: Mapped[list["Calendar"]] = relationship(
        "Calendar", secondary=iteration_annual_calendars, lazy="selectin", order_by="Calendar.year",
    )
    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="iterations")
    team_members: Mapped[list["TeamMember"]] = relationship(
        "TeamMember", back_populates="iteration"  # No cascade delete - keep team members for reuse
    )
    tasks: Mapped[list["Task"]] = relationship(
        "Task", back_populates="iteration", cascade="all, delete-orphan"
    )
    plan_shares: Mapped[list["PlanShare"]] = relationship(
        "PlanShare",
        back_populates="iteration",
        cascade="all, delete-orphan",
    )
