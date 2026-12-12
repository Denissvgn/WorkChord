"""Reusable rosters independent of credentials and runtime topology."""
from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, JSON, String, UniqueConstraint, false
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils.time import UTCDateTime, utc_now


class OperatingTeam(Base):
    __tablename__ = "operating_teams"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    version: Mapped[int] = mapped_column(server_default="1")
    archived: Mapped[bool] = mapped_column(server_default=false())


class OperatingTeamMember(Base):
    __tablename__ = "operating_team_members"
    __table_args__ = (
        CheckConstraint("(person_id IS NULL) <> (agent_id IS NULL)", name="ck_operating_member_kind"),
        UniqueConstraint("team_id", "person_id", name="uq_operating_team_person"),
        UniqueConstraint("team_id", "agent_id", name="uq_operating_team_agent"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("operating_teams.id", ondelete="RESTRICT"))
    person_id: Mapped[int | None] = mapped_column(ForeignKey("team_member_profiles.id", ondelete="RESTRICT"), index=True)
    agent_id: Mapped[int | None] = mapped_column(ForeignKey("agent_actors.id", ondelete="RESTRICT"), index=True)


class OperatingTeamEvent(Base):
    __tablename__ = "operating_team_events"
    __table_args__ = (UniqueConstraint("team_id", "version", name="uq_operating_event_version"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    team_id: Mapped[int | None] = mapped_column(ForeignKey("operating_teams.id", ondelete="RESTRICT"))
    version: Mapped[int]
    principal_id: Mapped[int | None]
    actor_id: Mapped[int | None]
    correlation_id: Mapped[str] = mapped_column(String(255))
    reason: Mapped[str | None] = mapped_column(String(1024))
    snapshot: Mapped[dict] = mapped_column(JSON)
    usable: Mapped[bool]
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)
