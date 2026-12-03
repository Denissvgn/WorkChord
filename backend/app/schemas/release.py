"""Release schemas."""

from app.schemas.work_metrics import WorkMetricSummary
from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ReleaseStatus(str, Enum):
    """Release lifecycle independent of task status."""

    PLANNED = "planned"
    BUILDING = "building"
    SHIPPED = "shipped"
    CANCELED = "canceled"


class ReleaseTaskSummary(BaseModel):
    """Compact task identity embedded in release responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    status: str
    # The stored status, or canceled / superseded for withdrawn work (which keeps its old stored status).
    displayed_state: Optional[str] = None
    project_id: Optional[int] = None


class ReleaseCreate(BaseModel):
    """Schema for creating a release."""

    model_config = ConfigDict(extra="forbid")

    project_id: int
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: ReleaseStatus = ReleaseStatus.PLANNED
    target_date: Optional[date] = None
    shipped_at: Optional[datetime] = None
    version: Optional[str] = Field(default=None, max_length=100)
    environment: Optional[str] = Field(default=None, max_length=100)
    task_ids: list[int] = Field(default_factory=list)


class ReleaseCreateRequest(BaseModel):
    """API request for creating a project-scoped release."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: ReleaseStatus = ReleaseStatus.PLANNED
    target_date: Optional[date] = None
    shipped_at: Optional[datetime] = None
    version: Optional[str] = Field(default=None, max_length=100)
    environment: Optional[str] = Field(default=None, max_length=100)
    task_ids: list[int] = Field(default_factory=list)


class ReleaseUpdate(BaseModel):
    """Schema for updating a release."""

    model_config = ConfigDict(extra="forbid")

    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[ReleaseStatus] = None
    target_date: Optional[date] = None
    shipped_at: Optional[datetime] = None
    version: Optional[str] = Field(default=None, max_length=100)
    environment: Optional[str] = Field(default=None, max_length=100)
    task_ids: Optional[list[int]] = None


class ReleaseUpdateRequest(ReleaseUpdate):
    """API request for partially updating a release."""


class ReleaseHistoryEntryResponse(BaseModel):
    """One recorded move or archive of a release."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    kind: str
    from_project_id: Optional[int] = None
    to_project_id: Optional[int] = None
    reason: Optional[str] = None
    details: dict = Field(default_factory=dict)
    recorded_by_principal_id: Optional[int] = None
    recorded_by_actor_id: Optional[int] = None
    source: Optional[str] = None
    created_at: datetime


class ReleaseMoveRequest(BaseModel):
    """Move one release, with its ID and history, to another project."""

    model_config = ConfigDict(extra="forbid")

    target_project_id: int = Field(..., ge=1)
    # The project the caller saw the release in; a release moved meanwhile is refused.
    expected_project_id: Optional[int] = Field(default=None, ge=1)
    # Linked tasks the caller deliberately unlinks because they cannot follow the release.
    unlink_task_ids: list[int] = Field(default_factory=list, max_length=500)
    reason: Optional[str] = Field(default=None, max_length=2000)


class ReleaseArchiveRequest(BaseModel):
    """Archive a historical release, keeping its links and history."""

    model_config = ConfigDict(extra="forbid")

    reason: str = Field(..., min_length=1, max_length=2000)
    superseded_by_release_id: Optional[int] = Field(default=None, ge=1)


class ReleaseMoveIncompatibleTask(BaseModel):
    """A linked task that cannot stay linked once the release moves."""

    id: int
    title: str
    project_id: Optional[int] = None


class ReleaseMoveCheckResponse(BaseModel):
    """What a move would do, and every reason it would be refused, before anything changes."""

    release_id: int
    source_project_id: int
    target_project_id: int
    can_move: bool
    authorized: bool
    refusals: list[dict] = Field(default_factory=list)
    incompatible_tasks: list[ReleaseMoveIncompatibleTask] = Field(default_factory=list)
    # Linked tasks in another project that the caller cannot read are counted, never named.
    hidden_incompatible_task_count: int = 0
    conflicting_release_ids: list[int] = Field(default_factory=list)


class ReleaseResponse(WorkMetricSummary):
    """Schema for release responses."""
    total_tasks: int = 0
    completed_tasks: int = 0
    overdue_tasks: int = 0
    target_overflow_tasks: int = 0


    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    name: str
    description: Optional[str] = None
    status: str
    target_date: Optional[date] = None
    shipped_at: Optional[datetime] = None
    version: Optional[str] = None
    environment: Optional[str] = None
    task_ids: list[int] = Field(default_factory=list)
    tasks: list[ReleaseTaskSummary] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    archived_at: Optional[datetime] = None
    archive_reason: Optional[str] = None
    archived_by_principal_id: Optional[int] = None
    superseded_by_release_id: Optional[int] = None
    # Eligible releases are the ones automation may select by project and version.
    is_eligible: bool = True
    history: list[ReleaseHistoryEntryResponse] = Field(default_factory=list)
