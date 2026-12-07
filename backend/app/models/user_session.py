from datetime import datetime
import secrets
from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import CheckConstraint, ForeignKey, Integer, String
from app.database import Base
from app.utils.time import UTCDateTime, utc_now

if TYPE_CHECKING:
    from app.models.identity import Principal
    from app.models.plan_share import PlanShare
    from app.models.project import ProjectUpdateEntry
    from app.models.saved_view import SavedView

class UserSession(Base):
    """Opaque browser identity with non-authoritative request audit metadata."""
    __tablename__ = "user_sessions"
    __table_args__ = (
        CheckConstraint("access IN ('full', 'observe')", name="ck_user_sessions_access"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    public_id: Mapped[str] = mapped_column(
        String(24),
        unique=True,
        index=True,
        default=lambda: secrets.token_hex(6),
    )
    principal_id: Mapped[int | None] = mapped_column(ForeignKey("principals.id", ondelete="RESTRICT"), index=True)
    csrf_token: Mapped[str | None] = mapped_column(String(128))
    # When the person signed in, or the observer was paired. Renewal keeps this
    # time, so the absolute renewal cap is measured from it.
    authenticated_at: Mapped[datetime | None] = mapped_column(UTCDateTime())
    # "observe" sessions only read; they are issued to paired background readers.
    access: Mapped[str] = mapped_column(String(16), nullable=False, default="full", server_default="full")
    # The name a paired reader gave itself, shown when approving and revoking it.
    client_label: Mapped[str | None] = mapped_column(String(80), nullable=True)
    principal: Mapped["Principal | None"] = relationship("Principal", lazy="selectin")
    # A trusted-local session's self-chosen person profile: a label for its own
    # queue, never a verified identity. Validated when chosen and when read.
    local_profile_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Sensitive admin writes are allowed from this session until this time: set by a
    # fresh re-authentication or a local admin code, never extended by use.
    elevated_until: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    # A trusted-local session whose operator proved access to the server machine
    # with a local admin code; it is a workspace admin for the rest of the session.
    local_admin_confirmed_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    session_token_hash: Mapped[str | None] = mapped_column(
        String(64),
        unique=True,
        index=True,
        nullable=True,
    )
    ip_address: Mapped[str] = mapped_column(String, index=True)
    user_agent: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now)
    last_seen_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utc_now, onupdate=utc_now)
    expires_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    saved_views: Mapped[list["SavedView"]] = relationship(
        "SavedView",
        back_populates="created_by_session",
    )
    project_updates: Mapped[list["ProjectUpdateEntry"]] = relationship(
        "ProjectUpdateEntry",
        back_populates="created_by_session",
    )
    plan_shares: Mapped[list["PlanShare"]] = relationship(
        "PlanShare",
        back_populates="created_by_session",
    )

    def __repr__(self) -> str:
        return f"<UserSession(public_id={self.public_id}, last_seen={self.last_seen_at})>"

    @property
    def display_name(self) -> str:
        """Return a privacy-safe stable label without exposing IP or token data."""
        principal = self.__dict__.get("principal")
        if principal is not None:
            return principal.display_name
        return f"Guest {self.public_id[-6:].upper()}"

    @property
    def authenticated(self) -> bool:
        return self.principal_id is not None

    @property
    def read_only(self) -> bool:
        """Anything but a full session is read-only, so an unknown level fails closed."""
        return self.access != "full"
