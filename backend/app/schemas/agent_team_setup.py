"""Portable agent-team setup, reconciliation, and readiness contracts."""

from __future__ import annotations

import re
from datetime import datetime
from enum import StrEnum
from typing import Any, Literal, Mapping
from urllib.parse import parse_qsl, urlsplit

from pydantic import (
    ConfigDict,
    Field,
    PrivateAttr,
    ValidationInfo,
    field_validator,
    model_validator,
)

from app.schemas.network_access import NetworkAccess
from app.schemas.pm import PMProjectOwnerRead
from app.schemas.project_access import ProjectAccessNotice
from app.autonomy.canonical import (
    ContractRuleError,
    StrictContractModel,
    canonical_json_bytes,
    ensure_secret_free,
    sha256_hex,
)


AGENT_TEAM_MASTER_SCHEMA_VERSION = "agent-team-master-v1"
AGENT_TEAM_PLAN_SCHEMA_VERSION = "agent-team-reconciliation-plan-v1"
AGENT_TEAM_STATUS_SCHEMA_VERSION = "agent-team-status-v1"
AGENT_TEAM_TOPOLOGY_SCHEMA_VERSION = "agent-team-topology-v1"
AGENT_TEAM_REPORT_SCHEMA_VERSION = "agent-team-setup-report-v1"
AGENT_TEAM_ACK_SCHEMA_VERSION = "agent-team-runtime-ack-v1"
AGENT_TEAM_HANDOFF_SCHEMA_VERSION = "agent-team-runtime-handoff-v1"
MAX_AGENT_TEAM_MANIFEST_BYTES = 65_536
MAX_AGENT_TEAM_PLAN_BYTES = 131_072
MAX_AGENT_TEAM_REPORT_BYTES = 65_536
MAX_AGENT_TEAM_MEMBERS = 128
# Every member can carry its own action plus a keep and a revoke action for
# the extra scopes its actor holds, and the current team can add removed members.
MAX_AGENT_TEAM_ACTIONS = 512
MAX_AGENT_TEAM_BLOCKERS = 64
SHA256_PATTERN = r"^[0-9a-f]{64}$"
_BINDING_KEY_RE = re.compile(r"^[a-z0-9](?:[a-z0-9._-]{0,118}[a-z0-9])?$")
STABLE_KEY_PATTERN = r"^[a-z0-9](?:[a-z0-9._-]{0,98}[a-z0-9])?$"
ACTION_ID_PATTERN = r"^[a-z0-9](?:[a-z0-9._:-]{0,126}[a-z0-9])?$"
FEATURE_PATTERN = r"^[a-z0-9](?:[a-z0-9._-]{0,126}[a-z0-9])?$"
RUNTIME_INSTANCE_ID_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,63}$"
SEMVER_PATTERN = r"^\d+\.\d+\.\d+$"


ROLE_SCOPE_PRESETS: dict[str, tuple[str, ...]] = {
    "pm-v1": (
        "assignments:read",
        "assignments:write",
        "planning:read",
        "planning:write",
        "recovery:read",
        "recovery:write",
        "reports:write",
        "skills:read",
        "tasks:read",
        "team:read",
        "team:write",
    ),
    "worker-v1": (
        "assignments:read",
        "events:write",
        "runs:write",
        "skills:read",
        "triage:write",
        "work:execute",
    ),
    "verifier-v1": (
        "assignments:read",
        "skills:read",
        "verification:read",
        "verification:write",
    ),
}
ROLE_SCOPE_PRESET_BY_ROLE = {
    "pm": "pm-v1",
    "worker": "worker-v1",
    "verifier": "verifier-v1",
}
ROLE_PACKAGE_COMPATIBILITY: dict[str, tuple[str, ...]] = {
    "pm": ("workchord-pm",),
    "worker": ("workchord-worker",),
    "verifier": ("workchord-reviewer",),
}
ROLE_ASSIGNMENT_MODE = {
    "pm": "ownership",
    "worker": "execution",
    "verifier": "verification",
}
# Validation context used only by the stored-contract loaders below. A
# contract an earlier apply stored was valid under the role rules of the
# release that wrote it, so reading it checks the shape only. A member that
# breaks today's role rules is marked while it is read, and the mark travels
# with the object, so embedding it in another model keeps it readable.
_STORED_CONTRACT: Mapping[str, bool] = {"stored_agent_team_contract": True}
# Member fields the role rules above govern.
AGENT_TEAM_ROLE_RULE_FIELDS = frozenset(
    {"scope_preset", "assignment_modes", "skill_package"}
)
SECRET_QUERY_KEYS = frozenset(
    {
        "access_token",
        "api_key",
        "apikey",
        "auth",
        "authorization",
        "credential",
        "password",
        "secret",
        "token",
    }
)


class ManifestRuleError(ValueError):
    """A manifest or request rule broken, with a stable ``code`` so a client can word it in the reader's language.

    The 422 body keeps the usual ``type``, ``loc`` and ``msg`` of the item and adds ``code`` and ``params`` beside them;
    ``msg`` stays the English sentence for every other client. A team setup 400 lists the same items in
    ``detail.errors``. Every code raised is listed once: in config/agent-team-schema-error-codes.json when the setup
    page words it, otherwise in config/agent-team-request-error-codes.json.
    backend/tests/test_agent_team_manifest_codes.py keeps the lists equal to the codes raised.

    Parameters carry ids, counts, field names, paths, kinds and limits, never a value a user typed.
    """

    def __init__(self, code: str, message: str, **params: Any) -> None:
        super().__init__(message)
        self.code = code
        self.params = params


def validation_error_item(error: Mapping[str, Any]) -> dict[str, Any]:
    """One refused rule as a client reads it, without the input.

    ``type``, ``loc`` and ``msg`` come from the schema library. A coded rule adds its ``code`` and ``params``.
    """

    item = {
        "type": error.get("type", "value_error"),
        "loc": list(error.get("loc", ())),
        "msg": error.get("msg", "Request validation failed"),
    }
    cause = (error.get("ctx") or {}).get("error")
    code = getattr(cause, "code", None)
    if isinstance(code, str):
        item["code"] = code
        item["params"] = {
            key: value
            for key, value in (getattr(cause, "params", None) or {}).items()
            if isinstance(value, (str, int, float, bool))
        }
    return item


def _ensure_secret_free(value: Any) -> None:
    """Run the shared contract checks and name the rule they refuse."""

    try:
        ensure_secret_free(value)
    except ContractRuleError as exc:
        if exc.rule == "secret_field":
            raise ManifestRuleError("secret_field_forbidden", str(exc), **exc.details) from exc
        if exc.rule == "secret_value":
            raise ManifestRuleError("secret_value_forbidden", str(exc), **exc.details) from exc
        if exc.rule == "nested_items":
            raise ManifestRuleError("manifest_too_many_items", str(exc), **exc.details) from exc
        if exc.rule == "string_bytes":
            raise ManifestRuleError("manifest_value_too_long", str(exc), **exc.details) from exc
        # The nesting depth and non-finite number rules cannot be broken: the setup schemas fix the shape
        # and hold no floating point field.
        raise


class UnsupportedAgentTeamMasterVersion(ValueError):
    """Raised when a caller submits an unknown manifest schema version."""


class AgentTeamReconciliationClass(StrEnum):
    CREATE = "create"
    SAFE_UPDATE = "safe_update"
    NO_CHANGE = "no_change"
    BLOCKED_CONFLICT = "blocked_conflict"
    REQUIRES_REPLACEMENT = "requires_replacement"
    PROPOSE_DISABLE = "propose_disable"
    UNMANAGED = "unmanaged"


class AgentTeamMemberLifecycle(StrEnum):
    DESIRED = "desired"
    CONFIGURED = "configured"
    CREDENTIAL_DELIVERED = "credential_delivered"
    ONBOARDING = "onboarding"
    CONNECTED = "connected"
    RUNTIME_READY = "runtime_ready"
    DISABLED = "disabled"


class AgentTeamActionStatus(StrEnum):
    PENDING = "pending"
    APPLIED = "applied"
    NO_CHANGE = "no_change"
    BLOCKED = "blocked"


def _normalize_unique_keys(
    values: tuple[str, ...],
    *,
    label: str,
) -> tuple[str, ...]:
    normalized = tuple(sorted(value.strip().lower() for value in values))
    if len(normalized) != len(set(normalized)):
        raise ManifestRuleError("entries_not_unique", f"{label} must be unique", field=label)
    return normalized


def _validate_reference(value: str, *, label: str) -> str:
    normalized = value.strip()
    if not normalized or len(normalized.encode("utf-8")) > 1_024:
        raise ManifestRuleError(
            "reference_not_bounded", f"{label} must be a bounded nonblank reference", field=label
        )
    try:
        parsed = urlsplit(normalized)
    except ValueError as exc:
        raise ManifestRuleError("reference_not_parseable", str(exc), field=label) from exc
    if parsed.username is not None or parsed.password is not None:
        raise ManifestRuleError(
            "reference_has_user_information", f"{label} must not contain user information", field=label
        )
    if any(key.strip().lower() in SECRET_QUERY_KEYS for key, _ in parse_qsl(parsed.query)):
        raise ManifestRuleError(
            "reference_has_secret_query", f"{label} must not contain secret-like query fields", field=label
        )
    try:
        _ensure_secret_free(normalized)
    except ManifestRuleError as exc:
        # The check sees only the value, so the field is named here.
        if exc.params.get("path") == "$":
            exc.params["path"] = label
        raise
    return normalized


class AgentTeamSetupModel(StrictContractModel):
    """Strict base with JSON-schema metadata shared by setup contracts."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
        validate_default=True,
        allow_inf_nan=False,
        json_schema_extra={"x-secret-free": True},
    )


class AgentTeamSkillPackage(AgentTeamSetupModel):
    """Exact immutable role-package identity expected by one runtime."""

    name: str = Field(pattern=STABLE_KEY_PATTERN)
    version: str = Field(pattern=SEMVER_PATTERN)
    sha256: str = Field(pattern=SHA256_PATTERN)


class AgentTeamMemberSpec(AgentTeamSetupModel):
    """Portable desired state for one logical actor/runtime membership."""

    actor_key: str = Field(pattern=STABLE_KEY_PATTERN, max_length=100)
    actor_name: str = Field(pattern=STABLE_KEY_PATTERN, max_length=100)
    display_name: str = Field(min_length=1, max_length=255)
    role: Literal["pm", "worker", "verifier"]
    scope_preset: Literal["pm-v1", "worker-v1", "verifier-v1"]
    profile_key: str = Field(pattern=STABLE_KEY_PATTERN, max_length=120)
    skill_package: AgentTeamSkillPackage
    assignment_modes: tuple[
        Literal["ownership", "execution", "verification", "design_handoff"], ...
    ] = Field(min_length=1, max_length=4)
    model_binding_keys: tuple[str, ...] = Field(min_length=1, max_length=16)
    default_model_binding_key: str = Field(
        pattern=STABLE_KEY_PATTERN,
        max_length=120,
    )
    runtime_ref: str = Field(min_length=1, max_length=1_024)
    credential_ref: str = Field(min_length=1, max_length=1_024)
    declared_tool_tags: dict[str, tuple[str, ...]] = Field(
        default_factory=dict,
        exclude_if=lambda value: not value,
        max_length=16,
        description=(
            "Reviewable tool capabilities the operator expects per model "
            "binding key. They are recorded as declared but unverified and "
            "never reach routing until the binding itself carries the tag."
        ),
    )
    _stored_under_earlier_rules: bool = PrivateAttr(default=False)

    @field_validator("declared_tool_tags")
    @classmethod
    def normalize_declared_tool_tags(
        cls,
        value: dict[str, tuple[str, ...]],
    ) -> dict[str, tuple[str, ...]]:
        normalized: dict[str, tuple[str, ...]] = {}
        for key, tags in value.items():
            if not _BINDING_KEY_RE.fullmatch(key):
                raise ManifestRuleError(
                    "tool_tag_keys_unstable",
                    "declared_tool_tags keys must be stable model binding keys",
                )
            if len(tags) > 32:
                raise ManifestRuleError(
                    "tool_tags_too_many", "declared_tool_tags may hold at most 32 tags"
                )
            cleaned = tuple(sorted({tag.strip().lower() for tag in tags}))
            if len(cleaned) != len(tags):
                raise ManifestRuleError(
                    "tool_tags_not_unique", "declared_tool_tags entries must be unique"
                )
            if any(not _BINDING_KEY_RE.fullmatch(tag) for tag in cleaned):
                raise ManifestRuleError(
                    "tool_tags_unstable",
                    "declared_tool_tags entries must be stable lowercase keys",
                )
            if cleaned:
                normalized[key] = cleaned
        return dict(sorted(normalized.items()))

    @field_validator("assignment_modes")
    @classmethod
    def normalize_assignment_modes(
        cls,
        value: tuple[str, ...],
    ) -> tuple[str, ...]:
        return _normalize_unique_keys(value, label="assignment_modes")

    @field_validator("model_binding_keys")
    @classmethod
    def normalize_model_binding_keys(
        cls,
        value: tuple[str, ...],
    ) -> tuple[str, ...]:
        normalized = _normalize_unique_keys(value, label="model_binding_keys")
        for key in normalized:
            if len(key) > 120:
                raise ManifestRuleError(
                    "binding_keys_too_long", "model_binding_keys must be bounded"
                )
            if not key or not key[0].isalnum() or not key[-1].isalnum() or any(
                character not in "abcdefghijklmnopqrstuvwxyz0123456789._-"
                for character in key
            ):
                raise ManifestRuleError(
                    "binding_keys_unstable",
                    "model_binding_keys must use stable lowercase identifiers",
                )
        return normalized

    @field_validator("runtime_ref", "credential_ref")
    @classmethod
    def validate_external_references(cls, value: str, info: Any) -> str:
        return _validate_reference(value, label=info.field_name)

    def role_rule_name(self) -> str | None:
        """The name of the current role rule this contract breaks, if any."""

        if self.scope_preset != ROLE_SCOPE_PRESET_BY_ROLE[self.role]:
            return "scope_preset"
        if ROLE_ASSIGNMENT_MODE[self.role] not in self.assignment_modes:
            return "assignment_mode"
        if self.skill_package.name not in ROLE_PACKAGE_COMPATIBILITY[self.role]:
            return "skill_package"
        return None

    def role_rule_violation(self) -> str | None:
        """Return the current role rule this contract breaks, if any."""

        if self.scope_preset != ROLE_SCOPE_PRESET_BY_ROLE[self.role]:
            return "Role and scope preset are incompatible"
        expected_mode = ROLE_ASSIGNMENT_MODE[self.role]
        if expected_mode not in self.assignment_modes:
            return f"{self.role} members require assignment mode {expected_mode}"
        if self.skill_package.name not in ROLE_PACKAGE_COMPATIBILITY[self.role]:
            return "Role and immutable skill package are incompatible"
        return None

    @model_validator(mode="after")
    def validate_role_compatibility(
        self,
        info: ValidationInfo,
    ) -> "AgentTeamMemberSpec":
        violation = self.role_rule_violation()
        if violation is not None and not self._stored_under_earlier_rules:
            if info.context is not _STORED_CONTRACT:
                raise ManifestRuleError(
                    "role_rule_violated",
                    violation,
                    rule=self.role_rule_name(),
                    role=self.role,
                )
            self._stored_under_earlier_rules = True
        if self.default_model_binding_key not in self.model_binding_keys:
            raise ManifestRuleError(
                "default_binding_undeclared",
                "default_model_binding_key must name one declared model binding",
            )
        if not set(self.declared_tool_tags).issubset(self.model_binding_keys):
            raise ManifestRuleError(
                "tool_tags_binding_undeclared",
                "declared_tool_tags must name declared model bindings",
            )
        ensure_agent_team_secret_free(self.model_dump(mode="json"))
        return self

    def digest(self) -> str:
        return sha256_hex(canonical_json_bytes(self))


class AgentTeamReadinessPolicy(AgentTeamSetupModel):
    """Backend-owned minimum topology needed before runtime readiness."""

    minimum_execution_workers: int = Field(default=1, ge=1, le=64)
    require_independent_verifier_when_assessed: bool = True
    maximum_runtime_staleness_seconds: int = Field(
        default=300,
        ge=30,
        le=86_400,
    )


class AgentTeamMaster(AgentTeamSetupModel):
    """Canonical portable desired-state document for one agent team."""

    schema_version: Literal["agent-team-master-v1", "agent-team-master-v2"] = (
        AGENT_TEAM_MASTER_SCHEMA_VERSION
    )
    topology_key: str = Field(pattern=STABLE_KEY_PATTERN, max_length=100)
    server_url: str = Field(min_length=1, max_length=2_000)
    credential_sink_ref: str = Field(min_length=1, max_length=1_024)
    required_server_features: tuple[str, ...] = Field(
        min_length=1,
        max_length=64,
    )
    controller: AgentTeamMemberSpec
    additional_pms: tuple[AgentTeamMemberSpec, ...] = Field(
        default=(), max_length=MAX_AGENT_TEAM_MEMBERS - 1, exclude_if=lambda value: not value,
    )
    workers: tuple[AgentTeamMemberSpec, ...] = Field(max_length=MAX_AGENT_TEAM_MEMBERS - 1)
    verifiers: tuple[AgentTeamMemberSpec, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_MEMBERS - 2,
    )
    readiness_policy: AgentTeamReadinessPolicy = Field(
        default_factory=AgentTeamReadinessPolicy
    )

    @field_validator("server_url")
    @classmethod
    def validate_server_url(cls, value: str) -> str:
        normalized = _validate_reference(value, label="server_url").rstrip("/")
        parsed = urlsplit(normalized)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ManifestRuleError(
                "server_url_not_absolute", "server_url must be an absolute HTTP(S) URL"
            )
        return normalized

    @field_validator("credential_sink_ref")
    @classmethod
    def validate_credential_sink_ref(cls, value: str) -> str:
        return _validate_reference(value, label="credential_sink_ref")

    @field_validator("required_server_features")
    @classmethod
    def normalize_required_features(
        cls,
        value: tuple[str, ...],
    ) -> tuple[str, ...]:
        normalized = _normalize_unique_keys(
            value,
            label="required_server_features",
        )
        import re

        if any(re.fullmatch(FEATURE_PATTERN, item) is None for item in normalized):
            raise ManifestRuleError(
                "server_feature_invalid", "required_server_features contains an invalid key"
            )
        return normalized

    @model_validator(mode="after")
    def validate_complete_topology(self) -> "AgentTeamMaster":
        if self.controller.role != "pm":
            raise ManifestRuleError(
                "controller_not_pm", "controller must be the primary PM"
            )
        if self.additional_pms and self.schema_version != "agent-team-master-v2":
            raise ManifestRuleError("additional_pms_require_v2", "Additional PMs require agent-team-master-v2")
        if any(member.role != "pm" for member in self.additional_pms):
            raise ManifestRuleError("additional_pms_wrong_role", "additional_pms may contain only PM members")
        if any(member.role != "worker" for member in self.workers):
            raise ManifestRuleError(
                "workers_wrong_role", "workers may contain only worker-role members"
            )
        if any(member.role != "verifier" for member in self.verifiers):
            raise ManifestRuleError(
                "verifiers_wrong_role", "verifiers may contain only verifier-role members"
            )
        members = self.all_members
        if len(members) > MAX_AGENT_TEAM_MEMBERS:
            raise ManifestRuleError(
                "too_many_members",
                f"Agent team may contain at most {MAX_AGENT_TEAM_MEMBERS} members",
                maximum=MAX_AGENT_TEAM_MEMBERS,
            )
        for attribute in (
            "actor_key",
            "actor_name",
            "runtime_ref",
            "credential_ref",
        ):
            values = [getattr(member, attribute) for member in members]
            if len(values) != len(set(values)):
                raise ManifestRuleError(
                    "team_values_not_unique",
                    f"Agent-team {attribute} values must be unique",
                    field=attribute,
                )
        # A team can be configured one agent at a time. Readiness still
        # requires the configured worker minimum.
        if self.readiness_policy.minimum_execution_workers > max(1, len(self.workers)):
            raise ManifestRuleError(
                "workers_below_minimum",
                "minimum_execution_workers exceeds declared worker membership",
            )
        ensure_agent_team_secret_free(self.model_dump(mode="json"))
        encoded = canonical_json_bytes(self)
        if len(encoded) > MAX_AGENT_TEAM_MANIFEST_BYTES:
            raise ManifestRuleError(
                "manifest_too_large",
                "Agent-team manifest exceeds "
                f"{MAX_AGENT_TEAM_MANIFEST_BYTES} canonical bytes",
                maximum=MAX_AGENT_TEAM_MANIFEST_BYTES,
            )
        return self

    @property
    def all_members(self) -> tuple[AgentTeamMemberSpec, ...]:
        return (self.controller, *self.additional_pms, *self.workers, *self.verifiers)

    def canonical_bytes(self) -> bytes:
        return canonical_json_bytes(self)

    def digest(self) -> str:
        return sha256_hex(self.canonical_bytes())


def ensure_agent_team_secret_free(value: Any) -> None:
    """Enforce setup-specific secret, prompt, environment, and log exclusions."""

    forbidden_fields = {
        "api_key",
        "api_token",
        "authorization",
        "client_secret",
        "credential",
        "credentials",
        "database_url",
        "environment",
        "environment_value",
        "password",
        "private_endpoint_token",
        "private_key",
        "prompt",
        "raw_log",
        "secret",
        "secret_key",
        "token",
    }

    def visit(item: Any, path: str = "") -> None:
        if isinstance(item, Mapping):
            for raw_key, nested in item.items():
                key = str(raw_key).strip().lower()
                child = f"{path}.{key}" if path else key
                if key in forbidden_fields:
                    raise ManifestRuleError(
                        "secret_field_forbidden",
                        f"Secret-bearing setup field is forbidden at {child}",
                        path=child,
                    )
                visit(nested, child)
        elif isinstance(item, (list, tuple)):
            for index, nested in enumerate(item):
                visit(nested, f"{path}[{index}]")

    visit(value)
    _ensure_secret_free(value)


def parse_agent_team_master(value: Any) -> AgentTeamMaster:
    """Validate one supported manifest and return its canonical model."""

    if isinstance(value, AgentTeamMaster):
        return value
    if not isinstance(value, Mapping):
        raise ValueError("Agent-team manifest must be a JSON object")
    version = value.get("schema_version")
    if version not in {AGENT_TEAM_MASTER_SCHEMA_VERSION, "agent-team-master-v2"}:
        raise UnsupportedAgentTeamMasterVersion(
            "Unsupported agent-team master schema version"
        )
    return AgentTeamMaster.model_validate(value)


def load_stored_agent_team_member(payload: str) -> AgentTeamMemberSpec:
    """Read a member contract an earlier apply stored.

    A contract written under earlier role rules still loads, so it can be
    shown and replaced; ``role_rule_violation`` says whether it is out of date.
    """

    return AgentTeamMemberSpec.model_validate_json(
        payload,
        context=_STORED_CONTRACT,
    )


def load_stored_agent_team_master(payload: str) -> AgentTeamMaster:
    """Read a stored manifest the way ``load_stored_agent_team_member`` does."""

    return AgentTeamMaster.model_validate_json(
        payload,
        context=_STORED_CONTRACT,
    )


class AgentTeamCurrentMember(AgentTeamSetupModel):
    """Redacted authoritative member projection used by reconciliation."""

    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    actor_id: int | None = Field(default=None, ge=1)
    actor_name: str = Field(pattern=STABLE_KEY_PATTERN)
    topology_key: str | None = Field(default=None, pattern=STABLE_KEY_PATTERN)
    object_revision: int = Field(ge=1)
    lifecycle_state: AgentTeamMemberLifecycle
    declared: bool = True
    desired_spec: AgentTeamMemberSpec


class AgentTeamCurrentSnapshot(AgentTeamSetupModel):
    """Current topology state with installation-local IDs kept separate."""

    topology_key: str = Field(pattern=STABLE_KEY_PATTERN)
    revision: int = Field(ge=0)
    manifest_digest: str | None = Field(default=None, pattern=SHA256_PATTERN)
    members: tuple[AgentTeamCurrentMember, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_MEMBERS * 2,
    )


class AgentTeamPlanAction(AgentTeamSetupModel):
    """One stable, redacted reconciliation decision."""

    action_id: str = Field(pattern=ACTION_ID_PATTERN, max_length=128)
    action_digest: str = Field(pattern=SHA256_PATTERN)
    reconciliation_class: AgentTeamReconciliationClass
    operation: Literal[
        "create_member",
        "adopt_member",
        "update_member",
        "no_change",
        "disable_member",
        "replace_member",
        "blocked",
        "unmanaged",
        "keep_extra_scopes",
        "revoke_extra_scopes",
        "update_team_settings",
    ]
    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    target_actor_id: int | None = Field(default=None, ge=1)
    expected_object_revision: int | None = Field(default=None, ge=1)
    expected_actor_revision: int | None = Field(default=None, ge=1)
    before: dict[str, Any] | None = None
    after: dict[str, Any] | None = None
    preconditions: dict[str, Any] = Field(default_factory=dict, max_length=32)
    blocker_code: str | None = Field(
        default=None,
        pattern=FEATURE_PATTERN,
        max_length=128,
    )
    requires_explicit_confirmation: bool = False
    authority_change: bool = False

    @model_validator(mode="after")
    def validate_redacted_action(self) -> "AgentTeamPlanAction":
        ensure_agent_team_secret_free(self.model_dump(mode="json"))
        return self


class AgentTeamPlanWarning(AgentTeamSetupModel):
    """A condition the plan leaves in place without being blocked by it.

    A member whose key delivery is unconfirmed is named here when the plan
    neither changes that member nor depends on its credential. Scopes an owner
    granted on top of a member's preset are named here too, with ``scopes``:
    ``keep_extra_scopes`` lists those every apply keeps, and
    ``privileged_extra_scopes`` those an apply of the member keeps only when
    the operator confirms its ``keep_extra_scopes`` action.
    """

    code: str = Field(pattern=FEATURE_PATTERN, max_length=128)
    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    actor_name: str = Field(pattern=STABLE_KEY_PATTERN)
    display_name: str = Field(min_length=1, max_length=255)
    scopes: tuple[str, ...] | None = Field(default=None, max_length=64)


class AgentTeamReconciliationPlan(AgentTeamSetupModel):
    """Digest-bound dry-run output applied only by exact action ID."""

    schema_version: Literal["agent-team-reconciliation-plan-v1"] = (
        AGENT_TEAM_PLAN_SCHEMA_VERSION
    )
    topology_key: str = Field(pattern=STABLE_KEY_PATTERN)
    expected_topology_revision: int = Field(ge=0)
    manifest_digest: str = Field(pattern=SHA256_PATTERN)
    actions: tuple[AgentTeamPlanAction, ...] = Field(
        max_length=MAX_AGENT_TEAM_ACTIONS,
    )
    blocker_codes: tuple[str, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_BLOCKERS,
    )
    warnings: tuple[AgentTeamPlanWarning, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_MEMBERS * 4,
    )
    plan_digest: str = Field(pattern=SHA256_PATTERN)

    @field_validator("blocker_codes")
    @classmethod
    def normalize_blocker_codes(
        cls,
        value: tuple[str, ...],
    ) -> tuple[str, ...]:
        return _normalize_unique_keys(value, label="blocker_codes")

    @model_validator(mode="after")
    def validate_plan_size(self) -> "AgentTeamReconciliationPlan":
        if len(canonical_json_bytes(self)) > MAX_AGENT_TEAM_PLAN_BYTES:
            raise ManifestRuleError(
                "plan_too_large",
                f"Agent-team plan exceeds {MAX_AGENT_TEAM_PLAN_BYTES} canonical bytes",
                maximum=MAX_AGENT_TEAM_PLAN_BYTES,
            )
        return self


def _member_projection(member: AgentTeamMemberSpec) -> dict[str, Any]:
    projection = member.model_dump(mode="json")
    ensure_agent_team_secret_free(projection)
    return projection


def _build_action(
    *,
    desired: AgentTeamMaster,
    actor_key: str,
    classification: AgentTeamReconciliationClass,
    operation: str,
    target_actor_id: int | None,
    expected_object_revision: int | None,
    expected_actor_revision: int | None,
    before: dict[str, Any] | None,
    after: dict[str, Any] | None,
    blocker_code: str | None = None,
    requires_confirmation: bool = False,
    authority_change: bool = False,
) -> AgentTeamPlanAction:
    action_id = f"{classification.value.replace('_', '-')}-{actor_key}"
    core = {
        "action_id": action_id,
        "reconciliation_class": classification.value,
        "operation": operation,
        "actor_key": actor_key,
        "target_actor_id": target_actor_id,
        "expected_object_revision": expected_object_revision,
        "expected_actor_revision": expected_actor_revision,
        "before": before,
        "after": after,
        "preconditions": {
            "manifest_digest": desired.digest(),
            "topology_key": desired.topology_key,
        },
        "blocker_code": blocker_code,
        "requires_explicit_confirmation": requires_confirmation,
        "authority_change": authority_change,
    }
    return AgentTeamPlanAction(
        **core,
        action_digest=sha256_hex(core),
    )


def build_agent_team_create_action(
    desired: AgentTeamMaster,
    member: AgentTeamMemberSpec,
) -> AgentTeamPlanAction:
    return _build_action(
        desired=desired,
        actor_key=member.actor_key,
        classification=AgentTeamReconciliationClass.CREATE,
        operation="create_member",
        target_actor_id=None,
        expected_object_revision=None,
        expected_actor_revision=None,
        before=None,
        after=_member_projection(member),
    )


def reconcile_agent_team_master(
    desired: AgentTeamMaster,
    current: AgentTeamCurrentSnapshot,
) -> AgentTeamReconciliationPlan:
    """Derive a deterministic, non-destructive baseline reconciliation plan."""

    if current.topology_key != desired.topology_key:
        raise ManifestRuleError(
            "agent_team_topology_identity_mismatch",
            "Current snapshot belongs to another topology",
        )
    by_key = {member.actor_key: member for member in current.members}
    desired_by_key = {member.actor_key: member for member in desired.all_members}
    actions: list[AgentTeamPlanAction] = []

    for member in sorted(desired.all_members, key=lambda item: item.actor_key):
        existing = by_key.get(member.actor_key)
        if existing is None:
            actions.append(build_agent_team_create_action(desired, member))
            continue
        before = _member_projection(existing.desired_spec)
        after = _member_projection(member)
        if existing.topology_key not in (None, desired.topology_key):
            actions.append(
                _build_action(
                    desired=desired,
                    actor_key=member.actor_key,
                    classification=AgentTeamReconciliationClass.BLOCKED_CONFLICT,
                    operation="blocked",
                    target_actor_id=existing.actor_id,
                    expected_object_revision=existing.object_revision,
                    expected_actor_revision=None,
                    before=before,
                    after=after,
                    blocker_code="cross_topology_owner",
                )
            )
            continue
        if (
            existing.actor_name != member.actor_name
            or existing.desired_spec.role != member.role
        ):
            actions.append(
                _build_action(
                    desired=desired,
                    actor_key=member.actor_key,
                    classification=AgentTeamReconciliationClass.REQUIRES_REPLACEMENT,
                    operation="replace_member",
                    target_actor_id=existing.actor_id,
                    expected_object_revision=existing.object_revision,
                    expected_actor_revision=None,
                    before=before,
                    after=after,
                    blocker_code="stable_identity_drift",
                    requires_confirmation=True,
                    authority_change=True,
                )
            )
            continue
        if existing.desired_spec == member:
            actions.append(
                _build_action(
                    desired=desired,
                    actor_key=member.actor_key,
                    classification=AgentTeamReconciliationClass.NO_CHANGE,
                    operation="no_change",
                    target_actor_id=existing.actor_id,
                    expected_object_revision=existing.object_revision,
                    expected_actor_revision=None,
                    before=before,
                    after=after,
                )
            )
            continue
        authority_change = (
            existing.desired_spec.scope_preset != member.scope_preset
            or existing.desired_spec.profile_key != member.profile_key
            or existing.desired_spec.role != member.role
        )
        actions.append(
            _build_action(
                desired=desired,
                actor_key=member.actor_key,
                classification=AgentTeamReconciliationClass.SAFE_UPDATE,
                operation="update_member",
                target_actor_id=existing.actor_id,
                expected_object_revision=existing.object_revision,
                expected_actor_revision=None,
                before=before,
                after=after,
                requires_confirmation=authority_change,
                authority_change=authority_change,
            )
        )

    for existing in sorted(current.members, key=lambda item: item.actor_key):
        if existing.actor_key in desired_by_key or (
            existing.lifecycle_state == AgentTeamMemberLifecycle.DISABLED and not existing.declared
        ):
            continue
        managed = existing.topology_key == desired.topology_key
        actions.append(
            _build_action(
                desired=desired,
                actor_key=existing.actor_key,
                classification=(
                    AgentTeamReconciliationClass.PROPOSE_DISABLE
                    if managed
                    else AgentTeamReconciliationClass.UNMANAGED
                ),
                operation="disable_member" if managed else "unmanaged",
                target_actor_id=existing.actor_id,
                expected_object_revision=existing.object_revision,
                expected_actor_revision=None,
                before=_member_projection(existing.desired_spec),
                after=None,
                requires_confirmation=managed,
                authority_change=managed,
            )
        )

    blocker_codes = tuple(
        sorted(
            {
                action.blocker_code
                for action in actions
                if action.blocker_code is not None
            }
        )
    )
    core = {
        "schema_version": AGENT_TEAM_PLAN_SCHEMA_VERSION,
        "topology_key": desired.topology_key,
        "expected_topology_revision": current.revision,
        "manifest_digest": desired.digest(),
        "actions": [action.model_dump(mode="json") for action in actions],
        "blocker_codes": list(blocker_codes),
    }
    return AgentTeamReconciliationPlan(
        **core,
        plan_digest=sha256_hex(core),
    )


class AgentTeamManifestRequest(AgentTeamSetupModel):
    manifest: AgentTeamMaster


class AgentTeamRolePackage(AgentTeamSkillPackage):
    role: Literal["pm", "worker", "verifier"]


class AgentTeamArchiveCleanup(AgentTeamSetupModel):
    topology_revision: int = Field(ge=0)
    actor_ids: tuple[int, ...]
    manifest: dict[str, Any] | None
    needs_replacement: bool


class AgentTeamStartingPoints(AgentTeamSetupModel):
    existing_actors_only: bool = False
    # Templates can describe missing server catalog entries. Stored manifests can
    # contain an older role contract. Validate either through the setup workflow.
    current: dict[str, Any] | None
    template: dict[str, Any]
    topology_revision: int = Field(ge=0)
    role_packages: tuple[AgentTeamRolePackage, ...]
    archive_cleanup: AgentTeamArchiveCleanup | None
    reserved_actor_keys: tuple[str, ...]


class AgentTeamValidateResponse(AgentTeamSetupModel):
    schema_version: Literal["agent-team-validation-v1"] = "agent-team-validation-v1"
    valid: bool
    manifest_digest: str = Field(pattern=SHA256_PATTERN)
    normalized_manifest: AgentTeamMaster
    blocker_codes: tuple[str, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_BLOCKERS,
    )


class AgentTeamPlanRequest(AgentTeamSetupModel):
    manifest: AgentTeamMaster
    expected_topology_revision: int = Field(ge=0)
    review_team_settings: bool = Field(default=False, exclude_if=lambda value: not value)
    # The team the caller means to change, when it has one in mind. A draft that
    # names another topology is refused as an identity mismatch, not as a stale
    # revision: refreshing cannot fix it, only the draft's topology_key can.
    expected_topology_key: str | None = Field(
        default=None,
        pattern=STABLE_KEY_PATTERN,
        max_length=100,
    )


class AgentTeamConnectPlanRequest(AgentTeamSetupModel):
    """Review one connection against the saved topology."""

    topology_key: str = Field(pattern=STABLE_KEY_PATTERN, max_length=100)
    expected_topology_revision: int = Field(ge=0)
    member: AgentTeamMemberSpec
    existing_actor_id: int | None = Field(default=None, gt=0, exclude_if=lambda value: value is None)
    additional_pm: bool = Field(default=False, exclude_if=lambda value: not value)
    team_display_name: str | None = Field(default=None, exclude_if=lambda value: value is None)

    @field_validator("team_display_name")
    @classmethod
    def validate_team_display_name(cls, value: str | None) -> str | None:
        return validate_team_display_name(value) if value is not None else None

    @model_validator(mode="after")
    def validate_additional_pm(self):
        if self.additional_pm and self.member.role != "pm":
            raise ManifestRuleError("additional_pms_wrong_role", "An additional PM must have the PM role")
        if self.team_display_name is not None and self.expected_topology_revision != 0:
            raise ManifestRuleError("team_name_only_at_creation", "Set the team name when creating a team")
        return self


class AgentTeamConnectApplyRequest(AgentTeamConnectPlanRequest):
    """Confirm the one action returned by Connect."""

    plan_digest: str = Field(pattern=SHA256_PATTERN)
    confirmed_action_id: str = Field(pattern=ACTION_ID_PATTERN, max_length=128)


class AgentTeamSetupTarget(AgentTeamSetupModel):
    topology_key: str
    topology_revision: int


def validate_team_display_name(value: str) -> str:
    name = value.strip()
    if not name or len(name) > 255 or any(ord(char) < 32 or ord(char) == 127 for char in name):
        raise ManifestRuleError(
            "team_name_invalid", "Enter a team name with 1 to 255 characters on one line", maximum=255
        )
    return name


class AgentTeamDirectoryEntry(AgentTeamSetupTarget):
    display_name: str
    name_revision: int


class AgentTeamDirectoryMember(AgentTeamSetupModel):
    actor_id: int
    actor_key: str


class AgentTeamDirectoryTeam(AgentTeamDirectoryEntry):
    members: tuple[AgentTeamDirectoryMember, ...]


class AgentTeamRename(AgentTeamSetupModel):
    display_name: str
    expected_name_revision: int = Field(ge=1)

    _display_name = field_validator("display_name")(validate_team_display_name)


class AgentTeamRemovalAgent(AgentTeamSetupModel):
    actor_id: int
    actor_name: str
    display_name: str


class AgentTeamRemovalPreview(AgentTeamSetupTarget):
    revision: str = Field(pattern=SHA256_PATTERN)
    agents: tuple[AgentTeamRemovalAgent, ...]
    assignments: int
    runs: int
    claims: int


class AgentTeamRemovalConfirmation(AgentTeamSetupModel):
    revision: str = Field(pattern=SHA256_PATTERN)


class AgentTeamWaitingRemovalPreview(AgentTeamSetupModel):
    revision: str = Field(pattern=SHA256_PATTERN)
    agent: AgentTeamRemovalAgent
    blocker: Literal["connected", "primary_pm", "project_owner", "held_work", "minimum_workers"] | None = None


class AgentTeamApplyRequest(AgentTeamSetupModel):
    manifest: AgentTeamMaster
    expected_topology_revision: int = Field(ge=0)
    plan_digest: str = Field(pattern=SHA256_PATTERN)
    review_team_settings: bool = Field(default=False, exclude_if=lambda value: not value)
    approved_action_ids: tuple[str, ...] = Field(
        min_length=1,
        max_length=MAX_AGENT_TEAM_ACTIONS,
    )
    confirmed_action_ids: tuple[str, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_ACTIONS,
    )

    @field_validator("approved_action_ids", "confirmed_action_ids")
    @classmethod
    def normalize_action_ids(
        cls,
        value: tuple[str, ...],
        info: Any,
    ) -> tuple[str, ...]:
        return _normalize_unique_keys(value, label=info.field_name)

    @model_validator(mode="after")
    def confirmations_are_approved(self) -> "AgentTeamApplyRequest":
        unapproved = set(self.confirmed_action_ids).difference(self.approved_action_ids)
        if unapproved:
            raise ManifestRuleError(
                "confirmed_actions_not_approved",
                "confirmed_action_ids must also be approved",
                count=len(unapproved),
            )
        return self


class AgentTeamActionReceipt(AgentTeamSetupModel):
    action_id: str = Field(pattern=ACTION_ID_PATTERN)
    action_digest: str = Field(pattern=SHA256_PATTERN)
    reconciliation_class: AgentTeamReconciliationClass
    operation: str = Field(pattern=FEATURE_PATTERN)
    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    status: AgentTeamActionStatus
    target_actor_id: int | None = Field(default=None, ge=1)
    before_revision: int | None = Field(default=None, ge=1)
    after_revision: int | None = Field(default=None, ge=1)
    blocker_code: str | None = Field(default=None, pattern=FEATURE_PATTERN)
    next_action: str | None = Field(default=None, max_length=255)


class AgentTeamApplyResponse(AgentTeamSetupModel):
    schema_version: Literal["agent-team-apply-receipt-v1"] = (
        "agent-team-apply-receipt-v1"
    )
    apply_id: str = Field(pattern=r"^[0-9a-f]{32}$")
    topology_key: str = Field(pattern=STABLE_KEY_PATTERN)
    manifest_digest: str = Field(pattern=SHA256_PATTERN)
    plan_digest: str = Field(pattern=SHA256_PATTERN)
    expected_topology_revision: int = Field(ge=0)
    resulting_topology_revision: int = Field(ge=0)
    status: Literal["completed", "partial", "blocked"]
    replayed: bool = False
    receipts: tuple[AgentTeamActionReceipt, ...] = Field(
        max_length=MAX_AGENT_TEAM_ACTIONS,
    )
    pending_action_ids: tuple[str, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_ACTIONS,
    )
    blocker_codes: tuple[str, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_BLOCKERS,
    )


class AgentTeamRuntimeAcknowledgement(AgentTeamSetupModel):
    schema_version: Literal["agent-team-runtime-ack-v1"] = (
        AGENT_TEAM_ACK_SCHEMA_VERSION
    )
    expected_previous_acknowledgement_digest: str | None = Field(default=None, pattern=SHA256_PATTERN)
    topology_key: str = Field(pattern=STABLE_KEY_PATTERN)
    topology_revision: int = Field(ge=1)
    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    role: Literal["pm", "worker", "verifier"]
    skill_package: AgentTeamSkillPackage
    profile_revision: str = Field(min_length=1, max_length=128)
    model_binding_revisions: dict[str, int] = Field(
        min_length=1,
        max_length=16,
    )
    server_features: tuple[str, ...] = Field(min_length=1, max_length=64)
    supported_assignment_modes: tuple[str, ...] = Field(
        min_length=1,
        max_length=4,
    )
    # The identity of the runtime instance, copied from the handoff. A runtime
    # without the runtime-instance-identity-v1 feature leaves it out.
    runtime_instance_id: str | None = Field(
        default=None,
        pattern=RUNTIME_INSTANCE_ID_PATTERN,
    )

    def stored_content(self) -> dict[str, Any]:
        """What is digested and stored: no previous-digest pointer, and no empty identity.

        An acknowledgement without an identity keeps the bytes, and so the
        digest, it had before the identity existed.
        """

        exclude = {"expected_previous_acknowledgement_digest"}
        if self.runtime_instance_id is None:
            exclude.add("runtime_instance_id")
        return self.model_dump(mode="json", exclude=exclude)

    @field_validator("server_features", "supported_assignment_modes")
    @classmethod
    def normalize_ack_sequences(
        cls,
        value: tuple[str, ...],
        info: Any,
    ) -> tuple[str, ...]:
        return _normalize_unique_keys(value, label=info.field_name)

    @field_validator("model_binding_revisions")
    @classmethod
    def validate_binding_revisions(
        cls,
        value: dict[str, int],
    ) -> dict[str, int]:
        if any(
            not isinstance(revision, int)
            or isinstance(revision, bool)
            or revision < 1
            for revision in value.values()
        ):
            raise ManifestRuleError(
                "binding_revisions_not_positive",
                "model_binding_revisions must be positive integers",
                field="model_binding_revisions",
                minimum=1,
            )
        return dict(sorted(value.items()))


class AgentTeamRuntimeAcknowledgementResponse(AgentTeamSetupModel):
    schema_version: Literal["agent-team-runtime-ack-receipt-v1"] = (
        "agent-team-runtime-ack-receipt-v1"
    )
    topology_key: str = Field(pattern=STABLE_KEY_PATTERN)
    topology_revision: int = Field(ge=1)
    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    actor_id: int = Field(ge=1)
    lifecycle_state: AgentTeamMemberLifecycle
    acknowledgement_digest: str = Field(pattern=SHA256_PATTERN)
    topology_runtime_ready: bool
    blocker_codes: tuple[str, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_BLOCKERS,
    )


class AgentTeamRuntimeHandoff(AgentTeamSetupModel):
    schema_version: Literal["agent-team-runtime-handoff-v1"] = (
        AGENT_TEAM_HANDOFF_SCHEMA_VERSION
    )
    topology_key: str = Field(pattern=STABLE_KEY_PATTERN)
    topology_revision: int = Field(ge=1)
    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    actor_id: int = Field(ge=1)
    previous_acknowledgement_digest: str | None = Field(default=None, pattern=SHA256_PATTERN)
    role: Literal["pm", "worker", "verifier"]
    server_url: str
    # Generated from the server's configured public origin, never from the manifest.
    network_access: NetworkAccess
    required_server_features: tuple[str, ...]
    skill_package: AgentTeamSkillPackage
    profile_key: str = Field(pattern=STABLE_KEY_PATTERN)
    profile_revision: str
    model_binding_revisions: dict[str, int]
    supported_assignment_modes: tuple[str, ...]
    # Issued by the server for this member's current actor. The runtime returns
    # it unchanged in its acknowledgement.
    runtime_instance_id: str = Field(pattern=RUNTIME_INSTANCE_ID_PATTERN)
    startup_instructions: tuple[str, ...] = Field(min_length=1, max_length=16)
    credential_ref: str = Field(min_length=1, max_length=1_024)

    @model_validator(mode="after")
    def validate_handoff(self) -> "AgentTeamRuntimeHandoff":
        _validate_reference(self.server_url, label="server_url")
        _validate_reference(self.credential_ref, label="credential_ref")
        ensure_agent_team_secret_free(self.model_dump(mode="json"))
        return self


class AgentTeamRuntimeIdentityStatus(AgentTeamSetupModel):
    """Which runtime instance acknowledged a member's handoff, and any change or refusal of it.

    ``unknown`` is a member that has not acknowledged, or acknowledged without
    an identity, as every acknowledgement did before the identity existed.
    ``current`` returned the identity the handoff carries now; ``changed`` did
    so after another identity (``previous_instance_id``) held the seat, and
    ``stale`` returned an earlier identity than the handoff carries now, as
    after a recovered credential. A runtime that returned an identity other
    than the issued one and was turned away is shown by ``refused_*``, beside
    whichever state the acknowledgement gives, until a matching acknowledgement
    clears it.
    """

    state: Literal["unknown", "current", "changed", "stale"] = "unknown"
    expected_instance_id: str | None = Field(default=None, pattern=RUNTIME_INSTANCE_ID_PATTERN)
    acknowledged_instance_id: str | None = Field(default=None, pattern=RUNTIME_INSTANCE_ID_PATTERN)
    previous_instance_id: str | None = Field(default=None, pattern=RUNTIME_INSTANCE_ID_PATTERN)
    changed_at: datetime | None = None
    refused_instance_id: str | None = Field(default=None, pattern=RUNTIME_INSTANCE_ID_PATTERN)
    refused_at: datetime | None = None


class AgentTeamRuntimeIdentityChangeAcknowledgement(AgentTeamSetupModel):
    """An operator's acknowledgement that a member's runtime identity changed, which settles the change.

    Both identities are named as the member's status shows them: the one that
    held the seat before (``previous_instance_id``) and the one that
    acknowledged since (``acknowledged_instance_id``, null when the new
    runtime sent no identity). The command is refused unless both still match,
    so an operator never settles a change they have not seen.
    """

    topology_key: str | None = Field(default=None, pattern=STABLE_KEY_PATTERN)
    previous_instance_id: str = Field(pattern=RUNTIME_INSTANCE_ID_PATTERN)
    acknowledged_instance_id: str | None = Field(pattern=RUNTIME_INSTANCE_ID_PATTERN)


class AgentTeamRuntimeIdentityChangeReceipt(AgentTeamSetupModel):
    schema_version: Literal["agent-team-runtime-identity-change-receipt-v1"] = (
        "agent-team-runtime-identity-change-receipt-v1"
    )
    topology_key: str = Field(pattern=STABLE_KEY_PATTERN)
    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    actor_id: int | None = Field(default=None, ge=1)
    previous_instance_id: str = Field(pattern=RUNTIME_INSTANCE_ID_PATTERN)
    acknowledged_instance_id: str | None = Field(default=None, pattern=RUNTIME_INSTANCE_ID_PATTERN)
    changed_at: datetime
    settled_at: datetime


class AgentTeamMemberStatus(AgentTeamSetupModel):
    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    actor_id: int | None = Field(default=None, ge=1)
    actor_name: str = Field(pattern=STABLE_KEY_PATTERN)
    display_name: str
    role: Literal["pm", "worker", "verifier"]
    desired: bool
    configured: bool
    lifecycle_state: AgentTeamMemberLifecycle
    enabled: bool
    directory_archived: bool = False
    profile_key: str = Field(pattern=STABLE_KEY_PATTERN)
    profile_revision: str | None = None
    binding_revisions: dict[str, int] = Field(default_factory=dict)
    skill_package: AgentTeamSkillPackage
    package_acknowledged: bool
    acknowledgement_state: Literal["missing", "current", "stale"] = "missing"
    runtime_identity: AgentTeamRuntimeIdentityStatus = Field(
        default_factory=AgentTeamRuntimeIdentityStatus
    )
    model_attestation: Literal["not_independently_attested"] = "not_independently_attested"
    credential_delivery_state: Literal[
        "pending",
        "delivered",
        "uncertain",
        "not_required",
    ]
    connection_state: Literal[
        "unobserved",
        "observed",
        "stale",
    ]
    last_seen_at: datetime | None = None
    queued_assignments: int | None = Field(default=None, ge=0)
    accepted_assignments: int | None = Field(default=None, ge=0)
    running_runs: int | None = Field(default=None, ge=0)
    runtime_ready: bool
    availability: Literal["availability_unknown"] = "availability_unknown"
    blocker_codes: tuple[str, ...] = Field(default=(), max_length=32)
    handoff: AgentTeamRuntimeHandoff | None = None
    declared_tool_tags: dict[str, tuple[str, ...]] = Field(default_factory=dict)
    unverified_tool_tags: dict[str, tuple[str, ...]] = Field(default_factory=dict)
    tool_capability_next_action: str | None = Field(default=None, max_length=500)
    primary_pm: bool | None = Field(default=None, exclude_if=lambda value: value is None)
    pm_harness_sessions_required: bool = Field(default=False, exclude_if=lambda value: not value)


class AgentTeamSetupStep(AgentTeamSetupModel):
    id: Literal[
        "authority",
        "master",
        "controller",
        "workers",
        "bindings",
        "verifier",
        "review",
    ]
    state: Literal["done", "warn", "blocked", "todo"]
    blocker_codes: tuple[str, ...] = Field(default=(), max_length=32)
    next_action: str | None = Field(default=None, max_length=255)


class AgentTeamStatusResponse(AgentTeamSetupModel):
    schema_version: Literal["agent-team-status-v1"] = (
        AGENT_TEAM_STATUS_SCHEMA_VERSION
    )
    topology_key: str | None = Field(default=None, pattern=STABLE_KEY_PATTERN)
    topology_revision: int | None = Field(default=None, ge=1)
    manifest_digest: str | None = Field(default=None, pattern=SHA256_PATTERN)
    topology_state: Literal[
        "absent",
        "configured",
        "onboarding",
        "runtime_ready",
        "blocked",
        "disabled",
    ]
    runtime_ready: bool
    availability: Literal["availability_unknown"] = "availability_unknown"
    blocker_codes: tuple[str, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_BLOCKERS,
    )
    steps: tuple[AgentTeamSetupStep, ...] = Field(max_length=7)
    members: tuple[AgentTeamMemberStatus, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_MEMBERS,
    )
    pending_action_ids: tuple[str, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_ACTIONS,
    )
    can_mutate: bool
    next_action: str | None = Field(default=None, max_length=255)
    feature_advertised: bool = True
    caller_binding: Literal["operator", "bound", "unbound"] = "operator"
    roster_scope: Literal["team", "workspace", "none"] = "workspace"
    # Set only when the caller is an agent whose principal holds no project role.
    access_notice: ProjectAccessNotice | None = None


class AgentTeamSetupReportCounts(AgentTeamSetupModel):
    """Bounded lifecycle and current-work counts without member internals."""

    desired: int = Field(ge=0, le=MAX_AGENT_TEAM_MEMBERS)
    configured: int = Field(ge=0, le=MAX_AGENT_TEAM_MEMBERS)
    credential_delivered: int = Field(ge=0, le=MAX_AGENT_TEAM_MEMBERS)
    onboarding: int = Field(ge=0, le=MAX_AGENT_TEAM_MEMBERS)
    connected: int = Field(ge=0, le=MAX_AGENT_TEAM_MEMBERS)
    runtime_ready: int = Field(ge=0, le=MAX_AGENT_TEAM_MEMBERS)
    blocked: int = Field(ge=0, le=MAX_AGENT_TEAM_MEMBERS)
    disabled: int = Field(ge=0, le=MAX_AGENT_TEAM_MEMBERS)
    queued_assignments: int = Field(ge=0)
    accepted_assignments: int = Field(ge=0)
    running_runs: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_member_counts(self) -> "AgentTeamSetupReportCounts":
        for field_name in (
            "configured",
            "credential_delivered",
            "onboarding",
            "connected",
            "runtime_ready",
            "blocked",
            "disabled",
        ):
            if getattr(self, field_name) > self.desired:
                raise ValueError(
                    f"{field_name} cannot exceed the desired member count"
                )
        if self.runtime_ready + self.blocked != self.desired:
            raise ValueError(
                "runtime_ready and blocked must partition desired members"
            )
        return self


class AgentTeamSetupReportEvidence(AgentTeamSetupModel):
    """Durable reconciliation evidence summarized without action payloads."""

    apply_runs: int = Field(ge=0)
    action_receipts: int = Field(ge=0)
    latest_apply_id: str | None = Field(
        default=None,
        pattern=r"^[0-9a-f]{32}$",
    )
    latest_apply_status: Literal[
        "running",
        "completed",
        "partial",
        "blocked",
    ] | None = None
    pending_actions: int = Field(ge=0, le=MAX_AGENT_TEAM_ACTIONS)


class AgentTeamTopologyMemberRead(AgentTeamSetupModel):
    """Which actor a team member is and which runtime reference runs it.

    Credential references, handoffs and acknowledgement payloads are never part
    of this read.
    """

    actor_key: str = Field(pattern=STABLE_KEY_PATTERN)
    actor_id: int | None = Field(default=None, ge=1)
    actor_name: str = Field(pattern=STABLE_KEY_PATTERN)
    display_name: str
    role: Literal["pm", "worker", "verifier"]
    desired: bool
    lifecycle_state: AgentTeamMemberLifecycle
    profile_key: str = Field(pattern=STABLE_KEY_PATTERN)
    runtime_ready: bool
    model_binding_keys: tuple[str, ...] = Field(default=(), max_length=16)
    default_model_binding_key: str | None = None
    runtime_ref: str = Field(min_length=1, max_length=1_024)
    primary_pm: bool | None = Field(default=None, exclude_if=lambda value: value is None)


class AgentTeamTopologyResponse(AgentTeamSetupModel):
    """The team as a reader sees it: members, roles, model bindings and runtime references."""

    schema_version: Literal["agent-team-topology-v1"] = AGENT_TEAM_TOPOLOGY_SCHEMA_VERSION
    topology_key: str | None = Field(default=None, pattern=STABLE_KEY_PATTERN)
    topology_revision: int | None = Field(default=None, ge=1)
    manifest_digest: str | None = Field(default=None, pattern=SHA256_PATTERN)
    topology_state: Literal[
        "absent",
        "configured",
        "onboarding",
        "runtime_ready",
        "blocked",
        "disabled",
    ]
    runtime_ready: bool
    availability: Literal["availability_unknown"] = "availability_unknown"
    pm_project_owners: tuple[PMProjectOwnerRead, ...] = Field(default=(), exclude_if=lambda value: not value)
    members: tuple[AgentTeamTopologyMemberRead, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_MEMBERS,
    )


class AgentTeamDispatchAvailability(AgentTeamSetupModel):
    """Explicitly withhold availability claims without task-bound evidence."""

    state: Literal["availability_unknown"] = "availability_unknown"
    task_id: int | None = Field(default=None, ge=1)
    assessment_id: int | None = Field(default=None, ge=1)
    planning_boundary: str | None = Field(default=None, max_length=255)
    dispatch_eligible: int | None = Field(default=None, ge=0)
    currently_available: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_unknown_availability(
        self,
    ) -> "AgentTeamDispatchAvailability":
        if any(
            value is not None
            for value in (
                self.task_id,
                self.assessment_id,
                self.planning_boundary,
                self.dispatch_eligible,
                self.currently_available,
            )
        ):
            raise ValueError(
                "availability_unknown cannot carry contextual eligibility claims"
            )
        return self


class AgentTeamSetupReport(AgentTeamSetupModel):
    """Portable redacted topology report derived only from current server state."""

    schema_version: Literal["agent-team-setup-report-v1"] = (
        AGENT_TEAM_REPORT_SCHEMA_VERSION
    )
    generated_at: datetime
    topology_key: str | None = Field(default=None, pattern=STABLE_KEY_PATTERN)
    topology_revision: int | None = Field(default=None, ge=1)
    manifest_digest: str | None = Field(default=None, pattern=SHA256_PATTERN)
    topology_state: Literal[
        "absent",
        "configured",
        "onboarding",
        "runtime_ready",
        "blocked",
        "disabled",
    ]
    runtime_ready: bool
    availability: Literal["availability_unknown"] = "availability_unknown"
    status_digest: str = Field(pattern=SHA256_PATTERN)
    counts: AgentTeamSetupReportCounts
    evidence: AgentTeamSetupReportEvidence
    dispatch_context: AgentTeamDispatchAvailability = Field(
        default_factory=AgentTeamDispatchAvailability
    )
    blocker_codes: tuple[str, ...] = Field(
        default=(),
        max_length=MAX_AGENT_TEAM_BLOCKERS,
    )

    @model_validator(mode="after")
    def validate_bounded_secret_free_report(self) -> "AgentTeamSetupReport":
        value = self.model_dump(mode="json")
        ensure_agent_team_secret_free(value)
        if len(canonical_json_bytes(value)) > MAX_AGENT_TEAM_REPORT_BYTES:
            raise ValueError(
                "Agent-team setup report exceeds "
                f"{MAX_AGENT_TEAM_REPORT_BYTES} canonical bytes"
            )
        if self.runtime_ready != (
            self.topology_state == "runtime_ready"
            and self.counts.blocked == 0
        ):
            raise ValueError(
                "Report runtime readiness must agree with state and counts"
            )
        return self
