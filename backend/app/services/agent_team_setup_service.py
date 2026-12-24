"""Operator-only agent-team validation, reconciliation, setup, and readiness."""

from __future__ import annotations

from app.services.agent_team_credentials import CredentialDeliveryError, AgentTeamCredentialSink, FilesystemAgentTeamCredentialSink

from app.services.operating_teams import teams_required
from app.commands import atomic_command, command_transaction, commit_or_flush, current_command, lock_planning

import hashlib
import json
import secrets
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING, Any
from uuid import uuid4

if TYPE_CHECKING:
    from app.services.pm_ownership_service import PMOwnership

from pydantic import ValidationError
from sqlalchemy import func, or_, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncSession
from sqlalchemy.orm import selectinload

from app.agent_contract import (
    AGENT_CONTRACT_FEATURES,
    AGENT_TEAM_MASTER_FEATURE,
    AGENT_TEAM_MULTI_PM_FEATURE,
    MODEL_AWARE_ROUTING_FEATURE,
    RUNTIME_INSTANCE_IDENTITY_FEATURE,
)
from app.config import get_settings
from app.models.agent import (
    AgentActor,
    AgentModelBinding,
    AgentModelCatalogEntry,
    AgentRun,
    AgentTeamActionReceipt as AgentTeamActionReceiptRecord,
    AgentTeamApplyRun,
    AgentTeamManagedObject,
    AgentTeamTopology,
    AgentTeamTopologyMember,
    AgentTaskAssignment,
    TaskEvent,
    new_runtime_instance_id,
)
from app.models.identity import CommandAudit
from app.models.pm import PMProjectOwner
from app.models.team_member import TeamMemberProfile
from app.schemas.agent import AgentActorUpdate
from app.schemas.agent_skill_bundle import SkillBundleCatalogResponse
from app.services.agent_skill_bundle_service import (
    AgentSkillBundleService,
    SkillBundleArtifactError,
)
from app.schemas.agent_team_setup import (
    AGENT_TEAM_PLAN_SCHEMA_VERSION,
    AGENT_TEAM_ROLE_RULE_FIELDS,
    MAX_AGENT_TEAM_ACTIONS,
    ROLE_SCOPE_PRESETS,
    AgentTeamActionReceipt,
    AgentTeamActionStatus,
    AgentTeamApplyRequest,
    AgentTeamApplyResponse,
    AgentTeamConnectApplyRequest,
    AgentTeamConnectPlanRequest,
    AgentTeamDirectoryEntry,
    AgentTeamDirectoryMember,
    AgentTeamDirectoryTeam,
    AgentTeamCurrentMember,
    AgentTeamCurrentSnapshot,
    AgentTeamManifestRequest,
    AgentTeamMaster,
    AgentTeamMemberLifecycle,
    AgentTeamMemberSpec,
    AgentTeamMemberStatus,
    AgentTeamPlanAction,
    AgentTeamPlanRequest,
    AgentTeamPlanWarning,
    AgentTeamReconciliationClass,
    AgentTeamReconciliationPlan,
    AgentTeamRemovalAgent,
    AgentTeamRemovalPreview,
    AgentTeamRename,
    AgentTeamWaitingRemovalPreview,
    AgentTeamRuntimeAcknowledgement,
    AgentTeamRuntimeAcknowledgementResponse,
    AgentTeamRuntimeHandoff,
    AgentTeamRuntimeIdentityChangeAcknowledgement,
    AgentTeamRuntimeIdentityChangeReceipt,
    AgentTeamRuntimeIdentityStatus,
    AgentTeamDispatchAvailability,
    AgentTeamSetupReport,
    AgentTeamSetupReportCounts,
    AgentTeamSetupReportEvidence,
    AgentTeamSetupStep,
    AgentTeamSkillPackage,
    AgentTeamStatusResponse,
    AgentTeamTopologyMemberRead,
    AgentTeamTopologyResponse,
    AgentTeamValidateResponse,
    build_agent_team_create_action,
    ensure_agent_team_secret_free,
    load_stored_agent_team_master,
    load_stored_agent_team_member,
    parse_agent_team_master,
    reconcile_agent_team_master,
    validation_error_item,
)
from app.utils.not_found import NotFoundError
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.services.agent_profile_catalog_service import (
    ALL_PROFILE_PRESETS,
    AgentProfileCatalogService,
)
from app.services.agent_routing_rollout import AgentRoutingTopologyReadiness
from app.services.network_access import build_network_access
from app.services.agent_service import (
    AGENT_PROFILE_IS_PERSON,
    AGENT_PROFILE_IS_PERSON_MESSAGE,
    PERSON_PROFILE_KIND,
    PM_HOLDS_WORK_EXECUTE,
    PM_WORK_EXECUTE_REFUSED,
    AgentConflictError,
    AgentPermissionError,
    AgentService,
    actor_scopes,
    hash_api_key,
    holds_refused_execution_scope,
    is_admin_reader,
    require_scope,
    validate_idempotency_key,
)
from app.admin_read import record_admin_read_grant
from app.utils.time import as_utc, utc_now


EXTRA_SCOPES_KEPT_ACTION = "agent_extra_scopes_kept"
EXTRA_SCOPES_REVOKED_ACTION = "agent_extra_scopes_revoked"
EXTRA_SCOPE_OPERATIONS = frozenset({"keep_extra_scopes", "revoke_extra_scopes"})
TEAM_REMOVED_EVENT = "agent.team_removed"
WAITING_MEMBER_REMOVED_EVENT = "agent.waiting_member_removed"
TEAM_REMOVED_CODE = "agent_team_removed"
TEAM_ACK_ARCHIVED_EVENT = "agent.team_runtime_acknowledgement_archived"
TEAM_SETTINGS_FIELDS = frozenset({"server_url", "credential_sink_ref", "required_server_features", "readiness_policy"})


def is_privileged_scope(scope: str) -> bool:
    """Whether keeping this scope outside a preset needs the operator's confirmation.

    Read scopes (admin:read among them) only read. admin, and every scope that
    writes or executes, widens what the actor may change.
    """
    return not scope.endswith(":read")


def extra_scopes_held(
    actor: AgentActor,
    scope_preset: str,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The actor's scopes outside its preset: (non-privileged, privileged), sorted.

    They are an owner's grants to one actor. An apply keeps the non-privileged
    ones and the privileged ones the operator confirmed keeping (a privileged
    one nobody confirmed is drift); only an explicit revoke_extra_scopes action
    removes the rest.
    """
    extras = set(actor_scopes(actor)).difference(ROLE_SCOPE_PRESETS[scope_preset])
    return (
        tuple(sorted(scope for scope in extras if not is_privileged_scope(scope))),
        tuple(sorted(scope for scope in extras if is_privileged_scope(scope))),
    )


def refused_extra_scopes(role: str, scopes: tuple[str, ...]) -> tuple[str, ...]:
    """The scopes among these that an actor of this role may not hold at all.

    No confirmation keeps them: a PM member's work:execute is never kept by an
    apply, and only the revoke_extra_scopes action removes it from a member the
    apply leaves unchanged.
    """
    return tuple(scope for scope in scopes if holds_refused_execution_scope(role, (scope,)))


def stored_privileged_confirmations(record: AgentTeamTopologyMember | None) -> frozenset[str]:
    """The privileged extras the operator confirmed keeping for this member, as stored."""
    if record is None:
        return frozenset()
    return frozenset(_json_loads(record.confirmed_privileged_scopes, []))


def unconfirmed_privileged_scopes(
    actor: AgentActor,
    member: AgentTeamMemberSpec,
    confirmed: frozenset[str],
) -> tuple[str, ...]:
    """Privileged extras the actor holds that no operator confirmed keeping.

    They are scope drift: the member's update drops them unless the operator
    confirms its keep_extra_scopes action. A scope the member's role may not
    hold at all is reported apart and is never offered for keeping.
    """
    _, held_privileged = extra_scopes_held(actor, member.scope_preset)
    refused = refused_extra_scopes(member.role, held_privileged)
    return tuple(
        scope
        for scope in held_privileged
        if scope not in refused and scope not in confirmed
    )


def preset_scopes_missing(actor: AgentActor, scope_preset: str) -> bool:
    """Whether the actor lacks any scope of its preset, which is scope drift."""
    return not set(ROLE_SCOPE_PRESETS[scope_preset]).issubset(actor_scopes(actor))


def extra_scope_action_id(operation: str, actor_key: str) -> str:
    return f"{operation.replace('_', '-')}-{actor_key}"


def record_extra_scopes_change(
    db: AsyncSession,
    *,
    action: str,
    actor: AgentActor,
    actor_key: str,
    topology_key: str,
    plan_action_id: str,
    scopes: list[str] | tuple[str, ...],
    previous_scopes: list[str],
    reason: str,
) -> None:
    """Audit extra scopes an apply kept or removed, the way admin:read grants are."""
    authority = db.info.get("authority")
    db.add(
        CommandAudit(
            principal_id=authority.principal_id if authority is not None else None,
            action=action,
            source=authority.source if authority is not None else "operator",
            correlation_id=(
                authority.correlation_id if authority is not None else uuid4().hex
            ),
            reason=authority.reason if authority is not None else None,
            details={
                "actor_id": actor.id,
                "actor_key": actor_key,
                "topology_key": topology_key,
                "plan_action_id": plan_action_id,
                "scopes": sorted(scopes),
                "privileged_scopes": sorted(
                    scope for scope in scopes if is_privileged_scope(scope)
                ),
                "reason": reason,
                "previous_scopes": sorted(previous_scopes),
                "resulting_scopes": sorted(actor_scopes(actor)),
            },
        )
    )


ACK_WINDOW_SECONDS = 60
ACK_ATTEMPT_LIMIT = 5
TEAM_STARTER_FEATURES = ("actor-roster-v1", AGENT_TEAM_MASTER_FEATURE, MODEL_AWARE_ROUTING_FEATURE)


class AgentTeamSetupConflictError(AgentConflictError):
    """Stable conflict envelope shared by setup REST and MCP reads."""

    def __init__(self, code: str, message: str, **context: Any):
        self.code = code
        self.message = message
        self.context = context
        super().__init__(message)

    def detail(self) -> dict[str, Any]:
        from app.refusal_next_steps import with_next_step

        return with_next_step({"code": self.code, "message": self.message, **self.context})


class AgentTeamSetupPermissionError(AgentPermissionError):
    """A refused setup command with a stable code of its own, reported as 403."""

    def __init__(self, code: str, message: str, **context: Any):
        self.code = code
        self.message = message
        self.context = context
        super().__init__(message)

    def detail(self) -> dict[str, Any]:
        from app.refusal_next_steps import with_next_step

        return with_next_step({"code": self.code, "message": self.message, **self.context})


CALLER_NOT_BOUND_BLOCKER = "caller_not_bound_to_topology"
# An agent key reaches the other members' rows only through a workspace role, so a
# team-setup write by an agent that is not a workspace operator is refused up front.
WORKSPACE_ROLE_REQUIRED = "workspace_role_required"


class AgentTeamCallerUnboundError(AgentPermissionError):
    """A PM asked for team status but is not bound to any live topology."""


@dataclass(frozen=True)
class AgentTeamMembershipBoundary:
    """Current topology/revision and active member set for exact-actor routing."""

    topology_id: int
    topology_key: str
    topology_revision: int
    primary_actor_id: int | None
    member_actor_ids: frozenset[int]
    runtime_ready_actor_ids: frozenset[int]
    # Declared members that are not runtime-ready now, for refusals that must say who is missing.
    non_ready_actors: tuple[dict[str, Any], ...] = ()
    maximum_runtime_staleness_seconds: int | None = None
    topology_runtime_ready: bool = False
    topology_blocker_codes: tuple[str, ...] = ()
    # Every actor bound to the topology, disabled members included. Work can be taken away from any of
    # them; only runtime-ready members can be given work.
    owner_actor_ids: frozenset[int] = frozenset()
    project_ownership: "PMOwnership | None" = None
    required_ready_actor_ids: frozenset[int] | None = None

    def responsible_pm(self, project_id: int | None) -> int | None:
        if self.project_ownership is not None:
            return self.project_ownership.owner(project_id)[0]
        return self.primary_actor_id


RUNTIME_READINESS_RULE = (
    "An actor is runtime-ready when it matches its declared role, scopes, profile and model bindings, its runtime "
    "handoff is issued, its current runtime acknowledgement (package, profile and model-binding revisions, runtime "
    "instance identity) is recorded, its credential is delivered, it is enabled and active, and it polled its queue "
    "within the last {seconds} seconds. blocker_codes name what is missing."
)
# A caller that is acting right now needs no recent poll, but must hold every other readiness condition.
CALLER_PRESENCE_BLOCKERS = frozenset({"runtime_stale", "runtime_unobserved"})


def _iso_or_none(value: Any) -> str | None:
    return as_utc(value).isoformat() if value is not None else None


def readiness_refusal_context(
    boundary: AgentTeamMembershipBoundary,
    *,
    required_actor_ids: frozenset[int] | None = None,
) -> dict[str, Any]:
    """Name the non-ready actors and the readiness rule for a refusal.

    ``required_actor_ids`` can narrow the team boundary to the exact actors the request needs.
    """

    seconds = boundary.maximum_runtime_staleness_seconds
    if required_actor_ids is None:
        required_actor_ids = boundary.required_ready_actor_ids
    return {
        "topology_key": boundary.topology_key,
        "topology_revision": boundary.topology_revision,
        "readiness_rule": RUNTIME_READINESS_RULE.format(seconds=seconds if seconds is not None else "the configured number of"),
        "maximum_runtime_staleness_seconds": seconds,
        "non_ready_actors": [
            {**row, "blocks_this_request": required_actor_ids is None or row["actor_id"] in required_actor_ids}
            for row in boundary.non_ready_actors
        ],
    }


def _json_loads(value: str | None, fallback: Any) -> Any:
    try:
        parsed = json.loads(value) if value else fallback
    except (json.JSONDecodeError, TypeError):
        return fallback
    return parsed


def _canonical_json(value: Any) -> str:
    ensure_agent_team_secret_free(value)
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _member_contract_outdated(
    record: AgentTeamTopologyMember | None,
    desired: AgentTeamMemberSpec,
) -> bool:
    """Say whether a member's stored contract breaks today's role rules.

    The member row is what acknowledgement checks, so status reads the same
    contract; the manifest entry is used only for a member without a row. A
    row that cannot be read at all is treated as outdated, so the member
    stays out of dispatch instead of failing status for the whole team.
    """

    if record is None:
        return desired.role_rule_violation() is not None
    try:
        stored = load_stored_agent_team_member(record.desired_member_payload)
    except ValueError:
        return True
    return stored.role_rule_violation() is not None


class AgentTeamSetupService:
    """Reconcile one portable topology without making the UI a control plane."""

    def __init__(
        self,
        db: AsyncSession,
        *,
        credential_sink: AgentTeamCredentialSink | None = None,
        skill_bundle_service: AgentSkillBundleService | None = None,
    ):
        self.db = db
        settings = get_settings()
        self.credential_sink = credential_sink or FilesystemAgentTeamCredentialSink(
            directory=getattr(settings, "agent_team_credential_sink_dir", ""),
            reference=getattr(
                settings,
                "agent_team_credential_sink_ref",
                "agent-team-secure-sink",
            ),
        )
        self.skill_bundle_service = skill_bundle_service or AgentSkillBundleService()

    @staticmethod
    def _require_operator(actor: AgentActor) -> None:
        require_scope(actor, "admin")
        if actor.name == "bootstrap-agent":
            raise AgentPermissionError(
                "The bootstrap provisioning identity cannot reconcile agent teams"
            )

    def _require_workspace_operator_role(self) -> None:
        """Refuse a team-setup plan or write by an agent key that is not a workspace operator.

        A plan reads, and a write changes, other members' rows, and an agent sees those only
        through a workspace role; without one a member it cannot see would be reported
        as missing. The admin scope alone does not make an agent an operator in a
        managed workspace, and the refusal never widens what the key may read. A
        trusted-local admin agent, a person and the admin key are operators already.
        """

        authority = self.db.info.get("authority")
        if authority is None or authority.kind != "agent" or authority.operator:
            return
        held = (
            f"its workspace role is {authority.workspace_role}"
            if authority.workspace_role is not None
            else "it has no workspace role"
        )
        raise AgentTeamSetupPermissionError(
            WORKSPACE_ROLE_REQUIRED,
            "This agent key holds the admin scope, but "
            + held
            + ". Planning or changing the agent team needs the workspace operator role.",
            principal_id=authority.principal_id,
            workspace_role=authority.workspace_role,
        )

    @staticmethod
    def _principal_key(actor: AgentActor) -> str:
        return f"actor:{actor.id}" if actor.id > 0 else actor.name

    @staticmethod
    def _supported_features() -> frozenset[str]:
        return frozenset(
            {
                *AGENT_CONTRACT_FEATURES,
                MODEL_AWARE_ROUTING_FEATURE,
                AGENT_TEAM_MASTER_FEATURE,
            }
        )

    def _skill_catalog(self) -> SkillBundleCatalogResponse:
        try:
            return self.skill_bundle_service.catalog()
        except SkillBundleArtifactError as exc:
            raise AgentTeamSetupConflictError(
                "agent_team_skill_catalog_unavailable",
                "The immutable agent role-package catalog is unavailable",
            ) from exc

    def _role_package_blocker(
        self, member: AgentTeamMemberSpec
    ) -> str | None:
        """Check one pin against the integrity-checked current and retained catalog."""
        entry = next(
            (
                item
                for item in self._skill_catalog().skills
                if (item.name, item.version)
                == (member.skill_package.name, member.skill_package.version)
            ),
            None,
        )
        if entry is None:
            return "role_package_missing"
        if member.skill_package.sha256 not in {
            archive.sha256 for archive in entry.archives
        }:
            return "role_package_checksum_mismatch"
        return None

    async def _compatibility_blockers(
        self,
        manifest: AgentTeamMaster,
        *,
        new_member: AgentTeamMemberSpec | None = None,
    ) -> tuple[str, ...]:
        blockers: set[str] = set()
        missing_features = set(manifest.required_server_features).difference(
            self._supported_features()
        )
        if missing_features:
            blockers.add("required_server_feature_missing")

        catalog = self._skill_catalog()
        packages = {
            (entry.name, entry.version): entry for entry in catalog.skills
        }
        members = (new_member,) if new_member is not None else manifest.all_members
        current_members = {}
        if new_member is None:
            snapshot = await self._current_snapshot(manifest)
            current_members = {item.actor_key: item for item in snapshot.members}
        require_existing = await teams_required(self.db)
        profile_keys = set() if require_existing else {item["key"] for item in ALL_PROFILE_PRESETS}
        existing_profile_rows = (
            await self.db.execute(
                select(TeamMemberProfile.seed_key).where(
                    TeamMemberProfile.seed_key.in_(
                        [member.profile_key for member in members]
                    )
                )
            )
        ).scalars()
        profile_keys.update(key for key in existing_profile_rows if key)

        binding_keys = sorted(
            {
                key
                for member in members
                for key in member.model_binding_keys
            }
        )
        catalog_rows = (
            await self.db.execute(
                select(AgentModelCatalogEntry).where(
                    AgentModelCatalogEntry.key.in_(binding_keys)
                )
            )
        ).scalars()
        model_entries = {entry.key: entry for entry in catalog_rows}

        for member in members:
            if member.profile_key not in profile_keys:
                blockers.add("profile_reference_missing")
            current = current_members.get(member.actor_key)
            package_pin_requires_verification = (
                current is None
                or member.skill_package != current.desired_spec.skill_package
            )
            if package_pin_requires_verification:
                package = packages.get(
                    (member.skill_package.name, member.skill_package.version)
                )
                if package is None:
                    blockers.add("role_package_missing")
                elif member.skill_package.sha256 not in {
                    archive.sha256 for archive in package.archives
                }:
                    blockers.add("role_package_checksum_mismatch")
            for key in member.model_binding_keys:
                entry = model_entries.get(key)
                if entry is None:
                    blockers.add("model_catalog_entry_missing")
                elif not entry.enabled:
                    blockers.add("model_catalog_entry_disabled")
            if not (
                member.credential_ref == manifest.credential_sink_ref
                or member.credential_ref.startswith(
                    f"{manifest.credential_sink_ref}/"
                )
            ):
                blockers.add("credential_sink_reference_mismatch")

        if not require_existing and (
            not self.credential_sink.available or self.credential_sink.reference != manifest.credential_sink_ref
        ):
            blockers.add("credential_sink_unavailable")
        if not all((await self._person_profile_links(members)).values()):
            blockers.add(AGENT_PROFILE_IS_PERSON)
        return tuple(sorted(blockers))

    async def _person_profile_links(
        self,
        members: tuple[AgentTeamMemberSpec, ...],
    ) -> dict[str, bool]:
        """Members whose profile is a person's, by actor key: True when their actor already has that link.

        A new link is refused; a link the actor already had is kept and reported as a warning.
        """
        keys = {member.profile_key for member in members}
        rows = {
            seed_key: (profile_id, kind)
            for seed_key, profile_id, kind in (
                await self.db.execute(
                    select(
                        TeamMemberProfile.seed_key,
                        TeamMemberProfile.id,
                        TeamMemberProfile.profile_kind,
                    ).where(TeamMemberProfile.seed_key.in_(keys))
                )
            ).all()
        }
        preset_kinds = {
            item["key"]: item["profile_kind"] for item in ALL_PROFILE_PRESETS
        }
        links: dict[str, bool] = {}
        for member in members:
            profile_id, kind = rows.get(
                member.profile_key,
                (None, preset_kinds.get(member.profile_key)),
            )
            if kind != PERSON_PROFILE_KIND:
                continue
            actor = await self._actor_by_name(member.actor_name)
            links[member.actor_key] = (
                profile_id is not None
                and actor is not None
                and actor.profile_id == profile_id
            )
        return links

    async def validate(
        self,
        actor: AgentActor,
        request: AgentTeamManifestRequest,
    ) -> AgentTeamValidateResponse:
        """Validate canonical bytes plus current server/package compatibility."""

        self._require_operator(actor)
        manifest = parse_agent_team_master(request.manifest)
        blockers = await self._compatibility_blockers(manifest)
        return AgentTeamValidateResponse(
            valid=not blockers,
            manifest_digest=manifest.digest(),
            normalized_manifest=manifest,
            blocker_codes=blockers,
        )

    async def _topology(
        self,
        topology_key: str,
        *,
        for_update: bool = False,
        load_members: bool = False,
    ) -> AgentTeamTopology | None:
        options: list[Any] = []
        if load_members:
            options.extend(
                [
                    selectinload(AgentTeamTopology.members)
                    .selectinload(AgentTeamTopologyMember.actor)
                    .selectinload(AgentActor.profile)
                    .selectinload(TeamMemberProfile.skills),
                    selectinload(AgentTeamTopology.members)
                    .selectinload(AgentTeamTopologyMember.actor)
                    .selectinload(AgentActor.model_bindings)
                    .selectinload(AgentModelBinding.model_catalog),
                    selectinload(AgentTeamTopology.apply_runs).selectinload(
                        AgentTeamApplyRun.action_receipts
                    ),
                ]
            )
        query = select(AgentTeamTopology).where(
            AgentTeamTopology.topology_key == topology_key
        )
        if options:
            query = query.options(*options).execution_options(
                populate_existing=True
            )
        if for_update:
            if self.db.get_bind().dialect.name == "sqlite":
                await self.db.execute(
                    text(
                        "UPDATE agent_team_topologies SET id = id "
                        "WHERE topology_key = :topology_key"
                    ),
                    {"topology_key": topology_key},
                )
            query = query.with_for_update()
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def _current_snapshot(
        self,
        manifest: AgentTeamMaster,
    ) -> AgentTeamCurrentSnapshot:
        topology = await self._topology(
            manifest.topology_key,
            load_members=True,
        )
        if topology is None:
            return AgentTeamCurrentSnapshot(
                topology_key=manifest.topology_key,
                revision=0,
            )
        retired_keys = {
            member.actor_key for member in topology.members
            if member.lifecycle_state == "disabled"
            and member.actor is not None and member.actor.directory_archived
        }
        if retired_keys:
            try:
                saved = load_stored_agent_team_master(topology.manifest_payload)
            except ValueError:
                retired_keys.clear()
            else:
                retired_keys.difference_update(member.actor_key for member in saved.all_members)
                retired_keys.difference_update(member.actor_key for member in manifest.all_members)
        try:
            declared = {member.actor_key for member in load_stored_agent_team_master(topology.manifest_payload).all_members}
        except ValueError:
            declared = None
        members: list[AgentTeamCurrentMember] = []
        for member in topology.members:
            if member.actor_key in retired_keys:
                continue
            try:
                desired = load_stored_agent_team_member(
                    member.desired_member_payload
                )
            except ValueError as exc:
                raise AgentTeamSetupConflictError(
                    "agent_team_stored_member_invalid",
                    "Stored agent-team member contract is invalid",
                    actor_key=member.actor_key,
                ) from exc
            members.append(
                AgentTeamCurrentMember(
                    actor_key=member.actor_key,
                    actor_id=member.actor_id,
                    actor_name=member.actor_name,
                    topology_key=topology.topology_key,
                    object_revision=member.object_revision,
                    lifecycle_state=member.lifecycle_state,
                    declared=declared is None or member.actor_key in declared,
                    desired_spec=desired,
                )
            )
        return AgentTeamCurrentSnapshot(
            topology_key=topology.topology_key,
            revision=topology.revision,
            manifest_digest=topology.manifest_digest,
            members=tuple(members),
        )

    @staticmethod
    def _action_with(
        action: AgentTeamPlanAction,
        **updates: Any,
    ) -> AgentTeamPlanAction:
        values = action.model_dump(mode="json")
        values.update(updates)
        values.pop("action_digest", None)
        values["action_digest"] = _digest(values)
        return AgentTeamPlanAction.model_validate(values)

    @staticmethod
    def _extra_scope_plan_items(
        *,
        manifest: AgentTeamMaster,
        member: AgentTeamMemberSpec,
        member_action: AgentTeamPlanAction,
        actor: AgentActor,
        confirmed: frozenset[str] = frozenset(),
    ) -> tuple[list[AgentTeamPlanAction], list[AgentTeamPlanWarning]]:
        """Report the actor's scopes beyond its preset and offer what may change them.

        Non-privileged extras, and the privileged ones an operator already
        confirmed keeping (stored on the member), are kept by every apply and
        named in a keep_extra_scopes note. Other privileged extras are named in
        a privileged_extra_scopes note: they are drift, so the member's action
        is an update or adoption that drops them unless the operator confirms
        its keep_extra_scopes action, and that confirmation is stored. Any
        extra is removed only through the revoke_extra_scopes action.
        A privileged extra the member's role may not hold at all (work:execute
        for a PM member) is named in a pm_holds_work_execute note instead and
        is never offered for keeping: an update or adoption drops it.
        """

        kept, held_privileged = extra_scopes_held(actor, member.scope_preset)
        refused = refused_extra_scopes(member.role, held_privileged)
        privileged = tuple(scope for scope in held_privileged if scope not in refused)
        unconfirmed = tuple(scope for scope in privileged if scope not in confirmed)
        kept = tuple(sorted((*kept, *(scope for scope in privileged if scope in confirmed))))
        warnings = [
            AgentTeamPlanWarning(
                code=code,
                actor_key=member.actor_key,
                actor_name=member.actor_name,
                display_name=member.display_name,
                scopes=scopes,
            )
            for code, scopes in (
                ("keep_extra_scopes", kept),
                ("privileged_extra_scopes", unconfirmed),
                (PM_HOLDS_WORK_EXECUTE, refused),
            )
            if scopes
        ]

        def scope_action(operation: str, before: tuple[str, ...], after: tuple[str, ...]) -> AgentTeamPlanAction:
            values = {
                "action_id": extra_scope_action_id(operation, member.actor_key),
                "reconciliation_class": AgentTeamReconciliationClass.SAFE_UPDATE.value,
                "operation": operation,
                "actor_key": member.actor_key,
                "target_actor_id": actor.id,
                "expected_object_revision": None,
                "expected_actor_revision": None,
                "before": {"scopes": list(before)},
                "after": {"scopes": list(after)},
                "preconditions": {
                    "manifest_digest": manifest.digest(),
                    "topology_key": manifest.topology_key,
                },
                "blocker_code": None,
                "requires_explicit_confirmation": True,
                "authority_change": True,
            }
            return AgentTeamPlanAction.model_validate(
                {**values, "action_digest": _digest(values)}
            )

        actions: list[AgentTeamPlanAction] = []
        if unconfirmed:
            actions.append(scope_action("keep_extra_scopes", unconfirmed, unconfirmed))
        if kept or held_privileged:
            actions.append(
                scope_action(
                    "revoke_extra_scopes",
                    tuple(sorted({*kept, *held_privileged})),
                    (),
                )
            )
        return actions, warnings

    async def _actor_by_name(self, name: str) -> AgentActor | None:
        result = await self.db.execute(
            select(AgentActor)
            .options(
                selectinload(AgentActor.profile).selectinload(
                    TeamMemberProfile.skills
                ),
                selectinload(AgentActor.model_bindings).selectinload(
                    AgentModelBinding.model_catalog
                ),
            )
            .where(AgentActor.name == name)
        )
        return result.scalar_one_or_none()

    @staticmethod
    def _actual_member_drift(
        actor: AgentActor,
        desired: AgentTeamMemberSpec,
        confirmed_privileged: frozenset[str] = frozenset(),
    ) -> tuple[tuple[str, ...], bool]:
        blockers: set[str] = set()
        authority_change = False
        if actor.role != desired.role:
            blockers.add("actor_role_mismatch")
            authority_change = True
        # Scopes beyond the preset are an owner's grants, reported apart. A
        # privileged one is drift until an operator confirms keeping it.
        if preset_scopes_missing(actor, desired.scope_preset) or (
            unconfirmed_privileged_scopes(actor, desired, confirmed_privileged)
        ):
            blockers.add("actor_scope_mismatch")
            authority_change = True
        if actor.profile is None or actor.profile.seed_key != desired.profile_key:
            blockers.add("actor_profile_mismatch")
            authority_change = True
        elif (
            not actor.profile.automation_enabled
            or desired.assignment_modes
            and not set(desired.assignment_modes).issubset(
                set(actor.profile.assignment_modes or [])
            )
        ):
            blockers.add("profile_assignment_mode_mismatch")
        bindings = {
            binding.model_catalog.key: binding
            for binding in actor.model_bindings
            if binding.model_catalog is not None
        }
        for key in desired.model_binding_keys:
            binding = bindings.get(key)
            if binding is None or not binding.selectable:
                blockers.add("model_binding_missing_or_disabled")
            elif (
                key == desired.default_model_binding_key
                and not binding.is_default
            ):
                blockers.add("default_model_binding_mismatch")
        if actor.lifecycle_state == "disabled":
            blockers.add("actor_disabled")
        return tuple(sorted(blockers)), authority_change

    async def _topology_identity_mismatch(
        self,
        manifest: AgentTeamMaster,
        *,
        expected_topology_key: str | None,
    ) -> AgentTeamSetupConflictError:
        configured = sorted(
            (
                await self.db.execute(select(AgentTeamTopology.topology_key))
            ).scalars()
        )
        target = expected_topology_key or (
            configured[0] if len(configured) == 1 else None
        )
        if target == manifest.topology_key:
            target = None
        context: dict[str, Any] = {
            "draft_topology_key": manifest.topology_key,
            "configured_topology_keys": configured,
        }
        if expected_topology_key is not None:
            context["expected_topology_key"] = expected_topology_key
        message = (
            f"The draft names topology {manifest.topology_key!r}, not the "
            f"configured team {target!r}; set topology_key to {target!r} to "
            "preview changes to that team"
            if target is not None
            else f"The draft names topology {manifest.topology_key!r}, which "
            "is not configured; set topology_key to a configured team's key, "
            "or plan a new topology with expected_topology_revision 0"
        )
        return AgentTeamSetupConflictError(
            "agent_team_topology_identity_mismatch",
            message,
            **context,
        )

    async def plan(
        self,
        actor: AgentActor,
        request: AgentTeamPlanRequest,
    ) -> AgentTeamReconciliationPlan:
        """Return the exact current redacted plan without mutating any object.

        The one write is housekeeping that changes no plan: stored keep
        confirmations of scopes the actors no longer hold are forgotten.
        """

        self._require_operator(actor)
        # A plan built from the rows the key can see would report hidden members as missing.
        self._require_workspace_operator_role()
        manifest = parse_agent_team_master(request.manifest)
        expected_key = request.expected_topology_key
        if expected_key is not None and expected_key != manifest.topology_key:
            raise await self._topology_identity_mismatch(
                manifest,
                expected_topology_key=expected_key,
            )
        snapshot = await self._current_snapshot(manifest)
        if snapshot.revision != request.expected_topology_revision:
            if snapshot.revision == 0:
                # The caller expects an existing team, but the draft names a
                # topology that does not exist: a fresh revision cannot help.
                raise await self._topology_identity_mismatch(
                    manifest,
                    expected_topology_key=expected_key,
                )
            raise AgentTeamSetupConflictError(
                "agent_team_topology_revision_conflict",
                "Topology revision changed; request a fresh setup plan",
                expected_topology_revision=request.expected_topology_revision,
                current_topology_revision=snapshot.revision,
            )
        topology = await self._topology(manifest.topology_key) if snapshot.revision else None
        if topology is not None:
            primary_key = next((row.actor_key for row in snapshot.members
                                if row.actor_id is not None and row.actor_id == topology.primary_actor_id), None)
            if primary_key is None:
                try:
                    primary_key = load_stored_agent_team_master(topology.manifest_payload).controller.actor_key
                except ValueError:
                    pass  # A valid proposal can repair the manifest for a team with no bound primary.
            if primary_key is not None and manifest.controller.actor_key != primary_key:
                raise AgentTeamSetupConflictError(
                    "agent_team_primary_transfer_required",
                    "Use the primary PM transfer command to change the controller seat.",
                    actor_key=primary_key,
                )
        await self._forget_confirmations_not_held(manifest.topology_key)
        baseline = reconcile_agent_team_master(manifest, snapshot)
        compatibility = set(await self._compatibility_blockers(manifest))
        person_profile_links = await self._person_profile_links(manifest.all_members)
        desired_by_key = {
            member.actor_key: member for member in manifest.all_members
        }
        reference_rows = (
            await self.db.execute(
                select(
                    AgentTeamTopologyMember.runtime_ref,
                    AgentTeamTopologyMember.credential_ref,
                    AgentTeamTopologyMember.actor_key,
                    AgentTeamTopology.topology_key,
                )
                .join(
                    AgentTeamTopology,
                    AgentTeamTopology.id
                    == AgentTeamTopologyMember.topology_id,
                )
                .where(
                    or_(
                        AgentTeamTopologyMember.runtime_ref.in_(
                            [member.runtime_ref for member in manifest.all_members]
                        ),
                        AgentTeamTopologyMember.credential_ref.in_(
                            [
                                member.credential_ref
                                for member in manifest.all_members
                            ]
                        ),
                    )
                )
            )
        ).all()
        runtime_reference_owners = {
            runtime_ref: (owner_topology_key, owner_actor_key)
            for (
                runtime_ref,
                _,
                owner_actor_key,
                owner_topology_key,
            ) in reference_rows
        }
        credential_reference_owners = {
            credential_ref: (owner_topology_key, owner_actor_key)
            for (
                _,
                credential_ref,
                owner_actor_key,
                owner_topology_key,
            ) in reference_rows
        }
        # Members of this topology whose key delivery is unconfirmed. Only a
        # plan that changes one of them, or takes over its credential or
        # runtime reference, is blocked; any other plan names them in a warning.
        unconfirmed_delivery = {
            record.actor_key: record
            for record in (
                await self.db.execute(
                    select(AgentTeamTopologyMember)
                    .join(
                        AgentTeamTopology,
                        AgentTeamTopology.id
                        == AgentTeamTopologyMember.topology_id,
                    )
                    .where(
                        AgentTeamTopology.topology_key
                        == manifest.topology_key,
                        AgentTeamTopologyMember.credential_delivery_state.in_(
                            ("pending", "uncertain")
                        ),
                    )
                )
            ).scalars()
        }
        warnings: list[AgentTeamPlanWarning] = []
        actions: list[AgentTeamPlanAction] = []
        member_specific_blockers = {
            "required_server_feature_missing",
            "profile_reference_missing",
            "role_package_missing",
            "role_package_checksum_mismatch",
            "model_catalog_entry_missing",
            "model_catalog_entry_disabled",
            "credential_sink_reference_mismatch",
        }

        existing_only = await teams_required(self.db)
        for action in baseline.actions:
            desired = desired_by_key.get(action.actor_key)
            current = next(
                (
                    item
                    for item in snapshot.members
                    if item.actor_key == action.actor_key
                ),
                None,
            )
            adjusted = action
            # The live actor this member's action keeps or changes, whose
            # scopes beyond its preset the plan reports.
            scope_actor: AgentActor | None = None
            # Adoption has no member record yet, so nothing is confirmed.
            scope_confirmations: frozenset[str] = frozenset()
            if (
                desired is not None
                and action.operation != "no_change"
                and any(
                    record.actor_key != action.actor_key
                    and (
                        record.credential_ref == desired.credential_ref
                        or record.runtime_ref == desired.runtime_ref
                    )
                    for record in unconfirmed_delivery.values()
                )
            ):
                # This member would take over the credential or runtime of a
                # member whose key delivery is unconfirmed; recover that one first.
                adjusted = self._action_with(
                    action,
                    reconciliation_class=(
                        AgentTeamReconciliationClass.BLOCKED_CONFLICT.value
                    ),
                    operation="blocked",
                    blocker_code="credential_delivery_uncertain",
                )
                actions.append(adjusted)
                continue
            if desired is not None:
                expected_owner = (
                    manifest.topology_key,
                    desired.actor_key,
                )
                if (
                    runtime_reference_owners.get(desired.runtime_ref)
                    not in {None, expected_owner}
                ):
                    adjusted = self._action_with(
                        action,
                        reconciliation_class=(
                            AgentTeamReconciliationClass.BLOCKED_CONFLICT.value
                        ),
                        operation="blocked",
                        blocker_code="cross_topology_runtime_reference",
                    )
                    actions.append(adjusted)
                    continue
                if (
                    credential_reference_owners.get(desired.credential_ref)
                    not in {None, expected_owner}
                ):
                    adjusted = self._action_with(
                        action,
                        reconciliation_class=(
                            AgentTeamReconciliationClass.BLOCKED_CONFLICT.value
                        ),
                        operation="blocked",
                        blocker_code="cross_topology_credential_reference",
                    )
                    actions.append(adjusted)
                    continue
            # Existing, unchanged pins are already trusted by the persisted
            # member record.  The catalog may have retired their release; only
            # a changed/new pin needs fresh retained-byte verification.
            package_pin_requires_verification = bool(
                desired is not None
                and (
                    current is None
                    or desired.skill_package
                    != current.desired_spec.skill_package
                )
            )
            member_package_blocker = (
                self._role_package_blocker(desired)
                if package_pin_requires_verification and desired is not None
                else None
            )
            relevant_compatibility = compatibility.difference(
                {"role_package_missing", "role_package_checksum_mismatch"}
            )
            if desired is not None and (
                relevant_compatibility.intersection(member_specific_blockers)
                or member_package_blocker is not None
            ):
                code = member_package_blocker or sorted(
                    relevant_compatibility.intersection(member_specific_blockers)
                )[0]
                adjusted = self._action_with(
                    action,
                    reconciliation_class=(
                        AgentTeamReconciliationClass.BLOCKED_CONFLICT.value
                    ),
                    operation="blocked",
                    blocker_code=code,
                )
                actions.append(adjusted)
                continue
            if desired is not None and desired.actor_key in person_profile_links:
                if not person_profile_links[desired.actor_key]:
                    # The action would newly link this agent to a person's profile.
                    actions.append(
                        self._action_with(
                            action,
                            reconciliation_class=(
                                AgentTeamReconciliationClass.BLOCKED_CONFLICT.value
                            ),
                            operation="blocked",
                            blocker_code=AGENT_PROFILE_IS_PERSON,
                        )
                    )
                    continue
                # A link the actor already had is kept and named in a warning.
                warnings.append(
                    AgentTeamPlanWarning(
                        code=AGENT_PROFILE_IS_PERSON,
                        actor_key=desired.actor_key,
                        actor_name=desired.actor_name,
                        display_name=desired.display_name,
                    )
                )

            if action.reconciliation_class == AgentTeamReconciliationClass.CREATE:
                assert desired is not None
                existing_actor = await self._actor_by_name(desired.actor_name)
                if existing_actor is None:
                    if "credential_sink_unavailable" in compatibility:
                        adjusted = self._action_with(
                            action,
                            reconciliation_class=(
                                AgentTeamReconciliationClass.BLOCKED_CONFLICT.value
                            ),
                            operation="blocked",
                            blocker_code="credential_sink_unavailable",
                        )
                else:
                    owner_result = await self.db.execute(
                        select(
                            AgentTeamTopologyMember,
                            AgentTeamTopology.topology_key,
                        )
                        .join(
                            AgentTeamTopology,
                            AgentTeamTopology.id
                            == AgentTeamTopologyMember.topology_id,
                        )
                        .where(
                            AgentTeamTopologyMember.actor_id == existing_actor.id
                        )
                    )
                    owner = owner_result.first()
                    drift, authority_change = self._actual_member_drift(
                        existing_actor,
                        desired,
                    )
                    if owner is not None:
                        adjusted = self._action_with(
                            action,
                            reconciliation_class=(
                                AgentTeamReconciliationClass.BLOCKED_CONFLICT.value
                            ),
                            operation="blocked",
                            target_actor_id=existing_actor.id,
                            expected_actor_revision=existing_actor.queue_revision,
                            blocker_code="cross_topology_owner",
                        )
                    elif any(
                        code in {"actor_role_mismatch", "actor_disabled"}
                        for code in drift
                    ):
                        adjusted = self._action_with(
                            action,
                            reconciliation_class=(
                                AgentTeamReconciliationClass.BLOCKED_CONFLICT.value
                            ),
                            operation="blocked",
                            target_actor_id=existing_actor.id,
                            expected_actor_revision=existing_actor.queue_revision,
                            blocker_code=drift[0],
                        )
                    else:
                        scope_actor = existing_actor
                        adjusted = self._action_with(
                            action,
                            reconciliation_class=(
                                AgentTeamReconciliationClass.SAFE_UPDATE.value
                            ),
                            operation="adopt_member",
                            target_actor_id=existing_actor.id,
                            expected_actor_revision=existing_actor.queue_revision,
                            requires_explicit_confirmation=True,
                            authority_change=authority_change or bool(drift),
                            blocker_code=None,
                        )
            elif current is not None and current.actor_id is not None:
                mapped_actor = await self._actor_by_name(current.actor_name)
                if mapped_actor is None or mapped_actor.id != current.actor_id:
                    adjusted = self._action_with(
                        action,
                        reconciliation_class=(
                            AgentTeamReconciliationClass.REQUIRES_REPLACEMENT.value
                        ),
                        operation="replace_member",
                        blocker_code="managed_actor_missing",
                        requires_explicit_confirmation=True,
                        authority_change=True,
                    )
                else:
                    if mapped_actor.directory_archived:
                        if action.operation == "no_change":
                            actions.append(action)
                            continue
                        if desired is not None and desired.actor_name == mapped_actor.name:
                            actions.append(self._action_with(
                                action,
                                reconciliation_class=AgentTeamReconciliationClass.BLOCKED_CONFLICT.value,
                                operation="blocked",
                                blocker_code="agent_team_actor_archived",
                            ))
                            continue
                    member_record_result = await self.db.execute(
                        select(AgentTeamTopologyMember).where(
                            AgentTeamTopologyMember.topology_id
                            == (
                                select(AgentTeamTopology.id)
                                .where(
                                    AgentTeamTopology.topology_key
                                    == manifest.topology_key
                                )
                                .scalar_subquery()
                            ),
                            AgentTeamTopologyMember.actor_key
                            == current.actor_key,
                        )
                    )
                    member_record = member_record_result.scalar_one_or_none()
                    needs_credential_recovery = (
                        not mapped_actor.directory_archived
                        and member_record is not None
                        and member_record.credential_delivery_state in {"pending", "uncertain"}
                    )
                    if (
                        needs_credential_recovery and action.operation == "no_change"
                    ):
                        # The plan leaves this member as it is: it stays
                        # disabled until its delivery is recovered, and the
                        # rest of the plan proceeds with a warning naming it.
                        warnings.append(
                            AgentTeamPlanWarning(
                                code="credential_delivery_uncertain",
                                actor_key=current.actor_key,
                                actor_name=current.actor_name,
                                display_name=current.desired_spec.display_name,
                            )
                        )
                    elif needs_credential_recovery:
                        adjusted = self._action_with(
                            action,
                            reconciliation_class=(
                                AgentTeamReconciliationClass.REQUIRES_REPLACEMENT.value
                            ),
                            operation="replace_member",
                            blocker_code="credential_delivery_uncertain",
                            requires_explicit_confirmation=True,
                            authority_change=True,
                            expected_actor_revision=mapped_actor.queue_revision,
                        )
                    elif (
                        member_record is not None
                        and desired is not None
                        and desired.skill_package.model_dump(mode="json")
                        != current.desired_spec.skill_package.model_dump(mode="json")
                        and await self._member_has_live_work(
                            mapped_actor.id, lock_actor=False
                        )
                    ):
                        adjusted = self._action_with(
                            action,
                            reconciliation_class=(
                                AgentTeamReconciliationClass.BLOCKED_CONFLICT.value
                            ),
                            operation="blocked",
                            blocker_code="member_has_live_work",
                        )
                    else:
                        scope_actor = mapped_actor
                        scope_confirmations = stored_privileged_confirmations(
                            member_record
                        )
                        drift, authority_change = self._actual_member_drift(
                            mapped_actor,
                            desired or current.desired_spec,
                            scope_confirmations,
                        )
                        if drift and action.operation == "no_change":
                            adjusted = self._action_with(
                                action,
                                reconciliation_class=(
                                    AgentTeamReconciliationClass.SAFE_UPDATE.value
                                ),
                                operation="update_member",
                                expected_actor_revision=(
                                    mapped_actor.queue_revision
                                ),
                                requires_explicit_confirmation=authority_change,
                                authority_change=authority_change,
                                blocker_code=None,
                            )
                        elif action.operation in {
                            "update_member",
                            "disable_member",
                            "replace_member",
                        }:
                            updates: dict[str, Any] = {
                                "expected_actor_revision": (
                                    mapped_actor.queue_revision
                                ),
                            }
                            if mapped_actor.directory_archived:
                                updates["preconditions"] = {
                                    **action.preconditions, "directory_archived": True,
                                }
                            if (
                                action.operation == "replace_member"
                                and desired is not None
                                and (
                                    desired.actor_name == current.actor_name
                                    or desired.runtime_ref
                                    == current.desired_spec.runtime_ref
                                    or desired.credential_ref
                                    == current.desired_spec.credential_ref
                                )
                            ):
                                updates["blocker_code"] = (
                                    "replacement_requires_new_identity_refs"
                                )
                            adjusted = self._action_with(
                                action,
                                **updates,
                            )
            if (existing_only and desired is not None
                    and adjusted.operation in {"create_member", "adopt_member", "replace_member"}
                    and adjusted.blocker_code != "credential_delivery_uncertain"):
                try:
                    candidate = await self._registered_actor(desired)
                    adjusted = self._action_with(adjusted, preconditions={**adjusted.preconditions,
                        "registered_actor_id": candidate.id, "registered_revision": candidate.queue_revision})
                except AgentTeamSetupConflictError as exc:
                    adjusted = self._action_with(adjusted, operation="blocked", blocker_code=exc.code,
                        reconciliation_class=AgentTeamReconciliationClass.BLOCKED_CONFLICT.value)
            actions.append(adjusted)
            if (
                desired is not None
                and scope_actor is not None
                and adjusted.operation
                in {"no_change", "update_member", "adopt_member"}
            ):
                extra_actions, extra_warnings = self._extra_scope_plan_items(
                    manifest=manifest,
                    member=desired,
                    member_action=adjusted,
                    actor=scope_actor,
                    confirmed=scope_confirmations,
                )
                actions.extend(extra_actions)
                warnings.extend(extra_warnings)

        if request.review_team_settings and topology is not None:
            try:
                saved = load_stored_agent_team_master(topology.manifest_payload)
            except ValueError:
                saved = None  # The existing repair flow can replace an unreadable manifest.
            if saved is not None:
                before = saved.model_dump(mode="json", include=TEAM_SETTINGS_FIELDS)
                after = manifest.model_dump(mode="json", include=TEAM_SETTINGS_FIELDS)
                if before != after:
                    settings_blockers = compatibility - {"credential_sink_unavailable"}
                    if saved.credential_sink_ref != manifest.credential_sink_ref:
                        settings_blockers = compatibility
                    blocker = min(settings_blockers, default=None)
                    settings = {
                        "action_id": "update-team-settings",
                        "actor_key": manifest.controller.actor_key,
                        "reconciliation_class": AgentTeamReconciliationClass.SAFE_UPDATE.value,
                        "operation": "update_team_settings",
                        "before": before,
                        "after": after,
                        "blocker_code": blocker,
                        "preconditions": {"topology_key": manifest.topology_key, "revision": topology.revision},
                    }
                    actions.append(AgentTeamPlanAction(**settings, action_digest=_digest(settings)))

        blocker_codes = tuple(
            sorted(
                {
                    *(
                        code
                        for code in compatibility
                        if code != "credential_sink_unavailable"
                    ),
                    *(
                        action.blocker_code
                        for action in actions
                        if action.blocker_code is not None
                    ),
                }
            )
        )
        core = {
            "schema_version": AGENT_TEAM_PLAN_SCHEMA_VERSION,
            "topology_key": manifest.topology_key,
            "expected_topology_revision": snapshot.revision,
            "manifest_digest": manifest.digest(),
            "actions": [item.model_dump(mode="json") for item in actions],
            "blocker_codes": list(blocker_codes),
        }
        # A plan without warnings keeps the digest it had before warnings
        # existed, so a plan read before an upgrade still applies after it.
        if warnings:
            core["warnings"] = [
                item.model_dump(mode="json") for item in warnings
            ]
        # A reviewed plan expires when its team is removed, even if a replacement
        # later has the same key and revision. Keep existing digests for other teams.
        last_removal = await self._latest_removal_event_id(manifest.topology_key)
        return AgentTeamReconciliationPlan(
            **core,
            plan_digest=_digest({**core, "last_removal": last_removal} if last_removal is not None else core),
        )

    def _connection_manifest(
        self,
        request: AgentTeamConnectPlanRequest,
        topology: AgentTeamTopology | None,
        *,
        server_url: str,
        replacement: AgentTeamTopologyMember | None,
    ) -> tuple[AgentTeamMaster, str, AgentTeamMemberSpec | None]:
        """Save this member without projecting or reordering the other entries."""
        previous = None
        member = request.member
        member_payload = member.model_dump(mode="json")
        if topology is None:
            if member.role != "pm" or request.additional_pm:
                raise AgentTeamSetupConflictError(
                    "agent_team_initial_controller_required",
                    "Connect a PM first to create the team",
                )
            payload = {
                "schema_version": AGENT_TEAM_MASTER_FEATURE,
                "topology_key": request.topology_key,
                "server_url": server_url,
                "credential_sink_ref": self.credential_sink.reference or "agent-team-secure-sink",
                "required_server_features": list(TEAM_STARTER_FEATURES),
                "controller": member_payload,
                "workers": [],
                "verifiers": [],
            }
        else:
            try:
                saved = load_stored_agent_team_master(topology.manifest_payload)
                if saved.topology_key != topology.topology_key:
                    raise ValueError("Stored manifest names a different topology")
            except ValueError as exc:
                raise AgentTeamSetupConflictError(
                    "agent_team_stored_manifest_invalid",
                    "Stored agent-team manifest is invalid",
                    topology_key=topology.topology_key,
                ) from exc
            payload = json.loads(topology.manifest_payload)
            if replacement is not None:
                previous = next((
                    entry for entry in saved.all_members
                    if (entry.actor_key, entry.actor_name, entry.role)
                    == (replacement.actor_key, replacement.actor_name, replacement.role)
                ), None)
                if previous is None:
                    raise AgentTeamSetupConflictError(
                        "agent_team_action_stale", "The archived agent no longer occupies a saved team slot",
                    )
            if request.additional_pm and previous is None:
                if topology.primary_actor_id is None:
                    raise AgentTeamSetupConflictError(
                        "agent_team_initial_controller_required", "Connect the primary PM first.",
                    )
                payload["schema_version"] = AGENT_TEAM_MULTI_PM_FEATURE
                payload.setdefault("additional_pms", []).append(member_payload)
            elif member.role == "pm" and (previous is None or previous.actor_key == saved.controller.actor_key):
                controller = saved.controller
                if request.additional_pm or replacement is None and (
                    topology.primary_actor_id is not None
                    or any(record.role == "pm" for record in topology.members)
                    or (controller.actor_key, controller.actor_name)
                    != (member.actor_key, member.actor_name)
                ):
                    raise AgentTeamSetupConflictError(
                        "agent_team_connect_pm_exists",
                        "This team already declares a PM; connect that PM in place",
                        actor_key=controller.actor_key,
                    )
                payload["controller"] = member_payload
            else:
                section = {"pm": "additional_pms", "worker": "workers", "verifier": "verifiers"}[member.role]
                entries = payload.setdefault(section, [])
                if previous is None:
                    entries.append(member_payload)
                else:
                    index = next(i for i, entry in enumerate(entries) if entry["actor_key"] == member.actor_key)
                    entries[index] = member_payload
        try:
            encoded = _canonical_json(payload)
            manifest = load_stored_agent_team_master(encoded)
        except ValueError as exc:
            # One code covers every manifest rule a connection can break, so name the rules, located in the
            # proposed manifest, as the plan and apply of a whole manifest name them.
            broken = exc.errors(include_url=False) if isinstance(exc, ValidationError) else []
            raise AgentTeamSetupConflictError(
                "agent_team_connect_manifest_conflict",
                "The proposed member cannot be added to this topology",
                actor_key=member.actor_key,
                errors=[validation_error_item({**error, "loc": ("manifest", *error["loc"])}) for error in broken],
            ) from exc
        if topology is None:
            encoded = manifest.canonical_bytes().decode("utf-8")
        return manifest, encoded, previous

    @staticmethod
    def _connection_member_details(member: AgentTeamMemberSpec) -> dict[str, str]:
        return {
            "actor_key": member.actor_key,
            "actor_name": member.actor_name,
            "display_name": member.display_name,
            "package_name": member.skill_package.name,
            "package_version": member.skill_package.version,
        }

    async def _registered_actor(self, member: AgentTeamMemberSpec, *, expected_id=None, lock=False) -> AgentActor:
        """Resolve the reviewed identity without creating a profile, actor or credential."""
        from app.services.quota_coverage import resolve_coverage
        query = select(AgentActor).where(AgentActor.name == member.actor_name).options(
            selectinload(AgentActor.profile), selectinload(AgentActor.model_bindings).selectinload(
                AgentModelBinding.model_catalog))
        if lock:
            query = query.with_for_update().execution_options(populate_existing=True)
        existing = await self.db.scalar(query)
        if existing is None or expected_id is not None and existing.id != expected_id:
            raise AgentTeamSetupConflictError("directory_actor_required",
                "Register the actor in Members first and review its existing identity.", actor_key=member.actor_key)
        if (not existing.enabled or existing.lifecycle_state != "active" or existing.role != member.role
                or existing.profile is None or existing.profile.seed_key != member.profile_key
                or existing.profile.merged_into_profile_id is not None
                or existing.profile.profile_kind not in {"agent", "hybrid"}):
            raise AgentTeamSetupConflictError("agent_team_profile_incompatible",
                "Select an active actor with the registered role and profile.", actor_key=member.actor_key)
        owner = await self.db.scalar(select(AgentTeamTopologyMember.id).where(
            AgentTeamTopologyMember.actor_id == existing.id))
        if owner is not None:
            raise AgentTeamSetupConflictError("cross_topology_owner",
                "This actor already has a runtime connection.", actor_key=member.actor_key)
        if {b.model_catalog.key for b in existing.model_bindings if b.selectable} != set(member.model_binding_keys):
            raise AgentTeamSetupConflictError("agent_team_model_catalog_incompatible",
                "Review all enabled model bindings for the registered actor.", actor_key=member.actor_key)
        if await self._member_has_live_work(existing.id, lock_actor=False):
            raise AgentTeamSetupConflictError("agent_team_member_has_live_work",
                "Complete the actor's current work before changing its connection.")
        coverage = await resolve_coverage(self.db, existing.id, lock=lock)
        if coverage.reason:
            raise AgentTeamSetupConflictError(coverage.reason, "Configure the actor's quota source before connecting.")
        return existing

    async def _plan_connection(
        self,
        request: AgentTeamConnectPlanRequest,
        topology: AgentTeamTopology | None,
        *,
        server_url: str,
    ) -> tuple[AgentTeamMaster, str, AgentTeamReconciliationPlan]:
        revision = topology.revision if topology is not None else 0
        if revision != request.expected_topology_revision:
            raise AgentTeamSetupConflictError(
                "agent_team_topology_revision_conflict",
                "Topology revision changed; review the new agent again",
                expected_topology_revision=request.expected_topology_revision,
                current_topology_revision=revision,
            )
        member = request.member
        member_detail = self._connection_member_details(member)
        records = topology.members if topology is not None else ()
        replacement = next((record for record in records if record.actor_key == member.actor_key), None)
        if replacement is not None:
            if replacement.actor is None or not replacement.actor.directory_archived or replacement.role != member.role:
                raise AgentTeamSetupConflictError(
                    "agent_team_action_stale", "The proposed agent identity is already in use", **member_detail,
                )
            if (
                member.actor_name == replacement.actor_name
                or member.runtime_ref == replacement.runtime_ref
                or member.credential_ref == replacement.credential_ref
            ):
                raise AgentTeamSetupConflictError(
                    "replacement_requires_new_identity_refs",
                    "Choose a new actor name, runtime reference, and credential reference for the replacement",
                    **member_detail,
                )
        try:
            manifest, payload, previous = self._connection_manifest(
                request, topology, server_url=server_url, replacement=replacement,
            )
            blockers = await self._compatibility_blockers(manifest, new_member=member)
        except AgentTeamSetupConflictError as exc:
            raise AgentTeamSetupConflictError(
                exc.code, exc.message, **{**exc.context, **member_detail},
            ) from exc
        if blockers:
            code = next((code for code in blockers if code.startswith("role_package_")), blockers[0])
            raise AgentTeamSetupConflictError(code, "The new agent cannot be configured", **member_detail)

        registered = None
        if await teams_required(self.db) or request.existing_actor_id is not None:
            if request.existing_actor_id is None:
                raise AgentTeamSetupConflictError("directory_actor_required", "Choose a registered agent in Members.")
            registered = await self._registered_actor(member, expected_id=request.existing_actor_id)
            if extra_scopes_held(registered, member.scope_preset)[1]:
                raise AgentTeamSetupConflictError("agent_team_extra_scopes_conflict",
                    "Review this agent's additional privileges in advanced setup.")
        elif await self._actor_by_name(member.actor_name) is not None:
            raise AgentTeamSetupConflictError(
                "agent_team_action_stale", "The proposed agent identity is already in use", **member_detail,
            )
        reference_owner = await self.db.scalar(
            select(AgentTeamTopologyMember).where(
                or_(
                    AgentTeamTopologyMember.runtime_ref == member.runtime_ref,
                    AgentTeamTopologyMember.credential_ref == member.credential_ref,
                )
            ).order_by(AgentTeamTopologyMember.id).limit(1)
        )
        if reference_owner is not None:
            if (
                topology is not None
                and reference_owner.topology_id == topology.id
                and reference_owner.credential_delivery_state in {"pending", "uncertain"}
            ):
                raise AgentTeamSetupConflictError(
                    "credential_delivery_uncertain",
                    "This change touches a member whose key delivery is unconfirmed",
                    actor_key=reference_owner.actor_key,
                    actor_name=reference_owner.actor_name,
                    display_name=(
                        reference_owner.actor.display_name
                        if reference_owner.actor is not None else reference_owner.actor_name
                    ),
                    package_name=reference_owner.skill_package_name,
                    package_version=reference_owner.skill_package_version,
                )
            code = (
                "cross_topology_runtime_reference"
                if reference_owner.runtime_ref == member.runtime_ref
                else "cross_topology_credential_reference"
            )
            raise AgentTeamSetupConflictError(code, "The proposed agent reference is already in use", **member_detail)

        warnings = [
            AgentTeamPlanWarning(
                code="credential_delivery_uncertain",
                actor_key=record.actor_key,
                actor_name=record.actor_name,
                display_name=record.actor.display_name if record.actor is not None else record.actor_name,
            )
            for record in sorted(records, key=lambda record: record.actor_key)
            if record.credential_delivery_state in {"pending", "uncertain"}
            and (record.actor is None or not record.actor.directory_archived)
        ]
        action = build_agent_team_create_action(manifest, member)
        if registered is not None:
            action = self._action_with(action, operation="adopt_member",
                reconciliation_class=AgentTeamReconciliationClass.SAFE_UPDATE.value,
                target_actor_id=registered.id, expected_actor_revision=registered.queue_revision,
                requires_explicit_confirmation=True, authority_change=True,
                preconditions={**action.preconditions, "registered_actor_id": registered.id,
                               "registered_revision": registered.queue_revision})
        if replacement is not None:
            assert previous is not None and replacement.actor is not None
            action = self._action_with(
                action,
                action_id=f"requires-replacement-{member.actor_key}",
                reconciliation_class=AgentTeamReconciliationClass.REQUIRES_REPLACEMENT.value,
                operation="replace_member",
                target_actor_id=replacement.actor_id,
                expected_object_revision=replacement.object_revision,
                expected_actor_revision=replacement.actor.queue_revision,
                before=previous.model_dump(mode="json"),
                preconditions={**action.preconditions, "directory_archived": True},
                requires_explicit_confirmation=True,
                authority_change=True,
            )
        core = {
            "schema_version": AGENT_TEAM_PLAN_SCHEMA_VERSION,
            "topology_key": request.topology_key,
            "expected_topology_revision": revision,
            "manifest_digest": manifest.digest(),
            "actions": [action.model_dump(mode="json")],
            "warnings": [warning.model_dump(mode="json") for warning in warnings],
        }
        plan = AgentTeamReconciliationPlan(
            **core,
            plan_digest=_digest({
                **core,
                "connect_member": member.actor_key,
                "topology_id": topology.id if topology is not None else None,
                "last_removal": await self._latest_removal_event_id(request.topology_key),
                **({"team_display_name": request.team_display_name} if request.team_display_name is not None else {}),
            }),
        )
        return manifest, payload, plan

    async def plan_connection(
        self, actor: AgentActor, request: AgentTeamConnectPlanRequest, *, server_url: str,
    ) -> AgentTeamReconciliationPlan:
        self._require_operator(actor)
        self._require_workspace_operator_role()
        topology = await self._topology(request.topology_key, load_members=True)
        _, _, plan = await self._plan_connection(request, topology, server_url=server_url)
        return plan

    async def _latest_removal_event_id(self, topology_key: str) -> int | None:
        return await self.db.scalar(
            select(func.max(TaskEvent.id)).where(
                TaskEvent.event_type == TEAM_REMOVED_EVENT,
                TaskEvent.actor_type == "operator",
                TaskEvent.actor_id.is_(None),
                TaskEvent.task_id.is_(None),
                TaskEvent.correlation_id == f"agent-team-removal:{topology_key}",
            )
        )

    async def _find_apply_run(
        self,
        *,
        principal_key: str,
        idempotency_key: str,
    ) -> AgentTeamApplyRun | None:
        result = await self.db.execute(
            select(AgentTeamApplyRun)
            .options(selectinload(AgentTeamApplyRun.action_receipts))
            .where(
                AgentTeamApplyRun.principal_key == principal_key,
                AgentTeamApplyRun.idempotency_key == idempotency_key,
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    def _apply_request_digest(
        request: AgentTeamApplyRequest,
        command: AgentPlanningCommandContext,
    ) -> str:
        return _digest(
            {
                "manifest": request.manifest.model_dump(mode="json"),
                "expected_topology_revision": request.expected_topology_revision,
                "plan_digest": request.plan_digest,
                "approved_action_ids": list(request.approved_action_ids),
                "confirmed_action_ids": list(request.confirmed_action_ids),
                **({"review_team_settings": True} if request.review_team_settings else {}),
                "rationale": command.rationale,
                "correlation_id": command.correlation_id,
            }
        )

    def _new_apply_run(
        self,
        actor: AgentActor,
        command: AgentPlanningCommandContext,
        plan: AgentTeamReconciliationPlan,
        *,
        idempotency_key: str,
        request_digest: str,
        approved_action_ids: tuple[str, ...],
        confirmed_action_ids: tuple[str, ...],
    ) -> AgentTeamApplyRun:
        return AgentTeamApplyRun(
            apply_id=secrets.token_hex(16),
            topology_key=plan.topology_key,
            principal_key=self._principal_key(actor),
            principal_actor_id=actor.id if actor.id > 0 else None,
            idempotency_key=idempotency_key,
            request_digest=request_digest,
            manifest_digest=plan.manifest_digest,
            plan_digest=plan.plan_digest,
            expected_topology_revision=plan.expected_topology_revision,
            resulting_topology_revision=plan.expected_topology_revision,
            approved_action_ids=_canonical_json(list(approved_action_ids)),
            confirmed_action_ids=_canonical_json(list(confirmed_action_ids)),
            plan_payload=_canonical_json(plan.model_dump(mode="json")),
            rationale=command.rationale,
            correlation_id=command.correlation_id,
            status="running",
            blocker_codes="[]",
            action_receipts=[],
        )

    @staticmethod
    def _receipt_from_record(
        record: AgentTeamActionReceiptRecord,
    ) -> AgentTeamActionReceipt:
        return AgentTeamActionReceipt(
            action_id=record.action_id,
            action_digest=record.action_digest,
            reconciliation_class=record.reconciliation_class,
            operation=record.operation,
            actor_key=record.actor_key,
            status=record.status,
            target_actor_id=record.target_actor_id,
            before_revision=record.before_revision,
            after_revision=record.after_revision,
            blocker_code=record.blocker_code,
            next_action=record.next_action,
        )

    async def _replay_apply(
        self,
        run: AgentTeamApplyRun,
        *,
        request_digest: str,
    ) -> AgentTeamApplyResponse | None:
        if not secrets.compare_digest(run.request_digest, request_digest):
            raise AgentTeamSetupConflictError(
                "agent_team_idempotency_conflict",
                "Idempotency key was already used for another setup request",
            )
        if run.response_payload is None:
            if run.status == "blocked" and TEAM_REMOVED_CODE in _json_loads(run.blocker_codes, []):
                raise AgentTeamSetupConflictError(
                    TEAM_REMOVED_CODE, "This setup attempt belongs to a removed team. Review changes again."
                )
            return None
        response = AgentTeamApplyResponse.model_validate_json(
            run.response_payload
        )
        return response.model_copy(update={"replayed": True})

    async def _ensure_topology_for_apply(
        self,
        manifest: AgentTeamMaster,
        run: AgentTeamApplyRun,
    ) -> tuple[AgentTeamTopology, bool]:
        topology = await self._topology(
            manifest.topology_key,
            for_update=True,
        )
        created = False
        if topology is None:
            if run.expected_topology_revision != 0:
                raise AgentTeamSetupConflictError(
                    "agent_team_topology_revision_conflict",
                    "Topology disappeared while applying the setup plan",
                )
            topology = AgentTeamTopology(
                topology_key=manifest.topology_key,
                revision=1,
                manifest_digest=manifest.digest(),
                manifest_payload=_canonical_json(
                    manifest.model_dump(mode="json")
                ),
                state="configured",
                blocker_codes="[]",
            )
            self.db.add(topology)
            await self.db.flush()
            created = True
        elif (
            topology.revision != run.expected_topology_revision
            and not (
                run.expected_topology_revision == 0
                and run.topology_id == topology.id
                and topology.revision == 1
            )
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_topology_revision_conflict",
                "Topology revision changed during setup apply",
                expected_topology_revision=run.expected_topology_revision,
                current_topology_revision=topology.revision,
            )
        run.topology_id = topology.id
        return topology, created

    async def _resolve_profile(
        self,
        member: AgentTeamMemberSpec,
        *,
        linked_actor: AgentActor | None = None,
    ) -> TeamMemberProfile:
        """The member's profile; a person's profile only for an actor that is already linked to it."""
        result = await self.db.execute(
            select(TeamMemberProfile)
            .options(selectinload(TeamMemberProfile.skills))
            .where(TeamMemberProfile.seed_key == member.profile_key)
        )
        profile = result.scalar_one_or_none()
        preset = next(
            (item for item in ALL_PROFILE_PRESETS if item["key"] == member.profile_key),
            None,
        )
        if profile is not None:
            kind = profile.profile_kind
        elif preset is not None:
            kind = preset["profile_kind"]
        else:
            raise AgentTeamSetupConflictError(
                "agent_team_profile_missing",
                "Referenced profile is not available",
                profile_key=member.profile_key,
            )
        if kind == PERSON_PROFILE_KIND and (
            profile is None
            or linked_actor is None
            or linked_actor.profile_id != profile.id
        ):
            raise AgentTeamSetupConflictError(
                AGENT_PROFILE_IS_PERSON,
                AGENT_PROFILE_IS_PERSON_MESSAGE,
                profile_key=member.profile_key,
            )
        if profile is None and await teams_required(self.db):
            raise AgentTeamSetupConflictError("profile_reference_missing", "Register this profile in Members first.")
        if profile is None:
            profile = await AgentProfileCatalogService(self.db).apply_preset(
                member.profile_key,
                commit=False,
            )
        if (
            not profile.automation_enabled
            or not set(member.assignment_modes).issubset(
                set(profile.assignment_modes or [])
            )
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_profile_incompatible",
                "Profile does not satisfy the declared runtime assignment modes",
                profile_key=member.profile_key,
            )
        return profile

    async def _catalog_entries(
        self,
        member: AgentTeamMemberSpec,
    ) -> dict[str, AgentModelCatalogEntry]:
        rows = (
            await self.db.execute(
                select(AgentModelCatalogEntry).where(
                    AgentModelCatalogEntry.key.in_(
                        list(member.model_binding_keys)
                    )
                )
            )
        ).scalars()
        entries = {row.key: row for row in rows}
        if set(entries) != set(member.model_binding_keys) or any(
            not entry.enabled for entry in entries.values()
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_model_catalog_incompatible",
                "Every declared model binding requires an enabled catalog entry",
                actor_key=member.actor_key,
            )
        return entries

    async def _reconcile_bindings(
        self,
        *,
        topology: AgentTeamTopology,
        actor: AgentActor,
        member: AgentTeamMemberSpec,
        entries: dict[str, AgentModelCatalogEntry],
        allow_binding_replacement: bool = False,
    ) -> dict[str, int]:
        result = await self.db.execute(
            select(AgentModelBinding)
            .options(selectinload(AgentModelBinding.model_catalog))
            .where(AgentModelBinding.actor_id == actor.id)
        )
        existing = {
            binding.model_catalog.key: binding
            for binding in result.scalars()
            if binding.model_catalog is not None
        }
        for key, binding in existing.items():
            if (
                key != member.default_model_binding_key
                and binding.is_default
            ):
                binding.is_default = False
                binding.revision += 1
        await self.db.flush()

        revisions: dict[str, int] = {}
        for key in member.model_binding_keys:
            binding = existing.get(key)
            desired_default = key == member.default_model_binding_key
            await self._upsert_managed_object(
                topology=topology,
                object_type="model_catalog",
                logical_key=key,
                object_id=entries[key].id,
                object_revision=entries[key].revision,
                desired_digest=_digest(
                    {
                        "catalog_key": key,
                        "catalog_revision": entries[key].revision,
                    }
                ),
            )
            if binding is None:
                binding = AgentModelBinding(
                    actor_id=actor.id,
                    model_catalog_id=entries[key].id,
                    is_default=desired_default,
                    enabled=True,
                    tool_tags=[],
                    data_policy_tags=[],
                    revision=1,
                )
                self.db.add(binding)
                await self.db.flush()
            else:
                changed = (
                    not binding.enabled
                    or binding.is_default != desired_default
                )
                if binding.archived_at is not None:
                    binding.archived_at = None
                    binding.tool_tags = []
                    binding.data_policy_tags = []
                binding.enabled = True
                binding.is_default = desired_default
                if changed:
                    binding.revision += 1
                await self.db.flush()
            revisions[key] = binding.revision
            await self._upsert_managed_object(
                topology=topology,
                object_type="model_binding",
                logical_key=f"{member.actor_key}:{key}",
                object_id=binding.id,
                object_revision=binding.revision,
                desired_digest=_digest(
                    {
                        "actor_key": member.actor_key,
                        "catalog_key": key,
                        "default": desired_default,
                        **(
                            {"declared_tool_tags": list(member.declared_tool_tags[key])}
                            if key in member.declared_tool_tags
                            else {}
                        ),
                    }
                ),
                allow_object_replacement=allow_binding_replacement,
            )
        return dict(sorted(revisions.items()))

    async def _upsert_managed_object(
        self,
        *,
        topology: AgentTeamTopology,
        object_type: str,
        logical_key: str,
        object_id: int,
        object_revision: int,
        desired_digest: str,
        allow_object_replacement: bool = False,
    ) -> None:
        owner_result = await self.db.execute(
            select(AgentTeamManagedObject).where(
                AgentTeamManagedObject.topology_id == topology.id,
                AgentTeamManagedObject.object_type == object_type,
                AgentTeamManagedObject.logical_key == logical_key,
            )
        )
        owner = owner_result.scalar_one_or_none()
        if (
            owner is not None
            and owner.object_id != object_id
            and not allow_object_replacement
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_managed_object_conflict",
                "A topology logical key now resolves to another object",
                object_type=object_type,
                logical_key=logical_key,
                expected_object_id=owner.object_id,
                object_id=object_id,
            )
        if owner is None:
            owner = AgentTeamManagedObject(
                topology_id=topology.id,
                object_type=object_type,
                logical_key=logical_key,
                object_id=object_id,
                object_revision=object_revision,
                desired_digest=desired_digest,
            )
            self.db.add(owner)
        else:
            owner.logical_key = logical_key
            owner.object_id = object_id
            owner.object_revision = object_revision
            owner.desired_digest = desired_digest

    @staticmethod
    def _set_member_contract(
        record: AgentTeamTopologyMember,
        member: AgentTeamMemberSpec,
    ) -> None:
        record.actor_key = member.actor_key
        record.actor_name = member.actor_name
        record.role = member.role
        record.desired_member_digest = member.digest()
        record.desired_member_payload = _canonical_json(
            member.model_dump(mode="json")
        )
        record.scope_preset = member.scope_preset
        record.profile_key = member.profile_key
        record.skill_package_name = member.skill_package.name
        record.skill_package_version = member.skill_package.version
        record.skill_package_checksum = member.skill_package.sha256
        record.model_binding_keys = _canonical_json(
            list(member.model_binding_keys)
        )
        record.default_model_binding_key = member.default_model_binding_key
        record.assignment_modes = _canonical_json(
            list(member.assignment_modes)
        )
        record.runtime_ref = member.runtime_ref
        record.credential_ref = member.credential_ref

    async def _forget_confirmations_not_held(self, topology_key: str) -> None:
        """Drop stored privileged-scope confirmations the member's actor no longer holds.

        A confirmation covers one grant. Once the scope is gone, whoever removed
        it and wherever, granting it again is asked about again; so every plan
        and apply forgets confirmations of scopes the actor does not hold now.
        """

        rows = (
            await self.db.execute(
                select(AgentTeamTopologyMember, AgentActor.scopes)
                .join(
                    AgentTeamTopology,
                    AgentTeamTopology.id == AgentTeamTopologyMember.topology_id,
                )
                .join(AgentActor, AgentActor.id == AgentTeamTopologyMember.actor_id)
                .where(AgentTeamTopology.topology_key == topology_key)
            )
        ).all()
        for record, scopes in rows:
            stored = stored_privileged_confirmations(record)
            held = _json_loads(scopes, [])
            still_held = stored.intersection(held if isinstance(held, list) else ())
            if still_held != stored:
                record.confirmed_privileged_scopes = _canonical_json(
                    sorted(still_held)
                )

    async def _member_record(
        self,
        topology_id: int,
        actor_key: str,
        *,
        for_update: bool = False,
    ) -> AgentTeamTopologyMember | None:
        query = (
            select(AgentTeamTopologyMember)
            .options(
                selectinload(AgentTeamTopologyMember.actor)
                .selectinload(AgentActor.profile)
                .selectinload(TeamMemberProfile.skills),
                selectinload(AgentTeamTopologyMember.actor)
                .selectinload(AgentActor.model_bindings)
                .selectinload(AgentModelBinding.model_catalog),
            )
            .where(
                AgentTeamTopologyMember.topology_id == topology_id,
                AgentTeamTopologyMember.actor_key == actor_key,
            )
        )
        if for_update:
            query = query.with_for_update()
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def _member_has_live_work(
        self, actor_id: int, *, lock_actor: bool = True
    ) -> bool:
        # Claim acquisition locks the same actor row before creating a live run.
        # Taking that lock here closes the preview/apply race for package moves.
        if lock_actor:
            await self.db.execute(
                select(AgentActor.id)
                .where(AgentActor.id == actor_id)
                .with_for_update()
            )
        assignment_count = await self.db.scalar(
            select(func.count(AgentTaskAssignment.id)).where(
                AgentTaskAssignment.actor_id == actor_id,
                AgentTaskAssignment.state.in_(("queued", "accepted")),
            )
        )
        running_count = await self.db.scalar(
            select(func.count(AgentRun.id)).where(
                AgentRun.actor_id == actor_id,
                AgentRun.status == "running",
            )
        )
        return bool(assignment_count or running_count)

    async def _stage_event(
        self,
        *,
        event_type: str,
        actor_id: int | None,
        correlation_id: str,
        idempotency_key: str | None,
        payload: dict[str, Any],
    ) -> None:
        ensure_agent_team_secret_free(payload)
        encoded = _canonical_json(payload)
        if len(encoded.encode("utf-8")) > 16_384:
            raise ValueError("Agent-team event payload is too large")
        self.db.add(
            TaskEvent(
                task_id=None,
                actor_type="agent" if actor_id else "operator",
                actor_id=actor_id,
                event_type=event_type,
                payload=encoded,
                correlation_id=correlation_id,
                idempotency_key=idempotency_key,
            )
        )

    async def _require_unarchived_setup_actor(self, actor_id: int) -> None:
        archived = await self.db.scalar(
            select(AgentActor.directory_archived).where(AgentActor.id == actor_id).with_for_update()
        )
        if archived:
            raise AgentTeamSetupConflictError(
                "agent_team_actor_archived",
                "This agent is archived. Connect a replacement to continue setup.",
                actor_id=actor_id,
            )

    async def _apply_create_or_update(
        self,
        *,
        topology: AgentTeamTopology,
        member: AgentTeamMemberSpec,
        action: AgentTeamPlanAction,
        run: AgentTeamApplyRun,
        is_controller: bool,
        kept_privileged_scopes: frozenset[str] = frozenset(),
    ) -> tuple[AgentTeamActionReceipt, bool]:
        if action.target_actor_id is not None:
            await self._require_unarchived_setup_actor(action.target_actor_id)
        record = await self._member_record(
            topology.id,
            member.actor_key,
            for_update=True,
        )
        actor: AgentActor | None = record.actor if record is not None else None
        generated_api_key: str | None = None
        kept_extras: tuple[str, ...] = ()
        dropped_extras: tuple[str, ...] = ()
        before_revision = record.object_revision if record else None

        if action.operation == "create_member":
            if await teams_required(self.db):
                raise AgentTeamSetupConflictError("directory_actor_required", "Select an existing directory actor.")
            if record is not None or await self._actor_by_name(member.actor_name):
                raise AgentTeamSetupConflictError(
                    "agent_team_action_stale",
                    "Create action target now exists; request a fresh plan",
                    action_id=action.action_id,
                )
            if not self.credential_sink.available:
                raise CredentialDeliveryError(
                    "The approved credential sink is unavailable"
                )
            profile = await self._resolve_profile(member)
            entries = await self._catalog_entries(member)
            generated_api_key = f"pmag_{secrets.token_urlsafe(32)}"
            actor = AgentActor(
                name=member.actor_name,
                display_name=member.display_name,
                api_key_hash=hash_api_key(generated_api_key),
                scopes=_canonical_json(
                    list(ROLE_SCOPE_PRESETS[member.scope_preset])
                ),
                enabled=False,
                lifecycle_state="onboarding",
                role=member.role,
                profile_id=profile.id,
                work_policy="assigned_only",
                max_parallel_work=1,
                queue_revision=1,
            )
            self.db.add(actor)
            await self.db.flush()
            record = AgentTeamTopologyMember(
                topology_id=topology.id,
                actor_key=member.actor_key,
                actor_id=actor.id,
                actor_name=member.actor_name,
                role=member.role,
                object_revision=1,
                lifecycle_state="configured",
                desired_member_digest=member.digest(),
                desired_member_payload=_canonical_json(
                    member.model_dump(mode="json")
                ),
                scope_preset=member.scope_preset,
                profile_key=member.profile_key,
                skill_package_name=member.skill_package.name,
                skill_package_version=member.skill_package.version,
                skill_package_checksum=member.skill_package.sha256,
                model_binding_keys=_canonical_json(
                    list(member.model_binding_keys)
                ),
                default_model_binding_key=member.default_model_binding_key,
                assignment_modes=_canonical_json(
                    list(member.assignment_modes)
                ),
                runtime_ref=member.runtime_ref,
                credential_ref=member.credential_ref,
                credential_delivery_state="pending",
            )
            self.db.add(record)
            await self.db.flush()
            await self._reconcile_bindings(
                topology=topology,
                actor=actor,
                member=member,
                entries=entries,
                allow_binding_replacement=action.operation == "replace_member",
            )
            from app.services.quota_coverage import require_coverage
            await require_coverage(self.db, actor.id)
            await self._upsert_managed_object(
                topology=topology,
                object_type="profile",
                logical_key=member.profile_key,
                object_id=profile.id,
                object_revision=1,
                desired_digest=_digest(
                    {
                        "profile_key": member.profile_key,
                        "assignment_modes": list(member.assignment_modes),
                    }
                ),
            )
            if is_controller:
                topology.primary_actor_id = actor.id
            await commit_or_flush(self.db)
            try:
                delivery_digest = await self.credential_sink.deliver(
                    credential_ref=member.credential_ref,
                    actor_key=member.actor_key,
                    actor_name=member.actor_name,
                    api_key=generated_api_key,
                )
            except Exception as exc:
                record = await self._member_record(
                    topology.id,
                    member.actor_key,
                    for_update=True,
                )
                assert record is not None and record.actor is not None
                record.credential_delivery_state = "uncertain"
                record.lifecycle_state = "disabled"
                record.object_revision += 1
                record.actor.enabled = False
                record.actor.lifecycle_state = "disabled"
                record.actor.queue_revision += 1
                topology = await self._topology(
                    member_topology_key := topology.topology_key,
                    for_update=True,
                )
                assert topology is not None
                topology.state = "blocked"
                topology.blocker_codes = _canonical_json(
                    ["credential_delivery_uncertain"]
                )
                await self._stage_event(
                    event_type="agent.team_setup_action",
                    actor_id=(
                        run.principal_actor_id
                        if run.principal_actor_id
                        else None
                    ),
                    correlation_id=run.correlation_id,
                    idempotency_key=run.idempotency_key,
                    payload={
                        "action_id": action.action_id,
                        "actor_key": member.actor_key,
                        "status": "blocked",
                        "blocker_code": "credential_delivery_uncertain",
                        "topology_key": member_topology_key,
                    },
                )
                await commit_or_flush(self.db)
                return (
                    AgentTeamActionReceipt(
                        action_id=action.action_id,
                        action_digest=action.action_digest,
                        reconciliation_class=action.reconciliation_class,
                        operation=action.operation,
                        actor_key=member.actor_key,
                        status=AgentTeamActionStatus.BLOCKED,
                        target_actor_id=record.actor_id,
                        before_revision=before_revision,
                        after_revision=record.object_revision,
                        blocker_code="credential_delivery_uncertain",
                        next_action=(
                            "Approve an explicit credential recovery or rotation"
                        ),
                    ),
                    True,
                )
            record = await self._member_record(
                topology.id,
                member.actor_key,
                for_update=True,
            )
            assert record is not None
            record.credential_delivery_state = "delivered"
            record.credential_delivery_receipt_digest = delivery_digest
            record.issued_runtime_instance_id = new_runtime_instance_id()
            record.lifecycle_state = "onboarding"
            record.object_revision += 1
            topology = await self._topology(
                topology.topology_key,
                for_update=True,
            )
            assert topology is not None
            topology.state = "onboarding"
            await self.db.flush()
        else:
            if action.operation == "adopt_member" and await teams_required(self.db):
                actor = await self._registered_actor(member, expected_id=action.target_actor_id, lock=True)
            elif action.target_actor_id is not None:
                actor = await self.db.get(AgentActor, action.target_actor_id)
            if actor is None:
                actor = await self._actor_by_name(member.actor_name)
            if actor is None:
                raise AgentTeamSetupConflictError(
                    "agent_team_action_stale",
                    "Adopt/update target no longer exists",
                    action_id=action.action_id,
                )
            if (
                action.expected_actor_revision is not None
                and actor.queue_revision != action.expected_actor_revision
            ):
                raise AgentTeamSetupConflictError(
                    "agent_team_actor_revision_conflict",
                    "Actor revision changed; request a fresh setup plan",
                    actor_id=actor.id,
                    expected_actor_revision=action.expected_actor_revision,
                    current_actor_revision=actor.queue_revision,
                )
            profile = await self._resolve_profile(member, linked_actor=actor)
            entries = await self._catalog_entries(member)
            if record is None:
                record = AgentTeamTopologyMember(
                    topology_id=topology.id,
                    actor_key=member.actor_key,
                    actor_id=actor.id,
                    actor_name=member.actor_name,
                    role=member.role,
                    object_revision=1,
                    lifecycle_state="connected",
                    desired_member_digest=member.digest(),
                    desired_member_payload=_canonical_json(
                        member.model_dump(mode="json")
                    ),
                    scope_preset=member.scope_preset,
                    profile_key=member.profile_key,
                    skill_package_name=member.skill_package.name,
                    skill_package_version=member.skill_package.version,
                    skill_package_checksum=member.skill_package.sha256,
                    model_binding_keys=_canonical_json(
                        list(member.model_binding_keys)
                    ),
                    default_model_binding_key=member.default_model_binding_key,
                    assignment_modes=_canonical_json(
                        list(member.assignment_modes)
                    ),
                    runtime_ref=member.runtime_ref,
                    credential_ref=member.credential_ref,
                    credential_delivery_state="not_required",
                )
                self.db.add(record)
            else:
                if (
                    action.expected_object_revision is not None
                    and record.object_revision
                    != action.expected_object_revision
                ):
                    raise AgentTeamSetupConflictError(
                        "agent_team_member_revision_conflict",
                        "Managed member revision changed; request a fresh plan",
                        actor_key=member.actor_key,
                    )
                previous_member = load_stored_agent_team_member(
                    record.desired_member_payload
                )
                if (
                    previous_member.skill_package != member.skill_package
                    and await self._member_has_live_work(actor.id)
                ):
                    raise AgentTeamSetupConflictError(
                        "agent_team_member_has_live_work",
                        "A role-package pin can change only after this runtime has no queued, accepted, or running work",
                        actor_key=member.actor_key,
                    )
                record.object_revision += 1
                record.lifecycle_state = (
                    "connected"
                    if actor.lifecycle_state == "active"
                    else "onboarding"
                )
                record.runtime_acknowledgement_digest = None
                record.runtime_acknowledgement_payload = None
                record.runtime_acknowledged_at = None
            self._set_member_contract(record, member)
            actor.display_name = member.display_name
            actor.role = member.role
            # Scopes the owner granted beyond the preset survive the rewrite:
            # every non-privileged one, and the privileged ones the operator
            # confirmed keeping, in this plan or in an earlier one. The other
            # privileged ones drop, and so does a scope the member's role may
            # not hold at all, even when a keep of it was confirmed.
            previous_scopes = actor_scopes(actor)
            non_privileged, held_privileged = extra_scopes_held(
                actor, member.scope_preset
            )
            refused_extras = refused_extra_scopes(member.role, held_privileged)
            privileged = tuple(
                scope for scope in held_privileged if scope not in refused_extras
            )
            kept_privileged_scopes = kept_privileged_scopes.union(
                stored_privileged_confirmations(record)
            )
            record.confirmed_privileged_scopes = _canonical_json(
                [scope for scope in privileged if scope in kept_privileged_scopes]
            )
            kept_extras = tuple(
                sorted(
                    (
                        *non_privileged,
                        *(
                            scope
                            for scope in privileged
                            if scope in kept_privileged_scopes
                        ),
                    )
                )
            )
            unconfirmed_extras = tuple(
                scope
                for scope in privileged
                if scope not in kept_privileged_scopes
            )
            dropped_extras = tuple(sorted((*unconfirmed_extras, *refused_extras)))
            actor.scopes = _canonical_json(
                list(ROLE_SCOPE_PRESETS[member.scope_preset]) + list(kept_extras)
            )
            for audit_action, scopes, reason in (
                (EXTRA_SCOPES_KEPT_ACTION, kept_extras, action.operation),
                (
                    EXTRA_SCOPES_REVOKED_ACTION,
                    unconfirmed_extras,
                    "privileged_keep_not_confirmed",
                ),
                (EXTRA_SCOPES_REVOKED_ACTION, refused_extras, PM_WORK_EXECUTE_REFUSED),
            ):
                if scopes:
                    record_extra_scopes_change(
                        self.db,
                        action=audit_action,
                        actor=actor,
                        actor_key=member.actor_key,
                        topology_key=topology.topology_key,
                        plan_action_id=action.action_id,
                        scopes=scopes,
                        previous_scopes=previous_scopes,
                        reason=reason,
                    )
            record_admin_read_grant(
                self.db, actor.id, previous_scopes, actor_scopes(actor)
            )
            actor.profile_id = profile.id
            actor.work_policy = "assigned_only"
            actor.max_parallel_work = 1
            actor.queue_revision += 1
            await self.db.flush()
            await self._reconcile_bindings(
                topology=topology,
                actor=actor,
                member=member,
                entries=entries,
                allow_binding_replacement=action.operation == "replace_member",
            )
            from app.services.quota_coverage import require_coverage
            await require_coverage(self.db, actor.id)
            await self._upsert_managed_object(
                topology=topology,
                object_type="profile",
                logical_key=member.profile_key,
                object_id=profile.id,
                object_revision=1,
                desired_digest=_digest(
                    {
                        "profile_key": member.profile_key,
                        "assignment_modes": list(member.assignment_modes),
                    }
                ),
            )
            if is_controller:
                topology.primary_actor_id = actor.id

        await self._stage_event(
            event_type="agent.team_setup_action",
            actor_id=run.principal_actor_id if run.principal_actor_id else None,
            correlation_id=run.correlation_id,
            idempotency_key=run.idempotency_key,
            payload={
                "action_id": action.action_id,
                "actor_key": member.actor_key,
                "status": "applied",
                "operation": action.operation,
                "topology_key": topology.topology_key,
                "target_actor_id": actor.id if actor else None,
                "object_revision": record.object_revision,
                **(
                    {"kept_extra_scopes": list(kept_extras)}
                    if kept_extras
                    else {}
                ),
                **(
                    {"dropped_extra_scopes": list(dropped_extras)}
                    if dropped_extras
                    else {}
                ),
            },
        )
        await commit_or_flush(self.db)
        return (
            AgentTeamActionReceipt(
                action_id=action.action_id,
                action_digest=action.action_digest,
                reconciliation_class=action.reconciliation_class,
                operation=action.operation,
                actor_key=member.actor_key,
                status=AgentTeamActionStatus.APPLIED,
                target_actor_id=actor.id if actor else None,
                before_revision=before_revision,
                after_revision=record.object_revision,
                next_action="Start the runtime with its secret-free handoff",
            ),
            True,
        )

    async def _apply_identity_replacement(
        self,
        *,
        topology: AgentTeamTopology,
        member: AgentTeamMemberSpec,
        action: AgentTeamPlanAction,
        run: AgentTeamApplyRun,
        is_controller: bool,
    ) -> tuple[AgentTeamActionReceipt, bool]:
        if action.preconditions.get("directory_archived"):
            archived = await self.db.scalar(select(AgentActor.id).where(
                AgentActor.id == action.target_actor_id, AgentActor.directory_archived,
            ).with_for_update())
            if archived is None:
                raise AgentTeamSetupConflictError(
                    "agent_team_actor_revision_conflict",
                    "The agent is no longer archived; review the plan again",
                    actor_id=action.target_actor_id,
                )
        record = await self._member_record(
            topology.id,
            member.actor_key,
            for_update=True,
        )
        if record is None:
            raise AgentTeamSetupConflictError(
                "agent_team_action_stale",
                "Managed member no longer exists for replacement",
                action_id=action.action_id,
            )
        if (
            action.expected_object_revision is not None
            and record.object_revision != action.expected_object_revision
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_member_revision_conflict",
                "Managed member changed before replacement",
                actor_key=member.actor_key,
            )
        old_actor = record.actor
        if (
            old_actor is not None
            and action.expected_actor_revision is not None
            and old_actor.queue_revision != action.expected_actor_revision
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_actor_revision_conflict",
                "Actor changed before replacement",
                actor_id=old_actor.id,
                expected_actor_revision=action.expected_actor_revision,
                current_actor_revision=old_actor.queue_revision,
            )
        if (
            member.actor_name == record.actor_name
            or member.runtime_ref == record.runtime_ref
            or member.credential_ref == record.credential_ref
        ):
            return (
                AgentTeamActionReceipt(
                    action_id=action.action_id,
                    action_digest=action.action_digest,
                    reconciliation_class=action.reconciliation_class,
                    operation=action.operation,
                    actor_key=member.actor_key,
                    status=AgentTeamActionStatus.BLOCKED,
                    target_actor_id=record.actor_id,
                    before_revision=record.object_revision,
                    blocker_code="replacement_requires_new_identity_refs",
                    next_action=(
                        "Choose new actor_name, runtime_ref, and credential_ref "
                        "values, then request a fresh plan"
                    ),
                ),
                False,
            )

        if await teams_required(self.db):
            replacement = await self._registered_actor(member,
                expected_id=action.preconditions.get("registered_actor_id"), lock=True)
            if (replacement.queue_revision != action.preconditions.get("registered_revision")
                    or extra_scopes_held(replacement, member.scope_preset)[1]
                    or (old_actor and await self._member_has_live_work(old_actor.id))):
                raise AgentTeamSetupConflictError("agent_team_action_stale", "Review the replacement and outstanding work.")
            if old_actor and not old_actor.directory_archived:
                old_actor.enabled = False
                old_actor.lifecycle_state = "disabled"
                old_actor.queue_revision += 1
            record.actor = replacement
            record.actor_id = replacement.id
            record.confirmed_privileged_scopes = "[]"
            record.credential_delivery_state = "not_required"
            record.credential_delivery_receipt_digest = None
            record.issued_runtime_instance_id = new_runtime_instance_id()
            record.acknowledged_runtime_instance_id = None
            record.previous_runtime_instance_id = None
            record.rejected_runtime_instance_id = None
            record.runtime_identity_changed_at = None
            record.handoff_digest = None
            await self.db.flush()
            return await self._apply_create_or_update(topology=topology, member=member,
                action=self._action_with(action, target_actor_id=replacement.id,
                    expected_actor_revision=replacement.queue_revision),
                run=run, is_controller=is_controller)
        name_owner = await self._actor_by_name(member.actor_name)
        if name_owner is not None:
            if old_actor is not None and name_owner.id == old_actor.id:
                return (
                    AgentTeamActionReceipt(
                        action_id=action.action_id,
                        action_digest=action.action_digest,
                        reconciliation_class=action.reconciliation_class,
                        operation=action.operation,
                        actor_key=member.actor_key,
                        status=AgentTeamActionStatus.BLOCKED,
                        target_actor_id=old_actor.id,
                        before_revision=record.object_revision,
                        blocker_code="replacement_requires_new_actor_name",
                        next_action=(
                            "Choose a new stable actor_name and request a fresh plan"
                        ),
                    ),
                    False,
                )
            raise AgentTeamSetupConflictError(
                "agent_team_replacement_name_conflict",
                "Replacement actor name is already owned by another identity",
                actor_name=member.actor_name,
                actor_id=name_owner.id,
            )
        if not self.credential_sink.available:
            raise CredentialDeliveryError(
                "The approved credential sink is unavailable"
            )

        profile = await self._resolve_profile(member)
        entries = await self._catalog_entries(member)
        api_key = f"pmag_{secrets.token_urlsafe(32)}"
        replacement = AgentActor(
            name=member.actor_name,
            display_name=member.display_name,
            api_key_hash=hash_api_key(api_key),
            scopes=_canonical_json(
                list(ROLE_SCOPE_PRESETS[member.scope_preset])
            ),
            enabled=False,
            lifecycle_state="onboarding",
            role=member.role,
            pm_write_generation=0 if old_actor and old_actor.pm_write_generation is not None and member.role == "pm" else None,
            profile_id=profile.id,
            work_policy="assigned_only",
            max_parallel_work=1,
            queue_revision=1,
        )
        self.db.add(replacement)
        await self.db.flush()

        old_actor_id = old_actor.id if old_actor is not None else None
        if old_actor is not None and not old_actor.directory_archived:
            old_actor.enabled = False
            old_actor.lifecycle_state = "disabled"
            old_actor.queue_revision += 1

        before_revision = record.object_revision
        record.actor = replacement
        record.actor_id = replacement.id
        record.object_revision += 1
        record.lifecycle_state = "configured"
        record.credential_delivery_state = "pending"
        record.credential_delivery_receipt_digest = None
        record.handoff_digest = None
        record.runtime_acknowledgement_digest = None
        record.runtime_acknowledgement_payload = None
        record.runtime_acknowledged_at = None
        record.ack_attempt_count = 0
        record.ack_window_started_at = None
        self._set_member_contract(record, member)
        await self._reconcile_bindings(
            topology=topology,
            actor=replacement,
            member=member,
            entries=entries,
            allow_binding_replacement=True,
        )
        await self._upsert_managed_object(
            topology=topology,
            object_type="profile",
            logical_key=member.profile_key,
            object_id=profile.id,
            object_revision=1,
            desired_digest=_digest(
                {
                    "profile_key": member.profile_key,
                    "assignment_modes": list(member.assignment_modes),
                }
            ),
        )
        if is_controller:
            topology.primary_actor_id = replacement.id
        elif topology.primary_actor_id == old_actor_id:
            topology.primary_actor_id = None
        topology.state = "onboarding"
        await commit_or_flush(self.db)

        try:
            receipt_digest = await self.credential_sink.deliver(
                credential_ref=member.credential_ref,
                actor_key=member.actor_key,
                actor_name=member.actor_name,
                api_key=api_key,
            )
        except Exception:
            record = await self._member_record(
                topology.id,
                member.actor_key,
                for_update=True,
            )
            assert record is not None and record.actor is not None
            record.credential_delivery_state = "uncertain"
            record.lifecycle_state = "disabled"
            record.object_revision += 1
            record.actor.enabled = False
            record.actor.lifecycle_state = "disabled"
            record.actor.queue_revision += 1
            current_topology = await self._topology(
                topology.topology_key,
                for_update=True,
            )
            assert current_topology is not None
            current_topology.state = "blocked"
            current_topology.blocker_codes = _canonical_json(
                ["credential_delivery_uncertain"]
            )
            await self._stage_event(
                event_type="agent.team_setup_action",
                actor_id=(
                    run.principal_actor_id
                    if run.principal_actor_id
                    else None
                ),
                correlation_id=run.correlation_id,
                idempotency_key=run.idempotency_key,
                payload={
                    "action_id": action.action_id,
                    "actor_key": member.actor_key,
                    "operation": "replace_member",
                    "status": "blocked",
                    "blocker_code": "credential_delivery_uncertain",
                    "topology_key": current_topology.topology_key,
                    "replaced_actor_id": old_actor_id,
                    "target_actor_id": record.actor_id,
                },
            )
            await commit_or_flush(self.db)
            return (
                AgentTeamActionReceipt(
                    action_id=action.action_id,
                    action_digest=action.action_digest,
                    reconciliation_class=action.reconciliation_class,
                    operation=action.operation,
                    actor_key=member.actor_key,
                    status=AgentTeamActionStatus.BLOCKED,
                    target_actor_id=record.actor_id,
                    before_revision=before_revision,
                    after_revision=record.object_revision,
                    blocker_code="credential_delivery_uncertain",
                    next_action=(
                        "Approve an explicit credential recovery or rotation"
                    ),
                ),
                True,
            )

        record = await self._member_record(
            topology.id,
            member.actor_key,
            for_update=True,
        )
        assert record is not None
        record.credential_delivery_state = "delivered"
        record.credential_delivery_receipt_digest = receipt_digest
        record.issued_runtime_instance_id = new_runtime_instance_id()
        record.lifecycle_state = "onboarding"
        record.object_revision += 1
        await self._stage_event(
            event_type="agent.team_setup_action",
            actor_id=run.principal_actor_id if run.principal_actor_id else None,
            correlation_id=run.correlation_id,
            idempotency_key=run.idempotency_key,
            payload={
                "action_id": action.action_id,
                "actor_key": member.actor_key,
                "operation": "replace_member",
                "status": "applied",
                "topology_key": topology.topology_key,
                "replaced_actor_id": old_actor_id,
                "target_actor_id": record.actor_id,
                "object_revision": record.object_revision,
            },
        )
        await commit_or_flush(self.db)
        return (
            AgentTeamActionReceipt(
                action_id=action.action_id,
                action_digest=action.action_digest,
                reconciliation_class=action.reconciliation_class,
                operation=action.operation,
                actor_key=member.actor_key,
                status=AgentTeamActionStatus.APPLIED,
                target_actor_id=record.actor_id,
                before_revision=before_revision,
                after_revision=record.object_revision,
                next_action="Start the replacement runtime and acknowledge its handoff",
            ),
            True,
        )

    async def _apply_replace_recovery(
        self,
        *,
        topology: AgentTeamTopology,
        member: AgentTeamMemberSpec,
        action: AgentTeamPlanAction,
        run: AgentTeamApplyRun,
    ) -> tuple[AgentTeamActionReceipt, bool]:
        if action.target_actor_id is not None:
            await self._require_unarchived_setup_actor(action.target_actor_id)
        record = await self._member_record(
            topology.id,
            member.actor_key,
            for_update=True,
        )
        if (
            record is None
            or record.actor is None
            or record.credential_delivery_state
            not in {"pending", "uncertain"}
            or action.blocker_code != "credential_delivery_uncertain"
        ):
            return (
                AgentTeamActionReceipt(
                    action_id=action.action_id,
                    action_digest=action.action_digest,
                    reconciliation_class=action.reconciliation_class,
                    operation=action.operation,
                    actor_key=action.actor_key,
                    status=AgentTeamActionStatus.BLOCKED,
                    target_actor_id=action.target_actor_id,
                    before_revision=action.expected_object_revision,
                    blocker_code=action.blocker_code or "replacement_requires_operator",
                    next_action="Resolve identity replacement outside setup apply",
                ),
                False,
            )
        try:
            stored_member = load_stored_agent_team_member(
                record.desired_member_payload
            )
        except ValueError as exc:
            raise AgentTeamSetupConflictError(
                "agent_team_stored_member_invalid",
                "Stored agent-team member contract is invalid",
                actor_key=member.actor_key,
            ) from exc
        if member.credential_ref == record.credential_ref:
            return (
                AgentTeamActionReceipt(
                    action_id=action.action_id,
                    action_digest=action.action_digest,
                    reconciliation_class=action.reconciliation_class,
                    operation=action.operation,
                    actor_key=member.actor_key,
                    status=AgentTeamActionStatus.BLOCKED,
                    target_actor_id=record.actor_id,
                    before_revision=record.object_revision,
                    blocker_code="credential_recovery_requires_new_reference",
                    next_action=(
                        "Choose a new credential_ref and request a fresh plan"
                    ),
                ),
                False,
            )
        # Recovery changes only credential_ref. A stored contract that breaks
        # today's role rules may also take the role-governed fields of the
        # current master, so the same approved recovery brings it up to date.
        recovery_fields = {"credential_ref"}
        if stored_member.role_rule_violation() is not None:
            recovery_fields |= AGENT_TEAM_ROLE_RULE_FIELDS
        if stored_member.model_dump(
            mode="json",
            exclude=recovery_fields,
        ) != member.model_dump(mode="json", exclude=recovery_fields):
            return (
                AgentTeamActionReceipt(
                    action_id=action.action_id,
                    action_digest=action.action_digest,
                    reconciliation_class=action.reconciliation_class,
                    operation=action.operation,
                    actor_key=member.actor_key,
                    status=AgentTeamActionStatus.BLOCKED,
                    target_actor_id=record.actor_id,
                    before_revision=record.object_revision,
                    blocker_code="credential_recovery_change_not_isolated",
                    next_action=(
                        "Change only credential_ref for recovery, then reconcile "
                        "other drift with a fresh plan"
                    ),
                ),
                False,
            )
        if not self.credential_sink.available:
            raise CredentialDeliveryError("Credential sink is unavailable")
        actor = record.actor
        if (
            action.expected_actor_revision is not None
            and actor.queue_revision != action.expected_actor_revision
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_actor_revision_conflict",
                "Actor changed before credential recovery",
            )
        api_key = f"pmag_{secrets.token_urlsafe(32)}"
        actor.api_key_hash = hash_api_key(api_key)
        actor.enabled = False
        actor.lifecycle_state = "onboarding"
        actor.queue_revision += 1
        record.credential_delivery_state = "pending"
        record.lifecycle_state = "configured"
        record.object_revision += 1
        self._set_member_contract(record, member)
        await commit_or_flush(self.db)
        try:
            receipt_digest = await self.credential_sink.deliver(
                credential_ref=member.credential_ref,
                actor_key=member.actor_key,
                actor_name=member.actor_name,
                api_key=api_key,
            )
        except Exception as exc:
            record = await self._member_record(
                topology.id,
                member.actor_key,
                for_update=True,
            )
            assert record is not None and record.actor is not None
            record.credential_delivery_state = "uncertain"
            record.lifecycle_state = "disabled"
            record.actor.lifecycle_state = "disabled"
            record.object_revision += 1
            await commit_or_flush(self.db)
            raise CredentialDeliveryError(
                "Credential recovery delivery remains uncertain"
            ) from exc
        record = await self._member_record(
            topology.id,
            member.actor_key,
            for_update=True,
        )
        assert record is not None
        record.credential_delivery_state = "delivered"
        record.credential_delivery_receipt_digest = receipt_digest
        record.issued_runtime_instance_id = new_runtime_instance_id()
        record.lifecycle_state = "onboarding"
        record.object_revision += 1
        await self._stage_event(
            event_type="agent.team_setup_credential_recovered",
            actor_id=run.principal_actor_id if run.principal_actor_id else None,
            correlation_id=run.correlation_id,
            idempotency_key=run.idempotency_key,
            payload={
                "action_id": action.action_id,
                "actor_key": member.actor_key,
                "topology_key": topology.topology_key,
                "credential_delivery_state": "delivered",
            },
        )
        await commit_or_flush(self.db)
        return (
            AgentTeamActionReceipt(
                action_id=action.action_id,
                action_digest=action.action_digest,
                reconciliation_class=action.reconciliation_class,
                operation=action.operation,
                actor_key=member.actor_key,
                status=AgentTeamActionStatus.APPLIED,
                target_actor_id=record.actor_id,
                before_revision=action.expected_object_revision,
                after_revision=record.object_revision,
                next_action="Restart the runtime and acknowledge the new handoff",
            ),
            True,
        )

    async def _apply_disable(
        self,
        *,
        topology: AgentTeamTopology,
        action: AgentTeamPlanAction,
        run: AgentTeamApplyRun,
    ) -> tuple[AgentTeamActionReceipt, bool]:
        record = await self._member_record(
            topology.id,
            action.actor_key,
            for_update=True,
        )
        if record is None:
            raise AgentTeamSetupConflictError(
                "agent_team_action_stale",
                "Managed member no longer exists",
                action_id=action.action_id,
            )
        if (
            action.expected_object_revision is not None
            and record.object_revision != action.expected_object_revision
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_member_revision_conflict",
                "Managed member changed before disable",
            )
        before_revision = record.object_revision
        await self._disable_member(
            topology, record, expected_actor_revision=action.expected_actor_revision,
            require_archived=action.preconditions.get("directory_archived") is True,
            action_id=action.action_id,
        )
        await self._stage_event(
            event_type="agent.team_setup_action",
            actor_id=run.principal_actor_id if run.principal_actor_id else None,
            correlation_id=run.correlation_id,
            idempotency_key=run.idempotency_key,
            payload={
                "action_id": action.action_id,
                "actor_key": action.actor_key,
                "operation": "disable_member",
                "status": "applied",
                "topology_key": topology.topology_key,
            },
        )
        await commit_or_flush(self.db)
        return (
            AgentTeamActionReceipt(
                action_id=action.action_id,
                action_digest=action.action_digest,
                reconciliation_class=action.reconciliation_class,
                operation=action.operation,
                actor_key=action.actor_key,
                status=AgentTeamActionStatus.APPLIED,
                target_actor_id=record.actor_id,
                before_revision=before_revision,
                after_revision=record.object_revision,
                next_action="Review replacement or rollback before re-enabling",
            ),
            True,
        )

    async def _member_owns_projects(self, record: AgentTeamTopologyMember) -> bool:
        return record.role == "pm" and await self.db.scalar(
            select(PMProjectOwner.project_id).where(PMProjectOwner.member_id == record.id).limit(1)
        ) is not None

    async def _disable_member(
        self, topology: AgentTeamTopology, record: AgentTeamTopologyMember, *,
        expected_actor_revision: int | None = None, require_archived: bool = False, **context: Any,
    ) -> None:
        from app.services.agent_work_service import AgentWorkService

        if await self._member_owns_projects(record):
            raise AgentTeamSetupConflictError(
                "agent_team_member_owns_projects", "Transfer the PM's projects before removing it.",
                actor_key=record.actor_key, **context,
            )
        if record.actor_id is not None:
            work_service = AgentWorkService(self.db)
            # Assigning or beginning work locks the task and then the actor. Hold the
            # actor lock while checking work, without taking any subsequent task lock.
            locked_actor = (await work_service._lock_actors((record.actor_id,))).get(record.actor_id)
            if locked_actor is not None and (
                (expected_actor_revision is not None and locked_actor.queue_revision != expected_actor_revision)
                or (require_archived and not locked_actor.directory_archived)
            ):
                raise AgentTeamSetupConflictError(
                    "agent_team_actor_revision_conflict",
                    "Actor changed before removal from the team; review the plan again",
                    actor_id=locked_actor.id,
                )
            held = await work_service.held_work(record.actor_id)
            if any(held.values()):
                raise AgentTeamSetupConflictError(
                    "agent_team_member_holds_work",
                    "Managed member still holds work; drain the actor, then apply the disable again",
                    actor_key=record.actor_key, actor_id=record.actor_id, **context, **held,
                )
        record.lifecycle_state = "disabled"
        record.object_revision += 1
        if record.actor is not None and not record.actor.directory_archived:
            record.actor.enabled = False
            record.actor.lifecycle_state = "disabled"
            record.actor.queue_revision += 1
        if topology.primary_actor_id == record.actor_id:
            topology.primary_actor_id = None

    async def _apply_extra_scopes(
        self,
        *,
        topology: AgentTeamTopology,
        member: AgentTeamMemberSpec,
        action: AgentTeamPlanAction,
        run: AgentTeamApplyRun,
    ) -> tuple[AgentTeamActionReceipt, bool]:
        """Apply a confirmed keep_extra_scopes or revoke_extra_scopes action.

        Keeping changes no scope: it stores the confirmation on the member, so
        this and every later apply keeps the listed privileged extras the
        actor still holds. Revoking removes exactly the extras the plan listed
        that the actor still holds, never a preset scope, and forgets their
        confirmation.
        """

        def receipt(
            status: AgentTeamActionStatus,
            *,
            blocker_code: str | None = None,
            next_action: str,
        ) -> AgentTeamActionReceipt:
            return AgentTeamActionReceipt(
                action_id=action.action_id,
                action_digest=action.action_digest,
                reconciliation_class=action.reconciliation_class,
                operation=action.operation,
                actor_key=action.actor_key,
                status=status,
                target_actor_id=action.target_actor_id,
                blocker_code=blocker_code,
                next_action=next_action,
            )

        record = await self._member_record(
            topology.id,
            member.actor_key,
            for_update=True,
        )
        actor = record.actor if record is not None else None
        if actor is None or actor.id != action.target_actor_id:
            # The actor is not this topology's member yet: adopt it first.
            return (
                receipt(
                    AgentTeamActionStatus.BLOCKED,
                    blocker_code="member_not_configured",
                    next_action="Apply the member's adoption, then request a fresh plan",
                ),
                False,
            )
        listed = set((action.before or {}).get("scopes", ())).difference(
            ROLE_SCOPE_PRESETS[member.scope_preset]
        )
        previous_scopes = actor_scopes(actor)
        affected = sorted(listed.intersection(previous_scopes))
        if not affected:
            return (
                receipt(
                    AgentTeamActionStatus.NO_CHANGE,
                    next_action="No operator action is required",
                ),
                False,
            )
        stored = stored_privileged_confirmations(record)
        if action.operation == "keep_extra_scopes":
            _, held_privileged = extra_scopes_held(actor, member.scope_preset)
            confirmed_now = stored.intersection(held_privileged).union(
                scope
                for scope in affected
                if scope not in refused_extra_scopes(member.role, (scope,))
            )
            record.confirmed_privileged_scopes = _canonical_json(
                sorted(confirmed_now)
            )
            newly_confirmed = sorted(confirmed_now.difference(stored))
            if newly_confirmed:
                record_extra_scopes_change(
                    self.db,
                    action=EXTRA_SCOPES_KEPT_ACTION,
                    actor=actor,
                    actor_key=member.actor_key,
                    topology_key=topology.topology_key,
                    plan_action_id=action.action_id,
                    scopes=newly_confirmed,
                    previous_scopes=previous_scopes,
                    reason=action.operation,
                )
        if action.operation == "revoke_extra_scopes":
            actor.scopes = _canonical_json(
                [scope for scope in previous_scopes if scope not in listed]
            )
            actor.queue_revision += 1
            record.confirmed_privileged_scopes = _canonical_json(
                sorted(stored.difference(listed))
            )
            record_extra_scopes_change(
                self.db,
                action=EXTRA_SCOPES_REVOKED_ACTION,
                actor=actor,
                actor_key=member.actor_key,
                topology_key=topology.topology_key,
                plan_action_id=action.action_id,
                scopes=affected,
                previous_scopes=previous_scopes,
                reason=action.operation,
            )
            record_admin_read_grant(
                self.db, actor.id, previous_scopes, actor_scopes(actor)
            )
        await self._stage_event(
            event_type="agent.team_setup_action",
            actor_id=run.principal_actor_id if run.principal_actor_id else None,
            correlation_id=run.correlation_id,
            idempotency_key=run.idempotency_key,
            payload={
                "action_id": action.action_id,
                "actor_key": member.actor_key,
                "operation": action.operation,
                "status": "applied",
                "topology_key": topology.topology_key,
                "target_actor_id": actor.id,
                "scopes": affected,
            },
        )
        await commit_or_flush(self.db)
        return (
            receipt(
                AgentTeamActionStatus.APPLIED,
                next_action=(
                    "The actor's next request uses its remaining scopes"
                    if action.operation == "revoke_extra_scopes"
                    else "No operator action is required"
                ),
            ),
            action.operation == "revoke_extra_scopes",
        )

    async def _record_action_receipt(
        self,
        run: AgentTeamApplyRun,
        receipt: AgentTeamActionReceipt,
    ) -> None:
        self.db.add(
            AgentTeamActionReceiptRecord(
                apply_run_id=run.id,
                action_id=receipt.action_id,
                action_digest=receipt.action_digest,
                reconciliation_class=receipt.reconciliation_class.value,
                operation=receipt.operation,
                actor_key=receipt.actor_key,
                status=receipt.status.value,
                target_actor_id=receipt.target_actor_id,
                before_revision=receipt.before_revision,
                after_revision=receipt.after_revision,
                blocker_code=receipt.blocker_code,
                next_action=receipt.next_action,
                result_payload=_canonical_json(
                    receipt.model_dump(mode="json")
                ),
            )
        )
        await commit_or_flush(self.db)

    async def _execute_action(
        self,
        *,
        manifest: AgentTeamMaster,
        action: AgentTeamPlanAction,
        run: AgentTeamApplyRun,
        confirmed_action_ids: set[str],
        confirmed_privileged_scopes: dict[str, frozenset[str]] | None = None,
    ) -> tuple[AgentTeamActionReceipt, bool, bool]:
        if (
            action.requires_explicit_confirmation
            and action.action_id not in confirmed_action_ids
        ):
            return (
                AgentTeamActionReceipt(
                    action_id=action.action_id,
                    action_digest=action.action_digest,
                    reconciliation_class=action.reconciliation_class,
                    operation=action.operation,
                    actor_key=action.actor_key,
                    status=AgentTeamActionStatus.BLOCKED,
                    target_actor_id=action.target_actor_id,
                    before_revision=action.expected_object_revision,
                    blocker_code="explicit_confirmation_required",
                    next_action="Confirm this exact current action ID",
                ),
                False,
                True,
            )
        if (
            action.blocker_code == "workers_below_minimum"
            or (action.operation == "update_team_settings" and action.blocker_code)
            or action.reconciliation_class in {
                AgentTeamReconciliationClass.BLOCKED_CONFLICT, AgentTeamReconciliationClass.UNMANAGED,
            }
        ):
            return (
                AgentTeamActionReceipt(
                    action_id=action.action_id,
                    action_digest=action.action_digest,
                    reconciliation_class=action.reconciliation_class,
                    operation=action.operation,
                    actor_key=action.actor_key,
                    status=AgentTeamActionStatus.BLOCKED,
                    target_actor_id=action.target_actor_id,
                    before_revision=action.expected_object_revision,
                    blocker_code=action.blocker_code or "action_blocked",
                    next_action="Resolve the conflict and request a fresh plan",
                ),
                False,
                True,
            )
        if action.reconciliation_class == AgentTeamReconciliationClass.NO_CHANGE:
            return (
                AgentTeamActionReceipt(
                    action_id=action.action_id,
                    action_digest=action.action_digest,
                    reconciliation_class=action.reconciliation_class,
                    operation=action.operation,
                    actor_key=action.actor_key,
                    status=AgentTeamActionStatus.NO_CHANGE,
                    target_actor_id=action.target_actor_id,
                    before_revision=action.expected_object_revision,
                    after_revision=action.expected_object_revision,
                    next_action="No operator action is required",
                ),
                False,
                False,
            )

        if action.operation == "update_team_settings":
            await self._stage_event(
                event_type="agent.team_settings_updated",
                actor_id=run.principal_actor_id or None,
                correlation_id=run.correlation_id,
                idempotency_key=run.idempotency_key,
                payload={"topology_key": manifest.topology_key, "before": action.before, "after": action.after},
            )
            return AgentTeamActionReceipt(
                action_id=action.action_id, action_digest=action.action_digest,
                reconciliation_class=action.reconciliation_class, operation=action.operation,
                actor_key=action.actor_key, status=AgentTeamActionStatus.APPLIED,
            ), True, False

        topology, created = await self._ensure_topology_for_apply(
            manifest,
            run,
        )
        desired = next(
            (
                member
                for member in manifest.all_members
                if member.actor_key == action.actor_key
            ),
            None,
        )
        if action.operation in {
            "create_member",
            "adopt_member",
            "update_member",
        }:
            if desired is None:
                raise AgentTeamSetupConflictError(
                    "agent_team_action_stale",
                    "Approved action is not present in the manifest",
                )
            receipt, mutated = await self._apply_create_or_update(
                topology=topology,
                member=desired,
                action=action,
                run=run,
                is_controller=desired.actor_key == manifest.controller.actor_key,
                kept_privileged_scopes=(confirmed_privileged_scopes or {}).get(
                    action.actor_key, frozenset()
                ),
            )
            return receipt, mutated or created, receipt.status == AgentTeamActionStatus.BLOCKED
        if action.operation in {"keep_extra_scopes", "revoke_extra_scopes"}:
            if desired is None:
                raise AgentTeamSetupConflictError(
                    "agent_team_action_stale",
                    "Approved action is not present in the manifest",
                )
            receipt, mutated = await self._apply_extra_scopes(
                topology=topology,
                member=desired,
                action=action,
                run=run,
            )
            return receipt, mutated or created, receipt.status == AgentTeamActionStatus.BLOCKED
        if action.operation == "replace_member":
            if desired is None:
                raise AgentTeamSetupConflictError(
                    "agent_team_action_stale",
                    "Replacement target is not present in the manifest",
                )
            if action.blocker_code == "credential_delivery_uncertain":
                receipt, mutated = await self._apply_replace_recovery(
                    topology=topology,
                    member=desired,
                    action=action,
                    run=run,
                )
            else:
                receipt, mutated = await self._apply_identity_replacement(
                    topology=topology,
                    member=desired,
                    action=action,
                    run=run,
                    is_controller=desired.actor_key == manifest.controller.actor_key,
                )
            return receipt, mutated or created, receipt.status == AgentTeamActionStatus.BLOCKED
        if action.operation == "disable_member":
            receipt, mutated = await self._apply_disable(
                topology=topology,
                action=action,
                run=run,
            )
            return receipt, mutated or created, False
        raise AgentTeamSetupConflictError(
            "agent_team_action_unsupported",
            "Approved setup action is not supported",
            action_id=action.action_id,
        )

    async def _profile_revision(
        self,
        actor: AgentActor,
    ) -> str:
        if actor.profile is None:
            return "missing"
        profile = actor.profile
        skills = sorted(
            profile.skills,
            key=lambda item: (item.skill_key, item.id),
        )
        revision_payload = {
            "profile_id": profile.id,
            "updated_at": profile.updated_at.isoformat(),
            "automation_enabled": profile.automation_enabled,
            "profile_kind": profile.profile_kind,
            "assignment_modes": sorted(profile.assignment_modes or []),
            "skills": [
                {
                    "id": skill.id,
                    "key": skill.skill_key,
                    "level": skill.level,
                    "interest": skill.interest,
                    "weakness": skill.is_weakness,
                    "updated_at": skill.updated_at.isoformat(),
                }
                for skill in skills
            ],
        }
        digest = hashlib.sha256(
            json.dumps(
                revision_payload,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()[:24]
        return f"p{profile.id}-{digest}"

    async def _binding_revisions(
        self,
        actor: AgentActor,
    ) -> dict[str, int]:
        result = await self.db.execute(
            select(AgentModelBinding)
            .options(selectinload(AgentModelBinding.model_catalog))
            .where(
                AgentModelBinding.actor_id == actor.id,
                AgentModelBinding.enabled.is_(True),
            )
        )
        return dict(
            sorted(
                (
                    binding.model_catalog.key,
                    binding.revision,
                )
                for binding in result.scalars()
                if binding.model_catalog is not None
                and binding.model_catalog.enabled
            )
        )

    async def _unverified_tool_tags(
        self,
        actor: AgentActor | None,
        member: AgentTeamMemberSpec,
    ) -> dict[str, tuple[str, ...]]:
        """Declared tool tags the binding does not carry yet, per binding key.

        Only a binding's own tool tags reach routing, so every tag listed here
        is still excluded from model selection.
        """

        if not member.declared_tool_tags:
            return {}
        verified: dict[str, set[str]] = {}
        if actor is not None:
            result = await self.db.execute(
                select(AgentModelBinding)
                .options(selectinload(AgentModelBinding.model_catalog))
                .where(AgentModelBinding.actor_id == actor.id, AgentModelBinding.archived_at.is_(None))
            )
            verified = {
                binding.model_catalog.key: set(binding.tool_tags or [])
                for binding in result.scalars()
                if binding.model_catalog is not None
            }
        gaps: dict[str, tuple[str, ...]] = {}
        for key, tags in member.declared_tool_tags.items():
            missing = tuple(sorted(set(tags) - verified.get(key, set())))
            if missing:
                gaps[key] = missing
        return gaps

    @staticmethod
    def _tool_capability_action(gaps: dict[str, tuple[str, ...]]) -> str | None:
        if not gaps:
            return None
        names = sorted({tag for tags in gaps.values() for tag in tags})
        shown: list[str] = []
        used = 0
        for name in names:
            if shown and used + len(name) > 200:
                break
            shown.append(name)
            used += len(name) + 2
        listing = ", ".join(shown)
        if len(names) > len(shown):
            listing += f" and {len(names) - len(shown)} more"
        return (
            f"Declared tool capabilities are unverified and excluded from routing: {listing}. "
            "Add them to the model binding with a binding edit, then have the "
            "runtime re-acknowledge the new binding revision."
        )

    @staticmethod
    def _runtime_identity_status(
        record: AgentTeamTopologyMember,
        *,
        expected_instance_id: str,
        acknowledgement: dict[str, Any],
    ) -> AgentTeamRuntimeIdentityStatus:
        """Read the acknowledging identity from the acknowledgement, and any change or refusal from stored state.

        The state follows the acknowledgement alone: ``current`` is an
        acknowledgement that returned the identity the handoff now carries
        (``changed`` when it replaced another identity), ``stale`` one that
        returned an earlier one, and ``unknown`` none or one without an
        identity. A refusal is not a state: it is shown beside it while it is
        recorded, and the matching acknowledgement clears it.
        """

        stored = acknowledgement.get("runtime_instance_id")
        acknowledged = stored if isinstance(stored, str) else None
        changed = record.runtime_identity_changed_at is not None
        if not acknowledgement:
            state = "unknown"
        elif acknowledged is None:
            state = "changed" if changed else "unknown"
        elif acknowledged != expected_instance_id:
            state = "stale"
        else:
            state = "changed" if changed else "current"
        return AgentTeamRuntimeIdentityStatus(
            state=state,
            expected_instance_id=expected_instance_id,
            acknowledged_instance_id=acknowledged,
            previous_instance_id=record.previous_runtime_instance_id,
            changed_at=record.runtime_identity_changed_at,
            refused_instance_id=record.rejected_runtime_instance_id,
            refused_at=record.rejected_runtime_instance_at,
        )

    async def _handoff(
        self,
        *,
        topology: AgentTeamTopology,
        manifest: AgentTeamMaster,
        member_record: AgentTeamTopologyMember,
        member: AgentTeamMemberSpec,
    ) -> AgentTeamRuntimeHandoff | None:
        actor = member_record.actor
        if actor is None or actor.directory_archived:
            return None
        if member_record.issued_runtime_instance_id is None:
            # The migration and the model default issue one for every member, so this is a damaged row. It
            # leaves this member without a handoff (the status names the blocker) instead of failing the read
            # for the whole team. Issuing one here would write from a read path that may not hold write
            # authority, and without the member lock.
            return None
        tool_action = self._tool_capability_action(
            await self._unverified_tool_tags(actor, member)
        )
        return AgentTeamRuntimeHandoff(
            topology_key=topology.topology_key,
            topology_revision=topology.revision,
            actor_key=member.actor_key,
            actor_id=actor.id,
            previous_acknowledgement_digest=member_record.runtime_acknowledgement_digest,
            role=member.role,
            server_url=manifest.server_url,
            network_access=build_network_access(),
            required_server_features=manifest.required_server_features,
            skill_package=member.skill_package,
            profile_key=member.profile_key,
            profile_revision=await self._profile_revision(actor),
            model_binding_revisions=await self._binding_revisions(actor),
            supported_assignment_modes=member.assignment_modes,
            runtime_instance_id=member_record.issued_runtime_instance_id,
            startup_instructions=(
                "Load the exact immutable role package and verify its checksum.",
                "Resolve credential_ref through the runtime secret store.",
                "Send one restricted onboarding acknowledgement before normal work, "
                "returning runtime_instance_id unchanged.",
                "Re-read capabilities and topology status after acknowledgement.",
                *((tool_action,) if tool_action else ()),
            ),
            credential_ref=member.credential_ref,
        )

    async def _refresh_handoffs(
        self,
        topology: AgentTeamTopology,
        manifest: AgentTeamMaster,
    ) -> None:
        for member in manifest.all_members:
            await self._refresh_member_handoff(topology, manifest, member)

    async def _refresh_member_handoff(
        self,
        topology: AgentTeamTopology,
        manifest: AgentTeamMaster,
        member: AgentTeamMemberSpec,
    ) -> None:
        record = await self._member_record(topology.id, member.actor_key)
        if record is not None:
            handoff = await self._handoff(
                topology=topology, manifest=manifest, member_record=record, member=member,
            )
            record.handoff_digest = _digest(handoff.model_dump(mode="json")) if handoff is not None else None

    async def _finish_apply_run(
        self, run: AgentTeamApplyRun, response: AgentTeamApplyResponse, topology: AgentTeamTopology | None,
    ) -> AgentTeamApplyResponse:
        run.topology_id = topology.id if topology is not None else None
        run.resulting_topology_revision = response.resulting_topology_revision
        run.status = response.status
        run.blocker_codes = _canonical_json(list(response.blocker_codes))
        run.response_payload = _canonical_json(response.model_dump(mode="json"))
        await commit_or_flush(self.db)
        return response

    @atomic_command
    async def apply_connection(
        self,
        actor: AgentActor,
        request: AgentTeamConnectApplyRequest,
        *,
        command: AgentPlanningCommandContext,
        server_url: str,
    ) -> AgentTeamApplyResponse:
        """Apply the one reviewed connection and preserve the rest of the team."""
        self._require_operator(actor)
        self._require_workspace_operator_role()
        idempotency_key = validate_idempotency_key(command.idempotency_key, required=True)
        assert idempotency_key is not None
        request_digest = _digest({
            "connect": request.model_dump(mode="json"),
            "rationale": command.rationale,
            "correlation_id": command.correlation_id,
        })
        topology = await self._topology(request.topology_key, for_update=True, load_members=True)
        principal_key = self._principal_key(actor)
        existing = await self._find_apply_run(principal_key=principal_key, idempotency_key=idempotency_key)
        if existing is not None:
            replay = await self._replay_apply(existing, request_digest=request_digest)
            if replay is not None:
                return replay
            raise AgentTeamSetupConflictError(
                "agent_team_action_stale", "The earlier connection has no complete receipt; review the team again",
            )

        manifest, payload, plan = await self._plan_connection(request, topology, server_url=server_url)
        if not secrets.compare_digest(plan.plan_digest, request.plan_digest):
            raise AgentTeamSetupConflictError(
                "agent_team_plan_digest_conflict", "The connection plan changed; review the agent again",
            )
        action = plan.actions[0]
        if action.action_id != request.confirmed_action_id:
            raise AgentTeamSetupConflictError(
                "agent_team_unknown_action", "Confirm the one reviewed action in this connection plan",
            )
        run = self._new_apply_run(
            actor, command, plan,
            idempotency_key=idempotency_key,
            request_digest=request_digest,
            approved_action_ids=(action.action_id,),
            confirmed_action_ids=(action.action_id,),
        )
        try:
            async with self.db.begin_nested():
                self.db.add(run)
                await self.db.flush()
        except IntegrityError:
            # A request to create the very first team has no topology row to lock.
            concurrent = await self._find_apply_run(principal_key=principal_key, idempotency_key=idempotency_key)
            if concurrent is not None:
                replay = await self._replay_apply(concurrent, request_digest=request_digest)
                if replay is not None:
                    return replay
            raise

        try:
            receipt, mutated, blocked = await self._execute_action(
                manifest=manifest, action=action, run=run, confirmed_action_ids={action.action_id},
            )
        except CredentialDeliveryError as exc:
            raise AgentTeamSetupConflictError(
                "credential_sink_unavailable", "The credential sink is unavailable; review the agent again",
                **self._connection_member_details(request.member),
            ) from exc
        except AgentTeamSetupConflictError as exc:
            details = self._connection_member_details(request.member)
            raise AgentTeamSetupConflictError(
                exc.code, exc.message, **{**exc.context, **details},
            ) from exc
        except IntegrityError as exc:
            raise AgentTeamSetupConflictError(
                "agent_team_action_stale", "The team or agent identity changed; review the agent again",
                **self._connection_member_details(request.member),
            ) from exc

        topology = await self._topology(request.topology_key, for_update=True)
        if mutated and topology is not None:
            if request.expected_topology_revision > 0:
                topology.revision += 1
            elif request.team_display_name is not None:
                topology.display_name = request.team_display_name
            topology.manifest_payload = payload
            topology.manifest_digest = plan.manifest_digest
            await self._refresh_member_handoff(topology, manifest, request.member)
        await self._record_action_receipt(run, receipt)
        response = AgentTeamApplyResponse(
            apply_id=run.apply_id,
            topology_key=request.topology_key,
            manifest_digest=plan.manifest_digest,
            plan_digest=plan.plan_digest,
            expected_topology_revision=request.expected_topology_revision,
            resulting_topology_revision=topology.revision if topology is not None else 0,
            status="blocked" if blocked else "completed",
            receipts=(receipt,),
            pending_action_ids=(),
            blocker_codes=(receipt.blocker_code,) if receipt.blocker_code else (),
        )
        return await self._finish_apply_run(run, response, topology)

    async def apply(
        self,
        actor: AgentActor,
        request: AgentTeamApplyRequest,
        *,
        command: AgentPlanningCommandContext,
    ) -> AgentTeamApplyResponse:
        """Apply only exact approved action IDs and persist resumable receipts."""
        if request.review_team_settings:
            async with command_transaction(self.db):
                return await self._apply(actor, request, command=command)
        return await self._apply(actor, request, command=command)

    async def _apply(
        self, actor: AgentActor, request: AgentTeamApplyRequest, *, command: AgentPlanningCommandContext,
    ) -> AgentTeamApplyResponse:
        self._require_operator(actor)
        self._require_workspace_operator_role()
        idempotency_key = validate_idempotency_key(
            command.idempotency_key,
            required=True,
        )
        assert idempotency_key is not None
        manifest = parse_agent_team_master(request.manifest)
        if current_command(self.db) is not None:
            # Hold the same team row as removal until the command commits.
            await self._topology(manifest.topology_key, for_update=True)
        principal_key = self._principal_key(actor)
        request_digest = self._apply_request_digest(request, command)
        existing_run = await self._find_apply_run(
            principal_key=principal_key,
            idempotency_key=idempotency_key,
        )
        if existing_run is not None:
            replay = await self._replay_apply(
                existing_run,
                request_digest=request_digest,
            )
            if replay is not None:
                return replay
            # A resumed apply reuses its stored plan; forget stale
            # confirmations here as a fresh plan would.
            await self._forget_confirmations_not_held(manifest.topology_key)
            run = existing_run
            plan = AgentTeamReconciliationPlan.model_validate_json(
                run.plan_payload
            )
        else:
            plan = await self.plan(
                actor,
                AgentTeamPlanRequest(
                    manifest=manifest,
                    review_team_settings=request.review_team_settings,
                    expected_topology_revision=(
                        request.expected_topology_revision
                    ),
                ),
            )
            if not secrets.compare_digest(plan.plan_digest, request.plan_digest):
                raise AgentTeamSetupConflictError(
                    "agent_team_plan_digest_conflict",
                    "Plan digest is stale or does not match current server actions",
                    current_plan_digest=plan.plan_digest,
                )
            action_ids = {action.action_id for action in plan.actions}
            unknown = sorted(set(request.approved_action_ids) - action_ids)
            if unknown:
                raise AgentTeamSetupConflictError(
                    "agent_team_unknown_action",
                    "Approved action IDs are not in the current plan",
                    unknown_action_ids=unknown,
                )
            contradicted = sorted(
                action.actor_key
                for action in plan.actions
                if action.operation == "keep_extra_scopes"
                and action.action_id in request.approved_action_ids
                and extra_scope_action_id("revoke_extra_scopes", action.actor_key)
                in request.approved_action_ids
            )
            if contradicted:
                raise AgentTeamSetupConflictError(
                    "agent_team_extra_scopes_conflict",
                    "Approve either keeping or revoking a member's extra scopes, not both",
                    actor_keys=contradicted,
                )
            if request.expected_topology_revision == 0:
                controller_action = next(
                    action
                    for action in plan.actions
                    if action.actor_key == manifest.controller.actor_key
                )
                if controller_action.action_id not in request.approved_action_ids:
                    raise AgentTeamSetupConflictError(
                        "agent_team_initial_controller_required",
                        "The controller must be included when creating a topology",
                        actor_key=manifest.controller.actor_key,
                    )
            run = self._new_apply_run(
                actor, command, plan,
                idempotency_key=idempotency_key,
                request_digest=request_digest,
                approved_action_ids=request.approved_action_ids,
                confirmed_action_ids=request.confirmed_action_ids,
            )
            self.db.add(run)
            try:
                await commit_or_flush(self.db)
            except IntegrityError:
                await self.db.rollback()
                concurrent = await self._find_apply_run(
                    principal_key=principal_key,
                    idempotency_key=idempotency_key,
                )
                if concurrent is None:
                    raise
                replay = await self._replay_apply(
                    concurrent,
                    request_digest=request_digest,
                )
                if replay is not None:
                    return replay
                run = concurrent
                plan = AgentTeamReconciliationPlan.model_validate_json(
                    run.plan_payload
                )

        approved = set(_json_loads(run.approved_action_ids, []))
        confirmed = set(_json_loads(run.confirmed_action_ids, []))
        completed_ids = {receipt.action_id for receipt in run.action_receipts}
        prior_topology = await self._topology(
            manifest.topology_key,
            load_members=True,
        )
        legacy_role_contracts_present = bool(
            prior_topology
            and any(
                load_stored_agent_team_member(
                    member.desired_member_payload
                ).role_rule_violation()
                is not None
                for member in prior_topology.members
            )
        )
        mutated = False
        blocked = False
        receipts = [
            self._receipt_from_record(record)
            for record in run.action_receipts
        ]
        actions_by_id = {action.action_id: action for action in plan.actions}
        settings_action = actions_by_id.get("update-team-settings")
        # A partial apply must still satisfy the effective worker minimum. Count the
        # actual member changes before applying settings or a reviewed removal.
        saved = None
        if request.review_team_settings and prior_topology is not None:
            try:
                saved = load_stored_agent_team_master(prior_topology.manifest_payload)
            except ValueError:
                pass  # An unreadable manifest is being repaired from the submitted configuration.
        working_workers = {member.actor_key for member in (saved or manifest).workers}
        desired_workers = {member.actor_key for member in manifest.workers}
        minimum = manifest.readiness_policy.minimum_execution_workers
        if settings_action is not None and (
            settings_action.action_id not in approved or settings_action.blocker_code
        ):
            minimum = settings_action.before["readiness_policy"]["minimum_execution_workers"]
        # Privileged extras an update or adoption keeps: only those a confirmed
        # keep_extra_scopes action of this plan lists.
        confirmed_privileged_scopes = {
            action.actor_key: frozenset((action.before or {}).get("scopes", ()))
            for action in plan.actions
            if action.operation == "keep_extra_scopes"
            and action.action_id in confirmed
        }
        for action_id in sorted(
            approved,
            key=lambda value: (
                {
                    "create_member": 0,
                    "adopt_member": 1,
                    "update_member": 2,
                    "keep_extra_scopes": 3,
                    "revoke_extra_scopes": 4,
                    "replace_member": 5,
                    "disable_member": 6,
                    "no_change": 7,
                    "update_team_settings": 8,
                }.get(actions_by_id[value].operation, 9),
                value,
            ),
        ):
            if action_id in completed_ids:
                continue
            action = actions_by_id[action_id]
            if request.review_team_settings:
                removes_worker = action.operation in {"disable_member", "replace_member"} and (
                    action.actor_key in working_workers and action.actor_key not in desired_workers
                )
                worker_count = len(working_workers) - int(removes_worker)
                if (removes_worker or action.operation == "update_team_settings") and minimum > max(1, worker_count):
                    action = action.model_copy(update={"blocker_code": "workers_below_minimum"})
            try:
                receipt, action_mutated, action_blocked = (
                    await self._execute_action(
                        manifest=manifest,
                        action=action,
                        run=run,
                        confirmed_action_ids=confirmed,
                        confirmed_privileged_scopes=confirmed_privileged_scopes,
                    )
                )
            except CredentialDeliveryError:
                receipt = AgentTeamActionReceipt(
                    action_id=action.action_id,
                    action_digest=action.action_digest,
                    reconciliation_class=action.reconciliation_class,
                    operation=action.operation,
                    actor_key=action.actor_key,
                    status=AgentTeamActionStatus.BLOCKED,
                    target_actor_id=action.target_actor_id,
                    before_revision=action.expected_object_revision,
                    blocker_code="credential_delivery_uncertain",
                    next_action="Approve explicit credential recovery or rotation",
                )
                action_mutated = True
                action_blocked = True
            await self._record_action_receipt(run, receipt)
            if request.review_team_settings and receipt.status == AgentTeamActionStatus.APPLIED and action.operation in {
                "create_member", "adopt_member", "update_member", "replace_member", "disable_member",
            }:
                if action.actor_key in desired_workers:
                    working_workers.add(action.actor_key)
                else:
                    working_workers.discard(action.actor_key)
            receipts.append(receipt)
            mutated = mutated or action_mutated
            blocked = blocked or action_blocked

        topology = await self._topology(
            manifest.topology_key,
            for_update=True,
            load_members=True,
        )
        resulting_revision = request.expected_topology_revision
        if topology is not None:
            # A partial apply must publish the effective state, not the full
            # proposal. Keep old member specs for unapproved/blocked actions;
            # otherwise status and handoffs would advertise pins that were
            # never installed by their runtimes.
            effective_payload = manifest.model_dump(mode="json")
            applied_action_ids = {
                receipt.action_id
                for receipt in receipts
                if receipt.status
                in {AgentTeamActionStatus.APPLIED, AgentTeamActionStatus.NO_CHANGE}
            }
            if settings_action is not None and settings_action.action_id not in applied_action_ids:
                effective_payload.update(settings_action.before)
            effective_members = {
                member.actor_key: member.model_dump(mode="json")
                for member in manifest.all_members
            }
            persisted_members = {
                record.actor_key: load_stored_agent_team_member(
                    record.desired_member_payload
                )
                for record in (
                    await self.db.execute(
                        select(AgentTeamTopologyMember).where(
                            AgentTeamTopologyMember.topology_id == topology.id
                        )
                    )
                ).scalars()
            }
            for action in plan.actions:
                if (
                    action.action_id in applied_action_ids
                    or action.operation in EXTRA_SCOPE_OPERATIONS
                    or action.operation == "update_team_settings"
                ):
                    # A member's extra scopes are not part of its contract.
                    continue
                previous = persisted_members.get(action.actor_key)
                if previous is not None:
                    effective_members[action.actor_key] = previous.model_dump(
                        mode="json"
                    )
                else:
                    effective_members.pop(action.actor_key, None)
            # A proposed removal is represented by disable_member. Retain it
            # in the effective manifest until that action actually applies.
            proposed_keys = {member.actor_key for member in manifest.all_members}
            for actor_key, previous in persisted_members.items():
                if actor_key not in proposed_keys:
                    disable_action = next(
                        (
                            item
                            for item in plan.actions
                            if item.actor_key == actor_key
                            and item.operation not in EXTRA_SCOPE_OPERATIONS | {"update_team_settings"}
                        ),
                        None,
                    )
                    if disable_action is not None and disable_action.action_id not in applied_action_ids:
                        effective_members[actor_key] = previous.model_dump(mode="json")
            controller_key = manifest.controller.actor_key
            effective_payload["controller"] = effective_members[controller_key]
            for section, role in (("workers", "worker"), ("verifiers", "verifier"), ("additional_pms", "pm")):
                desired_rows = [
                    item for key, item in sorted(effective_members.items())
                    if key != controller_key and item["role"] == role
                ]
                if section != "additional_pms" or desired_rows:
                    effective_payload[section] = desired_rows
                else:
                    effective_payload.pop(section, None)
            if effective_payload.get("additional_pms"):
                effective_payload["schema_version"] = AGENT_TEAM_MULTI_PM_FEATURE
            # This projection can intentionally retain a stored member for a
            # blocked or unapproved action. The submitted manifest was already
            # validated with today's strict rules; validate the effective
            # readback with the stored-contract loader so legacy members remain
            # readable until their own approved action replaces them.
            effective_manifest = load_stored_agent_team_master(
                _canonical_json(effective_payload)
            )
            # A complete repair of a topology written under incompatible role
            # rules is a runtime handoff boundary. Once every legacy role pair
            # is repaired, clear old acknowledgements only when the full team
            # is idle. Ordinary mixed-pin updates keep unrelated acknowledgements,
            # and live work is never made unready by this recovery.
            if legacy_role_contracts_present and all(
                member.role_rule_violation() is None
                for member in effective_manifest.all_members
            ):
                effective_records = list(
                    (
                        await self.db.execute(
                            select(AgentTeamTopologyMember).where(
                                AgentTeamTopologyMember.topology_id
                                == topology.id
                            )
                        )
                    ).scalars()
                )
                team_is_idle = True
                for record in sorted(
                    effective_records,
                    key=lambda item: item.actor_id or 0,
                ):
                    if record.actor_id is not None and await self._member_has_live_work(
                        record.actor_id,
                    ):
                        team_is_idle = False
                        break
                if team_is_idle:
                    for record in effective_records:
                        record.runtime_acknowledgement_digest = None
                        record.runtime_acknowledgement_payload = None
            effective_json = _canonical_json(
                effective_manifest.model_dump(mode="json")
            )
            if (
                (mutated or topology.manifest_payload != effective_json)
                and request.expected_topology_revision > 0
                and topology.revision == request.expected_topology_revision
            ):
                topology.revision += 1
            resulting_revision = topology.revision
            await self._save_effective_manifest(topology, effective_manifest, effective_json)
        pending = tuple(
            sorted(
                action.action_id
                for action in plan.actions
                if action.action_id not in approved
                and action.reconciliation_class
                not in {
                    AgentTeamReconciliationClass.NO_CHANGE,
                    AgentTeamReconciliationClass.UNMANAGED,
                }
                # Keeping or revoking extra scopes is the operator's choice,
                # not work the apply left undone.
                and action.operation not in EXTRA_SCOPE_OPERATIONS
            )
        )
        blocker_codes = tuple(
            sorted(
                {
                    receipt.blocker_code
                    for receipt in receipts
                    if receipt.blocker_code
                }
            )
        )
        response_status = (
            "blocked"
            if blocked
            else "partial"
            if pending
            else "completed"
        )
        response = AgentTeamApplyResponse(
            apply_id=run.apply_id,
            topology_key=manifest.topology_key,
            manifest_digest=manifest.digest(),
            plan_digest=plan.plan_digest,
            expected_topology_revision=request.expected_topology_revision,
            resulting_topology_revision=resulting_revision,
            status=response_status,
            receipts=tuple(receipts),
            pending_action_ids=pending,
            blocker_codes=blocker_codes,
        )
        run = await self.db.get(AgentTeamApplyRun, run.id)
        assert run is not None
        return await self._finish_apply_run(run, response, topology)

    async def _select_status_topology(
        self,
        actor: AgentActor,
        topology_key: str | None,
    ) -> tuple[AgentTeamTopology | None, bool]:
        if "admin" in actor_scopes(actor) or is_admin_reader(actor):
            # An admin reader reads any topology, as an operator does, and changes none.
            can_mutate = not is_admin_reader(actor)
            if topology_key is not None:
                return (
                    await self._topology(topology_key, load_members=True),
                    can_mutate,
                )
            result = await self.db.execute(
                select(AgentTeamTopology.topology_key).order_by(
                    AgentTeamTopology.id
                )
            )
            first = result.scalars().first()
            return (
                await self._topology(first, load_members=True)
                if first is not None
                else None,
                can_mutate,
            )
        require_scope(actor, "planning:read")
        result = await self.db.execute(
            select(AgentTeamTopology.topology_key)
            .join(
                AgentTeamTopologyMember,
                AgentTeamTopologyMember.topology_id
                == AgentTeamTopology.id,
            )
            .where(
                AgentTeamTopologyMember.actor_id == actor.id,
                AgentTeamTopologyMember.role == "pm",
                AgentTeamTopology.state != "disabled",
            )
        )
        bound_key = result.scalar_one_or_none()
        if bound_key is None:
            raise AgentTeamCallerUnboundError(
                "Only a topology-bound PM may read agent-team status"
            )
        if topology_key is not None and topology_key != bound_key:
            raise AgentPermissionError(
                "PM status reads are restricted to the bound topology"
            )
        return await self._topology(bound_key, load_members=True), False

    @staticmethod
    def _absent_steps() -> tuple[AgentTeamSetupStep, ...]:
        return (
            AgentTeamSetupStep(
                id="authority",
                state="todo",
                blocker_codes=("operator_authority_required",),
                next_action="Authenticate as an operator",
            ),
            AgentTeamSetupStep(
                id="master",
                state="todo",
                blocker_codes=("master_not_applied",),
                next_action="Import or select an agent-team master",
            ),
            AgentTeamSetupStep(
                id="controller",
                state="blocked",
                blocker_codes=("master_not_applied",),
            ),
            AgentTeamSetupStep(
                id="workers",
                state="blocked",
                blocker_codes=("master_not_applied",),
            ),
            AgentTeamSetupStep(
                id="bindings",
                state="blocked",
                blocker_codes=("master_not_applied",),
            ),
            AgentTeamSetupStep(
                id="verifier",
                state="blocked",
                blocker_codes=("master_not_applied",),
            ),
            AgentTeamSetupStep(
                id="review",
                state="blocked",
                blocker_codes=("topology_not_runtime_ready",),
            ),
        )

    async def list_setup_targets(self) -> list[AgentTeamDirectoryTeam]:
        """List team identities without reading configuration or runtime readiness."""
        rows = await self.db.execute(
            select(AgentTeamTopology.topology_key, AgentTeamTopology.revision, AgentTeamTopology.display_name,
                   AgentTeamTopology.name_revision, AgentTeamTopologyMember.actor_id, AgentTeamTopologyMember.actor_key)
            .outerjoin(AgentTeamTopologyMember)
            .order_by(AgentTeamTopology.id, AgentTeamTopologyMember.id)
        )
        entries = {}
        for key, revision, name, name_revision, actor_id, actor_key in rows:
            entry = entries.setdefault(key, {
                "topology_key": key, "topology_revision": revision,
                "display_name": name or key, "name_revision": name_revision, "members": [],
            })
            if actor_id is not None:
                entry["members"].append(AgentTeamDirectoryMember(actor_key=actor_key, actor_id=actor_id))
        return [AgentTeamDirectoryTeam(**entry) for entry in entries.values()]

    @staticmethod
    def _directory_entry(team: AgentTeamTopology) -> AgentTeamDirectoryEntry:
        return AgentTeamDirectoryEntry(
            topology_key=team.topology_key,
            topology_revision=team.revision,
            display_name=team.display_name or team.topology_key,
            name_revision=team.name_revision,
        )

    @atomic_command
    async def rename_team(
        self, operator: AgentActor, topology_key: str, data: AgentTeamRename,
    ) -> AgentTeamDirectoryEntry:
        self._require_operator(operator)
        team = await self._topology(topology_key, for_update=True)
        if team is None:
            raise NotFoundError("Agent team not found")
        previous = team.display_name or team.topology_key
        if previous == data.display_name:
            return self._directory_entry(team)
        if team.name_revision != data.expected_name_revision:
            raise AgentTeamSetupConflictError(
                "agent_team_name_revision_conflict", "The team name changed. Review the current name before saving.",
                current_name_revision=team.name_revision,
            )
        team.display_name = data.display_name
        team.name_revision += 1
        authority = self.db.info.get("authority")
        audit = CommandAudit(
            principal_id=authority.principal_id if authority else None,
            action="agent.team_renamed",
            source=authority.source if authority else "operator",
            correlation_id=authority.correlation_id if authority else uuid4().hex,
            details={
                "topology_key": topology_key,
                "previous_name": previous,
                "display_name": team.display_name,
                "name_revision": team.name_revision,
            },
        )
        self.db.add(audit)
        return self._directory_entry(team)

    async def _save_effective_manifest(
        self, topology: AgentTeamTopology, manifest: AgentTeamMaster, encoded: str,
    ) -> None:
        topology.manifest_digest = manifest.digest()
        topology.manifest_payload = encoded
        await self._refresh_handoffs(topology, manifest)
        status = await self._status_for_topology(topology, can_mutate=True, persist_state=False)
        topology.state = "runtime_ready" if status.runtime_ready else "blocked" if status.blocker_codes else "onboarding"
        topology.blocker_codes = _canonical_json(list(status.blocker_codes))

    async def _observe_waiting_removal(
        self, topology: AgentTeamTopology, actor_key: str,
    ) -> tuple[AgentTeamWaitingRemovalPreview, AgentTeamTopologyMember, AgentTeamMaster]:
        from app.services.agent_work_service import AgentWorkService

        manifest = load_stored_agent_team_master(topology.manifest_payload)
        record = next((row for row in topology.members if row.actor_key == actor_key), None)
        if record is None or record.actor is None or all(row.actor_key != actor_key for row in manifest.all_members):
            raise NotFoundError("Waiting agent not found in this team")
        status = await self._status_for_topology(topology, can_mutate=True, persist_state=False)
        member = next(row for row in status.members if row.actor_key == actor_key)
        waiting = member.credential_delivery_state in {"pending", "uncertain"} or (
            member.lifecycle_state != AgentTeamMemberLifecycle.DISABLED and (
                member.acknowledgement_state != "current"
                or bool(member.runtime_identity.refused_instance_id)
                or member.runtime_identity.state == "stale"
                or (member.enabled and member.connection_state in {"unobserved", "stale"})
            )
        )
        held = await AgentWorkService(self.db).held_work(record.actor.id)
        blocker = None
        if not waiting or record.actor.directory_archived:
            blocker = "connected"
        elif manifest.controller.actor_key == actor_key or topology.primary_actor_id == record.actor_id:
            blocker = "primary_pm"
        elif await self._member_owns_projects(record):
            blocker = "project_owner"
        elif any(held.values()):
            blocker = "held_work"
        elif record.role == "worker" and manifest.readiness_policy.minimum_execution_workers > max(1, len(manifest.workers) - 1):
            blocker = "minimum_workers"
        return AgentTeamWaitingRemovalPreview(
            revision=_digest({
                "team": [topology.id, topology.topology_key, topology.revision],
                "member": [record.id, record.actor.id, record.object_revision, record.actor.queue_revision],
                "acknowledgement": record.runtime_acknowledgement_digest,
                "held_work": held, "blocker": blocker,
            }),
            agent=AgentTeamRemovalAgent(
                actor_id=record.actor.id, actor_name=record.actor.name, display_name=record.actor.display_name,
            ),
            blocker=blocker,
        ), record, manifest

    async def preview_waiting_removal(self, topology_key: str, actor_key: str) -> AgentTeamWaitingRemovalPreview:
        topology = await self._topology(topology_key, load_members=True)
        if topology is None:
            raise NotFoundError("Agent team not found")
        preview, _, _ = await self._observe_waiting_removal(topology, actor_key)
        return preview

    @atomic_command
    async def remove_waiting_member(
        self, operator: AgentActor, topology_key: str, actor_key: str, revision: str,
    ) -> None:
        self._require_operator(operator)
        await lock_planning(self.db, observe_only=True)
        topology = await self._topology(topology_key, for_update=True, load_members=True)
        correlation = f"waiting-removal:{revision}"
        previous = await self.db.scalar(select(TaskEvent.payload).where(
            TaskEvent.event_type == WAITING_MEMBER_REMOVED_EVENT, TaskEvent.correlation_id == correlation,
        ))
        if previous is not None:
            receipt = _json_loads(previous, {})
            if (receipt.get("topology_key"), receipt.get("actor_key")) == (topology_key, actor_key):
                return
        if topology is None:
            raise NotFoundError("Agent team not found")
        preview, record, manifest = await self._observe_waiting_removal(topology, actor_key)
        if preview.blocker is not None or not secrets.compare_digest(preview.revision, revision):
            raise AgentTeamSetupConflictError(
                "agent_team_waiting_removal_stale",
                "The agent or team changed. Review the current connection before removing it.",
                blocker=preview.blocker,
            )
        assert record.actor is not None
        await self._disable_member(topology, record, expected_actor_revision=record.actor.queue_revision)
        record.actor.api_key_hash = hash_api_key(secrets.token_urlsafe(32))
        record.handoff_digest = None
        payload = manifest.model_dump(mode="json")
        for group in ("workers", "verifiers", "additional_pms"):
            if group in payload:
                payload[group] = [row for row in payload[group] if row["actor_key"] != actor_key]
        effective = load_stored_agent_team_master(_canonical_json(payload))
        topology.revision += 1
        await self._save_effective_manifest(topology, effective, _canonical_json(effective.model_dump(mode="json")))
        await self._stage_event(
            event_type=WAITING_MEMBER_REMOVED_EVENT,
            actor_id=operator.id if operator.id > 0 else None,
            correlation_id=correlation,
            idempotency_key=None,
            payload={"topology_key": topology_key, "actor_key": actor_key, "target_actor_id": record.actor_id},
        )

    async def _observe_removal(
        self, topology: AgentTeamTopology, *, lock_members: bool,
    ) -> tuple[AgentTeamRemovalPreview, list[tuple[AgentTeamTopologyMember, AgentActor | None]]]:
        from app.services.agent_work_service import AgentWorkService

        query = (
            select(AgentTeamTopologyMember, AgentActor)
            .outerjoin(AgentActor, AgentActor.id == AgentTeamTopologyMember.actor_id)
            .where(AgentTeamTopologyMember.topology_id == topology.id)
            .order_by(AgentTeamTopologyMember.id)
        )
        if lock_members:
            query = query.with_for_update(of=AgentTeamTopologyMember)
        members = list((await self.db.execute(query)).tuples())
        work = AgentWorkService(self.db)
        agents = []
        assignments = runs = claims = 0
        evidence = []
        for member, actor in members:
            evidence.append((member.id, member.actor_key, member.object_revision, member.actor_id))
            if actor is None:
                continue
            held = await work.held_work(actor.id)
            evidence.append((actor.id, actor.queue_revision, actor.enabled, actor.lifecycle_state,
                             actor.name, actor.display_name, held))
            agents.append(AgentTeamRemovalAgent(actor_id=actor.id, actor_name=actor.name, display_name=actor.display_name))
            assignments += len(held["assignment_ids"])
            runs += len(held["running_run_ids"])
            claims += len(held["claimed_task_ids"])
        # This data may be corrupt or contain a legacy secret. Only hash it,
        # without running the portability checks that reject a broken manifest.
        observed = [
            topology.id, topology.topology_key, topology.created_at.isoformat(),
            topology.revision, topology.manifest_payload,
            await self._latest_removal_event_id(topology.topology_key),
            evidence,
        ]
        revision = hashlib.sha256(
            json.dumps(observed, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        return AgentTeamRemovalPreview(
            topology_key=topology.topology_key, topology_revision=topology.revision, revision=revision,
            agents=tuple(agents), assignments=assignments, runs=runs, claims=claims,
        ), members

    async def preview_removal(self, topology_key: str) -> AgentTeamRemovalPreview:
        topology = await self._topology(topology_key)
        if topology is None:
            raise NotFoundError("Agent team not found")
        preview, _ = await self._observe_removal(topology, lock_members=False)
        return preview

    async def _archive_removal_acknowledgement(
        self, topology: AgentTeamTopology, member: AgentTeamTopologyMember,
    ) -> None:
        acknowledgement = _json_loads(member.runtime_acknowledgement_payload, None)
        if not isinstance(acknowledgement, dict):
            return
        try:
            digest = _digest(acknowledgement)
            if digest != member.runtime_acknowledgement_digest:
                return
            await self._stage_event(
                event_type=TEAM_ACK_ARCHIVED_EVENT,
                actor_id=None,
                correlation_id=f"agent-team-removal:{topology.topology_key}",
                idempotency_key=None,
                payload={"actor_id": member.actor_id, "digest": digest, "acknowledgement": acknowledgement},
            )
        except ValueError:
            # Unusable evidence must not prevent removing the team.
            return

    @atomic_command
    async def remove_team(self, operator: AgentActor, topology_key: str, revision: str) -> None:
        """Release held work and remove exactly one team's configuration and mappings."""
        from app.services.agent_work_service import AgentWorkService

        self._require_operator(operator)
        # Task commands take the planning reservation before locking tasks and actors.
        await lock_planning(self.db, observe_only=True)
        topology = await self._topology(topology_key, for_update=True)
        if topology is None:
            return  # A retry after a committed removal is safe.
        preview, members = await self._observe_removal(topology, lock_members=True)
        if not secrets.compare_digest(preview.revision, revision):
            raise AgentTeamSetupConflictError(
                "agent_team_removal_stale", "The team or its held work changed. Review removal again."
            )
        work = AgentWorkService(self.db)
        for member, actor in members:
            if actor is not None:
                await self._archive_removal_acknowledgement(topology, member)
                await work.update_actor(
                    operator, actor.id, AgentActorUpdate(enabled=False), drain_held_work=True,
                    preserve_other_work=True,
                    expected_queue_revision=actor.queue_revision, reason=f"Operator removed agent team {topology_key}",
                )
                actor.api_key_hash = hash_api_key(secrets.token_urlsafe(32))
            await self.db.delete(member)

        mappings = await self.db.scalars(
            select(AgentTeamManagedObject).where(AgentTeamManagedObject.topology_id == topology.id)
        )
        for mapping in mappings:
            await self.db.delete(mapping)
        # Preserve apply receipts. A previously interrupted request must not resume
        # against a replacement (completed requests still replay their receipts).
        unfinished = await self.db.scalars(
            select(AgentTeamApplyRun).where(
                AgentTeamApplyRun.topology_key == topology_key,
                AgentTeamApplyRun.response_payload.is_(None),
                or_(AgentTeamApplyRun.topology_id == topology.id, AgentTeamApplyRun.topology_id.is_(None)),
            )
        )
        for run in unfinished:
            run.status = "blocked"
            run.blocker_codes = _canonical_json([TEAM_REMOVED_CODE])
        await self.db.flush()
        await self.db.delete(topology)
        await self._stage_event(
            event_type=TEAM_REMOVED_EVENT, actor_id=None,
            correlation_id=f"agent-team-removal:{topology_key}", idempotency_key=None,
            payload={
                "topology_key": topology_key,
                "topology_id": topology.id,
                "topology_revision": topology.revision,
                "actor_ids": [agent.actor_id for agent in preview.agents],
                "assignments": preview.assignments, "runs": preview.runs, "claims": preview.claims,
            },
        )

    async def starting_points(
        self, actor: AgentActor, *, server_url: str, topology_key: str | None = None,
    ) -> dict[str, Any]:
        """Two places to start editing: the applied manifest, and a template.

        The template is filled from this server's own catalogs (the latest role
        package per role, with its digest), so it validates without hand-written
        digests; profile and model keys are the ones a new team usually sets up.
        On a configured team the template names that team's topology, so its dry
        run previews changes to the team instead of a second, unrelated topology.
        """
        topology, _ = await self._select_status_topology(actor, topology_key)
        current: AgentTeamMaster | None = None
        archive_cleanup = None
        reserved_actor_keys: list[str] = []
        if topology is not None:
            try:
                current = load_stored_agent_team_master(topology.manifest_payload)
            except ValueError:
                pass  # The template and removal are available with an unreadable stored configuration.
            else:
                archive_cleanup = self._archive_cleanup_draft(topology, current)
                reserved_actor_keys = sorted(
                    {record.actor_key for record in topology.members}
                    - {member.actor_key for member in current.all_members}
                )
        latest: dict[str, Any] = {}
        role_catalog = self._skill_catalog().skills
        for entry in role_catalog:
            version = tuple(int(part) for part in entry.version.split("."))
            if entry.role not in latest or version > latest[entry.role][0]:
                latest[entry.role] = (version, entry)
        def package(role: str, fallback: str) -> dict[str, str]:
            if role not in latest:
                return {"name": fallback, "version": "", "sha256": ""}
            entry = latest[role][1]
            return {"name": entry.name, "version": entry.version, "sha256": entry.archives[0].sha256 if entry.archives else ""}
        enabled_model = await self.db.scalar(
            select(AgentModelCatalogEntry.key).where(AgentModelCatalogEntry.enabled.is_(True)).order_by(AgentModelCatalogEntry.key).limit(1))
        sink = self.credential_sink.reference or "agent-team-secure-sink"
        # Fresh references avoid colliding with other teams or removed actors.
        namespace = f"team-{secrets.token_hex(8)}"

        def member(
            role: str,
            key: str,
            display: str,
            profile: str,
            modes: list[str],
            preset: str,
            binding: str,
            skill: str,
            *,
            existing: AgentTeamMemberSpec | None,
        ) -> dict[str, Any]:
            model = enabled_model or binding
            identity = f"{namespace}-{key}"
            actor_key = key if topology is None else identity
            actor_name = identity
            runtime_ref = f"runtime://{identity}"
            credential_ref = f"{sink}/{identity}"
            if existing is not None:
                # Keep the saved identity so reconciliation updates the member in place.
                actor_key = existing.actor_key
                actor_name = existing.actor_name
                runtime_ref = existing.runtime_ref
                if existing.credential_ref == sink or existing.credential_ref.startswith(f"{sink}/"):
                    credential_ref = existing.credential_ref
            return {
                "actor_key": actor_key,
                "actor_name": actor_name,
                "assignment_modes": modes,
                "credential_ref": credential_ref,
                "default_model_binding_key": model,
                "display_name": display,
                "model_binding_keys": [model],
                "profile_key": profile,
                "role": role,
                "runtime_ref": runtime_ref,
                "scope_preset": preset,
                "skill_package": package(role, skill),
            }

        template = {
            "schema_version": AGENT_TEAM_MASTER_FEATURE,
            "topology_key": topology.topology_key if topology is not None else topology_key or "default-agent-team",
            "server_url": server_url,
            "credential_sink_ref": sink,
            "required_server_features": list(TEAM_STARTER_FEATURES),
            "readiness_policy": {"maximum_runtime_staleness_seconds": 300, "minimum_execution_workers": 1,
                                 "require_independent_verifier_when_assessed": True},
            "controller": member(
                "pm", "primary-pm", "Primary PM", "pm-planning-agent", ["ownership"], "pm-v1",
                "planning-default", "workchord-pm", existing=current.controller if current else None,
            ),
            "workers": [member(
                "worker", "worker", "Worker", "general-purpose-worker", ["execution"], "worker-v1",
                "implementation-default", "workchord-worker", existing=current.workers[0] if current and current.workers else None,
            )],
            "verifiers": [member(
                "verifier", "independent-verifier", "Independent Reviewer", "qa-verification-agent", ["verification"],
                "verifier-v1", "verification-default", "workchord-reviewer",
                existing=current.verifiers[0] if current and current.verifiers else None,
            )],
        }
        if current and current.additional_pms:
            template["schema_version"] = AGENT_TEAM_MULTI_PM_FEATURE
            template["additional_pms"] = [pm.model_dump(mode="json") for pm in current.additional_pms]
        return {
            "current": current.model_dump(mode="json") if current is not None else None,
            "template": template,
            "existing_actors_only": await teams_required(self.db),
            "topology_revision": topology.revision if topology is not None else 0,
            "role_packages": [
                {"role": entry.role, "name": entry.name, "version": entry.version, "sha256": sha256}
                for entry in role_catalog
                for sha256 in sorted({archive.sha256 for archive in entry.archives})
            ],
            "archive_cleanup": archive_cleanup,
            "reserved_actor_keys": reserved_actor_keys,
        }

    @staticmethod
    def _archive_cleanup_draft(topology: AgentTeamTopology, saved: AgentTeamMaster) -> dict[str, Any] | None:
        archived = {
            (record.actor_key, record.actor.name): record.actor.id
            for record in topology.members
            if record.actor is not None and record.actor.directory_archived
        }
        archived_by_key = {
            member.actor_key: archived[member.actor_key, member.actor_name]
            for member in saved.all_members
            if (member.actor_key, member.actor_name) in archived
        }
        if not archived_by_key:
            return None

        workers = tuple(member for member in saved.workers if member.actor_key not in archived_by_key)
        needs_worker = len(workers) < saved.readiness_policy.minimum_execution_workers
        if needs_worker:
            workers = saved.workers
        verifiers = tuple(member for member in saved.verifiers if member.actor_key not in archived_by_key)
        additional_pms = tuple(member for member in saved.additional_pms if member.actor_key not in archived_by_key)
        draft = saved.model_copy(update={"workers": workers, "verifiers": verifiers, "additional_pms": additional_pms})
        retained = {member.actor_key for member in draft.all_members}
        remove_ids = [actor_id for key, actor_id in archived_by_key.items() if key not in retained]
        return {
            "topology_revision": topology.revision,
            "actor_ids": remove_ids,
            "manifest": draft.model_dump(mode="json") if remove_ids else None,
            "needs_replacement": needs_worker or saved.controller.actor_key in archived_by_key,
        }

    async def status(
        self,
        actor: AgentActor,
        *,
        topology_key: str | None = None,
    ) -> AgentTeamStatusResponse:
        """Return backend-derived secret-free setup and runtime readiness."""

        try:
            topology, can_mutate = await self._select_status_topology(
                actor,
                topology_key,
            )
        except AgentTeamCallerUnboundError:
            # Nothing about any topology is read: an unbound PM learns only
            # that it is unbound and what an operator must do next.
            return AgentTeamStatusResponse(
                topology_state="absent",
                runtime_ready=False,
                blocker_codes=(CALLER_NOT_BOUND_BLOCKER,),
                steps=(),
                can_mutate=False,
                next_action=(
                    "Ask an operator to bind this actor as the PM of an "
                    "agent-team topology; do not dispatch from the "
                    "workspace roster"
                ),
                caller_binding="unbound",
                roster_scope="none",
            )
        if topology is None:
            return AgentTeamStatusResponse(
                topology_state="absent",
                runtime_ready=False,
                blocker_codes=("topology_not_configured",),
                steps=self._absent_steps(),
                can_mutate=can_mutate,
                next_action="Validate and plan an agent-team master",
                caller_binding="operator" if can_mutate else "bound",
                roster_scope="workspace" if can_mutate else "team",
            )
        result = await self._status_for_topology(
            topology,
            can_mutate=can_mutate,
            persist_state=False,
        )
        return result.model_copy(
            update={
                "caller_binding": "operator" if can_mutate else "bound",
                "roster_scope": "workspace" if can_mutate else "team",
            }
        )

    async def topology(
        self,
        actor: AgentActor | None,
        *,
        topology_key: str | None = None,
    ) -> AgentTeamTopologyResponse:
        """Who is on the team, and which runtime reference runs each member.

        An agent reads it on the status rule: an operator any topology, a PM only
        its bound one. ``None`` is a person the route already admitted, who reads
        any topology. Credential references never leave this method.
        """
        from app.authority import internal_authority
        from app.services.pm_ownership_service import PMOwnershipService

        with internal_authority(self.db):
            if actor is not None:
                topology, _ = await self._select_status_topology(actor, topology_key)
            elif topology_key is not None:
                topology = await self._topology(topology_key, load_members=True)
            else:
                first = (await self.db.execute(
                    select(AgentTeamTopology.topology_key).order_by(AgentTeamTopology.id)
                )).scalars().first()
                topology = await self._topology(first, load_members=True) if first is not None else None
            if topology is None:
                return AgentTeamTopologyResponse(topology_state="absent", runtime_ready=False)
            status = await self._status_for_topology(topology, can_mutate=False, persist_state=False)
            rows = {row.actor_key: row for row in topology.members}
            owners = await PMOwnershipService(self.db).list(topology.topology_key)
            authority = self.db.info.get("authority")
            visible_owners = tuple(row for row in owners if authority is None or authority.allows(row.project_id, "read"))
        members = []
        for member in status.members:
            row = rows.get(member.actor_key)
            if row is None:
                continue
            members.append(AgentTeamTopologyMemberRead(
                actor_key=member.actor_key,
                actor_id=member.actor_id,
                actor_name=member.actor_name,
                display_name=member.display_name,
                role=member.role,
                desired=member.desired,
                lifecycle_state=member.lifecycle_state,
                profile_key=member.profile_key,
                runtime_ready=member.runtime_ready,
                model_binding_keys=tuple(json.loads(row.model_binding_keys or "[]")),
                default_model_binding_key=row.default_model_binding_key,
                runtime_ref=row.runtime_ref,
                primary_pm=member.primary_pm,
            ))
        return AgentTeamTopologyResponse(
            topology_key=status.topology_key,
            topology_revision=status.topology_revision,
            manifest_digest=status.manifest_digest,
            topology_state=status.topology_state,
            runtime_ready=status.runtime_ready,
            members=tuple(members),
            pm_project_owners=visible_owners,
        )

    async def report(
        self,
        actor: AgentActor,
        *,
        topology_key: str | None = None,
    ) -> AgentTeamSetupReport:
        """Return a bounded redacted report without availability overclaims."""

        topology, can_mutate = await self._select_status_topology(
            actor,
            topology_key,
        )
        if topology is None:
            status = AgentTeamStatusResponse(
                topology_state="absent",
                runtime_ready=False,
                blocker_codes=("topology_not_configured",),
                steps=self._absent_steps(),
                can_mutate=can_mutate,
                next_action="Validate and plan an agent-team master",
            )
            apply_runs: tuple[AgentTeamApplyRun, ...] = ()
        else:
            status = await self._status_for_topology(
                topology,
                can_mutate=can_mutate,
                persist_state=False,
            )
            apply_runs = tuple(topology.apply_runs)

        redacted_status = status.model_dump(mode="json")
        for member in redacted_status["members"]:
            member.pop("handoff", None)
        redacted_status.pop("can_mutate", None)
        redacted_status.pop("next_action", None)
        latest_apply = max(
            apply_runs,
            key=lambda item: (item.created_at, item.id),
            default=None,
        )
        members = status.members
        counts = AgentTeamSetupReportCounts(
            desired=len(members),
            configured=sum(member.configured for member in members),
            credential_delivered=sum(
                member.credential_delivery_state
                in {"delivered", "not_required"}
                for member in members
            ),
            onboarding=sum(
                member.lifecycle_state
                == AgentTeamMemberLifecycle.ONBOARDING
                for member in members
            ),
            connected=sum(
                member.connection_state == "observed" for member in members
            ),
            runtime_ready=sum(member.runtime_ready for member in members),
            blocked=sum(not member.runtime_ready for member in members),
            disabled=sum(
                member.lifecycle_state == AgentTeamMemberLifecycle.DISABLED
                for member in members
            ),
            queued_assignments=sum(
                member.queued_assignments or 0 for member in members
            ),
            accepted_assignments=sum(
                member.accepted_assignments or 0 for member in members
            ),
            running_runs=sum(member.running_runs or 0 for member in members),
        )
        report = AgentTeamSetupReport(
            generated_at=utc_now(),
            topology_key=status.topology_key,
            topology_revision=status.topology_revision,
            manifest_digest=status.manifest_digest,
            topology_state=status.topology_state,
            runtime_ready=status.runtime_ready,
            status_digest=_digest(redacted_status),
            counts=counts,
            evidence=AgentTeamSetupReportEvidence(
                apply_runs=len(apply_runs),
                action_receipts=sum(
                    len(run.action_receipts) for run in apply_runs
                ),
                latest_apply_id=(
                    latest_apply.apply_id if latest_apply is not None else None
                ),
                latest_apply_status=(
                    latest_apply.status if latest_apply is not None else None
                ),
                pending_actions=len(status.pending_action_ids),
            ),
            dispatch_context=AgentTeamDispatchAvailability(),
            blocker_codes=status.blocker_codes,
        )
        ensure_agent_team_secret_free(report.model_dump(mode="json"))
        return report

    async def _status_for_topology(
        self,
        topology: AgentTeamTopology,
        *,
        can_mutate: bool,
        persist_state: bool,
        project_pm: tuple[int | None, int] | None = None,
    ) -> AgentTeamStatusResponse:
        try:
            manifest = load_stored_agent_team_master(topology.manifest_payload)
        except ValueError as exc:
            raise AgentTeamSetupConflictError(
                "agent_team_stored_manifest_invalid",
                "Stored agent-team manifest is invalid",
                topology_key=topology.topology_key,
            ) from exc
        records = {member.actor_key: member for member in topology.members}
        required_pm_key = manifest.controller.actor_key if project_pm is None else next(
            (row.actor_key for row in topology.members if row.actor_id is not None and row.actor_id == project_pm[0]),
            None,
        )
        now = utc_now()
        member_statuses: list[AgentTeamMemberStatus] = []
        desired_by_key = {
            member.actor_key: member for member in manifest.all_members
        }
        actor_ids = tuple(
            member.actor_id
            for member in topology.members
            if member.actor_id is not None
        )
        assignment_counts: dict[int, dict[str, int]] = {}
        running_counts: dict[int, int] = {}
        if actor_ids:
            from app.services.review_workload import workload_counts

            assignment_rows = await workload_counts(self.db, actor_ids)
            for actor_id, state, count in assignment_rows:
                assignment_counts.setdefault(actor_id, {})[state] = count
            run_rows = await self.db.execute(
                select(AgentRun.actor_id, func.count(AgentRun.id))
                .where(
                    AgentRun.actor_id.in_(actor_ids),
                    AgentRun.status == "running",
                )
                .group_by(AgentRun.actor_id)
            )
            running_counts = {
                actor_id: count for actor_id, count in run_rows
            }
        runtime_ready_by_role = {"pm": 0, "worker": 0, "verifier": 0}
        all_binding_ready = True

        for desired in manifest.all_members:
            record = records.get(desired.actor_key)
            actor = record.actor if record is not None else None
            directory_archived = actor is not None and actor.directory_archived
            blockers: set[str] = set()
            contract_outdated = _member_contract_outdated(record, desired)
            if contract_outdated:
                blockers.add("stored_contract_outdated")
            profile_revision: str | None = None
            binding_revisions: dict[str, int] = {}
            connection_state = "unobserved"
            package_acknowledged = False
            acknowledgement_state = "missing"
            runtime_identity = AgentTeamRuntimeIdentityStatus()
            handoff = None
            last_seen_at = actor.last_seen_at if actor is not None else None
            shared_pm = bool(actor is not None and desired.role == "pm" and actor.pm_write_generation is not None)
            required = desired.role != "pm" or desired.actor_key == required_pm_key
            lifecycle = (
                AgentTeamMemberLifecycle(record.lifecycle_state)
                if record is not None
                else AgentTeamMemberLifecycle.DESIRED
            )
            credential_state = (
                record.credential_delivery_state
                if record is not None
                else "pending"
            )
            if record is None or actor is None:
                blockers.add("member_not_configured")
            else:
                profile_revision = await self._profile_revision(actor)
                binding_revisions = await self._binding_revisions(actor)
                handoff = await self._handoff(
                    topology=topology,
                    manifest=manifest,
                    member_record=record,
                    member=desired,
                )
                if handoff is None and not directory_archived:
                    blockers.add("runtime_instance_not_issued")
                if actor.role != desired.role:
                    blockers.add("actor_role_mismatch")
                if preset_scopes_missing(actor, desired.scope_preset) or (
                    unconfirmed_privileged_scopes(
                        actor, desired, stored_privileged_confirmations(record)
                    )
                ):
                    blockers.add("actor_scope_mismatch")
                if actor.profile is None or actor.profile.seed_key != desired.profile_key:
                    blockers.add("actor_profile_mismatch")
                missing_bindings = set(desired.model_binding_keys).difference(
                    binding_revisions
                )
                if missing_bindings:
                    blockers.add("model_binding_missing_or_disabled")
                default_binding = next(
                    (
                        binding
                        for binding in actor.model_bindings
                        if binding.is_default
                        and binding.enabled
                        and binding.model_catalog is not None
                        and binding.model_catalog.enabled
                    ),
                    None,
                )
                if (
                    default_binding is None
                    or default_binding.model_catalog.key
                    != desired.default_model_binding_key
                ):
                    blockers.add("default_model_binding_mismatch")
                ack_payload = _json_loads(
                    record.runtime_acknowledgement_payload,
                    {},
                )
                package_acknowledged = (
                    isinstance(ack_payload, dict)
                    and ack_payload.get("skill_package")
                    == desired.skill_package.model_dump(mode="json")
                )
                if ack_payload and handoff is not None:
                    try:
                        valid_ack = AgentTeamRuntimeAcknowledgement.model_validate(ack_payload)
                    except ValueError:
                        valid_ack = None
                    acknowledgement_current = (
                        valid_ack is not None
                        and package_acknowledged
                        and ack_payload.get("topology_key") == topology.topology_key
                        and ack_payload.get("actor_key") == desired.actor_key
                        and ack_payload.get("role") == desired.role
                        and ack_payload.get("profile_revision") == profile_revision
                        and ack_payload.get("model_binding_revisions") == binding_revisions
                        # An acknowledgement without an identity is a legacy one and stays current.
                        and ack_payload.get("runtime_instance_id", handoff.runtime_instance_id)
                        == handoff.runtime_instance_id
                        and set(handoff.required_server_features).issubset(valid_ack.server_features)
                        and set(handoff.supported_assignment_modes).issubset(valid_ack.supported_assignment_modes)
                    )
                    acknowledgement_state = "current" if acknowledgement_current else "stale"
                    if not acknowledgement_current:
                        blockers.add("runtime_acknowledgement_stale")
                if handoff is not None:
                    runtime_identity = self._runtime_identity_status(
                        record,
                        expected_instance_id=handoff.runtime_instance_id,
                        acknowledgement=ack_payload if isinstance(ack_payload, dict) else {},
                    )
                if not package_acknowledged:
                    blockers.add("role_package_not_acknowledged")
                if credential_state not in {"delivered", "not_required"}:
                    blockers.add(
                        "credential_delivery_uncertain"
                        if credential_state == "uncertain"
                        else "credential_not_delivered"
                    )
                if shared_pm:
                    from app.services.pm_harness_service import PMHarnessService

                    status = await PMHarnessService(self.db, setup=self).status_for_member(
                        record, actor, profile_revision, binding_revisions,
                    )
                    active = next((row for row in status.installations if row.id == status.active_installation_id), None)
                    last_seen_at = active.last_seen_at if active else None
                    blockers.difference_update({"runtime_acknowledgement_stale", "role_package_not_acknowledged"})
                    runtime_identity = AgentTeamRuntimeIdentityStatus()
                    package_acknowledged = active is not None
                    acknowledgement_state = "current" if active else "missing"
                    if active is None:
                        blockers.add("pm_harness_session_required")
                if last_seen_at is None:
                    connection_state = "unobserved"
                    blockers.add("runtime_unobserved")
                elif (
                    as_utc(now) - as_utc(last_seen_at)
                    > timedelta(
                        seconds=(
                            manifest.readiness_policy
                            .maximum_runtime_staleness_seconds
                        )
                    )
                ):
                    connection_state = "stale"
                    blockers.add("runtime_stale")
                else:
                    connection_state = "observed"
                if not actor.enabled or actor.lifecycle_state != "active":
                    blockers.add("actor_not_active")

            runtime_ready = (
                record is not None
                and actor is not None
                and lifecycle == AgentTeamMemberLifecycle.RUNTIME_READY
                and not blockers
            )
            if required and runtime_ready:
                runtime_ready_by_role[desired.role] += 1
            if required and any(
                "binding" in code
                or code == "role_package_not_acknowledged"
                or code
                in {
                    "member_not_configured",
                    "actor_profile_mismatch",
                }
                for code in blockers
            ):
                all_binding_ready = False
            tool_gaps = await self._unverified_tool_tags(actor, desired)
            member_statuses.append(
                AgentTeamMemberStatus(
                    actor_key=desired.actor_key,
                    actor_id=actor.id if actor is not None else None,
                    actor_name=desired.actor_name,
                    display_name=desired.display_name,
                    role=desired.role,
                    desired=True,
                    configured=record is not None and actor is not None,
                    lifecycle_state=lifecycle,
                    enabled=bool(actor and actor.enabled),
                    directory_archived=directory_archived,
                    profile_key=desired.profile_key,
                    profile_revision=profile_revision,
                    binding_revisions=binding_revisions,
                    skill_package=desired.skill_package,
                    package_acknowledged=package_acknowledged,
                    acknowledgement_state=acknowledgement_state,
                    runtime_identity=runtime_identity,
                    credential_delivery_state=credential_state,
                    connection_state=connection_state,
                    last_seen_at=last_seen_at,
                    queued_assignments=(
                        assignment_counts.get(actor.id, {}).get("queued", 0)
                        if actor is not None
                        else None
                    ),
                    accepted_assignments=(
                        assignment_counts.get(actor.id, {}).get("accepted", 0)
                        if actor is not None
                        else None
                    ),
                    running_runs=(
                        running_counts.get(actor.id, 0)
                        if actor is not None
                        else None
                    ),
                    runtime_ready=runtime_ready,
                    blocker_codes=tuple(sorted(blockers)),
                    handoff=None if contract_outdated else handoff,
                    declared_tool_tags=desired.declared_tool_tags,
                    unverified_tool_tags=tool_gaps,
                    tool_capability_next_action=self._tool_capability_action(
                        tool_gaps
                    ),
                    primary_pm=(desired.actor_key == manifest.controller.actor_key) if desired.role == "pm" else None,
                    pm_harness_sessions_required=shared_pm,
                )
            )

        required_members = [row for row in member_statuses if row.role != "pm" or row.actor_key == required_pm_key]
        topology_blockers: set[str] = set()
        if runtime_ready_by_role["pm"] != 1:
            topology_blockers.add("project_pm_not_runtime_ready" if project_pm else "primary_pm_not_runtime_ready")
        if (
            runtime_ready_by_role["worker"]
            < manifest.readiness_policy.minimum_execution_workers
        ):
            topology_blockers.add("minimum_workers_not_runtime_ready")
        if (
            manifest.readiness_policy.require_independent_verifier_when_assessed
            and runtime_ready_by_role["verifier"] < 1
        ):
            topology_blockers.add("independent_verifier_not_runtime_ready")
        if not all_binding_ready:
            topology_blockers.add("binding_or_package_drift")
        if any(
            member.credential_delivery_state == "uncertain"
            for member in required_members
        ):
            topology_blockers.add("credential_delivery_uncertain")
        if any(not member.runtime_ready for member in required_members):
            topology_blockers.add("declared_member_not_runtime_ready")
        contracts_outdated = any(
            "stored_contract_outdated" in member.blocker_codes
            for member in required_members
        )
        if contracts_outdated:
            topology_blockers.add("stored_contract_outdated")
        runtime_ready = not topology_blockers

        latest_run = max(
            topology.apply_runs,
            key=lambda item: (item.created_at, item.id),
            default=None,
        )
        pending_action_ids = (
            AgentTeamApplyResponse.model_validate_json(
                latest_run.response_payload
            ).pending_action_ids
            if latest_run and latest_run.response_payload
            else ()
        )

        controller_blockers = tuple(
            sorted(
                {
                    code
                    for member in member_statuses
                    if member.actor_key == required_pm_key
                    for code in member.blocker_codes
                }
            )
        )
        worker_blockers = tuple(
            sorted(
                {
                    code
                    for member in member_statuses
                    if member.role == "worker"
                    for code in member.blocker_codes
                }
            )
        )
        verifier_blockers = tuple(
            sorted(
                {
                    code
                    for member in member_statuses
                    if member.role == "verifier"
                    for code in member.blocker_codes
                }
            )
        )
        if (
            manifest.readiness_policy.require_independent_verifier_when_assessed
            and runtime_ready_by_role["verifier"] < 1
        ):
            verifier_blockers = tuple(
                sorted(
                    {
                        *verifier_blockers,
                        "independent_verifier_not_runtime_ready",
                    }
                )
            )
        steps = (
            AgentTeamSetupStep(
                id="authority",
                state="done",
                next_action=(
                    "Operator mutation controls are available"
                    if can_mutate
                    else "Read-only PM topology status"
                ),
            ),
            AgentTeamSetupStep(
                id="master",
                state="blocked" if contracts_outdated else "done",
                blocker_codes=(
                    ("stored_contract_outdated",) if contracts_outdated else ()
                ),
                next_action=(
                    "Plan and apply a manifest that meets the current role rules"
                    if contracts_outdated
                    else "Reconcile a new manifest revision when desired state changes"
                ),
            ),
            AgentTeamSetupStep(
                id="controller",
                state="done" if not controller_blockers else "warn",
                blocker_codes=controller_blockers,
                next_action=(
                    None
                    if not controller_blockers
                    else "Complete the PM runtime handoff and acknowledgement"
                ),
            ),
            AgentTeamSetupStep(
                id="workers",
                state=(
                    "done"
                    if runtime_ready_by_role["worker"]
                    >= manifest.readiness_policy.minimum_execution_workers
                    else "warn"
                ),
                blocker_codes=worker_blockers,
                next_action=(
                    None
                    if not worker_blockers
                    else "Complete worker setup or reconcile drift"
                ),
            ),
            AgentTeamSetupStep(
                id="bindings",
                state="done" if all_binding_ready else "warn",
                blocker_codes=(
                    ()
                    if all_binding_ready
                    else ("binding_or_package_drift",)
                ),
                next_action=(
                    None
                    if all_binding_ready
                    else "Reconcile bindings, packages, and acknowledgements"
                ),
            ),
            AgentTeamSetupStep(
                id="verifier",
                state=(
                    "done"
                    if (
                        not manifest.readiness_policy
                        .require_independent_verifier_when_assessed
                        or runtime_ready_by_role["verifier"] >= 1
                    )
                    else "warn"
                ),
                blocker_codes=verifier_blockers,
                next_action=(
                    None
                    if not verifier_blockers
                    else "Complete independent verifier setup"
                ),
            ),
            AgentTeamSetupStep(
                id="review",
                state="done" if runtime_ready else "blocked",
                blocker_codes=tuple(sorted(topology_blockers)),
                next_action=(
                    "Topology is runtime ready"
                    if runtime_ready
                    else "Resolve server-derived blockers before rollout activation"
                ),
            ),
        )
        topology_state = (
            "disabled"
            if topology.state == "disabled"
            else "runtime_ready"
            if runtime_ready
            else "blocked"
            if topology_blockers
            else "onboarding"
        )
        if persist_state:
            topology.state = topology_state
            topology.blocker_codes = _canonical_json(
                list(sorted(topology_blockers))
            )
        response = AgentTeamStatusResponse(
            topology_key=topology.topology_key,
            topology_revision=topology.revision,
            manifest_digest=topology.manifest_digest,
            topology_state=topology_state,
            runtime_ready=runtime_ready,
            blocker_codes=tuple(sorted(topology_blockers)),
            steps=steps,
            members=tuple(member_statuses),
            pending_action_ids=pending_action_ids,
            can_mutate=can_mutate,
            next_action=(
                "Model-aware routing may be enabled for new assignments"
                if runtime_ready
                else "Resume setup at the first warning or blocked step"
            ),
        )
        if any(member.unverified_tool_tags for member in member_statuses):
            response = response.model_copy(
                update={
                    "next_action": (
                        f"{response.next_action}. Some declared tool capabilities "
                        "are unverified; see tool_capability_next_action."
                    )
                }
            )
        return response

    @staticmethod
    def _count_ack_attempt(member: AgentTeamTopologyMember) -> None:
        now = utc_now()
        if (
            member.ack_window_started_at is None
            or as_utc(now) - as_utc(member.ack_window_started_at)
            >= timedelta(seconds=ACK_WINDOW_SECONDS)
        ):
            member.ack_window_started_at = now
            member.ack_attempt_count = 0
        if member.ack_attempt_count >= ACK_ATTEMPT_LIMIT:
            raise AgentTeamSetupConflictError(
                "agent_team_ack_rate_limited",
                "Runtime acknowledgement attempt limit reached",
                retry_after_seconds=ACK_WINDOW_SECONDS,
            )
        member.ack_attempt_count += 1

    async def _account_ack_attempt(
        self,
        api_key: str,
        supplied_instance_id: str | None,
    ) -> None:
        """Count this acknowledgement attempt against the limit, and turn away a foreign identity.

        A refused acknowledgement fails the request, and so the transaction it
        runs in, which would roll a counter written there back and leave the
        limit unreachable. Every attempt is therefore counted in its own short
        session: the member row is locked, the attempt is counted (and a
        returned identity other than the issued one is recorded as refused),
        and that session commits. Nothing of the request's own transaction is
        committed. The count belongs to the member row the authenticated actor
        is bound to, so a replacement handoff, which binds a new actor and
        starts from zero, is never held to an earlier handoff's count. This
        runs before the request has written or locked anything, so the two
        sessions cannot wait on each other, and concurrent attempts queue on
        the member row lock and are counted once each.

        The accounting session also authenticates the key itself, so it is the
        only connection this request holds while it runs: the request session
        has not queried yet. A pooled connection is never held while waiting
        for a second one, so simultaneous acknowledgements cannot exhaust the
        pool by each holding one and waiting for another.
        """

        from app.models.identity import Principal
        from app.authority import internal_authority
        from app.services.identity_service import bind_verified_system

        bind = self.db.bind
        engine = bind.engine if isinstance(bind, AsyncConnection) else bind
        actor_key = None
        foreign = False
        async with AsyncSession(engine, expire_on_commit=False) as accounting:
            actor_service = AgentService(accounting)
            actor = await actor_service.authenticate_onboarding(api_key)
            if actor is None:
                actor = await actor_service.authenticate(api_key, touch=False)
            if actor is None:
                # The request reports the invalid credential.
                return
            if actor.enabled and actor.pm_write_generation is not None:
                raise AgentTeamSetupConflictError(
                    "pm_harness_session_required", "Use the registered installation's enrollment handoff.",
                )
            with internal_authority(accounting):
                principal = await accounting.scalar(select(Principal).where(Principal.agent_actor_id == actor.id))
            if principal is not None and not principal.enabled:
                # The request reports the disabled principal; it is refused without counting.
                return
            # The same verified system authority the request uses, so the write is audited like it.
            await bind_verified_system(
                accounting,
                source="agent_onboarding",
                reason=f"Counted a runtime acknowledgement attempt for actor {actor.id}",
            )
            member = await accounting.scalar(
                select(AgentTeamTopologyMember)
                .where(AgentTeamTopologyMember.actor_id == actor.id)
                .with_for_update()
            )
            if member is None:
                # Not bound to a topology: the request reports that.
                return
            # A limit refusal changes nothing, so leaving the session rolls back nothing of value.
            self._count_ack_attempt(member)
            issued = member.issued_runtime_instance_id
            if (
                supplied_instance_id is not None
                and issued is not None
                and issued != supplied_instance_id
            ):
                foreign = True
                member.rejected_runtime_instance_id = supplied_instance_id
                member.rejected_runtime_instance_at = utc_now()
                actor_key = member.actor_key
            if principal is None:
                # Created here, under the member row lock, so concurrent first acknowledgements do not
                # race to insert it, and committed here, so the request never holds a write of its own
                # when it is refused. The count is flushed first so it is audited under the verified
                # authority, not the internal one the principal is written under.
                await accounting.flush()
                with internal_authority(accounting):
                    principal = await accounting.scalar(select(Principal).where(Principal.agent_actor_id == actor.id))
                    if principal is None:
                        accounting.add(Principal(kind="agent", display_name=actor.display_name, agent_actor_id=actor.id))
                        await accounting.flush()
            await accounting.commit()
        if foreign:
            raise AgentTeamSetupConflictError(
                "agent_team_ack_runtime_instance_mismatch",
                "Runtime instance identity does not match the handoff",
                actor_key=actor_key,
            )

    async def acknowledge_runtime(
        self,
        api_key: str,
        acknowledgement: AgentTeamRuntimeAcknowledgement,
    ) -> AgentTeamRuntimeAcknowledgementResponse:
        """Accept only the exact restricted onboarding handoff acknowledgement."""

        if self.db.new or self.db.dirty or self.db.deleted:
            # Each attempt is counted in its own session (see _account_ack_attempt),
            # which needs the member row. A request session that had written or locked anything first would
            # hold that row's database lock while the refusal session waited for it, or on SQLite hold the
            # only write lock. Every query below flushes pending changes, so this is the last point where
            # they are visible: fail loudly if a caller changes that order.
            raise RuntimeError("Acknowledge a runtime before the request writes anything")
        await self._account_ack_attempt(api_key, acknowledgement.runtime_instance_id)
        actor_service = AgentService(self.db)
        actor = await actor_service.authenticate_onboarding(api_key)
        if actor is None:
            actor = await actor_service.authenticate(api_key, touch=False)
        if actor is None:
            raise AgentPermissionError(
                "Invalid setup onboarding credential"
            )
        from app.models.identity import Principal
        from app.authority import internal_authority
        from app.services.identity_service import bind_verified_system
        with internal_authority(self.db):
            principal = await self.db.scalar(select(Principal).where(Principal.agent_actor_id == actor.id))
            if principal is not None and not principal.enabled:
                raise AgentPermissionError("The onboarding principal is disabled")
        await bind_verified_system(self.db, source="agent_onboarding", reason=f"Verified restricted runtime acknowledgement for actor {actor.id}")
        if self.db.get_bind().dialect.name == "sqlite":
            # SQLite takes no row lock, and a refused request has written nothing, so there is nothing
            # to release; a savepoint would only open a transaction that keeps the file's shared lock.
            return await self._acknowledge_runtime_locked(actor, acknowledgement)
        # The member row lock and everything written under it sit in a savepoint. A refusal rolls the
        # savepoint back, which releases the lock at once instead of when the caller ends the request
        # transaction: a later attempt is counted in its own session and would otherwise wait on that
        # lock for as long as the refused transaction stayed open.
        savepoint = await self.db.begin_nested()
        try:
            response = await self._acknowledge_runtime_locked(actor, acknowledgement)
        except BaseException:
            if savepoint.is_active:
                await savepoint.rollback()
            raise
        if savepoint.is_active:
            # Still open when an owning command commits later; a standalone commit has ended it.
            await savepoint.commit()
        return response

    async def _acknowledge_runtime_locked(
        self,
        actor: AgentActor,
        acknowledgement: AgentTeamRuntimeAcknowledgement,
    ) -> AgentTeamRuntimeAcknowledgementResponse:
        # Acquire the team before its member, in the same order as setup and removal.
        bound_topology = await self.db.scalar(
            select(AgentTeamTopology.id)
            .join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id)
            .where(AgentTeamTopologyMember.actor_id == actor.id)
            .with_for_update(of=AgentTeamTopology)
        )
        if bound_topology is None:
            raise AgentPermissionError(
                "Onboarding identity is not bound to an agent-team topology"
            )
        result = await self.db.execute(
            select(AgentTeamTopologyMember)
            .options(
                selectinload(AgentTeamTopologyMember.topology)
                .selectinload(AgentTeamTopology.members)
                .selectinload(AgentTeamTopologyMember.actor)
                .selectinload(AgentActor.profile)
                .selectinload(TeamMemberProfile.skills),
                selectinload(AgentTeamTopologyMember.topology)
                .selectinload(AgentTeamTopology.members)
                .selectinload(AgentTeamTopologyMember.actor)
                .selectinload(AgentActor.model_bindings)
                .selectinload(AgentModelBinding.model_catalog),
                selectinload(AgentTeamTopologyMember.topology)
                .selectinload(AgentTeamTopology.apply_runs)
                .selectinload(AgentTeamApplyRun.action_receipts),
                selectinload(AgentTeamTopologyMember.actor)
                .selectinload(AgentActor.profile)
                .selectinload(TeamMemberProfile.skills),
                selectinload(AgentTeamTopologyMember.actor)
                .selectinload(AgentActor.model_bindings)
                .selectinload(AgentModelBinding.model_catalog),
            )
            .where(AgentTeamTopologyMember.actor_id == actor.id)
            .with_for_update()
        )
        member = result.scalar_one_or_none()
        if member is None or member.lifecycle_state == "disabled":
            raise AgentPermissionError(
                "Onboarding identity is not bound to an agent-team topology"
            )
        await self.db.refresh(actor, attribute_names=["pm_write_generation", "enabled"])
        if actor.enabled and actor.pm_write_generation is not None:
            raise AgentTeamSetupConflictError(
                "pm_harness_session_required", "Use the registered installation's enrollment handoff.",
            )
        # Name an outdated contract first: no handoff can be current for it.
        desired = load_stored_agent_team_member(member.desired_member_payload)
        if desired.role_rule_violation() is not None:
            raise AgentTeamSetupConflictError(
                "agent_team_ack_contract_outdated",
                "Stored member contract no longer meets the role rules; "
                "apply a current manifest before acknowledging",
                actor_key=member.actor_key,
            )
        topology = member.topology
        if (
            topology.topology_key != acknowledgement.topology_key
            or topology.revision != acknowledgement.topology_revision
            or member.actor_key != acknowledgement.actor_key
            or member.role != acknowledgement.role
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_ack_identity_mismatch",
                "Acknowledgement does not match the exact current handoff",
            )
        supplied_instance_id = acknowledgement.runtime_instance_id
        if supplied_instance_id is not None and supplied_instance_id != member.issued_runtime_instance_id:
            # Reissued after the early check, under the lock taken above: the same refusal, now in the open transaction.
            raise AgentTeamSetupConflictError(
                "agent_team_ack_runtime_instance_mismatch",
                "Runtime instance identity does not match the handoff",
                actor_key=member.actor_key,
            )
        ack_content = acknowledgement.stored_content()
        ack_digest = _digest(ack_content)
        # Idempotent replay is valid only while the acknowledged authority is
        # still current. Otherwise an old, byte-identical receipt could be
        # replayed after profile or model-binding changes and look accepted
        # even though it no longer describes this runtime.
        profile_revision = await self._profile_revision(actor)
        binding_revisions = await self._binding_revisions(actor)
        if (
            acknowledgement.profile_revision != profile_revision
            or acknowledgement.model_binding_revisions != binding_revisions
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_ack_revision_mismatch",
                "Runtime acknowledgement uses stale profile or binding revisions",
            )
        if member.runtime_acknowledgement_digest is not None:
            if secrets.compare_digest(
                member.runtime_acknowledgement_digest,
                ack_digest,
            ):
                if (
                    supplied_instance_id is not None
                    and member.rejected_runtime_instance_id is not None
                ):
                    # The genuine runtime acknowledges again: the refusal of another one is no longer current.
                    member.rejected_runtime_instance_id = None
                    member.rejected_runtime_instance_at = None
                    # Contact was not observation evidence while the refusal stood (see
                    # AgentService.authenticate); this acknowledgement is, from the accepted instance.
                    actor.last_seen_at = utc_now()
                    await commit_or_flush(self.db)
                status = await self._status_for_topology(
                    topology,
                    can_mutate=False,
                    persist_state=False,
                )
                return AgentTeamRuntimeAcknowledgementResponse(
                    topology_key=topology.topology_key,
                    topology_revision=topology.revision,
                    actor_key=member.actor_key,
                    actor_id=actor.id,
                    lifecycle_state=member.lifecycle_state,
                    acknowledgement_digest=ack_digest,
                    topology_runtime_ready=status.runtime_ready,
                    blocker_codes=status.blocker_codes,
                )
            previous = acknowledgement.expected_previous_acknowledgement_digest
            if previous is None or not secrets.compare_digest(previous, member.runtime_acknowledgement_digest):
                raise AgentTeamSetupConflictError(
                    "agent_team_ack_replay_conflict",
                    "Refresh requires the exact previous acknowledgement digest and current handoff.",
                )
        elif acknowledgement.expected_previous_acknowledgement_digest is not None:
            raise AgentTeamSetupConflictError(
                "agent_team_ack_replay_conflict",
                "There is no previous acknowledgement to refresh.",
            )
        if acknowledgement.skill_package != desired.skill_package:
            raise AgentTeamSetupConflictError(
                "agent_team_ack_package_mismatch",
                "Runtime package identity does not match the handoff",
            )
        if (
            supplied_instance_id is None
            and RUNTIME_INSTANCE_IDENTITY_FEATURE in acknowledgement.server_features
        ):
            raise AgentTeamSetupConflictError(
                "agent_team_ack_runtime_instance_missing",
                "A runtime that lists the runtime instance identity feature must return it",
                actor_key=member.actor_key,
            )
        missing_modes = set(desired.assignment_modes).difference(acknowledgement.supported_assignment_modes)
        if missing_modes:
            raise AgentTeamSetupConflictError(
                "agent_team_ack_assignment_mode_mismatch",
                "Runtime does not support every assigned mode",
                missing_assignment_modes=sorted(missing_modes),
            )
        manifest = load_stored_agent_team_master(topology.manifest_payload)
        missing_features = set(manifest.required_server_features).difference(acknowledgement.server_features)
        if missing_features:
            raise AgentTeamSetupConflictError(
                "agent_team_ack_feature_mismatch",
                "Runtime did not acknowledge required server features",
                missing_server_features=sorted(missing_features),
            )
        if member.credential_delivery_state not in {
            "delivered",
            "not_required",
        }:
            raise AgentTeamSetupConflictError(
                "agent_team_ack_credential_state_invalid",
                "Credential delivery is not confirmed",
            )
        member.runtime_acknowledgement_digest = ack_digest
        member.runtime_acknowledgement_payload = _canonical_json(ack_content)
        member.runtime_acknowledged_at = utc_now()
        previous_instance_id = member.acknowledged_runtime_instance_id
        if previous_instance_id is not None and previous_instance_id != supplied_instance_id:
            # A runtime that had an identity now acknowledges under another, or none.
            member.previous_runtime_instance_id = previous_instance_id
            member.runtime_identity_changed_at = member.runtime_acknowledged_at
        member.acknowledged_runtime_instance_id = supplied_instance_id
        member.rejected_runtime_instance_id = None
        member.rejected_runtime_instance_at = None
        from app.services.quota_coverage import require_coverage
        await require_coverage(self.db, actor.id)
        # Quota locking refreshes the actor. Reload the relations used to check the handoff.
        await self._actor_by_name(actor.name)
        member.lifecycle_state = "runtime_ready"
        member.object_revision += 1
        actor.enabled = True
        actor.lifecycle_state = "active"
        actor.last_seen_at = utc_now()
        actor.queue_revision += 1
        status = await self._status_for_topology(
            topology,
            can_mutate=False,
            persist_state=True,
        )
        await self._stage_event(
            event_type="agent.team_runtime_acknowledged",
            actor_id=actor.id,
            correlation_id=f"agent-team-ack:{topology.topology_key}",
            idempotency_key=None,
            payload={
                "topology_key": topology.topology_key,
                "topology_revision": topology.revision,
                "actor_key": member.actor_key,
                "actor_id": actor.id,
                "role": member.role,
                "acknowledgement_digest": ack_digest,
                "runtime_ready": True,
                **({"runtime_instance_id": supplied_instance_id} if supplied_instance_id else {}),
            },
        )
        await commit_or_flush(self.db)
        return AgentTeamRuntimeAcknowledgementResponse(
            topology_key=topology.topology_key,
            topology_revision=topology.revision,
            actor_key=member.actor_key,
            actor_id=actor.id,
            lifecycle_state=member.lifecycle_state,
            acknowledgement_digest=ack_digest,
            topology_runtime_ready=status.runtime_ready,
            blocker_codes=status.blocker_codes,
        )

    async def acknowledge_runtime_identity_change(
        self,
        actor: AgentActor,
        actor_key: str,
        request: AgentTeamRuntimeIdentityChangeAcknowledgement,
        *,
        command: AgentPlanningCommandContext,
    ) -> AgentTeamRuntimeIdentityChangeReceipt:
        """Settle a member's changed runtime identity on an operator's word.

        A change is recorded when a runtime acknowledges under another identity
        than the one that held the seat. It stays until an operator who has
        seen both identities acknowledges it here; nothing the runtime sends
        settles it, so a takeover cannot hide itself by acknowledging again.
        The command is audited under the operator's authority, and its event
        names the member and both identities.
        """

        self._require_operator(actor)
        # Before any lookup: without a workspace role the member would read as not found.
        self._require_workspace_operator_role()
        idempotency_key = validate_idempotency_key(command.idempotency_key, required=True)
        assert idempotency_key is not None
        event_type = "agent.team_runtime_identity_change_acknowledged"
        operator_actor_id = actor.id if actor.id > 0 else None
        topology, _ = await self._select_status_topology(actor, request.topology_key)
        if topology is None:
            raise AgentTeamSetupConflictError(
                "agent_team_topology_not_found",
                "No agent-team topology matches the request",
            )
        record = await self._member_record(topology.id, actor_key, for_update=True)
        if record is None:
            raise AgentTeamSetupConflictError(
                "agent_team_member_not_found",
                "No member of this topology has that actor key",
                actor_key=actor_key,
            )
        # The topology read above may have loaded this row before the lock was taken: read it again under the lock,
        # so a concurrent settlement that committed meanwhile is seen.
        await self.db.refresh(
            record,
            attribute_names=["runtime_identity_changed_at", "previous_runtime_instance_id", "acknowledged_runtime_instance_id"],
        )
        if actor.id > 0 and actor.id == record.actor_id:
            # The member whose seat changed cannot vouch for the instance that took it.
            raise AgentTeamSetupPermissionError(
                "agent_team_runtime_identity_self_acknowledgement",
                "A member cannot acknowledge a change of its own runtime identity; an operator must",
            )
        # Looked up under the member lock, so a concurrent duplicate waits for the first and then replays its receipt.
        prior = (
            await self.db.scalars(
                select(TaskEvent)
                .where(
                    TaskEvent.task_id.is_(None),
                    TaskEvent.event_type == event_type,
                    TaskEvent.idempotency_key == idempotency_key,
                    TaskEvent.actor_id.is_(None)
                    if operator_actor_id is None
                    else TaskEvent.actor_id == operator_actor_id,
                )
                .order_by(TaskEvent.id.desc())
            )
        ).first()
        if prior is not None:
            settled = _json_loads(prior.payload, {})
            if (
                settled.get("topology_key") != topology.topology_key
                or settled.get("actor_key") != actor_key
                or settled.get("previous_instance_id") != request.previous_instance_id
                or settled.get("acknowledged_instance_id") != request.acknowledged_instance_id
            ):
                raise AgentTeamSetupConflictError(
                    "agent_team_idempotency_key_reused",
                    "This idempotency key already settled another runtime identity change",
                )
            return AgentTeamRuntimeIdentityChangeReceipt.model_validate(
                {key: settled.get(key) for key in AgentTeamRuntimeIdentityChangeReceipt.model_fields if key in settled}
            )
        if record.runtime_identity_changed_at is None or record.previous_runtime_instance_id is None:
            raise AgentTeamSetupConflictError(
                "agent_team_runtime_identity_not_changed",
                "This member's runtime identity has no unsettled change",
                actor_key=actor_key,
            )
        if (
            record.previous_runtime_instance_id != request.previous_instance_id
            or record.acknowledged_runtime_instance_id != request.acknowledged_instance_id
        ):
            # Identities are not secrets: the member's status shows both to the operator.
            raise AgentTeamSetupConflictError(
                "agent_team_runtime_identity_change_mismatch",
                "The named identities are not the change on record; read the member's status again",
                actor_key=actor_key,
                previous_instance_id=record.previous_runtime_instance_id,
                acknowledged_instance_id=record.acknowledged_runtime_instance_id,
            )
        changed_at = record.runtime_identity_changed_at
        settled_at = utc_now()
        record.runtime_identity_changed_at = None
        record.previous_runtime_instance_id = None
        receipt = AgentTeamRuntimeIdentityChangeReceipt(
            topology_key=topology.topology_key,
            actor_key=actor_key,
            actor_id=record.actor_id,
            previous_instance_id=request.previous_instance_id,
            acknowledged_instance_id=request.acknowledged_instance_id,
            changed_at=changed_at,
            settled_at=settled_at,
        )
        await self._stage_event(
            event_type=event_type,
            actor_id=operator_actor_id,
            correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
            payload={**receipt.model_dump(mode="json"), "rationale": command.rationale},
        )
        await commit_or_flush(self.db)
        return receipt

    async def membership_boundary(
        self,
        actor_id: int,
        *,
        project_id: int | None = None,
    ) -> AgentTeamMembershipBoundary | None:
        """Return the live, drift-aware topology boundary for one bound actor."""

        result = await self.db.execute(
            select(AgentTeamTopology.topology_key)
            .join(
                AgentTeamTopologyMember,
                AgentTeamTopologyMember.topology_id
                == AgentTeamTopology.id,
            )
            .where(
                AgentTeamTopologyMember.actor_id == actor_id,
                AgentTeamTopology.state != "disabled",
            )
        )
        topology_key = result.scalar_one_or_none()
        if topology_key is None:
            return None
        topology = await self._topology(topology_key, load_members=True)
        if topology is None:
            return None
        from app.services.pm_ownership_service import project_ownership

        ownership = await project_ownership(self.db, topology)
        project_pm = ownership.owner(project_id) if project_id in ownership.by_project else None
        status = await self._status_for_topology(
            topology,
            can_mutate=False,
            persist_state=False,
            project_pm=project_pm,
        )
        runtime_ready_actor_ids = frozenset(
            member.actor_id
            for member in status.members
            if member.actor_id is not None and member.runtime_ready
        )
        non_ready_actors = tuple(
            {
                "actor_id": member.actor_id,
                "actor_key": member.actor_key,
                "role": member.role,
                "connection_state": member.connection_state,
                "lifecycle_state": member.lifecycle_state.value if hasattr(member.lifecycle_state, "value") else member.lifecycle_state,
                "last_seen_at": _iso_or_none(member.last_seen_at),
                # The last poll while otherwise ready, known only when nothing but a recent poll is missing.
                "last_ready_at": (
                    _iso_or_none(member.last_seen_at)
                    if member.last_seen_at is not None
                    and member.acknowledgement_state == "current"
                    and set(member.blocker_codes) == {"runtime_stale"}
                    else None
                ),
                "blocker_codes": list(member.blocker_codes),
            }
            for member in status.members
            if not member.runtime_ready
        )
        staleness = load_stored_agent_team_master(topology.manifest_payload).readiness_policy.maximum_runtime_staleness_seconds
        return AgentTeamMembershipBoundary(
            topology_id=topology.id,
            topology_key=topology.topology_key,
            topology_revision=topology.revision,
            primary_actor_id=topology.primary_actor_id,
            project_ownership=ownership,
            required_ready_actor_ids=frozenset(
                row.actor_id for row in status.members if row.actor_id is not None
                and (row.role != "pm" or row.actor_id == ownership.owner(project_id)[0])
            ),
            member_actor_ids=frozenset(
                member.actor_id
                for member in topology.members
                if member.actor_id is not None
                and member.lifecycle_state != "disabled"
            ),
            runtime_ready_actor_ids=runtime_ready_actor_ids,
            non_ready_actors=non_ready_actors,
            maximum_runtime_staleness_seconds=staleness,
            topology_runtime_ready=status.runtime_ready,
            topology_blocker_codes=tuple(status.blocker_codes),
            owner_actor_ids=frozenset(
                member.actor_id for member in topology.members if member.actor_id is not None
            ),
        )

    async def require_dispatch_member(
        self,
        principal: AgentActor,
        target_actor_id: int,
        *,
        project_id: int | None = None,
    ) -> AgentTeamMembershipBoundary | None:
        """Fail closed when a bound caller selects outside its active roster."""

        boundary = await self.membership_boundary(principal.id, project_id=project_id)
        if boundary is None:
            return None
        if target_actor_id not in boundary.runtime_ready_actor_ids:
            raise AgentTeamSetupConflictError(
                "agent_team_actor_outside_topology",
                "Exact actor is not runtime-ready in the caller's current topology",
                target_actor_id=target_actor_id,
                **readiness_refusal_context(boundary, required_actor_ids=frozenset({target_actor_id})),
            )
        return boundary

    def _project_allows(self, project_id: int | None, action: str) -> bool:
        """Whether the caller's authority covers the project, without raising.

        With no authority set, this is true only in trusted_local mode, the single-user local mode where
        every caller is the workspace owner; any other mode needs an authority.
        """

        authority = self.db.info.get("authority")
        if authority is None:
            return get_settings().workchord_auth_mode == "trusted_local"
        return authority.allows(project_id, action)

    @staticmethod
    def _whole_team_readiness(boundary: AgentTeamMembershipBoundary) -> AgentRoutingTopologyReadiness:
        if boundary.topology_runtime_ready:
            return AgentRoutingTopologyReadiness.ready(
                topology_id=boundary.topology_key,
                topology_revision=boundary.topology_revision,
            )
        return AgentRoutingTopologyReadiness.not_ready(
            topology_id=boundary.topology_key,
            topology_revision=boundary.topology_revision,
            blocker_codes=boundary.topology_blocker_codes or ("topology_not_runtime_ready",),
        )

    async def readiness_gate(
        self,
        principal: AgentActor,
        *,
        verifier_actor_id: int | None = None,
        project_id: int | None = None,
        action: str = "manage",
        observed_boundaries: dict[int, AgentTeamMembershipBoundary | None] | None = None,
    ) -> tuple[AgentRoutingTopologyReadiness, dict[str, Any]]:
        """Judge routing readiness and say who is missing when it is not met.

        Without ``verifier_actor_id`` the whole topology must be ready. With one, a ready topology still
        passes, and otherwise verification needs only the selected verifier, as a runtime-ready member of
        the caller's team, and a caller whose own readiness is intact apart from a recent poll. A caller
        bound to no team may do this only with authority over the task's project, and is then judged by the
        verifier's team. The refusal detail names only the caller's own team, or the verifier's team for a
        caller with that authority.
        """

        boundary = await self.membership_boundary(principal.id, project_id=project_id)
        if observed_boundaries is not None:
            observed_boundaries[principal.id] = boundary
        if boundary is not None:
            whole = self._whole_team_readiness(boundary)
            if verifier_actor_id is None or boundary.topology_runtime_ready:
                return whole, ({} if boundary.topology_runtime_ready else readiness_refusal_context(boundary))
            required = frozenset({verifier_actor_id})
            codes: tuple[str, ...]
            if verifier_actor_id not in boundary.member_actor_ids:
                codes = ("verifier_outside_topology",)
            else:
                caller = next((row for row in boundary.non_ready_actors if row["actor_id"] == principal.id), None)
                if caller is not None and (
                    not set(caller["blocker_codes"]) <= CALLER_PRESENCE_BLOCKERS
                    or caller["lifecycle_state"] != AgentTeamMemberLifecycle.RUNTIME_READY.value
                ):
                    codes, required = ("caller_not_runtime_ready",), required | {principal.id}
                elif verifier_actor_id in boundary.runtime_ready_actor_ids:
                    return AgentRoutingTopologyReadiness.ready(
                        topology_id=boundary.topology_key,
                        topology_revision=boundary.topology_revision,
                    ), {}
                else:
                    codes = ("verifier_not_runtime_ready",)
            return (
                AgentRoutingTopologyReadiness.not_ready(
                    topology_id=boundary.topology_key,
                    topology_revision=boundary.topology_revision,
                    blocker_codes=codes,
                ),
                readiness_refusal_context(boundary, required_actor_ids=required),
            )
        if verifier_actor_id is None or not self._project_allows(project_id, action):
            return AgentRoutingTopologyReadiness.unavailable(), {}
        boundary = await self.membership_boundary(verifier_actor_id, project_id=project_id)
        if boundary is None:
            return AgentRoutingTopologyReadiness.unavailable(), {}
        if verifier_actor_id in boundary.runtime_ready_actor_ids:
            return AgentRoutingTopologyReadiness.ready(
                topology_id=boundary.topology_key,
                topology_revision=boundary.topology_revision,
            ), {}
        return (
            AgentRoutingTopologyReadiness.not_ready(
                topology_id=boundary.topology_key,
                topology_revision=boundary.topology_revision,
                blocker_codes=("verifier_not_runtime_ready",),
            ),
            readiness_refusal_context(boundary, required_actor_ids=frozenset({verifier_actor_id})),
        )

    async def routing_readiness(
        self,
        actor: AgentActor,
        *,
        project_id: int | None = None,
        observed_boundaries: dict[int, AgentTeamMembershipBoundary | None] | None = None,
    ) -> AgentRoutingTopologyReadiness:
        """Project authoritative setup state into the rollout readiness hook."""

        # Workers and reviewers cannot browse their peers. Evaluate the policy against
        # their actual team so a partial directory cannot switch enforcement off.
        authority = self.db.info.get("authority")
        if (authority is not None and authority.kind == "agent" and authority.actor_id == actor.id
                and authority.actor_role in {"worker", "verifier"} and not authority.workspace_role
                and authority.projects and (project_id is None or authority.allows(project_id))):
            from app.authority import internal_authority

            with internal_authority(self.db):
                readiness, _ = await self.readiness_gate(actor, project_id=project_id)
            return readiness
        readiness, _ = await self.readiness_gate(actor, project_id=project_id, observed_boundaries=observed_boundaries)
        return readiness
