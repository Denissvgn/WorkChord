"""Typed references, never provisioning payloads."""
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]


class ActorRef(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: Literal["person", "agent"]
    id: int = Field(strict=True, gt=0)


class DirectoryActor(ActorRef):
    profile_id: int | None
    display_name: str
    role: str
    capabilities: list[str]
    available: bool
    reason: str | None


class ActorDirectory(BaseModel):
    required: bool
    items: list[DirectoryActor]
    next_offset: int | None
    roster_complete: bool
    roster_reason: str | None


class OperatingTeamCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Name
    members: list[ActorRef] = Field(default_factory=list, max_length=500)


class OperatingTeamChange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_version: int = Field(strict=True, gt=0)
    name: Name | None = None
    members: list[ActorRef] | None = Field(default=None, max_length=500)
    archived: bool | None = None


class OperatingTeamResponse(BaseModel):
    id: int
    name: str
    version: int
    archived: bool
    members: list[ActorRef]
    roster_complete: bool


class TeamReviewRecord(BaseModel):
    """Display context for one entry in an operator's transition report."""
    id: int
    name: str
    description: str | None = None
    initiative_name: str | None = None
    project_id: int | None = None
    project_name: str | None = None
    iteration_id: int | None = None
    iteration_name: str | None = None
    role: str | None = None


class TeamTransitionReport(BaseModel):
    required: bool
    unmapped_initiatives: list[int]
    unmapped_projects: list[int]
    unlinked_agents: list[int]
    shared_profiles: list[int]
    unmapped_allocations: list[int]
    truncated: bool
    records: dict[str, list[TeamReviewRecord]] = Field(default_factory=dict)


PositiveId = Annotated[int, Field(gt=0)]


class TeamMapping(BaseModel):
    """Only fill missing references. No actor, grant, account or credential payloads."""
    model_config = ConfigDict(extra="forbid")

    dry_run: bool = True
    expected_digest: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    initiatives: dict[PositiveId, PositiveId] = Field(default_factory=dict, max_length=100)
    projects: dict[PositiveId, PositiveId] = Field(default_factory=dict, max_length=100)
    allocations: dict[PositiveId, ActorRef] = Field(default_factory=dict, max_length=100)


class TeamMappingResult(BaseModel):
    dry_run: bool
    digest: str
    changed: list[str]
    remaining: TeamTransitionReport
