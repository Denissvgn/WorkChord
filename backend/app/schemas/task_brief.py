"""Canonical brief inputs and separate execution evidence/review contracts."""

from datetime import datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.task_routing import TaskRouting


class BriefCriterion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(default_factory=lambda: uuid4().hex, min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    revision: int = Field(default=1, ge=1)
    text: str = Field(min_length=1, max_length=4000)
    verification: str = Field(default="", max_length=4000)

    @field_validator("text")
    @classmethod
    def meaningful_text(cls, value):
        if not value.strip():
            raise ValueError("Criterion text cannot be blank")
        return value


class TaskBrief(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    goal: str = Field(default="", max_length=8000)
    context: str = Field(default="", max_length=20000)
    scope: str = Field(default="", max_length=12000)
    exclusions: str = Field(default="", max_length=12000)
    acceptance_criteria: list[BriefCriterion] = Field(default_factory=list, max_length=100)
    verification: str = Field(default="", max_length=12000)
    artifact_expectations: str = Field(default="", max_length=12000)
    routing: TaskRouting | None = Field(default=None,
        description="First rung, escalation and reviewer as catalog entries; the brief text renders a Routing section from it.")
    owner_approval_gate: bool = Field(default=False, description=(
        "Work that depends on this task starts only after the owner's approval of it is recorded (POST "
        "/api/tasks/{task_id}/approvals). A writer that leaves it out keeps it. Like routing, it does not change "
        "what is accepted, so it leaves the brief revision and criterion evidence as they are."))

    @model_validator(mode="after")
    def unique_criteria(self):
        ids = [criterion.id for criterion in self.acceptance_criteria]
        if len(ids) != len(set(ids)):
            raise ValueError("Acceptance criterion IDs must be unique")
        return self


class BriefWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)
    brief: TaskBrief


class BriefConvert(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)
    apply: bool = False


class CriterionProgress(BaseModel):
    model_config = ConfigDict(extra="forbid")
    criterion_id: str = Field(min_length=1, max_length=64)
    criterion_revision: int = Field(ge=1)
    state: Literal["pending", "in_progress", "completed"] = "pending"
    evidence: str = Field(default="", max_length=8000)


class ProgressWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)
    criteria: list[CriterionProgress] = Field(max_length=100)
    artifacts: list[str] = Field(default_factory=list, max_length=50)

    @model_validator(mode="after")
    def validate_evidence(self):
        from app.utils.url_policy import normalize_stored_display_url
        ids = [item.criterion_id for item in self.criteria]
        if len(ids) != len(set(ids)):
            raise ValueError("Progress must contain each criterion at most once")
        self.artifacts = [normalize_stored_display_url(url) for url in self.artifacts]
        return self


class TaskReviewWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)
    brief_revision: int = Field(ge=0)
    artifact_revision: int = Field(ge=0)
    verdict: Literal["accept", "reject"]
    reason: str = Field(min_length=1, max_length=8000)
    evidence: str = Field(default="", max_length=8000)


class OwnerAcceptanceWrite(BaseModel):
    """An owner's acceptance of one resolved task without a verified review publisher."""
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)
    brief_revision: int = Field(ge=0)
    artifact_revision: int = Field(ge=0)
    reason: str = Field(min_length=1, max_length=2000, description="Why the owner accepts this work without an independent publisher review.")
    evidence: str = Field(default="", max_length=8000)

    @field_validator("reason")
    @classmethod
    def reason_has_content(cls, value):
        if not value.strip():
            raise ValueError("An owner override needs a reason")
        return value


class ClosedAcceptanceWrite(BaseModel):
    """An acceptance that was given for already closed work, recorded without changing its status."""
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)
    brief_revision: int = Field(ge=0)
    artifact_revision: int = Field(ge=0)
    verdict: Literal["accept"] = Field(description="Only an acceptance can be recorded; closed work is not reopened.")
    reason: str = Field(min_length=1, max_length=2000)
    evidence: str = Field(min_length=1, max_length=8000, description="What shows the work was reviewed and accepted.")

    @field_validator("reason", "evidence")
    @classmethod
    def has_content(cls, value):
        if not value.strip():
            raise ValueError("A recorded acceptance needs a reason and evidence")
        return value


class TaskReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    task_version: int
    reviewed_task_version: int | None = None
    brief_revision: int
    artifact_revision: int
    principal_id: int | None
    verdict: str
    kind: Literal["review", "owner_override"] = Field(default="review",
        description="owner_override marks acceptance under an explicit owner or operator override.")
    reason: str
    evidence: str
    created_at: datetime


class CurrentTaskReviewResponse(BaseModel):
    task_version: int
    review: TaskReviewResponse | None
