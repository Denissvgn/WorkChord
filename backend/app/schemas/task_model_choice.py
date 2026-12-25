"""Planning choices do not create an execution assignment."""
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.supplier_quota import QuotaObservation


class ModelTask(BaseModel):
    task_id: int
    title: str
    project_id: int | None
    iteration_id: int | None
    version: int
    assignee_id: int | None
    reason: str | None = None


class ModelTaskPage(BaseModel):
    items: list[ModelTask]
    next_after_id: int | None


class ModelOption(BaseModel):
    actor_id: int
    actor_name: str
    binding_id: int
    binding_revision: int
    catalog_key: str
    model: str
    assignee_id: int
    effort: str
    quota_mode: str | None
    available_hours: float | None
    reason: str | None
    revision: str
    observation: QuotaObservation | None = None


class TaskModelOptions(ModelTask):
    options: list[ModelOption]
    team_id: int | None = None
    team_source: str | None = None
    next_after_binding_id: int | None = None
    planned_actor_id: int | None = None
    planned_binding_id: int | None = None
    planned_catalog_key: str | None = None
    planned_stale: bool = False


class SetTaskModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_version: int = Field(ge=1)
    actor_id: int = Field(gt=0)
    binding_id: int = Field(gt=0)
    revision: str = Field(pattern=r"^[a-f0-9]{64}$")
    assignee_id: int = Field(gt=0)


class TaskModelSaved(BaseModel):
    task_id: int
    version: int
    actor_id: int
    binding_id: int
    catalog_key: str
