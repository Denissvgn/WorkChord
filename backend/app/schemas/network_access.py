"""Secret-free description of how a remote host reaches this server."""
from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class NetworkAccessModel(BaseModel):
    """Reject undeclared fields so nothing extra is ever published here."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class NetworkAccessCertificate(NetworkAccessModel):
    """Public certificate facts only; a private key is never read or exposed."""

    sha256_fingerprint: str = Field(pattern=r"^[0-9a-f]{64}$")
    issuer: str | None = None
    subject: str | None = None
    not_after: str | None = None
    self_signed: bool | None = None
    source: Literal["certificate_file", "configured_fingerprint"]


class NetworkAccessPlatformSteps(NetworkAccessModel):
    """Short steps for one operating system or client runtime."""

    platform: Literal["macos", "linux", "windows", "node", "python"]
    steps: list[str]


class NetworkAccess(NetworkAccessModel):
    """The origin a remote host must use, and what it must trust and resolve."""

    mode: Literal["loopback_only", "lan"]
    public_origin: str | None = None
    host: str | None = None
    port: int | None = None
    summary: str
    certificate: NetworkAccessCertificate | None = None
    name_resolution_steps: list[NetworkAccessPlatformSteps] = Field(default_factory=list)
    trust_steps: list[NetworkAccessPlatformSteps] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


FINGERPRINT_PATTERN = re.compile(r"^[0-9a-f]{64}$")
