"""An owner's approval of a task, recorded by an operator or the project's PM agent."""

from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.task_domain import RefusalNextStep


class TaskApprovalWrite(BaseModel):
    """Record that the owner approved this task, on the owner's instruction.

    The reason is the command reason: send it here or in the X-Command-Reason header.
    """

    model_config = ConfigDict(extra="forbid")
    approver_name: Optional[str] = Field(default=None, max_length=255, description=(
        "Who approved. Optional when approver_principal_id names them; their display name is used then."))
    approver_principal_id: Optional[int] = Field(default=None, ge=1, description="The approving person's principal, when they have one.")
    approved_on: Optional[date] = Field(default=None, description="The day the owner approved; today when left out. Never in the future.")
    brief_revision: int = Field(ge=0, description="The task's brief revision the owner approved; it must be the current one.")
    artifact_revision: int = Field(ge=0, description="The task's artifact revision the owner approved; it must be the current one.")
    note: Optional[str] = Field(default=None, max_length=4000, description="What the owner approved, in their words or a summary.")
    reason: Optional[str] = Field(default=None, max_length=2000, description=(
        "Why this approval is recorded. Required here or in the X-Command-Reason header."))

    @field_validator("approver_name", "note", "reason")
    @classmethod
    def strip_blank(cls, value):
        if value is None:
            return None
        value = value.strip()
        return value or None

    @model_validator(mode="after")
    def names_the_approver(self):
        if self.approver_name is None and self.approver_principal_id is None:
            raise ValueError("Name who approved: approver_name or approver_principal_id")
        return self


class TaskApprovalRecord(BaseModel):
    id: int
    task_id: int
    approver_name: str
    approver_principal_id: Optional[int] = None
    approved_on: date
    task_version: int
    brief_revision: int
    artifact_revision: int
    note: Optional[str] = None
    reason: str = Field(description="Why the recorder recorded the approval.")
    recorded_by_kind: Literal["person", "operator_key", "local_operator", "pm_agent"] = Field(description=(
        "person: a signed-in workspace owner or operator; operator_key: the operator API key; local_operator: a "
        "trusted-local browser with confirmed admin access; pm_agent: the project's PM agent. Each records the "
        "approval on the owner's instruction."))
    recorded_by_principal_id: Optional[int] = None
    recorded_by_actor_id: Optional[int] = None
    recorded_by_name: Optional[str] = None
    created_at: datetime
    current: bool = Field(description="Recorded at the task's current brief and artifact revisions.")


class TaskApprovalGateWait(BaseModel):
    """A prerequisite whose brief names the owner's approval as a start gate and that has none recorded."""

    task_id: int
    title: Optional[str] = Field(default=None, description="Left out when the caller cannot read the prerequisite.")


class OwnerApprovalGate(BaseModel):
    """A prerequisite that holds a start until the owner's approval of it is recorded, as this caller may see it."""

    task_id: int
    title: Optional[str] = Field(default=None, description="Null when the caller cannot read the prerequisite.")
    status: Optional[str] = Field(default=None, description=(
        "The prerequisite's status: with resolved or closed only the approval is missing on it. Null when the caller "
        "cannot read it."))
    accepted: Optional[bool] = Field(default=None, description=(
        "The prerequisite's work is accepted. Acceptance is not the owner's approval. Null when the caller cannot read it."))
    can_record: bool = Field(description="This caller may record the owner's approval, on the owner's instruction.")
    record_blocker: Optional[str] = Field(default=None, description=(
        "Why this caller cannot record it: approval_recorder_required, or approval_requires_leaf_work for a summary."))
    record_commands: dict[str, str] = Field(default_factory=dict, description=(
        "The REST route and MCP tool that record the approval; empty when can_record is false."))


class OwnerApprovalWait(BaseModel):
    """The start of this task would be refused because an owner's approval is not recorded. The same rule decides both."""

    code: Literal["owner_approval_required"] = Field(default="owner_approval_required", description=(
        "The code the start refusal and the start blockers use."))
    total: int = Field(ge=1, description="All prerequisites that wait for an approval.")
    gates: list[OwnerApprovalGate] = Field(max_length=10, description="The first 10 of them by task ID.")
    next_step: RefusalNextStep = Field(description=(
        "What this caller can do: record_owner_approval, ask_approval_recorder, or move_approval_gate when the "
        "prerequisite is a summary."))


class TaskApprovalsResponse(BaseModel):
    task_id: int
    approval_gate: bool = Field(description=(
        "The task's brief names the owner's approval as a start gate: work that depends on it starts only once an "
        "approval is recorded. Without the gate an approval is advisory."))
    approvals: list[TaskApprovalRecord] = Field(default_factory=list, description="Newest first.")
    waiting_on: list[TaskApprovalGateWait] = Field(default_factory=list, description=(
        "Prerequisites of this task that gate its start on an owner's approval not recorded yet."))
    advisory: Literal[True] = Field(default=True, description=(
        "An approval never resolves, closes or accepts work and never counts as an independent review."))
