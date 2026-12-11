"""PM harness and project ownership API contracts."""

from datetime import datetime
from typing import Annotated

from pydantic import Field, SecretStr, StringConstraints, model_validator

from app.autonomy.canonical import StrictContractModel, ensure_secret_free

InstallationId = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{32}$")]
Digest = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]


class PMHarnessAttach(StrictContractModel):
    label: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    kind: str = Field(pattern=r"^[a-z0-9][a-z0-9._-]{0,29}$")
    runtime_ref: str = Field(pattern=r"^runtime://[A-Za-z0-9._/-]{1,1014}$")
    model_binding_key: str = Field(min_length=1, max_length=120)
    supplier_account_id: int | None = Field(ge=1)

    @model_validator(mode="after")
    def validate_secret_free(self):
        ensure_secret_free(self.model_dump())
        return self


class PMHarnessEnrollment(StrictContractModel):
    grant: SecretStr
    credential: SecretStr
    handoff_digest: Digest


class PMHarnessActivation(StrictContractModel):
    expected_generation: int = Field(ge=0)
    credential: SecretStr


class PMHarnessHandoff(StrictContractModel):
    installation_id: InstallationId
    handoff_digest: Digest
    credential_ref: str
    credential_filename: str
    expires_at: datetime


class PMHarnessRead(StrictContractModel):
    id: str
    label: str
    kind: str
    runtime_ref: str
    model_binding_key: str
    supplier_account_id: int | None
    acknowledged_at: datetime | None
    last_seen_at: datetime | None
    revoked_at: datetime | None
    grant_expires_at: datetime
    current: bool


class PMHarnessStatus(StrictContractModel):
    supplier_account_id: int | None
    model_binding_keys: tuple[str, ...]
    legacy_runtime_instance_id: str | None
    legacy_acknowledged_at: datetime | None
    generation: int
    sessions_required: bool
    active_installation_id: str | None
    expires_at: datetime | None
    installations: tuple[PMHarnessRead, ...]


class PMHarnessWriter(StrictContractModel):
    installation_id: InstallationId
    generation: int
    expires_at: datetime


class PMProjectOwnerUpdate(StrictContractModel):
    actor_key: str | None = Field(max_length=100)
    expected_revision: int = Field(ge=0)
    expected_topology_revision: int = Field(ge=1)


class PMProjectOwnerRead(StrictContractModel):
    project_id: int
    actor_key: str | None
    revision: int


class PMPrimaryTransfer(StrictContractModel):
    actor_key: str = Field(min_length=1, max_length=100)
    expected_topology_revision: int = Field(ge=1)
