"""Discover portable repository, host, and authenticated WorkChord profiles.

All WorkChord requests made here are bounded GETs. Model checks invoke the
configured runtime adapter and require structured, alias-bound output.
"""

from __future__ import annotations

import argparse
import json
import ipaddress
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import tomllib
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class ProfileError(ValueError):
    pass


# Required feature contracts from the pinned worker and reviewer role entries
# in the server skill catalog. Optional package scopes are deliberately omitted.
WORKER_ROLE_FEATURES = {
    "actor-task-assignments", "agent-capabilities-v1", "agent-discovery-triage-v1",
    "agent-team-master-v1", "atomic-begin-submit", "atomic-renew-v1",
    "canonical-task-brief-v1", "complete-task-context", "fenced-claims",
    "my-work-v1", "review-provenance-v1", "snapshot-pagination-v1",
    "typed-rework-recovery", "work-etag-v1",
}
REVIEWER_ROLE_FEATURES = {
    "actor-task-assignments", "agent-capabilities-v1", "agent-team-master-v1",
    "canonical-task-brief-v1", "complete-task-context", "review-provenance-v1",
    "snapshot-pagination-v1", "typed-rework-recovery", "verification-v1",
}
WORKER_ROLE_SCOPES = {"assignments:read", "events:write", "runs:write", "triage:write", "work:execute"}
REVIEWER_ROLE_SCOPES = {"assignments:read", "verification:read", "verification:write"}
PLANNING_FEATURES = {"agent-capabilities-v1", "pm-control-v1"}


class _IterationProfileRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _read(path: Path) -> dict[str, Any]:
    try:
        with path.open("rb") as stream:
            value = tomllib.load(stream)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ProfileError(f"Cannot load profile {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ProfileError(f"Profile {path} must contain a TOML table")
    return value


def _path(value: str | None, base: Path) -> Path | None:
    if not value:
        return None
    candidate = Path(value).expanduser()
    return (candidate if candidate.is_absolute() else base / candidate).resolve()


def load_profiles(repository: Path, instance_file: Path | None, host_file: Path | None) -> dict[str, Any]:
    repository = repository.resolve()
    repo_file = repository / ".workchord" / "repository.toml"
    repo = _read(repo_file) if repo_file.is_file() else {}
    instance = _read(instance_file.resolve()) if instance_file else {}
    host = _read(host_file.resolve()) if host_file else {}
    return {"repository": repo, "instance": instance, "host": host,
            "repository_file": str(repo_file), "repository_root": repository,
            "instance_file": instance_file, "host_file": host_file}


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=10)
    if result.returncode:
        raise ProfileError("Git profile discovery failed; verify this checkout and repository profile")
    return result.stdout.strip()


def _check(name: str, owner: str, ok: bool, reason: str, report: list[dict[str, str]]) -> None:
    report.append({"check": name, "owner": owner, "status": "ready" if ok else "blocked", "reason": reason})


def _diagnostic(name: str, owner: str, status: str, reason: str, report: list[dict[str, str]]) -> None:
    report.append({"check": name, "owner": owner, "status": status, "reason": reason})


def _safe_origin(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlsplit(value)
    if value.startswith("/"):
        return True  # local path is accepted for disposable local repositories
    if re.fullmatch(r"[A-Za-z0-9_.-]+@[A-Za-z0-9_.-]+:[^\s]+", value):
        return True  # standard credential-free scp-style Git remote
    return parsed.scheme in {"https", "http", "ssh", "git", "file"} and bool(parsed.netloc or parsed.scheme == "file") and not parsed.username and not parsed.password and not parsed.query


def _service_origin(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
        _ = parsed.port  # Validate malformed/out-of-range explicit ports.
    except ValueError:
        return False
    if (parsed.scheme not in {"https", "http"} or not host or parsed.username
            or parsed.password or parsed.query or parsed.fragment or parsed.path not in {"", "/"}):
        return False
    if parsed.scheme == "https":
        return True
    # Plain HTTP is permitted only for explicit loopback development instances.
    try:
        return host.lower() == "localhost" or ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _same_service_origin(left: Any, right: Any) -> bool:
    if not (_service_origin(left) and _service_origin(right)):
        return False
    a, b = urlsplit(left), urlsplit(right)
    default_a = 443 if a.scheme == "https" else 80
    default_b = 443 if b.scheme == "https" else 80
    return (a.scheme.lower(), a.hostname.lower(), a.port or default_a) == (
        b.scheme.lower(), b.hostname.lower(), b.port or default_b)


def _get_json(origin: str, path: str, key: str, *, timeout: float = 8,
              header: str = "X-Agent-API-Key") -> dict[str, Any] | list[Any]:
    if not _service_origin(origin):
        raise ProfileError("WorkChord origin must use HTTPS remotely or HTTP on loopback, without credentials, path, query, or fragment")
    request = Request(origin.rstrip("/") + "/api" + path,
                      headers={header: key, "Accept": "application/json"}, method="GET")
    try:
        with build_opener(_IterationProfileRedirectHandler).open(request, timeout=timeout) as response:
            if response.status != 200 or "application/json" not in response.headers.get("Content-Type", ""):
                raise ProfileError("WorkChord read returned a non-JSON or unsuccessful response")
            value = json.loads(response.read(1_000_001))
    except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        if isinstance(exc, HTTPError) and (exc.code == 429 or (exc.code == 503 and exc.headers and exc.headers.get("Retry-After"))):
            from app.cli.iteration_throttle import ReadThrottle, retry_deadline
            raise ReadThrottle(retry_deadline(exc.headers or {}, time.time()), refused=exc.code == 429) from None
        # Never include request, exception text, or response body: they can contain credentials.
        raise ProfileError(f"WorkChord read unavailable ({type(exc).__name__}); owner: instance operator") from None
    if not isinstance(value, (dict, list)):
        raise ProfileError("WorkChord read returned an unexpected JSON shape")
    return value


def _binding(actor: dict[str, Any] | None, key: str, alias: str) -> bool:
    if not isinstance(actor, dict):
        return False
    bindings = actor.get("eligible_model_bindings")
    if not isinstance(bindings, list):
        return False
    return any(isinstance(row, dict) and row.get("enabled") is True
               and row.get("model_catalog_key") == key
               and isinstance(row.get("model_catalog"), dict)
               and row["model_catalog"].get("enabled") is True
               and row["model_catalog"].get("configured_model_alias") == alias
               for row in bindings)


def _capability_object(value: Any) -> dict[str, Any] | None:
    """Return only capability payloads with the typed shapes consumed below."""
    if not isinstance(value, dict):
        return None
    actor = value.get("actor")
    if (not isinstance(actor, dict)
            or not isinstance(value.get("scopes"), list)
            or not all(isinstance(item, str) for item in value["scopes"])
            or not isinstance(actor.get("scopes"), list)
            or not all(isinstance(item, str) for item in actor["scopes"])
            or not isinstance(value.get("features"), list)
            or not all(isinstance(item, str) for item in value["features"])):
        return None
    return value


def doctor(profiles: dict[str, Any], *, probe_models: bool = False, http_get=_get_json,
           run=subprocess.run) -> dict[str, Any]:
    root: Path = profiles["repository_root"]
    repo, instance, host = profiles["repository"], profiles["instance"], profiles["host"]
    checks: list[dict[str, str]] = []
    workchord_called = False
    model_invoked = False
    requested_raw = instance.get("requested_stages", [])
    requested_stages = set(requested_raw) if isinstance(requested_raw, list) and all(isinstance(x, str) for x in requested_raw) else set()
    requested_valid = isinstance(requested_raw, list) and bool(requested_stages) and all(isinstance(x, str) for x in requested_raw) and requested_stages.issubset(
        {"inspect", "plan", "execute", "verify", "publish", "merge", "deploy"})

    # Never guess a remote: it is an authorization boundary, not a convenience.
    try:
        remote_names = _git(root, "remote").splitlines()
        selected = repo.get("remote")
        allowed_url = repo.get("remote_url")
        if not selected or selected not in remote_names or not _safe_origin(allowed_url):
            _check("repository", "repository owner", False,
                   "set repository.remote and credential-free repository.remote_url to the authorized destination", checks)
        else:
            actual = _git(root, "remote", "get-url", selected)
            matches = actual == allowed_url
            _check("remote", "repository owner", matches,
                   "selected remote matches the authorized URL" if matches else "selected remote differs from authorized URL; repository owner must resolve", checks)
            base = repo.get("base_branch")
            if not isinstance(base, str) or not base:
                _check("base branch", "repository owner", False, "set repository.base_branch explicitly", checks)
            else:
                local = subprocess.run(["git", "-C", str(root), "show-ref", "--verify", "--quiet", f"refs/heads/{base}"], capture_output=True).returncode == 0
                tracking = subprocess.run(["git", "-C", str(root), "show-ref", "--verify", "--quiet", f"refs/remotes/{selected}/{base}"], capture_output=True).returncode == 0
                head = _git(root, "symbolic-ref", "--quiet", f"refs/remotes/{selected}/HEAD") if subprocess.run(["git", "-C", str(root), "symbolic-ref", "--quiet", f"refs/remotes/{selected}/HEAD"], capture_output=True).returncode == 0 else ""
                remote_default = head.rsplit("/", 1)[-1] if head else None
                okay = local or tracking
                detail = f"{base} available locally or as a remote tracking ref; remote default={remote_default or 'unresolved'}"
                _check("base branch", "repository owner", okay, detail if okay else f"{base} is absent; fetch the authorized remote or correct base_branch", checks)
                _check("remote default", "repository owner", bool(remote_default),
                       f"remote default branch is {remote_default}" if remote_default else "remote HEAD is unresolved; repository owner must configure and fetch its default branch", checks)
    except (ProfileError, OSError, subprocess.SubprocessError):
        _check("repository", "repository owner", False, "Git discovery failed; verify remote authorization and base branch", checks)

    for key in ("state_root", "evidence_root"):
        path = _path(host.get(key), root)
        _check(key.removesuffix("_root"), "host owner", path is not None,
               f"resolved relative to checkout: {path}" if path else f"configure host.{key} as a portable relative path", checks)
    for name, command in host.get("tools", {}).items() if isinstance(host.get("tools", {}), dict) else []:
        resolved = shutil.which(command) if isinstance(command, str) else None
        _check(f"tool:{name}", "host owner", resolved is not None,
               f"available at {resolved}" if resolved else f"configure an available executable for host.tools.{name}", checks)

    secret_refs = instance.get("secret_refs", {}) if isinstance(instance.get("secret_refs", {}), dict) else {}
    role_facts: dict[str, dict[str, Any]] = {}
    expected_api = "workchord-agent/v1"
    for role in ("worker", "reviewer"):
        config = instance.get(role, {})
        config = config if isinstance(config, dict) else {}
        origin = config.get("base_url", instance.get("base_url"))
        default_origin = instance.get("base_url")
        ref = config.get("secret_ref")
        env_name = secret_refs.get(ref) if isinstance(ref, str) else None
        key = os.environ.get(env_name, "") if isinstance(env_name, str) else ""
        expected_role = "worker" if role == "worker" else "verifier"
        required_scopes: set[str] = WORKER_ROLE_SCOPES if role == "worker" else REVIEWER_ROLE_SCOPES
        required_features = WORKER_ROLE_FEATURES if role == "worker" else REVIEWER_ROLE_FEATURES
        facts = None
        okay = False
        if not _service_origin(origin) or not _same_service_origin(origin, default_origin):
            reason = f"configure instance.{role}.base_url to the approved instance origin (HTTPS remotely or loopback HTTP); credentials cannot be sent to another origin; owner: instance operator"
        elif not isinstance(env_name, str) or not key:
            reason = f"configure instance.{role}.secret_ref and its environment variable; owner: credential administrator"
        else:
            try:
                workchord_called = True
                facts = http_get(origin, "/agent/capabilities", key)
                # Retain only a capability record with the shapes consumed by
                # later checks. A malformed actor/list is unknown evidence,
                # never an exception or partial authorization.
                facts = _capability_object(facts)
                if facts is None:
                    role_facts[role] = {}
                    raise ProfileError("capabilities shape is invalid")
                role_facts[role] = facts
                actor = facts["actor"]
                top_scopes, actor_scopes = facts.get("scopes"), actor.get("scopes") if isinstance(actor, dict) else None
                live_features = facts.get("features")
                okay = (facts.get("api_contract") == expected_api and isinstance(actor, dict)
                        and actor.get("enabled") is True and actor.get("lifecycle_state") == "active"
                        and actor.get("role") == expected_role
                        and isinstance(top_scopes, list) and all(isinstance(x, str) for x in top_scopes)
                        and isinstance(actor_scopes, list) and all(isinstance(x, str) for x in actor_scopes)
                        and isinstance(live_features, list) and all(isinstance(x, str) for x in live_features)
                        and required_scopes.issubset(set(top_scopes))
                        and required_scopes.issubset(set(actor_scopes))
                        and required_features.issubset(set(live_features))
                        and isinstance(facts.get("server_version"), str))
                if config.get("profile_id") is not None:
                    okay = okay and actor.get("profile_id") == config["profile_id"]
                if config.get("actor_id") is not None:
                    okay = okay and actor.get("id") == config["actor_id"]
                reason = (f"authenticated {expected_role} actor and {expected_api} verified" if okay else
                          f"live actor/contract/scope/feature/profile mismatch; owner: WorkChord administrator (required {expected_role}, scopes={','.join(sorted(required_scopes))})")
            except (ProfileError, OSError, ValueError) as exc:
                okay = False
                reason = f"capabilities unavailable or invalid ({type(exc).__name__}); owner: instance operator"
        stage_relevant = bool(requested_stages & ({"inspect", "execute"} if role == "worker" else {"verify"}))
        _diagnostic(f"capabilities:{role}", "instance operator",
                    "ready" if okay else "blocked" if stage_relevant else "diagnostic", reason, checks)

    # The roster is an authenticated PM-only surface. Never infer reviewer
    # eligibility from prose or the reviewer's own self-report alone.
    pm_cfg = instance.get("routing_reader", {}) if isinstance(instance.get("routing_reader", {}), dict) else {}
    pm_env = secret_refs.get(pm_cfg.get("secret_ref"))
    pm_key = os.environ.get(pm_env, "") if isinstance(pm_env, str) else ""
    reviewer_caps = role_facts.get("reviewer", {})
    reviewer = reviewer_caps.get("actor", {}) if isinstance(reviewer_caps, dict) else {}
    reviewer = reviewer if isinstance(reviewer, dict) else {}
    # Eligibility is positive evidence from both the role capability read and
    # the PM-only roster. An unobserved roster must never inherit readiness.
    reviewer_actor_ready = (reviewer.get("role") == "verifier" and reviewer.get("enabled") is True
                            and reviewer.get("lifecycle_state") == "active")
    reviewer_ready = False
    models = host.get("models", {}) if isinstance(host.get("models", {}), dict) else {}
    reviewer_model = models.get("reviewer", {}) if isinstance(models.get("reviewer", {}), dict) else {}
    reviewer_model_key, reviewer_model_alias = reviewer_model.get("catalog_key"), reviewer_model.get("alias")
    roster: list[Any] = []
    pm_origin = pm_cfg.get("base_url", instance.get("base_url"))
    pm_origin_allowed = _service_origin(pm_origin) and _same_service_origin(pm_origin, instance.get("base_url"))
    roster_observed = False
    if pm_key and pm_origin_allowed:
        try:
            workchord_called = True
            response = http_get(pm_origin, "/agent/actors", pm_key)
            roster_observed = isinstance(response, list)
            roster = response if roster_observed else []
            if roster_observed:
                roster_reviewer = next((row for row in roster if isinstance(row, dict)
                                        and row.get("id") == reviewer.get("id")), None)
                profile = roster_reviewer.get("profile") if isinstance(roster_reviewer, dict) else None
                binding_ready = (_binding(roster_reviewer, reviewer_model_key, reviewer_model_alias)
                                 if isinstance(reviewer_model_key, str) and isinstance(reviewer_model_alias, str)
                                 else False)
                reviewer_ready = (reviewer_actor_ready and isinstance(roster_reviewer, dict)
                                  and roster_reviewer.get("enabled") is True
                                  and roster_reviewer.get("lifecycle_state") == "active"
                                  and roster_reviewer.get("role") == "verifier"
                                  and isinstance(profile, dict)
                                  and profile.get("id") == reviewer.get("profile_id")
                                  and profile.get("automation_enabled") is True
                                  and isinstance(profile.get("assignment_modes"), list)
                                  and "verification" in profile["assignment_modes"]
                                  and binding_ready)
            else:
                reviewer_ready = False
        except (ProfileError, OSError, ValueError):
            reviewer_ready = False
            roster_observed = False
    _diagnostic("reviewer routing eligibility", "WorkChord administrator",
           "ready" if reviewer_ready else "blocked" if "verify" in requested_stages else "diagnostic",
           "reviewer is active and eligible in live secret-free actor roster" if reviewer_ready else
            ("PM roster was unobserved or invalid; verify routing_reader access and the live reviewer profile" if not roster_observed else
            "live roster lacks an enabled reviewer with the matching profile, verification assignment mode, and configured model binding"), checks)

    caps = role_facts.get("worker", {})
    model_route = caps.get("model_aware_routing", {})
    route_mode = model_route.get("effective_mode") if isinstance(model_route, dict) else None
    features = caps.get("features", [])
    route_advertised = (isinstance(model_route, dict) and model_route.get("feature_advertised") is True
                        and isinstance(features, list) and "model-aware-routing-v1" in features)
    rework_cfg = instance.get("rework_route", {})
    route_configured = (reviewer_ready and isinstance(rework_cfg, dict)
                    and rework_cfg.get("reviewer_profile_id") == reviewer.get("profile_id")
                    and rework_cfg.get("owner"))
    rework_feature = "typed-rework-recovery" in features
    preview_available = route_advertised and route_mode in {"shadow", "enforced"}
    rework_ready = bool(route_configured and rework_feature and route_advertised and route_mode in {"shadow", "enforced"})
    if route_mode == "off":
        rework_reason = "preview and model-aware rework are unavailable in effective Off; same-worker supervised rework can use the supported PM handoff. Owner: WorkChord administrator."
    elif route_mode == "shadow":
        rework_reason = ("Shadow is effective but its model-aware feature flag is not advertised; preview and automatic dispatch are unavailable. Owner: WorkChord administrator."
                         if not preview_available else
                         "preview and observability are available; automatic model-aware dispatch is held in Shadow. Compatible supervised rework requires the PM's explicit assignment and remains available when the live reviewer, typed-rework feature and configured route are verified. Owner: PM for each supervised assignment; WorkChord administrator for dispatch mode."
                         if rework_ready else "Shadow allows preview and observability only; the compatible supervised route is not fully verified, and automatic dispatch remains held. Owner: WorkChord administrator and PM.")
    elif route_mode == "enforced":
        rework_reason = ("enforced mode is effective but its model-aware feature flag is not advertised; dispatch is unavailable. Owner: WorkChord administrator."
                         if not preview_available else
                         "enforced model-aware dispatch is available; compatible supervised operations still require explicit PM assignment."
                         if rework_ready else "Enforced mode is live, but reviewer, feature, or route configuration is unverified. Owner: WorkChord administrator.")
    else:
        rework_reason = f"effective routing mode is unobserved or invalid ({route_mode or 'unknown'}); no rework capability is inferred. Owner: WorkChord administrator."
    _diagnostic("rework route", "WorkChord administrator", "ready" if rework_ready else "diagnostic",
                rework_reason, checks)

    # Stage authorization is the intersection of all declared profile scopes
    # and the authenticated WorkChord role capabilities. TOML cannot authorize
    # publication, merge, or deployment; those need a separately governed
    # approval reference whose state this read-only command cannot verify.
    profile_stages = []
    for label, profile in (("repository", repo), ("instance", instance), ("host", host)):
        stages = profile.get("authorized_stages")
        if not isinstance(stages, list) or not all(isinstance(item, str) for item in stages):
            profile_stages = None
            break
        profile_stages.append(set(stages))
    _check("requested stages", "instance profile owner", requested_valid,
           "instance.requested_stages is an explicit supported stage list" if requested_valid else
           "configure instance.requested_stages as a list of supported stage names", checks)

    # Planning is a PM write operation. Authenticate its distinct principal
    # only when planning is requested; a worker's assignment read is not plan authority.
    pm_facts = None
    if "plan" in requested_stages:
        plan_cfg = instance.get("planning_principal", {})
        plan_cfg = plan_cfg if isinstance(plan_cfg, dict) else {}
        plan_ref = plan_cfg.get("secret_ref")
        plan_env = secret_refs.get(plan_ref) if isinstance(plan_ref, str) else None
        plan_key = os.environ.get(plan_env, "") if isinstance(plan_env, str) else ""
        plan_origin = plan_cfg.get("base_url", instance.get("base_url"))
        if plan_key and _service_origin(plan_origin) and _same_service_origin(plan_origin, instance.get("base_url")):
            try:
                workchord_called = True
                response = http_get(plan_origin, "/agent/capabilities", plan_key)
                pm_facts = _capability_object(response)
            except (ProfileError, OSError, ValueError):
                pm_facts = None
    stage_requirements = {
        "inspect": ("worker", tuple(sorted(WORKER_ROLE_SCOPES)), tuple(sorted(WORKER_ROLE_FEATURES))),
        "plan": ("planning_principal", ("planning:write",), tuple(sorted(PLANNING_FEATURES))),
        "execute": ("worker", tuple(sorted(WORKER_ROLE_SCOPES)), tuple(sorted(WORKER_ROLE_FEATURES))),
        "verify": ("reviewer", tuple(sorted(REVIEWER_ROLE_SCOPES)), tuple(sorted(REVIEWER_ROLE_FEATURES))),
    }
    stage_results = []
    for stage, (role_name, required_scopes, required_features) in stage_requirements.items():
        allowed = profile_stages is not None and bool(profile_stages) and all(stage in group for group in profile_stages)
        requested = stage in requested_stages
        stage_caps = (pm_facts or {}) if role_name == "planning_principal" else role_facts.get(role_name, {})
        stage_actor = stage_caps.get("actor", {}) if isinstance(stage_caps, dict) else {}
        top_scopes = stage_caps.get("scopes") if isinstance(stage_caps, dict) else None
        actor_scopes = stage_actor.get("scopes") if isinstance(stage_actor, dict) else None
        stage_scopes = (set(top_scopes) & set(actor_scopes)
                        if isinstance(top_scopes, list) and all(isinstance(item, str) for item in top_scopes)
                        and isinstance(actor_scopes, list) and all(isinstance(item, str) for item in actor_scopes)
                        else set())
        raw_features = stage_caps.get("features") if isinstance(stage_caps, dict) else None
        stage_features = set(raw_features) if isinstance(raw_features, list) and all(isinstance(item, str) for item in raw_features) else set()
        stage_contract_ok = (stage == "plan" and stage_caps.get("api_contract") == expected_api
                             and isinstance(stage_caps.get("server_version"), str)) if stage == "plan" else True
        if stage == "plan":
            plan_cfg = instance.get("planning_principal", {})
            plan_cfg = plan_cfg if isinstance(plan_cfg, dict) else {}
            stage_contract_ok = (stage_contract_ok and isinstance(stage_caps.get("features"), list)
                                 and all(isinstance(feature, str) for feature in stage_caps.get("features", []))
                                 and stage_actor.get("profile_id") == plan_cfg.get("profile_id")
                                 and plan_cfg.get("profile_id") is not None
                                 and (plan_cfg.get("actor_id") is None or stage_actor.get("id") == plan_cfg.get("actor_id")))
        feature_ok = set(required_features).issubset(stage_features)
        scope_ok = set(required_scopes).issubset(stage_scopes)
        role_ok = (stage_actor.get("role") == "pm" and stage_actor.get("enabled") is True
                   and stage_actor.get("lifecycle_state") == "active") if stage == "plan" else True
        if stage == "execute":
            role_ok = (stage_actor.get("role") == "worker" and stage_actor.get("enabled") is True
                       and stage_actor.get("lifecycle_state") == "active"
                       and stage_actor.get("work_policy") == "assigned_only"
                       and stage_actor.get("max_parallel_work") == 1)
        if not requested:
            status = "not_requested"
            reason = "stage is outside the explicitly requested stopping point"
            stage_owner = "profile owner"
        elif stage in {"publish", "merge", "deploy"}:
            status = "blocked"
            reason = "requested external operation authority cannot be verified here; TOML declarations cannot grant it"
            stage_owner = "coordinator / external stage approver"
        elif not allowed:
            reason = "stage is not authorized in every repository, instance, and host profile; owner: repository/instance/host profile owner"
            stage_owner = "repository/instance/host profile owner"
            status = "blocked"
        elif not role_ok or not scope_ok or not feature_ok or not stage_contract_ok:
            missing_scopes = sorted(set(required_scopes) - stage_scopes)
            missing_features = sorted(set(required_features) - stage_features)
            problems = []
            if not role_ok:
                problems.append("actor role/status does not match the required role")
            if not stage_contract_ok:
                problems.append("API contract, server version, or configured profile/actor identity is unverified")
            if missing_scopes:
                problems.append(f"missing scopes: {','.join(missing_scopes)}")
            if missing_features:
                problems.append(f"missing features: {','.join(missing_features)}")
            reason = f"live {role_name} capabilities {('; '.join(problems))}; owner: WorkChord administrator"
            stage_owner = "WorkChord administrator"
            status = "blocked"
        elif stage == "verify" and not reviewer_ready:
            reason = "PM roster did not positively confirm an eligible verifier; verifier needs verification:read and verification:write; owner: PM and WorkChord administrator"
            stage_owner = "PM and WorkChord administrator"
            status = "blocked"
        else:
            reason = "configured in all profile scopes and confirmed by live role capabilities"
            stage_owner = "PM" if stage in {"verify", "plan"} else "WorkChord administrator"
            status = "ready"
        stage_results.append({"stage": stage, "status": status, "owner": stage_owner, "reason": reason})
    for stage in ("publish", "merge", "deploy"):
        requested = stage in requested_stages
        status = "blocked" if requested else "not_requested"
        reason = ("requested external operation authority cannot be verified here; TOML declarations cannot grant it"
                  if requested else "stage is outside the explicitly requested stopping point")
        stage_results.append({"stage": stage, "status": status, "owner": "coordinator / external stage approver", "reason": reason})
    checks.extend({"check": f"stage:{row['stage']}", "owner": row["owner"], "status": row["status"], "reason": row["reason"]} for row in stage_results)

    runtime = host.get("runtime", {}) if isinstance(host.get("runtime", {}), dict) else {}
    for name, config in runtime.items():
        argv = config.get("argv") if isinstance(config, dict) else None
        executable = argv[0] if isinstance(argv, list) and argv else None
        okay = isinstance(executable, str) and shutil.which(executable) is not None
        _check(f"runtime:{name}", "host owner", okay,
               "configured runtime executable is available" if okay else f"configure host.runtime.{name}.argv with an installed harness", checks)
    arch = host.get("architecture")
    actual_arch = os.uname().machine if hasattr(os, "uname") else "unknown"
    _check("architecture", "host owner", arch in {actual_arch, "any"},
           f"host={actual_arch}; configured requirement={arch or 'missing'}", checks)

    for role in ("worker", "reviewer"):
        model = models.get(role, {})
        model = model if isinstance(model, dict) else {}
        role_config = instance.get(role, {}) if isinstance(instance.get(role, {}), dict) else {}
        facts = role_facts.get(role, {})
        actor = facts.get("actor", {}) if isinstance(facts, dict) else {}
        key = model.get("catalog_key")
        alias = model.get("alias")
        roster_actor = next((row for row in roster if isinstance(row, dict)
                             and row.get("id") == actor.get("id")), {})
        binding_ok = _binding(roster_actor, key, alias) if isinstance(key, str) and isinstance(alias, str) else False
        observed = False
        reason = ""
        if not binding_ok:
            reason = f"live actor has no enabled binding for configured catalog_key/alias; owner: WorkChord administrator"
        elif not probe_models:
            reason = "configuration and live binding verified; runtime availability remains unobserved; rerun with --probe-models"
        else:
            argv = model.get("probe_argv")
            timeout = model.get("timeout_seconds", 20)
            if not isinstance(argv, list) or not argv or not all(isinstance(part, str) for part in argv) or not isinstance(timeout, int) or not 1 <= timeout <= 60:
                reason = f"configure a bounded probe_argv (1-60 seconds) through the intended {role} harness"
            elif not any("{prompt}" in part for part in argv) or not any("{model_alias}" in part for part in argv):
                reason = "probe_argv must pass both {prompt} and {model_alias} to the intended harness"
            else:
                model_alias = alias
                nonce = "WORKCHORD_PROBE_" + os.urandom(24).hex()
                prompt = f"Return exactly {nonce} and no other text."
                expanded = [part.replace("{prompt}", prompt).replace("{model_alias}", alias) for part in argv]
                try:
                    model_invoked = True
                    secret_env_names = {value for value in secret_refs.values() if isinstance(value, str)}
                    runtime_env = {name: os.environ[name] for name in
                                   ("PATH", "HOME", "TMPDIR", "TMP", "TEMP", "XDG_CONFIG_HOME", "CODEX_HOME")
                                   if name in os.environ and name not in secret_env_names}
                    runtime_env["WORKCHORD_MODEL_ALIAS"] = alias
                    result = run(expanded, capture_output=True, text=True, timeout=timeout, check=False,
                                 env=runtime_env)
                    try:
                        output = json.loads(result.stdout)
                    except (json.JSONDecodeError, TypeError):
                        output = None
                    observed = (result.returncode == 0 and isinstance(output, dict)
                                and output.get("model_alias") == alias
                                and output.get("text") == nonce)
                    reason = (f"bounded {role} invocation returned exact nonce from configured alias {alias}; output is structured and alias-bound"
                              if observed else f"bounded invocation did not prove exact alias and nonce; owner: runtime operator (exit={getattr(result, 'returncode', 'unknown')})")
                except (OSError, subprocess.SubprocessError, ValueError):
                    reason = "bounded invocation failed; owner: runtime operator; inspect local credential-safe runtime logs"
        role_relevant = bool(requested_stages & ({"inspect", "execute"} if role == "worker" else {"verify"}))
        _diagnostic(f"model binding:{role}", "WorkChord administrator",
                    "ready" if binding_ok else "blocked" if role_relevant else "diagnostic",
                    "live capability actor binding matches configured catalog key and alias" if binding_ok else reason, checks)
        _diagnostic(f"model invocation:{role}", "runtime operator",
                    "ready" if observed else "blocked" if role_relevant else "diagnostic",
                    reason if probe_models or not binding_ok else "not invoked; live binding is configuration evidence only", checks)

    for hook, config in (repo.get("hooks", {}) if isinstance(repo.get("hooks", {}), dict) else {}).items():
        from app.cli.iteration_hooks import Hold, hook_dependencies
        try:
            hook_dependencies(hook, config)
        except (Hold, TypeError, ValueError) as exc:
            _check(f"hook:{hook}", "repository owner", False, str(exc), checks)
        else:
            _check(f"hook:{hook}", "repository owner", True, "declared local hook contract", checks)
    return {"repository": str(root), "interfaces": {"workchord": (
                "live HTTP GET attempted" if workchord_called and http_get is _get_json else
                "injected test transport; not live" if workchord_called else "not called"),
            "model_runtime": ("mock model harness behind bounded subprocess adapter" if model_invoked and
                              any(isinstance(value, dict) and value.get("harness") == "fixture" for value in
                                  (host.get("models", {}) or {}).values()) else
                              "configured subprocess invocation; model provider result is self-reported" if model_invoked else
                              "not invoked")},
            "profiles": {"repository": profiles["repository_file"],
            "instance": str(profiles.get("instance_file") or "unconfigured"),
            "host": str(profiles.get("host_file") or "unconfigured")},
            "stages": stage_results, "checks": checks,
            "requested_stages": sorted(requested_stages),
            "ready": bool(checks) and all(item["status"] != "blocked" for item in checks)}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("doctor", help="inspect repository, live WorkChord and host profiles")
    add_doctor_arguments(check)
    return parser


def add_doctor_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the shared doctor options to each supported command surface."""
    parser.add_argument("--repository", type=Path, default=Path.cwd())
    parser.add_argument("--instance-profile", type=Path)
    parser.add_argument("--host-profile", type=Path)
    parser.add_argument("--probe-models", action="store_true", help="invoke configured role-bound harness probes")
    parser.add_argument("--format", choices=("text", "json"), default="text")


def main(argv: list[str] | None = None, *, http_get=_get_json, run=subprocess.run) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = doctor(load_profiles(args.repository, args.instance_profile, args.host_profile),
                        probe_models=args.probe_models, http_get=http_get, run=run)
    except ProfileError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(f"Iteration profile doctor: {'READY' if result['ready'] else 'NEEDS CONFIGURATION'}")
        for item in result["checks"]:
            print(f"{item['status'].upper():7} {item['check']} ({item['owner']}): {item['reason']}")
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
