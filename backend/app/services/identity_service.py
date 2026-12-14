"""Trusted OIDC sign-in and durable principal/session lifecycle."""

import base64
from dataclasses import replace
from datetime import timedelta
import hashlib
import json
import secrets
from urllib.parse import urlencode, urlsplit, unquote

import httpx
import jwt
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from app.authority import Authority, AuthorityError, internal_authority, require_operator
from app.commands import atomic_command, commit_or_flush
from app.config import get_settings
from app.maintenance import MaintenanceModeError
from app.models.identity import (LOCAL_PROFILE_ISSUER, Principal, IdentitySubject, WorkspaceMembership, WorkspaceAuthorityState,
    ProjectMembership, PrincipalProfileLink, OIDCLoginAttempt, OwnershipTransfer, CommandAudit)
from app.models.user_session import UserSession
from app.utils.time import utc_now, as_utc


LOGIN_ATTEMPT_LIFETIME = timedelta(minutes=10)
AGENT_ADMIN_SESSION_AUDIT_ACTION = "agent_admin_session_created"


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def require_identity_writes():
    if get_settings().maintenance_mode != "off":
        raise MaintenanceModeError(operation="identity lifecycle", mode=get_settings().maintenance_mode)


def session_lifetimes(access):
    """(lifetime of one session, absolute renewal cap from sign-in) for an access level."""
    settings = get_settings()
    if access == "full":
        return settings.auth_session_max_age_seconds, settings.auth_session_absolute_max_age_seconds
    return settings.auth_observer_session_max_age_seconds, settings.auth_observer_absolute_max_age_seconds


def renewable_until(session):
    """The last moment renewal can carry this session to; then sign in or pair again."""
    signed_in = session.authenticated_at or session.created_at
    return as_utc(signed_in) + timedelta(seconds=session_lifetimes(session.access)[1])


def session_grant(session, raw):
    return {"access_token": raw, "token_type": "Bearer", "expires_at": session.expires_at,
            "access": session.access, "renewable_until": renewable_until(session)}


async def local_work_profile(db, profile_id):
    """Return a person profile a local session may work as, or None."""
    if profile_id is None:
        return None
    from app.models.team_member import TeamMemberProfile
    with internal_authority(db):
        profile = await db.get(TeamMemberProfile, profile_id)
    return profile if profile is not None and profile.profile_kind == "human" else None


# A local person profile's own principal is keyed by this issuer, which no sign-in
# provider uses, so it can never be signed in to and never takes the profile's link.


async def acting_principal_id(db, *, create=True):
    """The principal a command is recorded under.

    A trusted-local session that chose a person profile has no principal of its own;
    it is recorded under that profile's local principal, created on first use, so
    the record names who acted just as a signed-in person's would."""
    authority = db.info.get("authority")
    if authority is None or authority.principal_id is not None:
        return getattr(authority, "principal_id", None)
    if not authority.is_local_person or authority.read_only or authority.profile_id is None:
        return None
    profile = await local_work_profile(db, authority.profile_id)
    if profile is None:
        return None
    lookup = select(IdentitySubject.principal_id).where(IdentitySubject.issuer == LOCAL_PROFILE_ISSUER,
                                                        IdentitySubject.subject == str(profile.id))
    # The caller's own pending changes are authorized as the caller, never inside the identity boundary.
    if create:
        await db.flush()
    with internal_authority(db):
        principal_id = await db.scalar(lookup)
        if principal_id is not None or not create:
            return principal_id
        require_identity_writes()
        try:
            async with db.begin_nested():
                principal = Principal(kind="human", display_name=profile.display_name)
                db.add(principal)
                await db.flush()
                db.add(IdentitySubject(principal_id=principal.id, issuer=LOCAL_PROFILE_ISSUER, subject=str(profile.id)))
                await db.flush()
            return principal.id
        except IntegrityError:
            # Another request created it first.
            return await db.scalar(lookup)


def safe_return_path(value: str) -> str:
    decoded = value
    for _ in range(4):
        next_value = unquote(decoded)
        if next_value == decoded:
            break
        decoded = next_value
    if decoded.startswith("//") or "\\" in decoded or any(ord(c) < 32 for c in decoded):
        return "/"
    if not value.startswith("/") or value.startswith("//") or "\\" in value or any(ord(c) < 32 for c in value):
        return "/"
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or value.startswith("/api/"):
        return "/"
    return value[:512]


def oidc_url(value: str) -> str:
    settings = get_settings()
    parsed = urlsplit(value)
    local_http = (settings.oidc_allow_http_loopback and settings.deployment_environment != "production"
                  and parsed.hostname in {"localhost", "127.0.0.1", "::1", "oidc"})
    if not parsed.hostname or parsed.username or parsed.password or parsed.fragment or parsed.scheme != "https" and not (parsed.scheme == "http" and local_http):
        raise AuthorityError("identity_configuration_required", "Configure a trusted HTTPS OIDC provider and callback.", 503)
    return value


async def provider_json(client: httpx.AsyncClient, method, url, **kwargs):
    try:
        async with client.stream(method, oidc_url(url), **kwargs) as response:
            response.raise_for_status()
            body = bytearray()
            async for chunk in response.aiter_bytes():
                body.extend(chunk)
                if len(body) > 1024 * 1024:
                    raise AuthorityError("identity_provider_error", "The identity provider returned an oversized response.", 502)
        value = json.loads(body)
        if not isinstance(value, dict):
            raise ValueError("Object required")
        return value
    except (httpx.HTTPError, ValueError) as exc:
        raise AuthorityError("identity_provider_unavailable", "Sign-in is temporarily unavailable. Start again when the identity provider is reachable.", 503) from exc


async def provider_configuration(client):
    settings = get_settings()
    if not settings.oidc_client_id or not settings.oidc_issuer_url or not settings.oidc_redirect_uri:
        raise AuthorityError("identity_configuration_required", "Ask the workspace operator to configure sign-in.", 503)
    oidc_url(settings.oidc_redirect_uri)
    issuer = oidc_url(settings.oidc_issuer_url)
    config = await provider_json(client, "GET", issuer.rstrip("/") + "/.well-known/openid-configuration")
    if config.get("issuer") != issuer:
        raise AuthorityError("identity_provider_error", "The identity issuer does not match the trusted configuration.", 502)
    for key in ["authorization_endpoint", "token_endpoint", "jwks_uri"]:
        oidc_url(config.get(key, ""))
    return config


def validate_id_token(token, jwks, nonce, *, access_token=None, code=None):
    settings = get_settings()
    try:
        header = jwt.get_unverified_header(token)
        if header.get("crit"):
            raise ValueError("Unsupported critical token header")
        if header.get("alg") != "RS256" or not isinstance(header.get("kid"), str):
            raise ValueError("Unsupported signing key")
        material = jwks.get("keys", [])
        if not isinstance(material, list) or len(material) > 100:
            raise ValueError("Invalid signing key set")
        keys = [key for key in material if isinstance(key, dict) and key.get("kid") == header["kid"] and key.get("kty") == "RSA"
                and key.get("use", "sig") == "sig" and key.get("alg", "RS256") == "RS256"
                and "verify" in key.get("key_ops", ["verify"])]
        if len(keys) != 1:
            raise ValueError("Signing key is missing or ambiguous")
        claims = jwt.decode(token, jwt.PyJWK.from_dict(keys[0]).key, algorithms=["RS256"],
            issuer=settings.oidc_issuer_url, audience=settings.oidc_client_id, leeway=30,
            options={"require": ["iss", "sub", "aud", "exp", "iat", "nonce"]})
        if not isinstance(claims["sub"], str) or not claims["sub"] or len(claims["sub"]) > 255:
            raise ValueError("Invalid subject")
        if not isinstance(claims["nonce"], str) or not secrets.compare_digest(claims["nonce"], nonce):
            raise ValueError("Nonce mismatch")
        multiple_audiences = isinstance(claims["aud"], list) and len(claims["aud"]) > 1
        if multiple_audiences or "azp" in claims:
            if claims.get("azp") != settings.oidc_client_id:
                raise ValueError("Authorized party mismatch")
        for name, value in (("at_hash", access_token), ("c_hash", code)):
            if name in claims:
                expected = base64.urlsafe_b64encode(hashlib.sha256(value.encode()).digest()[:16]).rstrip(b"=").decode() if isinstance(value, str) else ""
                if not expected or not secrets.compare_digest(claims[name], expected):
                    raise ValueError("Token binding mismatch")
        return claims
    except (jwt.PyJWTError, ValueError, TypeError, KeyError) as exc:
        raise AuthorityError("invalid_identity_token", "Sign-in could not be verified. Start sign-in again.", 401) from exc


class IdentityService:
    def __init__(self, db):
        self.db = db

    async def context(self, principal: Principal, *, actor=None, session=None, source="rest"):
        membership = await self.db.get(WorkspaceMembership, principal.id)
        projects = (await self.db.scalars(select(ProjectMembership).where(ProjectMembership.principal_id == principal.id))).all()
        link = await self.db.get(PrincipalProfileLink, principal.id)
        return Authority(principal.id, principal.kind, membership.role if membership else None,
            {item.project_id: item.role for item in projects}, actor_id=actor.id if actor else principal.agent_actor_id,
            actor_role=actor.role if actor else None, session_id=session.id if session else None,
            profile_id=link.profile_id if link else getattr(actor, "profile_id", None), source=source,
            local=get_settings().workchord_auth_mode == "trusted_local",
            scopes=frozenset(json.loads(actor.scopes)) if actor else frozenset(),
            elevated_until=session.elevated_until if session else None)

    async def actor_context(self, actor, *, source="rest", provision=True):
        with internal_authority(self.db):
            principal = await self.db.scalar(select(Principal).where(Principal.agent_actor_id == actor.id))
            if principal is None and not provision:
                # The same empty grants as a newly provisioned actor, without creating a principal.
                return Authority(None, "agent", actor_id=actor.id, actor_role=actor.role, source=source,
                                 profile_id=actor.profile_id, scopes=frozenset(json.loads(actor.scopes)),
                                 local=get_settings().workchord_auth_mode == "trusted_local")
            if principal is None:
                require_identity_writes()
                principal = Principal(kind="agent", display_name=actor.display_name, agent_actor_id=actor.id)
                self.db.add(principal)
                await self.db.flush()
            if not principal.enabled:
                raise AuthorityError("authentication_required", "This identity is disabled.", 401)
            return await self.context(principal, actor=actor, source=source)

    @atomic_command
    async def begin_login(self, return_path="/", *, elevate_session_id=None):
        """Start sign-in, or, with a session, a fresh re-authentication that elevates it.

        Re-authentication asks the provider to sign the person in again now
        (prompt=login, max_age=0) whatever its own session says.
        """
        require_identity_writes()
        async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
            provider = await provider_configuration(client)
        state, browser, nonce, verifier = [secrets.token_urlsafe(32) for _ in range(4)]
        with internal_authority(self.db):
            self.db.add(OIDCLoginAttempt(state_hash=digest(state), browser_hash=digest(browser), nonce=nonce,
                verifier=verifier, return_path=safe_return_path(return_path), expires_at=utc_now() + LOGIN_ATTEMPT_LIFETIME,
                purpose="elevate" if elevate_session_id is not None else "login", session_id=elevate_session_id))
            await self.db.flush()
        query = {"client_id": get_settings().oidc_client_id, "redirect_uri": get_settings().oidc_redirect_uri,
                 "response_type": "code", "scope": "openid profile", "state": state, "nonce": nonce,
                 "code_challenge": base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode(),
                 "code_challenge_method": "S256"}
        if elevate_session_id is not None:
            query.update(prompt="login", max_age="0")
        return provider["authorization_endpoint"] + ("&" if "?" in provider["authorization_endpoint"] else "?") + urlencode(query), browser

    @atomic_command
    async def finish_login(self, code, state, browser, *, ip_address, user_agent, session_token=None):
        """Complete sign-in and issue a session; or complete an elevation and return no session.

        An elevation attempt's every failure is recorded and counts toward the
        failed-attempt limit for that person.
        """
        require_identity_writes()
        with internal_authority(self.db):
            attempt = await self.db.get(OIDCLoginAttempt, digest(state))
        if attempt is not None and attempt.purpose == "elevate":
            return await self._finish_elevation(attempt, code, browser, session_token)
        with internal_authority(self.db):
            await self._consume_attempt(attempt, browser)
            claims = await self._verified_claims(attempt, code)
            subject = await self.db.scalar(select(IdentitySubject).where(IdentitySubject.issuer == claims["iss"], IdentitySubject.subject == claims["sub"]))
            if subject is None:
                try:
                    async with self.db.begin_nested():
                        principal = Principal(kind="human", display_name=str(claims.get("name") or "Member")[:255])
                        self.db.add(principal)
                        await self.db.flush()
                        subject = IdentitySubject(principal_id=principal.id, issuer=claims["iss"], subject=claims["sub"])
                        self.db.add(subject)
                        await self.db.flush()
                except IntegrityError:
                    subject = await self.db.scalar(select(IdentitySubject).where(IdentitySubject.issuer == claims["iss"], IdentitySubject.subject == claims["sub"]))
                    if subject is None:
                        raise
            principal = await self.db.get(Principal, subject.principal_id)
            if not principal.enabled or principal.kind != "human":
                raise AuthorityError("authentication_required", "This identity is disabled.", 401)
            session, raw = await self.issue_session(principal.id, ip_address, user_agent)
            attempt.verifier = attempt.nonce = "consumed"
            return session, raw, attempt.return_path

    async def _consume_attempt(self, attempt, browser):
        if attempt is None or attempt.consumed_at is not None or as_utc(attempt.expires_at) <= utc_now() or not browser or not secrets.compare_digest(attempt.browser_hash, digest(browser)):
            raise AuthorityError("invalid_login_state", "Sign-in expired or belongs to another browser. Start again.", 401)
        used = await self.db.execute(update(OIDCLoginAttempt).where(OIDCLoginAttempt.state_hash == attempt.state_hash,
            OIDCLoginAttempt.consumed_at.is_(None)).values(consumed_at=utc_now()).execution_options(synchronize_session=False))
        if used.rowcount != 1:
            raise AuthorityError("invalid_login_state", "This sign-in attempt has already been used.", 401)

    async def _verified_claims(self, attempt, code):
        async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
            provider = await provider_configuration(client)
            payload = {"grant_type": "authorization_code", "code": code, "client_id": get_settings().oidc_client_id,
                       "redirect_uri": get_settings().oidc_redirect_uri, "code_verifier": attempt.verifier}
            if get_settings().oidc_client_secret:
                payload["client_secret"] = get_settings().oidc_client_secret
            tokens = await provider_json(client, "POST", provider["token_endpoint"], data=payload)
            jwks = await provider_json(client, "GET", provider["jwks_uri"])
        return validate_id_token(tokens.get("id_token", ""), jwks, attempt.nonce,
                                 access_token=tokens.get("access_token"), code=code)

    async def _finish_elevation(self, attempt, code, browser, session_token):
        """Elevate the session that started this attempt after a fresh sign-in as its person.

        The provider must report when the person signed in (auth_time), and that
        time must not be older than the request to elevate; a provider that does
        not report it cannot elevate a session.
        """
        from app.services import admin_elevation
        with internal_authority(self.db):
            session = await self.db.get(UserSession, attempt.session_id) if attempt.session_id else None
        principal_id = session.principal_id if session is not None else None
        audit = {"principal_id": principal_id, "session_id": attempt.session_id, "method": "oidc",
                 "correlation_id": secrets.token_hex(16)}
        try:
            with internal_authority(self.db):
                await self._consume_attempt(attempt, browser)
            await admin_elevation.refuse_if_rate_limited(self.db, **audit)
            if (session is None or principal_id is None or session.revoked_at is not None or session.expires_at is None
                    or as_utc(session.expires_at) <= utc_now()):
                raise AuthorityError("session_expired", "Sign in again to continue.", 401)
            if not session_token or session.session_token_hash != digest(session_token):
                raise AuthorityError("invalid_login_state", "Re-authenticate from the browser session that asked for it.", 401)
            with internal_authority(self.db):
                claims = await self._verified_claims(attempt, code)
                subject = await self.db.scalar(select(IdentitySubject).where(IdentitySubject.issuer == claims["iss"],
                                                                             IdentitySubject.subject == claims["sub"]))
                principal = await self.db.get(Principal, principal_id)
            if subject is None or subject.principal_id != principal_id:
                raise AuthorityError("step_up_identity_mismatch", "Sign in again as the person signed in to this session.", 403)
            if principal is None or not principal.enabled or principal.kind != "human" or not await admin_elevation.holds_admin_role(self.db, principal_id):
                raise AuthorityError("operator_required", "Workspace operator permission is required.")
            auth_time = claims.get("auth_time")
            if isinstance(auth_time, bool) or not isinstance(auth_time, (int, float)):
                raise AuthorityError("step_up_unsupported_provider",
                                     "The identity provider does not report when you signed in, so it cannot confirm a fresh sign-in.", 403)
            requested = as_utc(attempt.expires_at) - LOGIN_ATTEMPT_LIFETIME
            if auth_time < requested.timestamp() - 60:
                raise AuthorityError("step_up_not_fresh", "The identity provider did not ask you to sign in again. Try again.", 403)
        except AuthorityError as error:
            if error.code != admin_elevation.RATE_LIMITED:
                await admin_elevation.refuse(self.db, error, **audit)
            raise
        with internal_authority(self.db):
            session.elevated_until = admin_elevation.elevation_ends()
            attempt.verifier = attempt.nonce = "consumed"
            await self.db.flush()
        await admin_elevation.record(self.db, admin_elevation.ELEVATION_GRANTED, **audit,
                                     elevated_until=session.elevated_until.isoformat())
        return None, None, attempt.return_path

    async def issue_session(self, principal_id, ip_address, user_agent, *, access="full", client_label=None,
                            authenticated_at=None):
        """Issue a session; a renewal passes the original sign-in time so its cap still applies."""
        require_identity_writes()
        raw = secrets.token_urlsafe(32)
        now = utc_now()
        signed_in = as_utc(authenticated_at) if authenticated_at is not None else now
        lifetime, cap = session_lifetimes(access)
        expires = min(now + timedelta(seconds=lifetime), signed_in + timedelta(seconds=cap))
        if expires <= now:
            if access == "full":
                raise AuthorityError("session_renewal_limit", "Sign in again to continue.", 401)
            raise AuthorityError("session_renewal_limit", "Pair this reader again to keep reading.", 401)
        with internal_authority(self.db):
            session = UserSession(principal_id=principal_id, session_token_hash=digest(raw),
                csrf_token=secrets.token_urlsafe(32) if access == "full" else None, authenticated_at=signed_in,
                access=access, client_label=client_label,
                ip_address=ip_address[:128], user_agent=(user_agent or "")[:512], expires_at=expires)
            self.db.add(session)
            await self.db.flush()
        return session, raw

    @atomic_command
    async def issue_agent_admin_session(self, authority, ip_address, user_agent):
        """Exchange an agent key holding admin:read for a short read-only browser session.

        The session reads as the agent, never writes, lives for
        ``auth_agent_admin_session_seconds`` from now and is never renewed. Its
        creation is audited; the token is not recorded anywhere but its hash.
        """
        require_identity_writes()
        lifetime = get_settings().auth_agent_admin_session_seconds
        raw = secrets.token_urlsafe(32)
        now = utc_now()
        with internal_authority(self.db):
            # The CSRF token lets the browser sign this session out; nothing else it sends may write.
            session = UserSession(principal_id=authority.principal_id, session_token_hash=digest(raw),
                csrf_token=secrets.token_urlsafe(32), authenticated_at=now, access="observe",
                client_label="agent admin view", ip_address=ip_address[:128], user_agent=(user_agent or "")[:512],
                expires_at=now + timedelta(seconds=lifetime))
            self.db.add(session)
            await self.db.flush()
            self.db.add(CommandAudit(principal_id=authority.principal_id, action=AGENT_ADMIN_SESSION_AUDIT_ACTION,
                source=authority.source, correlation_id=authority.correlation_id, reason=authority.reason,
                details={"actor_id": authority.actor_id, "session": session.public_id, "access": "observe",
                         "lifetime_seconds": lifetime, "expires_at": session.expires_at.isoformat()}))
            await self.db.flush()
        return session, raw

    @atomic_command
    async def renew_session(self, source_id, ip_address, user_agent, *, rotate):
        """Issue a successor at the same access level and sign-in time; optionally end the source.

        Renewal never upgrades an observer and never outlives the absolute cap
        measured from the original sign-in or pairing.
        """
        require_identity_writes()
        with internal_authority(self.db):
            source = await self.db.scalar(select(UserSession).where(UserSession.id == source_id)
                .with_for_update().execution_options(populate_existing=True))
            if (source is None or source.revoked_at is not None or source.expires_at is None
                    or as_utc(source.expires_at) <= utc_now()):
                raise AuthorityError("session_expired", "Sign in again to continue.", 401)
            if source.principal_id is not None and (await self.db.get(Principal, source.principal_id)).kind == "agent":
                raise AuthorityError("session_renewal_unavailable", "An agent admin session is never renewed. Ask for a new one.", 401)
            session, raw = await self.issue_session(source.principal_id, ip_address, user_agent,
                access=source.access, client_label=source.client_label,
                authenticated_at=source.authenticated_at or source.created_at)
            if rotate:
                source.revoked_at, source.csrf_token = utc_now(), None
                await self.db.flush()
        return session, raw

    @atomic_command
    async def transfer_guest(self, raw_token, principal_id, *, operator_reason=None, guest_id=None):
        require_identity_writes()
        authority = self.db.info.get("authority")
        if authority is None or authority.principal_id is None:
            raise AuthorityError("authentication_required", "Sign in before transferring personal data.", 401)
        if guest_id is not None:
            require_operator(self.db)
            if not operator_reason or len(operator_reason.strip()) < 8:
                raise AuthorityError("recovery_reason_required", "Explain the ownership recovery decision.", 422)
        elif principal_id != authority.principal_id:
            raise AuthorityError()
        from app.models.saved_view import SavedView
        from app.models.plan_share import PlanShare
        with internal_authority(self.db):
            guest = await self.db.scalar(select(UserSession).where(
                UserSession.id == guest_id if guest_id is not None else UserSession.session_token_hash == digest(raw_token or "")
            ).with_for_update())
            if guest is None or guest.principal_id is not None:
                raise AuthorityError("guest_proof_required", "A valid guest session or operator recovery is required.", 403)
            transfer = await self.db.get(OwnershipTransfer, guest.id)
            if transfer is not None:
                if transfer.principal_id != principal_id:
                    raise AuthorityError()
                return {"transferred": False, "already_transferred": True}
            if guest_id is None and (guest.revoked_at is not None or guest.expires_at is None or as_utc(guest.expires_at) <= utc_now()):
                raise AuthorityError("guest_proof_expired", "This guest token can no longer prove ownership.", 403)
            target = await self.db.get(Principal, principal_id)
            if target is None or target.kind != "human" or not target.enabled:
                raise AuthorityError()
            views = await self.db.execute(update(SavedView).where(SavedView.created_by_session_id == guest.id, SavedView.owner_principal_id.is_(None)).values(owner_principal_id=principal_id))
            shares = (await self.db.scalars(select(PlanShare).where(PlanShare.created_by_session_id == guest.id, PlanShare.owner_principal_id.is_(None)))).all()
            for share in shares:
                share.owner_principal_id = principal_id
                share.public_id = secrets.token_urlsafe(24)
            reason = operator_reason or "Owner proved the current guest token and explicitly requested transfer"
            self.db.add(OwnershipTransfer(guest_session_id=guest.id, principal_id=principal_id,
                authorized_by_principal_id=authority.principal_id, reason=reason))
            guest.revoked_at = utc_now()
            self.db.add(CommandAudit(principal_id=authority.principal_id, action="guest_ownership_transferred", source=authority.source,
                correlation_id=authority.correlation_id, reason=reason,
                details={"guest_session_id": guest.id, "principal_id": principal_id, "view_count": views.rowcount, "rotated_share_count": len(shares)}))
            await self.db.flush()
            return {"transferred": True, "view_count": views.rowcount, "rotated_share_count": len(shares)}

    @atomic_command
    async def cleanup_sessions(self, *, limit=100):
        require_operator(self.db)
        require_identity_writes()
        if not 1 <= limit <= 500:
            raise ValueError("Cleanup limit must be between 1 and 500")
        from sqlalchemy import or_, and_
        cutoff = utc_now() - timedelta(days=get_settings().session_metadata_retention_days)
        with internal_authority(self.db):
            rows = (await self.db.scalars(select(UserSession).where(
                or_(UserSession.expires_at <= cutoff, UserSession.revoked_at <= cutoff,
                    and_(UserSession.expires_at.is_(None), UserSession.last_seen_at <= cutoff)),
                or_(UserSession.ip_address != "redacted", UserSession.user_agent.is_not(None), UserSession.session_token_hash.is_not(None)))
                .order_by(UserSession.id).limit(limit))).all()
            for row in rows:
                row.ip_address, row.user_agent, row.session_token_hash, row.csrf_token = "redacted", None, None, None
                row.revoked_at = row.revoked_at or utc_now()
            expired_attempts = (await self.db.scalars(select(OIDCLoginAttempt).where(OIDCLoginAttempt.expires_at <= utc_now()).order_by(OIDCLoginAttempt.expires_at).limit(limit))).all()
            for attempt in expired_attempts:
                await self.db.delete(attempt)
            await self.db.flush()
            return {"anonymized": len(rows), "expired_login_attempts_removed": len(expired_attempts), "limit": limit, "references_preserved": True}


async def bind_verified_system(db, *, source, reason):
    """Bind an integration only after its server-owned credential has been verified."""
    if db.info.get("authority") is not None:
        return
    with internal_authority(db):
        state = await db.get(WorkspaceAuthorityState, 1)
        if state is None or state.operator_principal_id is None:
            if get_settings().workchord_auth_mode == "trusted_local":
                return
            raise AuthorityError("identity_migration_required", "Apply the identity migration before running integrations.", 503)
        principal = await db.get(Principal, state.operator_principal_id)
        if principal is None or not principal.enabled:
            raise AuthorityError("authentication_required", "The integration authority is disabled.", 401)
        db.info["authority"] = Authority(principal.id, "system", workspace_role="operator", source=source, reason=reason)


async def initialize_control_plane(db):
    """Seed the control-plane principal during explicit post-migration repair, never schema-only bootstrap."""
    require_identity_writes()
    with internal_authority(db):
        state = await db.get(WorkspaceAuthorityState, 1)
        if state is not None:
            return state.operator_principal_id
        principal = Principal(kind="system", display_name="Operator API", enabled=True)
        db.add(principal)
        await db.flush()
        db.add(WorkspaceAuthorityState(id=1, operator_principal_id=principal.id))
        await db.flush()
        return principal.id
