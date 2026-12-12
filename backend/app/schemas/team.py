"""Team member schemas."""

from app.schemas.agent_team_setup import STABLE_KEY_PATTERN
from app.schemas.planning_inputs import PlanningInputRevisions, WorkingZone
from datetime import date, datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def _clean_optional_text(value: Optional[str]) -> Optional[str]:
    """Trim optional text values and normalize blanks to null."""
    if value is None:
        return None
    text = value.strip()
    return text or None


def _dedupe_keywords(values: list[Any]) -> list[str]:
    """Trim keyword strings and preserve first occurrence order."""
    result: list[str] = []
    for value in values or []:
        text = str(value).strip()
        if text and text not in result:
            result.append(text)
    return result


class TeamCleanupConfirmation(BaseModel):
    revision: str = Field(pattern=r"^[a-f0-9]{64}$")


class ModelCleanupDuplicate(BaseModel):
    remove: str
    keep: str


class ModelCleanupPreview(TeamCleanupConfirmation):
    disabled: list[str]
    duplicates: list[ModelCleanupDuplicate]
    bindings: int
    remaining: int
    blockers: list[str]


class BindingCleanupAgent(BaseModel):
    id: int
    name: str
    bindings: int


class BindingCleanupPreview(TeamCleanupConfirmation):
    agents: list[BindingCleanupAgent]
    bindings: int
    hidden_by_catalog: int
    live_work: bool


class AgentDeletionPreview(TeamCleanupConfirmation):
    task_events: int
    assignments: int
    action: Literal["delete", "archive", "blocked"]
    protected_reason: Literal["enabled", "profile", "work", "archived"] | None = None
    name: str
    bindings: int
    project_grants: int
    setup_members: int
    setup_receipts: int
    blockers: list[str]


class TeamCleanupPreview(TeamCleanupConfirmation):
    profiles: int
    agents: int
    people: int
    assignments: int
    runs: int


class VacationCreate(PlanningInputRevisions):
    """Schema for creating a vacation."""
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_date_range(self) -> "VacationCreate":
        """Reject an inverted vacation period."""
        if self.start_date > self.end_date:
            raise ValueError("start_date must be before or equal to end_date")
        return self


class VacationUpdate(PlanningInputRevisions):
    """Schema for partially updating a vacation period."""

    start_date: Optional[date] = None
    end_date: Optional[date] = None

    @field_validator("start_date", "end_date")
    @classmethod
    def reject_null_date(cls, value):
        if value is None:
            raise ValueError("Vacation dates cannot be null")
        return value


class VacationResponse(BaseModel):
    """Schema for vacation response."""
    id: int
    team_member_id: int
    start_date: date
    end_date: date

    class Config:
        from_attributes = True


class VacationImportError(BaseModel):
    """One vacation import row that could not be applied."""
    row: int
    message: str


class VacationImportRequest(BaseModel):
    """CSV text for bulk importing team vacations."""
    csv_text: str = Field(..., min_length=1)


class VacationImportResponse(BaseModel):
    """Summary of bulk vacation import results."""
    imported_count: int
    skipped_count: int
    errors: list[VacationImportError] = Field(default_factory=list)
    vacations: list[VacationResponse] = Field(default_factory=list)


class TeamMemberCreate(PlanningInputRevisions):
    """Schema for creating a team member."""
    name: str = Field(..., min_length=1, max_length=255)
    position: str = Field(..., min_length=1, max_length=255)
    email: Optional[str] = Field(default=None, max_length=255)
    agent_id: int | None = Field(default=None, gt=0, strict=True)
    profile_id: Optional[int] = None
    availability_percent: float = Field(default=100.0, ge=0, le=100)
    professionalism_coefficient: float = Field(default=1.0, ge=0.5, le=5.0)
    operational_utilization: float = Field(default=20.0, ge=0, le=100)


class TeamMemberUpdate(PlanningInputRevisions):
    """Schema for updating a team member."""
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    position: Optional[str] = Field(default=None, min_length=1, max_length=255)
    email: Optional[str] = Field(default=None, max_length=255)
    agent_id: int | None = Field(default=None, gt=0, strict=True)
    profile_id: Optional[int] = None
    availability_percent: Optional[float] = Field(default=None, ge=0, le=100)
    professionalism_coefficient: Optional[float] = Field(default=None, ge=0.5, le=5.0)
    operational_utilization: Optional[float] = Field(default=None, ge=0, le=100)


class TeamMemberProfileSkillCreate(PlanningInputRevisions):
    """Schema for creating a profile skill or weakness."""
    skill_key: str = Field(..., min_length=1, max_length=120)
    skill_name: str = Field(..., min_length=1, max_length=255)
    category: Optional[str] = Field(default=None, max_length=120)
    level: int = Field(default=3, ge=1, le=5)
    interest: int = Field(default=3, ge=1, le=5)
    is_weakness: bool = False
    keywords_json: list[str] = Field(default_factory=list)
    notes: Optional[str] = None

    @field_validator("skill_key", "skill_name", mode="after")
    @classmethod
    def trim_required_text(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("Text fields cannot be blank")
        return text

    @field_validator("category", "notes", mode="after")
    @classmethod
    def trim_optional_text(cls, value: Optional[str]) -> Optional[str]:
        return _clean_optional_text(value)

    @field_validator("keywords_json", mode="before")
    @classmethod
    def validate_keywords(cls, value: Any) -> list[str]:
        if value is None:
            return []
        if not isinstance(value, list):
            raise ValueError("keywords_json must be a list")
        return _dedupe_keywords(value)


class TeamMemberProfileSkillUpdate(PlanningInputRevisions):
    """Schema for updating a profile skill or weakness."""
    skill_key: Optional[str] = Field(default=None, min_length=1, max_length=120)
    skill_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    category: Optional[str] = Field(default=None, max_length=120)
    level: Optional[int] = Field(default=None, ge=1, le=5)
    interest: Optional[int] = Field(default=None, ge=1, le=5)
    is_weakness: Optional[bool] = None
    keywords_json: Optional[list[str]] = None
    notes: Optional[str] = None

    @field_validator("skill_key", "skill_name", mode="after")
    @classmethod
    def trim_required_text(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        text = value.strip()
        if not text:
            raise ValueError("Text fields cannot be blank")
        return text

    @field_validator("category", "notes", mode="after")
    @classmethod
    def trim_optional_text(cls, value: Optional[str]) -> Optional[str]:
        return _clean_optional_text(value)

    @field_validator("keywords_json", mode="before")
    @classmethod
    def validate_keywords(cls, value: Any) -> Optional[list[str]]:
        if value is None:
            return None
        if not isinstance(value, list):
            raise ValueError("keywords_json must be a list")
        return _dedupe_keywords(value)


class TeamMemberProfileSkillResponse(BaseModel):
    """Schema for profile skill responses."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    profile_id: int
    skill_key: str
    skill_name: str
    category: Optional[str] = None
    level: int
    interest: int
    is_weakness: bool
    keywords_json: list[str] = Field(default_factory=list)
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class TeamMemberProfileCreate(BaseModel):
    """Schema for creating a reusable team-member profile."""
    seed_key: Optional[str] = Field(default=None, max_length=120)
    display_name: str = Field(..., min_length=1, max_length=255)
    email: Optional[str] = Field(default=None, max_length=255)
    headline: Optional[str] = Field(default=None, max_length=255)
    summary: Optional[str] = None
    notes: Optional[str] = None
    automation_enabled: bool = True
    profile_kind: Literal["human", "agent", "hybrid"] = "human"
    assignment_modes: list[Literal["ownership", "execution", "verification", "design_handoff"]] = Field(
        default_factory=list
    )

    @field_validator("display_name", mode="after")
    @classmethod
    def trim_display_name(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("display_name cannot be blank")
        return text

    @field_validator("seed_key", "email", "headline", "summary", "notes", mode="after")
    @classmethod
    def trim_optional_text(cls, value: Optional[str]) -> Optional[str]:
        return _clean_optional_text(value)


class TeamMemberProfileUpdate(PlanningInputRevisions):
    """Schema for updating a reusable team-member profile."""
    display_name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    email: Optional[str] = Field(default=None, max_length=255)
    headline: Optional[str] = Field(default=None, max_length=255)
    summary: Optional[str] = None
    notes: Optional[str] = None
    automation_enabled: Optional[bool] = None
    profile_kind: Optional[Literal["human", "agent", "hybrid"]] = None
    assignment_modes: Optional[
        list[Literal["ownership", "execution", "verification", "design_handoff"]]
    ] = None

    @field_validator("display_name", mode="after")
    @classmethod
    def trim_display_name(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        text = value.strip()
        if not text:
            raise ValueError("display_name cannot be blank")
        return text

    @field_validator("email", "headline", "summary", "notes", mode="after")
    @classmethod
    def trim_optional_text(cls, value: Optional[str]) -> Optional[str]:
        return _clean_optional_text(value)


class TeamMemberProfileSeedKeyBind(BaseModel):
    """Operator request that binds a stable seed key to a profile that has none."""
    seed_key: str = Field(..., min_length=1, max_length=100, pattern=STABLE_KEY_PATTERN)
    reason: Optional[str] = Field(default=None, max_length=500)

    @field_validator("seed_key", "reason", mode="after")
    @classmethod
    def trim_text(cls, value: Optional[str]) -> Optional[str]:
        return _clean_optional_text(value)


class TeamMemberProfileResponse(BaseModel):
    """Schema for reusable team-member profile responses."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    seed_key: Optional[str] = None
    display_name: str
    email: Optional[str] = None
    headline: Optional[str] = None
    summary: Optional[str] = None
    notes: Optional[str] = None
    automation_enabled: bool
    profile_kind: str = "human"
    assignment_modes: list[str] = Field(default_factory=list)
    skills: list[TeamMemberProfileSkillResponse] = Field(default_factory=list)
    merged_into_profile_id: Optional[int] = Field(
        default=None,
        description="Set on a merged profile: the profile it was merged into. A merged profile takes no new work or links.",
    )
    merged_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class TeamMemberProfileMergeConflict(BaseModel):
    """One finding of a merge preview. A blocking finding must be resolved before the merge applies."""
    code: str
    blocking: bool
    message: str
    iteration_id: Optional[int] = None
    iteration_name: Optional[str] = None
    row_ids: list[int] = Field(default_factory=list)
    details: dict[str, Any] = Field(default_factory=dict)


class TeamMemberProfileMergeRow(BaseModel):
    """A capacity row of the merged profile; it moves to the surviving profile with its vacations and adjustments."""
    id: int
    iteration_id: Optional[int] = None
    iteration_name: Optional[str] = None
    name: str
    availability_percent: float
    vacations: int = 0
    adjustments: int = 0


class TeamMemberProfileMergeActor(BaseModel):
    """An agent actor of the merged profile; it moves with its model bindings, quota account and assignments."""
    id: int
    name: str
    display_name: str
    role: str
    enabled: bool
    models: list[str] = Field(default_factory=list)
    supplier_account_id: Optional[int] = None
    live_assignments: int = 0


class TeamMemberProfileMergeTask(BaseModel):
    """A task that refers to the merged profile: as its owner, or through a moving capacity row."""
    id: int
    title: str
    status: str
    iteration_id: Optional[int] = None
    references: list[Literal["owner", "assignee", "reviewer"]] = Field(default_factory=list)


class TeamMemberProfileMergePreview(BaseModel):
    """Everything a merge would move, every conflict it finds, and the revisions to apply it at."""
    survivor_profile_id: int
    survivor_name: str
    source_profile_id: int
    source_name: str
    can_apply: bool
    conflicts: list[TeamMemberProfileMergeConflict] = Field(default_factory=list)
    rows: list[TeamMemberProfileMergeRow] = Field(default_factory=list)
    actors: list[TeamMemberProfileMergeActor] = Field(default_factory=list)
    tasks: list[TeamMemberProfileMergeTask] = Field(default_factory=list)
    tasks_total: int = 0
    tasks_truncated: bool = False
    owned_project_ids: list[int] = Field(default_factory=list)
    owned_initiative_ids: list[int] = Field(default_factory=list)
    absences: int = 0
    skills_added: list[str] = Field(default_factory=list)
    skills_kept_on_merged_profile: list[str] = Field(default_factory=list)
    assignment_modes_added: list[str] = Field(default_factory=list)
    models_after: list[str] = Field(default_factory=list)
    models_added: list[str] = Field(default_factory=list)
    seed_key_moves: Optional[str] = None
    merged_profiles_repointed: list[int] = Field(default_factory=list)
    expected_revisions: dict[int, int] = Field(default_factory=dict)
    preview_digest: str


class TeamMemberProfileMerge(PlanningInputRevisions):
    """Operator request that merges a duplicate profile into this one, as previewed."""
    source_profile_id: int = Field(..., gt=0)
    preview_digest: str = Field(..., min_length=16, max_length=128)
    reason: str = Field(..., min_length=1, max_length=500)

    @field_validator("reason", mode="after")
    @classmethod
    def trim_reason(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("reason cannot be blank")
        return text


class TeamMemberProfileMergeResult(BaseModel):
    """The surviving profile after a merge, the tombstone left behind and the audit record."""
    survivor: TeamMemberProfileResponse
    merged_profile_id: int
    audit_id: int
    preview: TeamMemberProfileMergePreview


class TeamMemberProfileCompact(BaseModel):
    """Compact profile data embedded in team-member responses.

    A reader who may read the team row but not the profile itself gets the id, display name,
    kind, automation flag, assignment modes and agent_connected; email, headline and skills
    are then null or empty.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    display_name: str
    email: Optional[str] = None
    headline: Optional[str] = None
    automation_enabled: bool
    profile_kind: str = "human"
    assignment_modes: list[str] = Field(default_factory=list)
    skills: list[TeamMemberProfileSkillResponse] = Field(default_factory=list)
    agent_connected: bool = Field(
        default=False,
        description="True when an enabled agent is bound to this profile. Read-only; names no agent.",
    )


class TeamMemberResponse(BaseModel):
    """Schema for team member response."""
    id: int
    iteration_id: Optional[int] = None
    profile_id: Optional[int] = None
    name: str
    position: str
    email: Optional[str] = None
    availability_percent: float
    professionalism_coefficient: float
    operational_utilization: float
    profile: Optional[TeamMemberProfileCompact] = None
    vacations: list[VacationResponse] = []

    class Config:
        from_attributes = True

    @model_validator(mode="wrap")
    @classmethod
    def _assignee_profile_for_every_reader(cls, data: Any, handler):
        """Embed the reader-safe profile part when the reader cannot read the whole profile."""
        response = handler(data)
        if response.profile is None:
            response.profile = getattr(data, "assignee_profile", None)
        return response


class TeamMemberOptionResponse(BaseModel):
    """Compact team-member identity for owner and assignee selectors."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    iteration_id: Optional[int] = None
    iteration_name: Optional[str] = None
    name: str
    position: str
    email: Optional[str] = None


class MemberCapacity(BaseModel):
    """Capacity calculation for a team member."""
    team_member_id: int
    working_days: int
    vacation_days: int
    available_days: float
    effective_days: float
    adjusted_days: float
    hours: float
    calendar_source: str = "legacy_allocation"
    calendar_uncertain: bool = False
    outside_calendar_year: bool = False
    missing_calendar_years: list[int] = Field(default_factory=list)
    timezone: str | None = None


class MemberWorkload(BaseModel):
    """Workload information for a team member."""
    missing_calendar_years: list[int] = Field(default_factory=list, exclude_if=lambda rows: not rows)
    calendar_uncertain: bool = Field(default=False, exclude_if=lambda value: not value)
    team_member_id: int
    name: str
    capacity_days: float
    allocated_days: float
    free_days: float  # Can be negative
    workload_status: Literal["green", "yellow", "red"]
    workload_percent: float
    # Hours are the unit people compare in; one day is nominal_day_hours on the member's calendar.
    capacity_hours: float = 0.0
    allocated_hours: float = 0.0
    free_hours: float = 0.0
    nominal_day_hours: float = 8.0


class TeamImportRequest(PlanningInputRevisions):
    """Request for importing team members from text."""
    text: str
    profile_ids: list[int] | None = Field(default=None, max_length=500)
    agent_ids: list[int | None] | None = Field(default=None, max_length=500)


class TeamImportResponse(BaseModel):
    """Response for team import."""
    imported_count: int
    members: list[TeamMemberResponse]


class AssigneeRecommendationResponse(BaseModel):
    """Explainable candidate score for assigning a task or triage item."""
    team_member_id: int
    name: str
    position: str
    profile_id: Optional[int] = None
    score: float
    confidence: float
    matched_skills: list[str] = Field(default_factory=list)
    weakness_matches: list[str] = Field(default_factory=list)
    workload_warnings: list[str] = Field(default_factory=list)
    rationale: str


class CapacityAdjustmentItem(BaseModel):
    """One dated replacement of a capacity row's availability percentage."""

    start_date: date
    end_date: date
    availability_percent: float = Field(ge=0, le=100)
    reason: Optional[str] = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def validate_date_range(self) -> "CapacityAdjustmentItem":
        if self.start_date > self.end_date:
            raise ValueError("start_date must be before or equal to end_date")
        if (self.end_date - self.start_date).days > 365:
            raise ValueError("An adjustment covers at most 366 days")
        self.reason = _clean_optional_text(self.reason)
        return self


class CapacityAdjustmentCommand(PlanningInputRevisions):
    """Record and withdraw dated adjustments on one capacity row in one command."""

    adjustments: list[CapacityAdjustmentItem] = Field(default_factory=list, max_length=50)
    withdraw_adjustment_ids: list[int] = Field(default_factory=list, max_length=50)
    reason: str = Field(min_length=1, max_length=1000)

    @model_validator(mode="after")
    def validate_change(self) -> "CapacityAdjustmentCommand":
        self.reason = self.reason.strip()
        if not self.reason:
            raise ValueError("Give a reason for the adjustment")
        if not self.adjustments and not self.withdraw_adjustment_ids:
            raise ValueError("Record or withdraw at least one adjustment")
        if any(value < 1 for value in self.withdraw_adjustment_ids):
            raise ValueError("Use positive adjustment IDs")
        if len(set(self.withdraw_adjustment_ids)) != len(self.withdraw_adjustment_ids):
            raise ValueError("Name each withdrawn adjustment once")
        return self


class CapacityAdjustmentResponse(BaseModel):
    """A recorded or withdrawn dated adjustment, with who recorded it."""

    id: Optional[int] = None
    team_member_id: int
    start_date: date
    end_date: date
    availability_percent: float
    base_availability_percent: float
    reason: str
    group_token: Optional[str] = None
    created_by_principal_id: Optional[int] = None
    created_at: Optional[datetime] = None
    withdrawn_at: Optional[datetime] = None
    withdrawn_by_principal_id: Optional[int] = None
    withdrawal_reason: Optional[str] = None
    withdrawn_group_token: Optional[str] = None
    active: bool = True

    model_config = ConfigDict(from_attributes=True)


class TeamMemberDetailResponse(TeamMemberResponse):
    """A capacity row with its active dated adjustments."""

    active_adjustments: list[CapacityAdjustmentResponse] = Field(default_factory=list, description=(
        "Dated adjustments not withdrawn, in date order. Each replaces availability_percent on its dates; "
        "a date without one keeps the row's own percentage."))


class EffectiveCapacityDay(BaseModel):
    """One date of this row and of every row sharing its person, before and after the change."""

    date: date
    availability_percent_before: float
    availability_percent_after: float
    row_hours_before: Optional[float] = None
    row_hours_after: Optional[float] = None
    available_hours: Optional[float] = None
    allocated_hours_before: Optional[float] = None
    allocated_hours_after: Optional[float] = None
    overallocated_hours_before: Optional[float] = None
    overallocated_hours_after: Optional[float] = None


class CapacityAdjustmentResult(BaseModel):
    """Effective capacity for the changed dates and the adjustments the command records."""

    applied: bool
    member_id: int
    iteration_id: int
    profile_id: Optional[int] = None
    group_token: Optional[str] = None
    created: list[CapacityAdjustmentResponse]
    withdrawn: list[CapacityAdjustmentResponse]
    active_adjustments: list[CapacityAdjustmentResponse]
    reduced_dates: list[date]
    effective_capacity: list[EffectiveCapacityDay]
    observed_revisions: dict[int, int]
    resulting_revisions: dict[int, int] = Field(default_factory=dict)
    planning_revision: Optional[int] = None
    formula: str = (
        "row hours = person calendar hours after absence × the row's percentage on that date; "
        "allocated = the sum of row hours over every row of the same person"
    )


class CapacityTransferSource(BaseModel):
    """A capacity row that lends part of its availability percentage."""

    member_id: int = Field(ge=1)
    transferred_percent: float = Field(gt=0, le=100)


class CapacityTransferCommand(PlanningInputRevisions):
    """Lend availability from one or more rows to a row of the same person for a bounded date range.

    Each source row counts its own percentage minus ``transferred_percent`` on each
    date from ``start_date`` through ``end_date``; the target row counts its own
    percentage plus the sum of the lent percentages. Every other date keeps each
    row's own percentage, so the shares return after ``end_date`` on their own.
    """

    target_member_id: int = Field(ge=1)
    sources: list[CapacityTransferSource] = Field(min_length=1, max_length=20)
    start_date: date
    end_date: date
    reason: str = Field(min_length=1, max_length=1000)

    @model_validator(mode="after")
    def validate_transfer(self) -> "CapacityTransferCommand":
        self.reason = self.reason.strip()
        if not self.reason:
            raise ValueError("Give a reason for the transfer")
        if self.start_date > self.end_date:
            raise ValueError("start_date must be before or equal to end_date")
        if (self.end_date - self.start_date).days > 365:
            raise ValueError("A transfer covers at most 366 days")
        members = [source.member_id for source in self.sources]
        if len(set(members)) != len(members):
            raise ValueError("Name each source row once")
        if self.target_member_id in members:
            raise ValueError("A row cannot lend capacity to itself")
        return self


class CapacityTransferWithdrawal(PlanningInputRevisions):
    """Return the lent capacity of every row of one transfer together."""

    reason: str = Field(min_length=1, max_length=1000)

    @model_validator(mode="after")
    def validate_reason(self) -> "CapacityTransferWithdrawal":
        self.reason = self.reason.strip()
        if not self.reason:
            raise ValueError("Give a reason for returning the capacity")
        return self


class CapacityTransferDay(BaseModel):
    """One date of one row of a transfer, before and after the command."""

    date: date
    availability_percent_before: float
    availability_percent_after: float
    row_hours_before: Optional[float] = None
    row_hours_after: Optional[float] = None


class CapacityTransferSide(BaseModel):
    """One row of a transfer: the target that receives or a source that lends."""

    role: Literal["target", "source"]
    member_id: int
    iteration_id: Optional[int] = None
    project_id: Optional[int] = None
    base_availability_percent: float
    transferred_percent: float
    availability_percent: float
    adjustment: Optional[CapacityAdjustmentResponse] = None
    retained: Optional[CapacityAdjustmentResponse] = None
    effective_capacity: list[CapacityTransferDay] = Field(default_factory=list)


class PersonCapacityDay(BaseModel):
    """The person's totals over every row of the same profile on one date."""

    date: date
    available_hours: Optional[float] = None
    allocated_hours_before: Optional[float] = None
    allocated_hours_after: Optional[float] = None
    overallocated_hours_before: Optional[float] = None
    overallocated_hours_after: Optional[float] = None


class CapacityTransferResult(BaseModel):
    """Effective capacity of every row of a transfer, and the adjustments the command records or withdraws."""

    applied: bool
    action: Literal["transfer", "withdrawal"]
    group_token: Optional[str] = None
    withdrawal_group_token: Optional[str] = None
    profile_id: Optional[int] = None
    start_date: date
    end_date: date
    returns_on: date
    restored_from: Optional[date] = None
    reason: str
    target: CapacityTransferSide
    sources: list[CapacityTransferSide]
    person_capacity: list[PersonCapacityDay] = Field(default_factory=list)
    observed_revisions: dict[int, int]
    resulting_revisions: dict[int, int] = Field(default_factory=dict)
    planning_revision: Optional[int] = None
    formula: str = (
        "source percentage = its own percentage - the lent percentage; target percentage = its own "
        "percentage + the sum of lent percentages, on each date of the transfer only; "
        "row hours = person calendar hours after absence × the row's percentage on that date"
    )


class CapacityTransferRecord(BaseModel):
    """A recorded transfer: every row it changes and whether it is still active."""

    group_token: str
    active: bool
    profile_id: Optional[int] = None
    start_date: date
    end_date: date
    returns_on: date
    reason: str
    created_by_principal_id: Optional[int] = None
    created_at: Optional[datetime] = None
    withdrawn_at: Optional[datetime] = None
    withdrawal_reason: Optional[str] = None
    withdrawn_group_token: Optional[str] = None
    target: CapacityTransferSide
    sources: list[CapacityTransferSide]
