"""GitHub integration schemas."""
from datetime import datetime
from typing import Annotated, Any, Literal, Optional

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from app.utils.github_links import normalize_target_branch

GitHubAutomationEventType = Literal[
    "github_pr_opened",
    "github_pr_reopened",
    "github_pr_ready_for_review",
    "github_pr_synchronize",
    "github_pr_closed",
    "github_pr_merged",
]
GitHubAutomationFromStatus = Literal["planned", "active", "resolved", "closed"]
# A rule cannot close work: closing records acceptance and needs a review.
GitHubAutomationTargetStatus = Literal["active", "resolved"]
# Rules stored before that still read back, and fail with the reason when they would apply.
GitHubAutomationStoredTargetStatus = Literal["active", "resolved", "closed"]
GitHubAutomationOutcome = Literal["applied", "skipped", "failed"]
TargetBranch = Annotated[str, AfterValidator(normalize_target_branch), Field(min_length=1, max_length=255)]


class GitHubStatusAutomationRuleBase(BaseModel):
    """Shared GitHub status automation rule fields."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    enabled: bool = False
    github_event_type: GitHubAutomationEventType
    from_status: Optional[GitHubAutomationFromStatus] = None
    target_status: GitHubAutomationTargetStatus
    project_id: Optional[int] = Field(default=None, gt=0)
    target_branch: Optional[TargetBranch] = None
    reason_template: Optional[str] = None
    sort_order: int = 0


class GitHubStatusAutomationRuleCreate(GitHubStatusAutomationRuleBase):
    """Create a GitHub status automation rule."""


class GitHubStatusAutomationRuleUpdate(BaseModel):
    """Update a GitHub status automation rule."""

    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    enabled: Optional[bool] = None
    github_event_type: Optional[GitHubAutomationEventType] = None
    from_status: Optional[GitHubAutomationFromStatus] = None
    target_status: Optional[GitHubAutomationTargetStatus] = None
    project_id: Optional[int] = Field(default=None, gt=0)
    target_branch: Optional[TargetBranch] = None
    reason_template: Optional[str] = None
    sort_order: Optional[int] = None


class GitHubStatusAutomationRuleResponse(GitHubStatusAutomationRuleBase):
    """Response for one GitHub status automation rule."""

    id: int
    target_status: GitHubAutomationStoredTargetStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GitHubStatusAutomationResult(BaseModel):
    """Result of applying one GitHub status automation rule."""

    rule_id: int
    outcome: GitHubAutomationOutcome
    from_status: str
    target_status: str
    reason: Optional[str] = None
    error: Optional[str] = None


class GitHubWebhookResponse(BaseModel):
    """Response returned after receiving a GitHub webhook delivery."""

    accepted: bool
    event: str
    action: Optional[str] = None
    matched: bool = False
    external_link_id: Optional[int] = None
    task_id: Optional[int] = None
    triage_item_id: Optional[int] = None
    ignored_reason: Optional[str] = None
    automation_results: list[GitHubStatusAutomationResult] = Field(default_factory=list)
    # A published GitHub release: the project and release it resolved to, and
    # for a refused match the releases that were candidates.
    project_id: Optional[int] = None
    release_id: Optional[int] = None
    release_shipped: Optional[bool] = None
    candidate_release_ids: list[int] = Field(default_factory=list)


class GitHubSubmissionReview(BaseModel):
    """One review assignment bound to a submitted commit."""

    assignment_id: int
    actor_id: Optional[int] = None
    state: str


class GitHubPullSubmission(BaseModel):
    """One run's submitted commit for a pull request, with the review that saw it."""

    run_id: int
    commit_sha: str
    commit_url: Optional[str] = None
    pr_url: Optional[str] = None
    submitted_at: Optional[datetime] = None
    reviews: list[GitHubSubmissionReview] = Field(default_factory=list)


class GitHubPullChecks(BaseModel):
    """Checks GitHub reported for the observed head commit."""

    state: Optional[str] = None
    total: Optional[int] = None
    sha: Optional[str] = None
    error: Optional[str] = None
    error_code: Optional[str] = None
    error_reads: Optional[str] = None


class GitHubPullReview(BaseModel):
    """The WorkChord review state of the task, decided only by the independent reviewer."""

    accepted: bool
    state: str


class GitHubPullReconciliation(BaseModel):
    """A linked pull request compared with what the task submitted."""

    link_id: int
    url: Optional[str] = None
    title: Optional[str] = None
    state: str
    submitted_sha: Optional[str] = None
    submissions: list[GitHubPullSubmission] = Field(default_factory=list)
    observed_head_sha: Optional[str] = None
    target_branch: Optional[str] = None
    checks: GitHubPullChecks
    merged: bool
    merge_commit_sha: Optional[str] = None
    merged_at: Optional[str] = None
    closed_at: Optional[str] = None
    observed_at: Optional[datetime] = None
    observation_source: Optional[str] = None
    observation_error: Optional[str] = None
    observation_error_code: Optional[str] = None
    review: GitHubPullReview
    differences: list[str] = Field(default_factory=list)
    next_owner: str
    next_action: str
    next_action_code: Optional[str] = None
    next_action_reads: Optional[str] = None


class GitHubReplacementRole(BaseModel):
    """The replacement disposition the task takes part in."""

    role: Literal["original", "replacement"]
    original_task_id: int
    replacement_task_id: int


class GitHubSuccessor(BaseModel):
    """The task that replaced this one, with its own pull requests."""

    task_id: int
    status: str
    pull_requests: list[GitHubPullReconciliation] = Field(default_factory=list)


class GitHubReconciliationResponse(BaseModel):
    """What a task submitted against what GitHub shows now, and who acts next."""

    task_id: int
    task_status: str
    accepted: bool
    replacement: Optional[GitHubReplacementRole] = None
    successor: Optional[GitHubSuccessor] = None
    pull_requests: list[GitHubPullReconciliation] = Field(default_factory=list)
    merge_hold: Optional[dict[str, Any]] = Field(default=None, description=(
        "For Implemented work: why acceptance waits for the delivery pull request's verified merge; null when it may be accepted."))
    merge_approval: Optional[dict[str, Any]] = Field(default=None, description=(
        "The latest independent approval recorded while the merge was pending: its state, whether it can close the task "
        "now, and why not."))


class ProjectGitHubRepositoriesUpdate(BaseModel):
    """The complete set of GitHub repositories whose published releases ship a project's releases."""

    model_config = ConfigDict(extra="forbid")

    repositories: list[str] = Field(default_factory=list, max_length=50)


class ProjectGitHubRepositoryResponse(BaseModel):
    """One repository mapped to a project."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    repo_full_name: str
