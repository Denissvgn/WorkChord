"""Enroll PM installations and fence the writing session on their shared actor."""

import json
import re
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import delete, select, update
from sqlalchemy.orm import selectinload

from app.authority import AuthorityError, internal_authority
from app.config import get_settings
from app.models.agent import AgentActor, AgentTeamTopology, AgentTeamTopologyMember
from app.models.identity import CommandAudit
from app.models.pm import PMHarnessInstallation, PMHarnessSession
from app.models.team_member import TeamMemberProfile
from app.schemas.pm import PMHarnessHandoff, PMHarnessRead, PMHarnessStatus, PMHarnessWriter
from app.services.agent_team_credentials import CredentialDeliveryError
from app.utils.time import utc_now
from app.utils.not_found import NotFoundError

INSTALLATION_PREFIX = "wcpm-i."
SESSION_PREFIX = "wcpm-s."
GRANT_LIFETIME = timedelta(minutes=30)
SESSION_LIFETIME = timedelta(hours=12)


@dataclass(frozen=True)
class PMHarnessCredential:
    installation_id: str
    generation: int | None = None
    expires_at: datetime | None = None


def is_pm_harness_credential(value: str) -> bool:
    return value.startswith((INSTALLATION_PREFIX, SESSION_PREFIX))


def _digest(value: str) -> str:
    from app.services.agent_service import hash_api_key
    return hash_api_key(value)


def _credential_hash(value: str, prefix: str) -> str:
    if not value.startswith(prefix) or re.fullmatch(r"[a-f0-9]{64}", value[len(prefix):]) is None:
        raise AuthorityError("pm_harness_credential_invalid", "Generate a new harness credential with the launcher.", 422)
    return _digest(value)


def _key_fingerprint(actor: AgentActor) -> str:
    return _digest(f"pm-harness:{actor.api_key_hash}")


async def authenticate_pm_harness(db, raw: str) -> AgentActor | None:
    """Resolve the actor and remember which credential proved this request's identity."""
    digest = _digest(raw)
    query = select(AgentActor, PMHarnessInstallation).join(
        PMHarnessInstallation, PMHarnessInstallation.actor_id == AgentActor.id
    ).join(AgentTeamTopologyMember, AgentTeamTopologyMember.actor_id == AgentActor.id).join(
        AgentTeamTopology, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id
    ).where(
        AgentActor.enabled.is_(True), AgentActor.lifecycle_state == "active", AgentActor.role == "pm",
        AgentTeamTopologyMember.role == "pm", AgentTeamTopologyMember.lifecycle_state != "disabled",
        AgentTeamTopology.state != "disabled",
        PMHarnessInstallation.revoked_at.is_(None), PMHarnessInstallation.acknowledged_at.is_not(None),
    )
    if raw.startswith(SESSION_PREFIX):
        query = query.add_columns(PMHarnessSession).join(
            PMHarnessSession, (PMHarnessSession.installation_id == PMHarnessInstallation.id)
            & (PMHarnessSession.actor_id == AgentActor.id),
        ).where(PMHarnessSession.credential_hash == digest, PMHarnessSession.expires_at > utc_now())
    else:
        query = query.where(PMHarnessInstallation.credential_hash == digest)
    with internal_authority(db):
        row = (await db.execute(query)).one_or_none()
    if row is None:
        return None
    actor, installation, *sessions = row
    if not secrets.compare_digest(installation.key_fingerprint, _key_fingerprint(actor)):
        return None
    session = sessions[0] if sessions else None
    db.info["pm_harness_credential"] = PMHarnessCredential(
        installation.id,
        session.generation if session else None,
        session.expires_at if session else None,
    )
    return actor


async def observe_pm_harness(db) -> None:
    """Update presence only for the installation that actually authenticated."""
    credential = db.info.get("pm_harness_credential")
    if credential is None or get_settings().maintenance_mode != "off":
        return
    now = utc_now()
    cutoff = now - timedelta(seconds=get_settings().agent_last_seen_interval_seconds)
    with internal_authority(db):
        await db.execute(update(PMHarnessInstallation).where(
            PMHarnessInstallation.id == credential.installation_id,
            PMHarnessInstallation.revoked_at.is_(None),
            PMHarnessInstallation.last_seen_at < cutoff,
        ).values(last_seen_at=now))


class PMHarnessService:
    def __init__(self, db, *, setup=None):
        from app.services.agent_team_setup_service import AgentTeamSetupService
        self.db = db
        self.setup = setup or AgentTeamSetupService(db)

    @staticmethod
    def contract_digest(member, actor, model_binding_key, profile_revision, binding_revisions):
        revision = binding_revisions.get(model_binding_key)
        if revision is None:
            return None
        source = f"{actor.supplier_account_id}"
        if actor.quota_revision:
            source += f":{actor.quota_revision}"
        return _digest(f"{member.desired_member_digest}:{profile_revision}:{model_binding_key}:{revision}:{source}")

    async def _contract(self, member, actor, model_binding_key):
        return self.contract_digest(
            member, actor, model_binding_key,
            await self.setup._profile_revision(actor), await self.setup._binding_revisions(actor),
        )

    async def _member(self, actor_id, *, locked=False, require_runtime=True):
        from app.services.pm_ownership_service import lock_pm_team
        if locked:
            await lock_pm_team(self.db, actor_id=actor_id)
        with internal_authority(self.db):
            member_query = (
                select(AgentTeamTopologyMember)
                .join(AgentTeamTopology, AgentTeamTopology.id == AgentTeamTopologyMember.topology_id)
                .where(AgentTeamTopologyMember.actor_id == actor_id, AgentTeamTopologyMember.role == "pm")
            )
            if require_runtime:
                member_query = member_query.where(AgentTeamTopology.state != "disabled")
            member = await self.db.scalar(member_query)
            query = select(AgentActor).where(AgentActor.id == actor_id).options(
                selectinload(AgentActor.profile).selectinload(TeamMemberProfile.skills)
            ).execution_options(populate_existing=True)
            if locked:
                # This row also fences a change of the actor's PM key or supplier account.
                query = query.with_for_update(key_share=True)
            actor = await self.db.scalar(query)
        if member is None or actor is None or actor.role != "pm":
            raise NotFoundError("Configured team PM not found")
        can_enroll = member.lifecycle_state == "runtime_ready" or (
            actor.pm_write_generation is not None and member.lifecycle_state == "connected"
        )
        if require_runtime and (
            not actor.enabled or actor.lifecycle_state != "active" or not can_enroll
        ):
            raise AuthorityError("pm_member_unavailable", "Connect the PM and acknowledge its handoff first.", 409)
        return member, actor

    async def _installation(self, actor, installation_id):
        with internal_authority(self.db):
            installation = await self.db.get(PMHarnessInstallation, installation_id, populate_existing=True)
        if installation is None or installation.actor_id != actor.id:
            raise NotFoundError("PM harness installation not found")
        return installation

    @staticmethod
    def _current_key(actor, installation):
        return installation.revoked_at is None and secrets.compare_digest(
            installation.key_fingerprint, _key_fingerprint(actor)
        )

    async def _audit(self, action, actor_id, installation_id, **details):
        authority = self.db.info.get("authority")
        self.db.add(CommandAudit(
            principal_id=authority.principal_id if authority else None, action=action,
            source=authority.source if authority else "agent_rest",
            correlation_id=authority.correlation_id if authority else secrets.token_hex(16),
            details={"actor_id": actor_id, "installation_id": installation_id, **details},
        ))

    async def attach(self, actor_id, data):
        member, actor = await self._member(actor_id, locked=True)
        if data.supplier_account_id != actor.supplier_account_id:
            raise AuthorityError(
                "pm_harness_supplier_account_mismatch",
                "All harnesses for this PM use its assigned supplier account.", 409,
            )
        contract = await self._contract(member, actor, data.model_binding_key)
        if contract is None or data.model_binding_key not in json.loads(member.model_binding_keys):
            raise AuthorityError("pm_harness_binding_unavailable", "Choose an enabled model binding declared for this PM.", 409)
        with internal_authority(self.db):
            previous = await self.db.scalar(select(PMHarnessInstallation).where(
                PMHarnessInstallation.actor_id == actor.id, PMHarnessInstallation.runtime_ref == data.runtime_ref
            ))
        if previous is not None:
            if ((previous.label, previous.kind, previous.model_binding_key, previous.contract_digest)
                    != (data.label, data.kind, data.model_binding_key, contract)
                    or not self._current_key(actor, previous)):
                raise AuthorityError("pm_harness_reference_used", "Choose a new runtime reference for this installation.", 409)
            return self._handoff(previous.id, contract, previous.grant_expires_at, previous.credential_ref)
        installation_id = secrets.token_hex(16)
        sink = self.setup.credential_sink
        if not sink.available:
            raise AuthorityError("agent_team_credential_sink_unavailable", "Configure the private credential folder first.", 409)
        grant = "wcpm-g." + secrets.token_urlsafe(32)
        expiry = utc_now() + GRANT_LIFETIME
        ref = f"{sink.reference}/pm-harnesses/{installation_id}"
        handoff = self._handoff(installation_id, contract, expiry, ref)
        async with self.db.begin_nested():
            with internal_authority(self.db):
                self.db.add(PMHarnessInstallation(
                    id=installation_id, actor_id=actor.id, label=data.label, kind=data.kind,
                    runtime_ref=data.runtime_ref, model_binding_key=data.model_binding_key,
                    supplier_account_id=data.supplier_account_id, key_fingerprint=_key_fingerprint(actor),
                    grant_hash=_digest(grant), grant_expires_at=expiry, contract_digest=contract, credential_ref=ref,
                ))
                await self._audit("pm.harness_attached", actor.id, installation_id)
                await self.db.flush()
            try:
                await sink.deliver(credential_ref=handoff.credential_ref, actor_key=installation_id, actor_name=actor.name, api_key=grant)
            except CredentialDeliveryError as exc:
                raise AuthorityError("pm_harness_delivery_failed", "The private enrollment grant could not be delivered.", 409) from exc
        return handoff

    @staticmethod
    def _handoff(installation_id, contract, expiry, ref):
        return PMHarnessHandoff(
            installation_id=installation_id, handoff_digest=contract,
            credential_ref=ref, credential_filename=f"{_digest(ref)[:24]}-{installation_id}.json", expires_at=expiry,
        )

    async def enroll(self, actor_id, installation_id, data, *, raw_key):
        member, actor = await self._member(actor_id, locked=True)
        if is_pm_harness_credential(raw_key) or not secrets.compare_digest(actor.api_key_hash, _digest(raw_key)):
            raise AuthorityError("pm_harness_enrollment_key_required", "Use the PM key to enroll this installation.", 401)
        installation = await self._installation(actor, installation_id)
        if not self._current_key(actor, installation):
            raise AuthorityError("pm_harness_enrollment_unavailable", "Request a fresh enrollment grant.", 409)
        digest = _credential_hash(data.credential.get_secret_value(), INSTALLATION_PREFIX)
        contract = await self._contract(member, actor, installation.model_binding_key)
        if contract != installation.contract_digest or data.handoff_digest != contract:
            raise AuthorityError("pm_harness_handoff_stale", "Use the current handoff for this installation.", 409)
        if (installation.credential_hash == digest and installation.acknowledged_at is not None
                and installation.grant_expires_at > utc_now()):
            return self._view(installation, current=True)
        if (installation.grant_hash is None or installation.grant_expires_at <= utc_now()
                or not secrets.compare_digest(installation.grant_hash, _digest(data.grant.get_secret_value()))):
            raise AuthorityError("pm_harness_enrollment_unavailable", "Request a fresh enrollment grant.", 409)
        with internal_authority(self.db):
            if await self.db.scalar(select(PMHarnessInstallation.id).where(PMHarnessInstallation.credential_hash == digest)):
                raise AuthorityError("pm_harness_credential_used", "Generate a fresh installation credential.", 409)
            installation.credential_hash = digest
            installation.grant_hash = None
            installation.acknowledged_at = installation.last_seen_at = utc_now()
            await self._audit("pm.harness_enrolled", actor.id, installation.id)
            await self.db.flush()
        return self._view(installation, current=True)

    async def activate(self, actor_id, installation_id, data):
        credential = self.db.info.get("pm_harness_credential")
        if credential is None or credential.installation_id != installation_id or credential.generation is not None:
            raise AuthorityError("pm_harness_installation_required", "Use this installation's credential to take control.")
        member, actor = await self._member(actor_id, locked=True)
        installation = await self._installation(actor, installation_id)
        contract = await self._contract(member, actor, installation.model_binding_key)
        if (not self._current_key(actor, installation) or installation.acknowledged_at is None
                or contract != installation.contract_digest):
            raise AuthorityError("pm_harness_handoff_stale", "Enroll the installation with a current handoff.", 409)
        from app.services.quota_coverage import require_coverage
        await require_coverage(self.db, actor.id)
        digest = _credential_hash(data.credential.get_secret_value(), SESSION_PREFIX)
        now = utc_now()
        with internal_authority(self.db):
            session = await self.db.get(PMHarnessSession, digest)
            generation = actor.pm_write_generation or 0
            if session:
                if (session.installation_id == installation_id and session.generation == generation
                        and generation == data.expected_generation + 1 and session.expires_at > now):
                    return self._writer(session)
                raise AuthorityError("pm_harness_credential_used", "Generate a fresh session credential.", 409)
            if data.expected_generation != generation:
                raise await self._writer_conflict(actor, "The writing session changed. Check its owner before taking control.")
            actor.pm_write_generation = generation + 1
            member.lifecycle_state = "runtime_ready"
            session = PMHarnessSession(
                actor_id=actor.id, installation_id=installation.id, credential_hash=digest,
                generation=actor.pm_write_generation, expires_at=now + SESSION_LIFETIME,
            )
            self.db.add(session)
            installation.last_seen_at = now
            await self._audit("pm.harness_activated", actor.id, installation.id, generation=session.generation)
            await self.db.execute(delete(PMHarnessSession).where(
                PMHarnessSession.actor_id == actor.id, PMHarnessSession.expires_at < now - SESSION_LIFETIME
            ))
            await self.db.flush()
        return self._writer(session)

    async def revoke(self, actor_id, installation_id):
        _, actor = await self._member(actor_id, locked=True, require_runtime=False)
        installation = await self._installation(actor, installation_id)
        if installation.revoked_at is None:
            with internal_authority(self.db):
                installation.revoked_at = utc_now()
                installation.grant_hash = None
                await self._audit("pm.harness_revoked", actor.id, installation.id)
                await self.db.flush()

    async def _session(self, actor):
        if actor.pm_write_generation is None:
            return None
        with internal_authority(self.db):
            return await self.db.scalar(select(PMHarnessSession).join(
                PMHarnessInstallation, PMHarnessInstallation.id == PMHarnessSession.installation_id
            ).where(
                PMHarnessSession.actor_id == actor.id,
                PMHarnessSession.generation == actor.pm_write_generation,
                PMHarnessSession.expires_at > utc_now(),
                PMHarnessInstallation.revoked_at.is_(None),
                PMHarnessInstallation.key_fingerprint == _key_fingerprint(actor),
            ))

    @staticmethod
    def _writer(session):
        return PMHarnessWriter(
            installation_id=session.installation_id, generation=session.generation, expires_at=session.expires_at
        )

    async def _writer_conflict(self, actor, message):
        session = await self._session(actor)
        return AuthorityError("pm_harness_writer_changed", message, 409, extra={
            "generation": actor.pm_write_generation or 0,
            "active_installation_id": session.installation_id if session else None,
        })

    async def require_writer(self, member, actor):
        """Check already-locked current actor state even for requests with an old PM key."""
        credential = self.db.info.get("pm_harness_credential")
        if credential is None:
            if actor.pm_write_generation is None:
                return
            raise AuthorityError("pm_harness_session_required", "Start the PM with a registered writing session.", 409)
        if (credential.generation is None or credential.generation != actor.pm_write_generation
                or credential.expires_at <= utc_now()):
            raise await self._writer_conflict(actor, "This connection does not hold the current writing session.")
        installation = await self._installation(actor, credential.installation_id)
        if (not self._current_key(actor, installation) or installation.acknowledged_at is None
                or await self._contract(member, actor, installation.model_binding_key) != installation.contract_digest):
            raise AuthorityError("pm_harness_handoff_stale", "Enroll the installation with a current handoff.", 409)
        self.db.info["pm_writer"] = credential

    @staticmethod
    def _view(installation, *, current):
        return PMHarnessRead.model_validate({
            name: getattr(installation, name) for name in PMHarnessRead.model_fields if name != "current"
        } | {"current": current})

    async def status(self, actor_id):
        member, actor = await self._member(actor_id, require_runtime=False)
        return await self.status_for_member(
            member, actor, await self.setup._profile_revision(actor), await self.setup._binding_revisions(actor)
        )

    async def status_for_member(self, member, actor, profile_revision, binding_revisions):
        now = utc_now()
        with internal_authority(self.db):
            rows = (await self.db.scalars(select(PMHarnessInstallation).where(
                PMHarnessInstallation.actor_id == actor.id
            ).order_by(PMHarnessInstallation.id))).all()
        session = await self._session(actor)
        installations = tuple(self._view(row, current=(
            self._current_key(actor, row) and row.acknowledged_at is not None
            and row.contract_digest == self.contract_digest(member, actor, row.model_binding_key, profile_revision, binding_revisions)
        )) for row in rows)
        active = next((row for row in installations if actor.enabled and member.lifecycle_state == "runtime_ready"
                       and session and row.id == session.installation_id and row.current), None)
        return PMHarnessStatus(
            supplier_account_id=actor.supplier_account_id,
            model_binding_keys=tuple(key for key in json.loads(member.model_binding_keys) if key in binding_revisions),
            legacy_runtime_instance_id=member.acknowledged_runtime_instance_id or member.issued_runtime_instance_id,
            legacy_acknowledged_at=member.runtime_acknowledged_at,
            generation=actor.pm_write_generation or 0,
            sessions_required=actor.pm_write_generation is not None,
            active_installation_id=active.id if active else None,
            expires_at=session.expires_at if active and session.expires_at > now else None,
            installations=installations,
        )
