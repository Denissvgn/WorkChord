"""Why an agent sees nothing: the notice an agent without a project role is given."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.task_domain import RefusalNextStep


class ProjectAccessNotice(BaseModel):
    """An agent on a managed workspace whose principal holds no project role.

    Its project reads come back empty and project resources answer as not found
    until a workspace owner or operator, or the project's manager, gives the
    principal a role. The server never grants one by itself.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: Literal["no_project_membership"]
    message: str
    principal_id: int | None = Field(default=None, description="The principal that needs a project role.")
    next_step: RefusalNextStep
