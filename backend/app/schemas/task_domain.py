"""Explicit task commands and typed action availability."""

from typing import Any, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator


TaskAction = Literal["start_manual", "resolve_manual", "block", "unblock", "cancel", "reopen", "commit", "uncommit", "hold_for_merge"]


class TaskActionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: TaskAction
    expected_version: int = Field(ge=1)
    reason: str = Field(min_length=1, max_length=2000)
    iteration_id: int | None = Field(default=None, ge=1)
    expected_revisions: dict[int, int] = Field(default_factory=dict)
    expected_claim_generation: int | None = Field(default=None, ge=0)
    expected_running_run_ids: list[int] = Field(default_factory=list, max_length=100)
    expected_live_assignment_ids: list[int] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def schedule_destination(self):
        if self.action == "commit" and self.iteration_id is None:
            raise ValueError("iteration_id is required for schedule commitment")
        if not self.reason.strip():
            raise ValueError("A reason is required")
        return self


class RefusalNextStep(BaseModel):
    """What a person or agent may do about a refusal, from the shared refusal catalogue."""

    kind: str = Field(description="Stable key for the step, such as record_provenance or accept_as_owner.")
    authority: str = Field(description="Who may take the step.")
    message: str = Field(description="One sentence a person can act on.")
    commands: dict[str, str] = Field(default_factory=dict, description="The REST route or MCP tool that takes the step.")
    ui_action: str | None = Field(default=None, description="The task page form that takes the step, when there is one.")
    remedy: str | None = Field(default=None, exclude_if=lambda value: value is None, description=(
        "Delivery merge holds only, whose one kind serves several remedies: which of them the message is."))
    reads: str | None = Field(default=None, exclude_if=lambda value: value is None, description=(
        "Delivery merge holds only: demo, off or unreadable, when the message says that this server reads no GitHub."))


class CodedRefusal(BaseModel):
    """A review or acceptance refused for one specific cause, with the catalogue's next step when it has one."""

    code: str = Field(description="Stable refusal code.")
    message: str = Field(description="Why the command was refused.")
    next_step: RefusalNextStep | None = Field(default=None, description="What may be done about it; absent when the code has none.")


class CodedRefusalResponse(BaseModel):
    """The error body of a coded refusal."""

    detail: CodedRefusal


class RootBlocker(BaseModel):
    """The first task in a dependency chain that is blocked for its own reason."""

    task_id: int
    title: str
    code: str
    message: str
    next_action: str


class TaskActionBlocker(BaseModel):
    code: str
    message: str
    next_step: RefusalNextStep | None = None
    root_blocker: RootBlocker | None = None


class TaskActionAvailability(BaseModel):
    action: str
    allowed: bool
    blockers: list[TaskActionBlocker] = Field(default_factory=list)
    holds_for_merge: bool = Field(default=False, exclude_if=lambda value: not value, description=(
        "accept_review only: the delivery pull request is not verified as merged, so accepting records accepted, "
        "awaiting merge; the task stays Implemented and closes when the merge is verified."))
    merge_hold: Optional[dict[str, Any]] = Field(default=None, exclude_if=lambda value: value is None, description=(
        "accept_review only, with holds_for_merge: why the delivery merge is not verified yet."))


class TaskActionsResponse(BaseModel):
    task_id: int
    version: int
    actions: list[TaskActionAvailability]
    claim_generation: int
    running_run_ids: list[int]
    live_assignment_ids: list[int]


class BacklogRestoreRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_versions: dict[int, int]
    reason: str = Field(min_length=1, max_length=2000)
