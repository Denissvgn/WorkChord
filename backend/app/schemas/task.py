"""Task schemas."""

from app.schemas.work_metrics import TaskMetricSignals
from app.schemas.task_brief import TaskBrief
from app.schemas.task_routing import RoutingCheck, RoutingResolution
from datetime import date, datetime
from enum import Enum
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, PrivateAttr, field_validator, model_validator

from app.schemas.delivery_evidence import DeliveryEvidence
from app.schemas.external_link import ExternalLinkResponse
from app.schemas.merge_approval import AgentMergeApprovalReceipt
from app.schemas.task_approval import OwnerApprovalWait
from app.schemas.team import AssigneeRecommendationResponse
from app.utils.source_link_policy import SourceLinkRefused, normalize_source_link

MAX_TASK_TEXT_IMPORT_CHARS = 200_000
# Dates the schedule owns; a task update that names one is refused.
SCHEDULER_DATE_FIELDS = ("start_date", "end_date")


def _normalize_optional_url(value: Optional[str]) -> Optional[str]:
    if value is None or not str(value).strip():
        return None
    try:
        return normalize_source_link(value)
    except SourceLinkRefused as exc:
        raise ValueError(str(exc)) from exc


class TaskStatus(str, Enum):
    """Task status enumeration for work tracking.

    Workflow: PLANNED -> ACTIVE -> RESOLVED -> CLOSED
    """
    PLANNED = "planned"
    ACTIVE = "active"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TaskCreate(BaseModel):
    """Schema for creating a task."""
    expected_revision: Optional[int] = Field(default=None, ge=1)
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    parent_id: Optional[int] = None
    priority: int = Field(default=5, ge=1, le=10)
    effort_days: Optional[float] = Field(default=None, ge=0, allow_inf_nan=False)
    effort_hours: Optional[float] = Field(default=None, ge=0, allow_inf_nan=False)  # Auto-calculated if not provided
    owner_profile_id: Optional[int] = Field(default=None, ge=1)
    brief: Optional[TaskBrief] = None
    estimate_provenance: Optional[Literal["unknown", "assumed", "estimated"]] = None
    assignee_id: Optional[int] = None
    project_id: Optional[int] = None
    milestone_id: Optional[int] = None
    depends_on: list[int] = Field(default_factory=list, description="Task IDs")
    is_optional: bool = False
    is_deferred: bool = False
    tags: list[str] = Field(default_factory=list)
    sort_order: int = 0
    min_start_date: Optional[date] = None
    max_end_date: Optional[date] = None
    external_key: Optional[str] = Field(default=None, max_length=255)
    source: Optional[str] = Field(default=None, max_length=100)
    source_url: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("source_url")
    @classmethod
    def validate_source_url(cls, value: Optional[str]) -> Optional[str]:
        return _normalize_optional_url(value)


class TaskUpdate(BaseModel):
    """Schema for updating a task."""
    expected_version: Optional[int] = Field(default=None, ge=1)
    title: Optional[str] = Field(default=None, min_length=1, max_length=500)
    description: Optional[str] = None
    priority: Optional[int] = Field(default=None, ge=1, le=10)
    effort_days: Optional[float] = Field(default=None, ge=0, allow_inf_nan=False)
    effort_hours: Optional[float] = Field(default=None, ge=0, allow_inf_nan=False)
    owner_profile_id: Optional[int] = Field(default=None, ge=1)
    brief: Optional[TaskBrief] = None
    estimate_provenance: Optional[Literal["unknown", "assumed", "estimated"]] = None
    assignee_id: Optional[int] = None
    project_id: Optional[int] = None
    milestone_id: Optional[int] = None
    status: Optional[TaskStatus] = None
    is_optional: Optional[bool] = None
    is_deferred: Optional[bool] = None
    tags: Optional[list[str]] = None
    sort_order: Optional[int] = None
    depends_on: Optional[list[int]] = Field(default=None, description="Task IDs this task depends on")
    min_start_date: Optional[date] = None
    max_end_date: Optional[date] = None
    external_key: Optional[str] = Field(default=None, max_length=255)
    source: Optional[str] = Field(default=None, max_length=100)
    source_url: Optional[str] = Field(default=None, max_length=1000)
    routing_resolution: RoutingResolution = Field(default="check", description=(
        "How an assignee or routing change treats the brief's structured routing: check it against the assignee and the "
        "project's review policy (refused or warned as the project is configured), or save the suggested consistent routing."))

    @model_validator(mode="before")
    @classmethod
    def refuse_scheduler_dates(cls, data: Any) -> Any:
        # Every task update path (REST, batch, agent and MCP patches) validates through this model, so a date
        # the scheduler owns is refused on all of them instead of being dropped. Scheduler writes bypass this model.
        if isinstance(data, dict) and any(field in data for field in SCHEDULER_DATE_FIELDS):
            from app.commands import PlanningConflict
            raise PlanningConflict(
                "dates_set_by_scheduler",
                "Start and end dates are set by the scheduler; a task update cannot set them.")
        return data

    @field_validator("source_url")
    @classmethod
    def validate_source_url(cls, value: Optional[str]) -> Optional[str]:
        return _normalize_optional_url(value)


class TaskDependencyCreate(BaseModel):
    """Schema for creating a task dependency."""
    depends_on_id: int
    expected_version: Optional[int] = Field(default=None, ge=1)


class TaskReorder(BaseModel):
    """Schema for reordering tasks."""
    expected_revision: Optional[int] = Field(default=None, ge=1)

    task_ids: list[int]
    iteration_id: Optional[int] = None
    parent_id: Optional[int] = None


class TaskMoveRequest(BaseModel):
    """Schema for moving a task subtree to another iteration."""
    expected_revisions: dict[int, int] = Field(default_factory=dict)

    iteration_id: int
    parent_id: Optional[int] = None
    expected_version: Optional[int] = Field(default=None, ge=1)


class TaskAssignee(BaseModel):
    """Brief assignee info for task."""
    id: int
    name: str
    kind: Optional[Literal["human", "agent", "hybrid"]] = Field(
        default=None,
        description="Kind of the assignee's profile. Read-only; null when it is not known.",
    )

    class Config:
        from_attributes = True


class TaskClaimedBy(BaseModel):
    """Brief agent info for task claim state."""
    id: int
    name: str
    display_name: str

    class Config:
        from_attributes = True


class TaskProject(BaseModel):
    """Brief project info for task."""
    id: int
    name: str
    status: str
    health: str

    class Config:
        from_attributes = True


class TaskMilestone(BaseModel):
    """Brief milestone info for task."""
    id: int
    project_id: int
    name: str
    status: str
    target_date: Optional[date] = None

    class Config:
        from_attributes = True


class TaskAgentReadinessCriterion(BaseModel):
    """One deterministic criterion used for agent-readiness evaluation."""
    key: str
    label: str
    passed: bool
    reason: str


class TaskAgentReadiness(BaseModel):
    """Computed advisory readiness for agent execution."""
    is_ready: bool = False
    definition_ready: bool = False
    start_ready: bool = False
    stage: Optional[Literal["planned", "active", "in_review", "waiting_on_merge", "done", "postponed", "canceled"]] = Field(
        default=None, description=(
            "Where the work is: planned, active, in_review (resolved), waiting_on_merge (accepted, only its delivery "
            "merge is missing), done (closed), postponed or canceled. Only planned work is judged on start rules; "
            "other stages name themselves and add no start blocker."))
    stage_reason: Optional[str] = Field(default=None, description="One sentence naming the stage.")
    blocker_codes: list[str] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    criteria: list[TaskAgentReadinessCriterion] = Field(default_factory=list)


class PrerequisiteAcceptanceFlag(BaseModel):
    """A prerequisite this work started on while it was accepted, awaiting merge, whose acceptance later changed."""
    task_id: int
    title: str
    reason: Literal["acceptance_withdrawn", "acceptance_superseded"] = Field(description=(
        "acceptance_withdrawn: the prerequisite has no current approval any more (rejected, resubmitted, reopened "
        "or canceled). acceptance_superseded: a newer approval of another candidate replaced the one this work "
        "started on."))
    approval_id: Optional[int] = Field(default=None, description="The approval the start relied on.")
    current_approval_id: Optional[int] = None


class RetainedWork(BaseModel):
    """A released attempt with output awaiting a new, authorized delivery."""

    run_id: int
    kind: Literal["unclassified", "draft", "local_commit"] = "unclassified"
    evidence_revision: str | None = None
    remaining_hours: float | None = None
    estimate_state: Literal["current", "review_required", "never_reviewed"] = "never_reviewed"
    reviewed_at: datetime | None = None
    reviewed_by: int | None = None
    previous_hours: float | None = None
    review_reason: Literal["basis_changed", "missing_evidence"] | None = None
    _context: str | None = PrivateAttr(default=None)
    _task_id: int | None = PrivateAttr(default=None)
    _project_id: int | None = PrivateAttr(default=None)
    _release_id: int | None = PrivateAttr(default=None)
    _executor: int | None = PrivateAttr(default=None)
    _binding: int | None = PrivateAttr(default=None)
    _member: int | None = PrivateAttr(default=None)


class TaskResponse(TaskMetricSignals):
    """Schema for task response."""
    iteration_revision: Optional[int] = None
    baseline_start_date: Optional[date] = None
    baseline_end_date: Optional[date] = None
    baseline_revision: int = 0
    baseline_provenance: str = "legacy_unknown"
    started_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    accepted_at: Optional[datetime] = None

    id: int
    iteration_id: Optional[int]
    project_id: Optional[int] = None
    milestone_id: Optional[int] = None
    parent_id: Optional[int]
    title: str
    description: Optional[str]
    priority: int
    effort_days: Optional[float]
    effort_hours: Optional[float]
    nominal_day_hours: float = 8
    estimate_provenance: str = "unknown"
    owner_profile_id: Optional[int] = None
    owner: Optional[TaskAssignee] = None
    ownership_provenance: str = "unassigned"
    # True when an agent holds a live execution assignment; None when not loaded.
    agent_working: Optional[bool] = None
    retained_work: RetainedWork | None = None
    blocked_reason: Optional[str] = None
    canceled_at: Optional[datetime] = None
    canceled_reason: Optional[str] = None
    execution_mode: str = "scheduled"
    brief: Optional[TaskBrief] = None
    brief_revision: int = 0
    brief_provenance: str = "legacy_text"
    legacy_description: Optional[str] = None
    brief_migration_notes: list[str] = Field(default_factory=list)
    artifact_revision: int = 0
    progress: Optional[dict[str, Any]] = None
    project: Optional[TaskProject] = None
    milestone: Optional[TaskMilestone] = None
    assignee: Optional[TaskAssignee] = None
    status: str
    displayed_state: Optional[str] = Field(
        default=None,
        description="The state to show: the stored status, or canceled / superseded for withdrawn work. "
                    "Canceled work keeps the status it had when it was canceled; read this instead of status to count or show it.",
    )
    successor_task_id: Optional[int] = Field(
        default=None, description="The task that delivers this task's work instead, for superseded work.")
    successor_kind: Optional[Literal["replacement", "supersession"]] = Field(
        default=None, description="How the successor delivers it: a clean replacement or an earlier supersession.")
    start_date: Optional[date]
    end_date: Optional[date]
    actual_start_date: Optional[date] = None  # When status changed to ACTIVE
    actual_end_date: Optional[date] = None    # When status changed to CLOSED
    min_start_date: Optional[date] = None
    max_end_date: Optional[date] = None
    is_overdue: bool = False
    is_delayed: bool = False  # start_date < today and status == PLANNED
    is_composite: bool = False
    is_optional: bool = False
    is_deferred: bool = False
    is_outside_constraints: bool = False
    tags: list[str] = []
    sort_order: int = 0
    external_key: Optional[str] = None
    source: Optional[str] = None
    source_url: Optional[str] = None
    external_links: list[ExternalLinkResponse] = Field(default_factory=list)
    request_count: int = 0
    agent_readiness: TaskAgentReadiness = Field(default_factory=TaskAgentReadiness)
    delivery_holds: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Delivery prerequisites not yet satisfied, each with reason, hold case and next owner. Filled on the agent pipeline and task context.",
    )
    owner_approval_wait: Optional[OwnerApprovalWait] = Field(default=None, exclude_if=lambda value: value is None,
        description=("Planned work whose start would be refused until the owner's approval of a prerequisite is recorded: "
                     "the prerequisites and what this caller can do. agent_readiness does not judge it. Filled on task "
                     "lists, task reads, task detail, the agent pipeline, assigned work and task context; absent when "
                     "no approval is missing."))
    merge_hold: Optional[dict[str, Any]] = Field(
        default=None,
        description=("Why Implemented work cannot be accepted yet: its delivery pull request is not verified as merged into "
                     "the intended target. Filled on the agent pipeline, task detail and a pass recorded as a merge approval."),
    )
    merge_approval: Optional[AgentMergeApprovalReceipt] = Field(default=None, exclude_if=lambda value: value is None,
        description=("The approval that waits for this task's delivery merge: returned by an accepting review recorded "
                     "while the merge is not verified, and on the task detail of Implemented work that has one."))
    accepted_awaiting_merge: bool = Field(default=False, description=(
        "Implemented work with a current independent approval that waits only for its delivery merge. Work that "
        "depends on it may start when an assigned agent verifier gave the approval; on a person's or operator's "
        "approval it starts once the merge is verified. None of it can be accepted until this task closes. Filled "
        "on iteration task lists, task reads and the Gantt."))
    delivery_evidence: Optional[DeliveryEvidence] = Field(default=None, exclude_if=lambda value: value is None,
        description=("Verified review, check, merge and deployment facts of Implemented or closed leaf work. Filled on "
                     "task lists, task reads and the task detail; absent for other work and where it is not read."))
    prerequisite_acceptance_flags: list[PrerequisiteAcceptanceFlag] = Field(default_factory=list, description=(
        "Prerequisites this open work started on while they were accepted, awaiting merge, whose acceptance was "
        "later withdrawn or superseded. The work is not changed; review whether it still builds on the right base."))
    version: int = 1
    claimed_by: Optional[TaskClaimedBy] = None
    claim_expires_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    children: list["TaskResponse"] = []
    dependencies: list[int] = []
    routing_check: Optional[RoutingCheck] = Field(default=None, description=(
        "Present on a single-task read (the task, its detail and the agent task read) and on a write that changed "
        "the assignee or routing: whether the routing is consistent, its issues and a consistent replacement with a "
        "suggested reviewer. GET /api/tasks/{id}/routing/check reads it alone, also for a proposed assignee."))

    class Config:
        from_attributes = True


class TaskMerge(BaseModel):
    """Request schema for merging tasks under a new parent."""
    expected_revision: Optional[int] = Field(default=None, ge=1)

    task_ids: list[int] = Field(..., min_length=2, description="IDs of tasks to merge (min 2)")
    parent_title: str = Field(..., min_length=1, max_length=500)
    parent_description: Optional[str] = None


class TaskUnmerge(BaseModel):
    """Request schema for unmerging a parent task."""
    expected_revision: Optional[int] = Field(default=None, ge=1)

    delete_parent: bool = Field(default=True, description="Delete the parent task after unmerging")


TaskBulkAction = Literal[
    "set_assignee",
    "clear_assignee",
    "auto_assign",
    "set_project",
    "clear_project",
    "set_milestone",
    "clear_milestone",
    "set_priority",
    "add_labels",
    "remove_labels",
    "set_flags",
    "change_status",
    "delete",
]

TaskBulkOutcome = Literal["updated", "deleted", "skipped", "failed", "would_update", "would_delete"]


class TaskBulkOperationRequest(BaseModel):
    """Request schema for selected-task bulk operations."""
    expected_versions: dict[int, int] = Field(default_factory=dict)
    expected_revisions: dict[int, int] = Field(default_factory=dict)
    task_ids: list[int] = Field(..., min_length=1, max_length=200)
    action: TaskBulkAction
    payload: dict[str, Any] = Field(default_factory=dict)
    dry_run: bool = True


class TaskBulkOperationResult(BaseModel):
    """Per-task result returned by a selected-task bulk operation."""
    task_id: int
    outcome: TaskBulkOutcome
    changes: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    error: Optional[str] = None
    task: Optional[TaskResponse] = None
    assignee_recommendation: Optional[AssigneeRecommendationResponse] = None
    routing_check: Optional[RoutingCheck] = None
    merge_hold: Optional[dict[str, Any]] = Field(default=None, description=(
        "Why closing this task waits for its delivery pull request's verified merge."))
    refusal: Optional[dict[str, Any]] = Field(default=None, description=(
        "The typed refusal of this task's change: its code, message, and the work that must be released first."))


class TaskBulkOperationResponse(BaseModel):
    """Response for selected-task bulk operations."""
    input_revisions: dict[int, int] = Field(default_factory=dict)
    task_versions: dict[int, int] = Field(default_factory=dict)
    requested_count: int
    succeeded_count: int
    failed_count: int
    dry_run: bool
    results: list[TaskBulkOperationResult] = Field(default_factory=list)


TaskImportDestination = Literal["tasks", "triage", "auto"]


class TasksImportRequest(BaseModel):
    """Request for importing tasks from text."""
    expected_revision: Optional[int] = Field(default=None, ge=1)
    text: str = Field(
        ...,
        min_length=1,
        max_length=MAX_TASK_TEXT_IMPORT_CHARS,
        description="Text content with tasks",
    )
    destination: TaskImportDestination = Field(
        "tasks",
        description="Where parsed rows should be created: tasks, triage, or auto split.",
    )


class TaskTextContext(BaseModel):
    """One text editing base and its observed iteration revision."""
    text: str
    iteration_id: int
    iteration_revision: int = Field(ge=1)


class TaskImportTriageItemResponse(BaseModel):
    """Triage item shape returned by task import endpoints."""
    id: int
    title: str
    description: Optional[str] = None
    source: Optional[str] = None
    source_url: Optional[str] = None
    external_key: Optional[str] = None
    status: str
    priority_hint: Optional[int] = None
    assignee_hint: Optional[str] = None
    project_hint_id: Optional[int] = None
    iteration_hint_id: Optional[int] = None
    labels: list[str] = Field(default_factory=list)
    snoozed_until: Optional[datetime] = None
    duplicate_of_id: Optional[int] = None
    duplicate_task_id: Optional[int] = None
    converted_task_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TasksImportResponse(BaseModel):
    """Response for task import."""
    imported_count: int
    task_count: int = 0
    triage_count: int = 0
    tasks: list[TaskResponse] = Field(default_factory=list)
    triage_items: list[TaskImportTriageItemResponse] = Field(default_factory=list)


class TaskStatusChange(BaseModel):
    """Request for changing task status."""
    status: TaskStatus
    reason: Optional[str] = Field(default=None, max_length=500, description="Reason for status change")
    expected_version: Optional[int] = Field(default=None, ge=1)
    brief_revision: Optional[int] = Field(default=None, ge=0, description=(
        "With artifact_revision, evidence, reason and expected_version, closes as an accepting review "
        "(the same as POST /api/tasks/{task_id}/review). Closing without them is refused."))
    artifact_revision: Optional[int] = Field(default=None, ge=0)
    evidence: Optional[str] = Field(default=None, max_length=8000, description="Review evidence for an accepting close.")


class TaskStatusLogResponse(BaseModel):
    """Response for task status log entry."""
    id: int
    task_id: int
    task_title: Optional[str] = None
    from_status: str
    to_status: str
    changed_at: datetime
    reason: Optional[str] = None
    triggered_by: str = "user"
    affected_task_ids: list[int] = []


class TaskStatusStats(BaseModel):
    """Response for status transition statistics (aggregated)."""
    from_status: str
    to_status: str
    count: int


class CascadeUpdateInfo(BaseModel):
    """Information about cascading date updates."""
    task_id: int
    task_title: str
    old_start_date: Optional[date]
    new_start_date: Optional[date]
    old_end_date: Optional[date]
    new_end_date: Optional[date]


class TaskStatusChangeResponse(BaseModel):
    """Response for status change with cascade info."""
    task: TaskResponse
    cascade_updates: list[CascadeUpdateInfo] = []
    notifications_sent: bool = False


class TaskBatchUpdateItem(BaseModel):
    """Schema for a single task update item in a batch."""
    task_id: int
    update: TaskUpdate
    status_reason: Optional[str] = None
    expected_version: Optional[int] = Field(default=None, ge=1)


class TaskBatchUpdateRequest(BaseModel):
    """Schema for updating multiple tasks in a single request."""
    tasks: list[TaskBatchUpdateItem]
    expected_revision: Optional[int] = Field(default=None, ge=1)
    expected_planning_revision: Optional[int] = Field(default=None, ge=0)


class TaskBatchUpdateResponseItem(BaseModel):
    """Schema for a single task update response inside a batch response."""
    task_id: int
    success: bool
    error: Optional[str] = None


class TaskBatchUpdateResponse(BaseModel):
    """Response schema for a batch task update."""
    results: list[TaskBatchUpdateResponseItem]
    updated_tasks: list[TaskResponse]
    schedule_result: Optional[Any] = None


# Enable forward references
TaskResponse.model_rebuild()
