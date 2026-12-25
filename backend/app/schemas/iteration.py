"""Iteration schemas."""

from app.schemas.planning_inputs import PlanningInputRevisions, WorkingZone
from app.schemas.supplier_quota import QuotaUtilization, SupplierQuotaIssue
from app.schemas.task_approval import OwnerApprovalWait

from app.schemas.work_metrics import WorkMetricSummary
from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator


class IterationCreatePolicy(BaseModel):
    """Proposed delivery policy for a read-only preview."""
    require_merged_prerequisites: bool
    prerequisite_repository: Optional[str] = Field(default=None, max_length=255)
    prerequisite_branch: Optional[str] = Field(default=None, max_length=255)


class IterationCreate(BaseModel):
    """Schema for creating an iteration."""
    name: str = Field(..., min_length=1, max_length=255)
    calendar_id: Optional[int] = None
    additional_calendar_ids: list[int] = Field(default_factory=list, max_length=100)
    project_id: Optional[int] = None
    start_date: date
    end_date: date
    manager_email: Optional[str] = Field(default=None, max_length=255)
    require_merged_prerequisites: bool = False
    prerequisite_repository: Optional[str] = Field(default=None, max_length=255)
    prerequisite_branch: Optional[str] = Field(default=None, max_length=255)


class IterationUpdate(PlanningInputRevisions):
    """Schema for updating an iteration."""
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    calendar_id: Optional[int] = None
    additional_calendar_ids: list[int] | None = Field(default=None, max_length=100)
    project_id: Optional[int] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    manager_email: Optional[str] = Field(default=None, max_length=255)
    require_merged_prerequisites: Optional[bool] = None
    prerequisite_repository: Optional[str] = Field(default=None, max_length=255)
    prerequisite_branch: Optional[str] = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_merge_policy(self):
        if "require_merged_prerequisites" in self.model_fields_set and self.require_merged_prerequisites is None:
            raise ValueError("require_merged_prerequisites cannot be null")
        policy = {"require_merged_prerequisites", "prerequisite_repository", "prerequisite_branch"}
        fields = self.model_fields_set - {"expected_revisions"}
        if fields & policy and fields - policy:
            raise ValueError("Update prerequisite policy separately from scheduling fields")
        return self


class IterationSeriesStop(BaseModel):
    """Stop rule for generating a back-to-back iteration series."""
    mode: Literal["count", "until_date"]
    count: Optional[int] = Field(default=None, ge=1, le=100)
    until_date: Optional[date] = None

    @model_validator(mode="after")
    def validate_stop_rule(self) -> "IterationSeriesStop":
        """Ensure the stop rule carries the field required by its mode."""
        if self.mode == "count" and self.count is None:
            raise ValueError("count is required when mode is 'count'")
        if self.mode == "until_date" and self.until_date is None:
            raise ValueError("until_date is required when mode is 'until_date'")
        return self


class IterationSeriesCreate(BaseModel):
    """Schema for creating multiple back-to-back iterations."""
    base_name: str = Field(..., min_length=1, max_length=255)
    calendar_id: Optional[int] = None
    additional_calendar_ids: list[int] = Field(default_factory=list, max_length=100)
    project_id: Optional[int] = None
    start_date: date
    duration_days: int = Field(default=14, ge=1, le=366)
    stop: IterationSeriesStop
    manager_email: Optional[str] = Field(default=None, max_length=255)


class IterationProjectSummary(BaseModel):
    """Compact project identity embedded in iteration responses."""
    id: int
    name: str
    status: str
    health: str

    class Config:
        from_attributes = True


class IterationResponse(BaseModel):
    nominal_day_hours: float = 8
    """Schema for iteration response."""
    revision: int = 1
    closed_on: date | None = None

    id: int
    name: str
    calendar_id: int
    additional_calendar_ids: list[int] = Field(default_factory=list)
    missing_calendar_years: list[int] = Field(default_factory=list)
    project_id: Optional[int] = None
    project: Optional[IterationProjectSummary] = None
    start_date: date
    end_date: date
    manager_email: Optional[str] = None
    require_merged_prerequisites: bool = False
    prerequisite_repository: Optional[str] = None
    prerequisite_branch: Optional[str] = None
    working_days: int = 0  # Computed field
    released_hours: float | None = Field(default=None, description=(
        "Released hours recorded when the iteration closed, the same value the closure read reports. Null while "
        "the iteration is open; null on a closed iteration means the value is unknown, never 0."))

    class Config:
        from_attributes = True


class IterationSeriesResponse(BaseModel):
    """Response returned after creating an iteration series."""
    iterations: list[IterationResponse]


class IterationSummary(WorkMetricSummary):
    """Summary statistics for an iteration."""
    missing_calendar_years: list[int] = Field(default_factory=list)
    id: int
    name: str
    project_id: Optional[int] = None
    project: Optional[IterationProjectSummary] = None
    start_date: date
    end_date: date
    working_days: int
    total_tasks: int
    completed_tasks: int
    total_effort_days: float
    team_capacity_days: float
    overdue_tasks_count: int
    # What "are we on track for the end date?" needs, from the same leaf aggregate.
    status_counts: dict[str, int] = Field(default_factory=dict)
    blocked_tasks: int = 0
    remaining_effort_days: float = 0.0
    scheduled_finish: Optional[date] = None
    remaining_working_days: Optional[int] = None


class PlanCheckpoint(BaseModel):
    """One of the six plan checkpoints, in the order people and the PM work them."""
    id: Literal["iteration", "team", "work", "blockers", "schedule", "review"]
    state: Literal["done", "warn", "todo", "blocked"]
    reason_codes: list[str] = Field(default_factory=list)
    counts: dict[str, int] = Field(default_factory=dict)


class InvertedDependency(BaseModel):
    """A saved dependency whose dates start the dependent on or before its prerequisite's last day."""
    task_id: int
    task_title: str
    task_start_date: date
    prerequisite_id: int
    prerequisite_title: str
    prerequisite_end_date: date


class AgentDefinitionCriterion(BaseModel):
    """One failed definition criterion, worded as the task's own readiness states it."""
    key: str
    label: str
    reason: str


class AgentDefinitionBlocker(BaseModel):
    """A planned, agent-assigned task that does not pass the agent definition check."""
    task_id: int
    task_title: str
    criteria: list[AgentDefinitionCriterion] = Field(default_factory=list)


class TaskOwnerApprovalWait(BaseModel):
    """A planned task whose start would be refused until the owner's approval of a prerequisite is recorded."""
    task_id: int
    task_title: str
    wait: OwnerApprovalWait


class UndispatchableAgentRow(BaseModel):
    """An agent capacity row carrying open work whose profile has no agent the team's PM can dispatch."""
    team_member_id: int
    row_name: str
    profile_id: int
    # Only for a reader who may read the profile itself; the row name is always given.
    profile_name: str | None = None
    reason: Literal[
        "no_agent", "agent_disabled", "agent_not_active", "agent_not_authorized",
        "agent_team_disabled", "agent_outside_team", "no_model_binding",
    ] = Field(description=(
        "no_agent: no agent actor is bound to the profile; agent_disabled: every bound actor is disabled; "
        "agent_not_active: the bound actor is still onboarding; agent_not_authorized: its role or scopes do not "
        "allow execution; agent_team_disabled: its team or team membership is disabled; agent_outside_team: it "
        "belongs to another team than the reading PM's; no_model_binding: model-aware routing is enforced and no "
        "otherwise dispatchable actor has an enabled model binding. Runtime presence is not judged."))
    open_task_count: int


class ReleasedHoursRow(BaseModel):
    """The hours one capacity row released when its iteration closed."""
    team_member_id: int
    row_name: str
    hours: float | None = Field(description=(
        "Calendar hours from the closing date to the planned end, after absences and dated adjustments; "
        "null when the row's calendar misses a year on those dates."))


class IterationClosure(BaseModel):
    revision: int
    can_manage: bool
    blocking_tasks: dict[str, int]
    closed_on: date | None
    released_hours: float | None
    released_hours_by_row: list[ReleasedHoursRow] = Field(default_factory=list, description=(
        "For a closed iteration, released hours per capacity row, computed on read from the rows, absences "
        "and dated adjustments as they are now. Unchanged inputs add up to released_hours, the value "
        "recorded at the close; a later change to them can make the rows differ from it. Empty while open."))


class QuotaReview(BaseModel):
    """A weekly drift decision only applies to this exact plan and observation."""
    digest: str
    at_risk_task_ids: list[int]
    observed_at: datetime
    expires_at: datetime
    allowed_task_id: int | None = None
    allowed_task_version: int | None = None


class QuotaReviewDecision(BaseModel):
    digest: str = Field(pattern=r"^[a-f0-9]{64}$")
    task_id: int = Field(gt=0)
    task_version: int = Field(gt=0)
    decision: Literal["allow", "hold"]
    reason: str = Field(min_length=1, max_length=1000, pattern=r"\S")


class IterationPlanningReadinessSummary(BaseModel):
    """Compact planning inputs used by persistent navigation."""
    closure: IterationClosure
    iteration_id: int
    calendar_name: str | None = None
    additional_calendar_ids: list[int] = Field(default_factory=list)
    missing_calendar_years: list[int] = Field(default_factory=list)
    team_member_count: int
    # Capacity rows whose profile is an agent; the rest are people (decision: agents count as capacity).
    team_agent_count: int = 0
    team_capacity_hours: float
    # Effort of the iteration's planning leaves, and the part assigned to a capacity row.
    planned_hours: float = 0.0
    assigned_hours: float = 0.0
    team_members_no_capacity: int
    task_count: int
    tasks_without_assignee: int
    tasks_without_effort: int
    # Planned leaves an agent is working on that have no capacity row.
    tasks_agent_without_capacity: int = 0
    # Planned leaves assigned to an agent row that fail the agent definition check (complete count),
    # and a bounded list of them in task order.
    tasks_agent_definition_gaps: int = 0
    agent_definition_blockers: list[AgentDefinitionBlocker] = Field(default_factory=list)
    # Planned leaves whose start waits for an owner's approval of a prerequisite (complete count), and a
    # bounded list of them: first those with a prerequisite on which only the approval may be missing.
    # Reported on Blockers with the code owner_approval_required; no checkpoint state depends on it.
    tasks_waiting_on_owner_approval: int = 0
    owner_approval_waits: list[TaskOwnerApprovalWait] = Field(default_factory=list, max_length=20)
    # Agent rows with open work that no agent can be dispatched for, judged for the reading PM's team
    # (any team for other readers, named by dispatch_team_key when a team is used). Reported, not enforced.
    agent_rows_undispatchable: int = 0
    undispatchable_agent_rows: list[UndispatchableAgentRow] = Field(default_factory=list)
    dispatch_team_key: str | None = None
    # Agent rows that plan by supplier quota: planned utilization per supplier and model, and the quota
    # findings (over-commitment, sharing with other iterations, drift with the tasks at risk, unknown quota).
    quota_utilization: list[QuotaUtilization] = Field(default_factory=list)
    supplier_quota_issues: list[SupplierQuotaIssue] = Field(default_factory=list)
    has_schedule: bool
    risk_count: int
    # Saved dependency pairs placed out of order; a schedule preview shows the corrected dates.
    inverted_dependencies: list[InvertedDependency] = Field(default_factory=list)
    checkpoints: list[PlanCheckpoint] = Field(default_factory=list)
    checkpoints_done: int = 0
    checkpoints_total: int = 6
    quota_review: QuotaReview | None = None


class IterationPage(BaseModel):
    items: list[IterationResponse]
    has_more: bool
    next_after_id: int | None
    upper_id: int
    consistency: str = "live_bounded_id_order"


class IterationDateMoveRequest(PlanningInputRevisions):
    """A proposed iteration start, end and calendar to check against shared capacity."""

    start_date: Optional[date] = None
    end_date: Optional[date] = None
    calendar_id: Optional[int] = None
    additional_calendar_ids: list[int] | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def validate_proposal(self) -> "IterationDateMoveRequest":
        proposed = self.model_fields_set & {"start_date", "end_date", "calendar_id", "additional_calendar_ids"}
        if not proposed:
            raise ValueError("Propose a start date, an end date or a calendar")
        for name in sorted(proposed):
            if getattr(self, name) is None:
                raise ValueError(f"{name} cannot be null; leave it out to keep the current value")
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date must be before or equal to end_date")
        return self

    def as_update(self) -> IterationUpdate:
        """The iteration update that applies this proposal."""
        return IterationUpdate(**self.model_dump(exclude_unset=True))


class IterationPeriod(BaseModel):
    """An iteration's dates and annual calendars."""

    start_date: date
    end_date: date
    calendar_id: int
    additional_calendar_ids: list[int] = Field(default_factory=list)
    working_days: int
    missing_calendar_years: list[int] = Field(default_factory=list)


class DateMoveBooking(BaseModel):
    """Hours one other iteration books from the same person on one date."""

    iteration_id: int
    project_id: Optional[int] = None
    hours: float


class DateMoveShortfall(BaseModel):
    """One person and date where the proposed period requests more than the person has."""

    profile_id: int
    member_ids: list[int]
    date: date
    available_hours: float
    requested_hours: float
    booked_elsewhere_hours: float
    # Hours booked in iterations the caller cannot read, without naming them.
    private_booked_hours: float = 0.0
    bookings: list[DateMoveBooking] = Field(default_factory=list)
    overallocated_hours: float
    shortfall_hours: float
    current_overallocated_hours: Optional[float] = None


class DateMoveProfile(BaseModel):
    """How the proposed period fits one person of the iteration team."""

    profile_id: int
    member_ids: list[int]
    shortfall_days: int
    shortfall_hours: float
    first_shortfall_date: Optional[date] = None
    calendar_uncertain: bool = False
    missing_calendar_years: list[int] = Field(default_factory=list)


class IterationDateMovePreview(BaseModel):
    """Shared capacity for a proposed iteration period. Nothing is saved."""

    applied: bool = False
    iteration_id: int
    current: IterationPeriod
    proposed: IterationPeriod
    profiles: list[DateMoveProfile]
    shortfalls: list[DateMoveShortfall]
    shortfalls_truncated: bool = False
    max_shortfalls: int
    unlinked_member_ids: list[int] = Field(default_factory=list)
    expected_revisions: dict[int, int]
    planning_revision: Optional[int] = None
    apply_with: str = (
        "Update the iteration with the same start_date, end_date and calendar fields and these "
        "expected_revisions; a changed iteration is refused. Bookings in other iterations are not "
        "fenced by that update: preview again if planning_revision has changed."
    )
    formula: str = (
        "requested = this iteration's capacity rows: person calendar hours after absence × the row's percentage "
        "on that date; booked elsewhere = the same for every other row of the person; "
        "overallocated = requested + booked elsewhere − available; shortfall = min(requested, overallocated)"
    )
