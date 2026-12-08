"""Team member model."""
from datetime import date, datetime
from uuid import uuid4
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import Boolean, CheckConstraint, Date, Float, ForeignKey, Index, Integer, JSON, String, Text, UniqueConstraint, select
from sqlalchemy.orm import Mapped, column_property, mapped_column, relationship

from app.database import Base
from app.utils.time import UTCDateTime, utc_now

if TYPE_CHECKING:
    from app.models.agent import AgentActor
    from app.models.iteration import Iteration
    from app.models.project import Initiative, Project
    from app.models.task import Task


class TeamMember(Base):
    """Team member model with availability and capacity settings."""
    __tablename__ = "team_members"
    __table_args__ = (UniqueConstraint("allocation_token", name="uq_team_members_allocation_token"), {"sqlite_autoincrement": True})

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    allocation_token: Mapped[str] = mapped_column(String(36), nullable=False, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    position: Mapped[str] = mapped_column(String(255), nullable=False)

    # Email for notifications (optional)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Availability settings
    availability_percent: Mapped[float] = mapped_column(Float, default=100.0)
    professionalism_coefficient: Mapped[float] = mapped_column(Float, default=1.0)
    operational_utilization: Mapped[float] = mapped_column(Float, default=20.0)

    # Foreign keys - nullable to allow team member reuse across iterations
    iteration_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("iterations.id", ondelete="SET NULL"), nullable=True
    )
    profile_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("team_member_profiles.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Relationships
    iteration: Mapped["Iteration | None"] = relationship("Iteration", back_populates="team_members")
    profile: Mapped["TeamMemberProfile | None"] = relationship(
        "TeamMemberProfile",
        back_populates="team_members",
    )
    vacations: Mapped[list["Vacation"]] = relationship(
        "Vacation", back_populates="team_member", cascade="all, delete-orphan"
    )
    tasks: Mapped[list["Task"]] = relationship("Task", back_populates="assignee")
    owned_projects: Mapped[list["Project"]] = relationship(
        "Project", back_populates="owner"
    )
    owned_initiatives: Mapped[list["Initiative"]] = relationship(
        "Initiative", back_populates="owner"
    )

    @property
    def iteration_name(self) -> str | None:
        """Return the iteration display name for compact owner selectors."""
        return self.iteration.name if self.iteration else None


class TeamMemberProfile(Base):
    """Reusable person profile for durable capability and preference metadata."""
    __tablename__ = "team_member_profiles"
    __table_args__ = (
        Index("ix_team_member_profiles_display_name", "display_name"),
        Index("ix_team_member_profiles_email", "email"),
        Index("ix_team_member_profiles_automation_enabled", "automation_enabled"),
        UniqueConstraint("profile_token", name="uq_team_member_profiles_profile_token"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profile_token: Mapped[str] = mapped_column(String(36), nullable=False, default=lambda: str(uuid4()))
    seed_key: Mapped[Optional[str]] = mapped_column(
        String(120), nullable=True, unique=True, index=True
    )
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    headline: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    automation_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    profile_kind: Mapped[str] = mapped_column(String(30), default="human", nullable=False)
    assignment_modes: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    # Set when an operator merged this profile into another. The profile then stays as a
    # tombstone, so every reference to it still resolves, and takes no new work or links.
    merged_into_profile_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        # No ON DELETE action: the profile it points to cannot be deleted while the tombstone exists.
        ForeignKey(
            "team_member_profiles.id",
            name="fk_team_member_profiles_merged_into_profile_id",
        ),
        nullable=True,
        index=True,
    )
    merged_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime(), nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False
    )

    skills: Mapped[list["TeamMemberProfileSkill"]] = relationship(
        "TeamMemberProfileSkill",
        back_populates="profile",
        cascade="all, delete-orphan",
        order_by="TeamMemberProfileSkill.category, TeamMemberProfileSkill.skill_name, TeamMemberProfileSkill.id",
    )
    team_members: Mapped[list["TeamMember"]] = relationship(
        "TeamMember",
        back_populates="profile",
        passive_deletes=True,
    )
    agent_actors: Mapped[list["AgentActor"]] = relationship(
        "AgentActor",
        back_populates="profile",
        passive_deletes=True,
    )
    owned_projects: Mapped[list["Project"]] = relationship(
        "Project",
        back_populates="owner_profile",
        passive_deletes=True,
    )
    owned_initiatives: Mapped[list["Initiative"]] = relationship(
        "Initiative",
        back_populates="owner_profile",
        passive_deletes=True,
    )


class TeamMemberProfileSkill(Base):
    """Structured skill or weakness attached to a reusable team-member profile."""
    __tablename__ = "team_member_profile_skills"
    __table_args__ = (
        CheckConstraint("level >= 1 AND level <= 5", name="ck_team_member_profile_skills_level"),
        CheckConstraint("interest >= 1 AND interest <= 5", name="ck_team_member_profile_skills_interest"),
        Index("ix_team_member_profile_skills_profile_id", "profile_id"),
        Index("ix_team_member_profile_skills_skill_key", "skill_key"),
        Index("ix_team_member_profile_skills_category", "category"),
        Index("ix_team_member_profile_skills_is_weakness", "is_weakness"),
        UniqueConstraint(
            "profile_id",
            "skill_key",
            name="uq_team_member_profile_skills_profile_skill_key",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profile_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("team_member_profiles.id", ondelete="CASCADE"),
        nullable=False,
    )
    skill_key: Mapped[str] = mapped_column(String(120), nullable=False)
    skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    level: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    interest: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    is_weakness: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    keywords_json: Mapped[list[Any]] = mapped_column(JSON, default=list, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        UTCDateTime(), default=utc_now, onupdate=utc_now, nullable=False
    )

    profile: Mapped["TeamMemberProfile"] = relationship(
        "TeamMemberProfile",
        back_populates="skills",
    )


class Vacation(Base):
    """Vacation period for a team member."""
    __tablename__ = "vacations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)

    # Foreign keys
    team_member_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("team_members.id"), nullable=False
    )

    profile_absence_id: Mapped[int | None] = mapped_column(
        ForeignKey("profile_absences.id", ondelete="RESTRICT"), nullable=True, index=True
    )

    # Relationships
    team_member: Mapped["TeamMember"] = relationship("TeamMember", back_populates="vacations")


class TeamMemberCapacityAdjustment(Base):
    """A dated replacement of one capacity row's availability percentage.

    On each date from ``start_date`` through ``end_date`` the row counts
    ``availability_percent`` instead of its own percentage; every other date keeps
    the row's percentage. Rows are never edited: a change withdraws an adjustment
    and records a new one, so the prior value and who changed it stay readable.
    Adjustments recorded by one command share ``group_token`` (for example both
    rows of a capacity transfer).
    """
    __tablename__ = "team_member_capacity_adjustments"
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="ck_team_member_capacity_adjustments_dates"),
        CheckConstraint(
            "availability_percent >= 0 AND availability_percent <= 100",
            name="ck_team_member_capacity_adjustments_percent",
        ),
        Index("ix_team_member_capacity_adjustments_member_dates", "team_member_id", "start_date", "end_date"),
        Index("ix_team_member_capacity_adjustments_group_token", "group_token"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    team_member_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("team_members.id", ondelete="CASCADE"), nullable=False
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    availability_percent: Mapped[float] = mapped_column(Float, nullable=False)
    # The row's own percentage when the adjustment was recorded.
    base_availability_percent: Mapped[float] = mapped_column(Float, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    group_token: Mapped[str] = mapped_column(String(36), nullable=False)
    created_by_principal_id: Mapped[int | None] = mapped_column(
        ForeignKey("principals.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, nullable=False)
    withdrawn_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    withdrawn_by_principal_id: Mapped[int | None] = mapped_column(
        ForeignKey("principals.id", ondelete="SET NULL"), nullable=True
    )
    withdrawal_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    withdrawn_group_token: Mapped[str | None] = mapped_column(String(36), nullable=True)


# The kind of the row's profile, read with the row. A task names its assignee by this row, and
# every reader of the task needs to know whether that assignee is an agent, including readers
# who may not read the profile itself. The subquery reads the profile table directly so that
# only this one column is read; it carries no personal profile details.
_profiles = TeamMemberProfile.__table__
TeamMember.assignee_kind = column_property(
    select(_profiles.c.profile_kind)
    .where(_profiles.c.id == TeamMember.__table__.c.profile_id)
    .correlate_except(_profiles)
    .scalar_subquery()
)
