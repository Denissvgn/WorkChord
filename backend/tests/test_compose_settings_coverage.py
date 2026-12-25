"""Every backend setting reaches the container in each Compose combination, or is left out on purpose.

The Compose files list the backend environment by hand, so a new field in
``app.config.Settings`` is easy to forget. These tests merge each supported
combination of Compose files the way Compose does, normalise the backend
environment and compare it with the Settings fields. A setting that is not
passed must be on the allow-list below with the reason it is left out.

The self-hosted acceptance script rewrites its environment file on every run,
so a value an operator adds there survives only if the script writes it back.
The last tests check that every variable the script's services read is
written by the script or allow-listed with a reason.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from typing import Any

from pydantic import AliasChoices, AliasPath
import pytest
import yaml

from app.config import Settings
from app.services.system_settings_service import SETTING_DEFINITIONS


ROOT = Path(__file__).resolve().parents[2]
ACCEPTANCE_SCRIPT = "scripts/server/accept_self_hosted.sh"

DEVELOPMENT = "development"
REHEARSAL = "rehearsal"
SERVER = "self-hosted server"
SERVER_WITH_OVERLAYS = "self-hosted server with credential sink and sign-in"
PRODUCTION = "production"

# Every supported way of starting the backend, in Compose file order.
COMBINATIONS: dict[str, tuple[str, ...]] = {
    DEVELOPMENT: ("docker-compose.yml",),
    REHEARSAL: ("docker-compose.yml", "docker-compose.rehearsal.yml"),
    SERVER: ("docker-compose.yml", "docker-compose.server.yml"),
    SERVER_WITH_OVERLAYS: (
        "docker-compose.yml",
        "docker-compose.server.yml",
        "docker-compose.credential-sink.yml",
        "docker-compose.dex.yml",
    ),
    PRODUCTION: ("docker-compose.prod.yml",),
}
SERVER_COMBINATIONS = (SERVER, SERVER_WITH_OVERLAYS)

ALL = frozenset(COMBINATIONS)
LOCAL_STACKS = frozenset({DEVELOPMENT, REHEARSAL, SERVER, SERVER_WITH_OVERLAYS})
DEVELOPMENT_STACKS = frozenset({DEVELOPMENT, REHEARSAL})

# Shared reasons. RUNTIME_SETTING is checked against the runtime settings catalog.
RUNTIME_SETTING = (
    "Runtime setting: a workspace admin sets it under Settings and the server stores it "
    "in the database; the environment value is only a fallback."
)
DATABASE_TUNING = (
    "Database tuning with validated defaults that every topology uses; change it in an "
    "override file only after load testing."
)
SKILL_BUNDLE_LIMIT = (
    "Skill bundle upload limit with a validated default; no deployment needs another bound."
)
DEVELOPMENT_MCP = (
    "The development stack is served on loopback, which the built-in MCP host and origin "
    "allow-lists cover; the server and production files set exact values."
)
PLAIN_DATABASE_TLS = (
    "PostgreSQL runs on the private Compose network with DATABASE_SSL_MODE=disable, so "
    "there is no database certificate to pass."
)


@dataclass(frozen=True)
class Omission:
    """A setting deliberately not passed to the backend in some combinations."""

    reason: str
    combinations: frozenset[str] = ALL


# Settings the backend service deliberately does not receive.
NOT_PASSED: dict[str, Omission] = {
    "APP_UI_LANGUAGE": Omission(RUNTIME_SETTING),
    "AI_LANGUAGE_MODE": Omission(RUNTIME_SETTING),
    **{
        name: Omission(RUNTIME_SETTING, LOCAL_STACKS)
        for name in (
            "LLM_PROVIDER",
            "LLM_API_KEY",
            "LLM_API_URL",
            "LLM_MODEL",
            "LLM_TEMPERATURE",
            "LLM_MAX_OUTPUT_TOKENS",
            "GITHUB_API_URL",
            "GITHUB_TOKEN",
            "GITHUB_ANONYMOUS_READS",
            "GITHUB_REQUEST_TIMEOUT_SECONDS",
            "GITHUB_WEBHOOK_SECRET",
            "GITHUB_WEBHOOK_CREATE_TRIAGE_FOR_UNMATCHED",
            "WEB_INTAKE_TOKEN",
            "WEB_INTAKE_RATE_LIMIT_PER_MINUTE",
        )
    },
    **{
        name: Omission(DATABASE_TUNING)
        for name in (
            "DATABASE_POOL_TIMEOUT_SECONDS",
            "DATABASE_POOL_RECYCLE_SECONDS",
            "DATABASE_POOL_PRE_PING",
            "DATABASE_CONNECT_TIMEOUT_SECONDS",
            "DATABASE_STATEMENT_TIMEOUT_MS",
            "DATABASE_LOCK_TIMEOUT_MS",
            "DATABASE_READINESS_TIMEOUT_SECONDS",
            "DATABASE_SLOW_QUERY_THRESHOLD_MS",
        )
    },
    "DATABASE_POOL_SIZE": Omission(
        "Each web process on a single host uses the default pool (15 plus 5 overflow), which "
        "is exactly the approved web budget; production sizes its replicas explicitly.",
        LOCAL_STACKS,
    ),
    "DATABASE_MAX_OVERFLOW": Omission(
        "Each web process on a single host uses the default overflow (5), which with the "
        "default pool is exactly the approved web budget; production sets it explicitly.",
        LOCAL_STACKS,
    ),
    "DATABASE_APPLICATION_NAME": Omission(
        "On a single host the default name 'workchord' identifies the connections; production "
        "names each process because several share one database server.",
        LOCAL_STACKS,
    ),
    "DATABASE_SESSION_ROLE": Omission(
        "The development database connects as its owner; only the server and production "
        "layouts split owner and runtime roles.",
        DEVELOPMENT_STACKS,
    ),
    "DATABASE_SSL_ROOT_CERT": Omission(PLAIN_DATABASE_TLS, LOCAL_STACKS),
    "DATABASE_SSL_CERT": Omission(PLAIN_DATABASE_TLS, LOCAL_STACKS),
    "DATABASE_SSL_KEY": Omission(PLAIN_DATABASE_TLS, LOCAL_STACKS),
    **{
        name: Omission(SKILL_BUNDLE_LIMIT)
        for name in (
            "AGENT_SKILL_BUNDLE_MAX_ARTIFACTS",
            "AGENT_SKILL_BUNDLE_MAX_ARTIFACT_BYTES",
            "AGENT_SKILL_BUNDLE_MAX_TOTAL_BYTES",
            "AGENT_SKILL_BUNDLE_MAX_METADATA_BYTES",
            "AGENT_SKILL_BUNDLE_MAX_FILE_BYTES",
        )
    },
    "AGENT_TEAM_CREDENTIAL_SINK_DIR": Omission(
        "A path inside the container is only useful with its bind mount: layer "
        "docker-compose.credential-sink.yml, which sets the path and mounts "
        "WORKCHORD_CREDENTIAL_SINK_HOST_DIR together.",
        frozenset({PRODUCTION}),
    ),
    **{
        name: Omission(DEVELOPMENT_MCP, DEVELOPMENT_STACKS)
        for name in (
            "MCP_DNS_REBINDING_PROTECTION",
            "MCP_ALLOWED_HOSTS",
            "MCP_ALLOWED_ORIGINS",
            "MCP_UNSAFE_ALLOW_PUBLIC_BINDING",
        )
    },
    "MCP_HTTP_HOST": Omission(
        "Bind address of the standalone MCP runner only; in the containers MCP is mounted "
        "in the backend application, which uvicorn binds to 0.0.0.0:8001."
    ),
    "OIDC_ALLOW_HTTP_LOOPBACK": Omission(
        "Admits a plain-HTTP loopback identity provider for local sign-in tests only; a "
        "deployment uses an HTTPS issuer, and production ignores the switch."
    ),
    "SESSION_COOKIE_NAME": Omission(
        "No deployment needs another cookie name, and changing it signs every browser out."
    ),
    "WORKCHORD_DEMO_MODE": Omission(
        "Only the disposable demo workspace (scripts/demo) sets it; production refuses it."
    ),
}

# Backend environment variables that are not Settings fields.
NOT_SETTINGS: dict[str, str] = {
    "SSL_CERT_FILE": (
        "Read by Python's TLS stack: the sign-in overlay points it at a bundle that trusts "
        "the private identity provider's certificate."
    ),
}

# Variables the acceptance script's services read but the script does not write
# to its environment file, so they last for one run only.
MAINTENANCE_WINDOW = (
    "A maintenance window is given in the operator's shell for one run; keeping it in "
    "server.env would start the next deployment fenced."
)
NOT_KEPT_BY_ACCEPTANCE_SCRIPT: dict[str, str] = {
    "MAINTENANCE_MODE": MAINTENANCE_WINDOW,
    "MAINTENANCE_REVISION": MAINTENANCE_WINDOW,
    "MAINTENANCE_REPLICA_ID": MAINTENANCE_WINDOW,
    "MAINTENANCE_RETRY_AFTER_SECONDS": MAINTENANCE_WINDOW,
    "MAINTENANCE_VALIDATION_ALLOWLIST": MAINTENANCE_WINDOW,
    "WORKCHORD_ADMIN_STEP_UP_ENABLED": (
        "Recovery switch for an identity-provider outage; it is read from the operator's "
        "shell for that run so that it never stays off by accident."
    ),
    "AGENT_TEAM_CREDENTIAL_SINK_DIR": (
        "The script sets the container path through docker-compose.credential-sink.yml "
        "when WORKCHORD_CREDENTIAL_SINK_HOST_DIR is set, and keeps that host directory."
    ),
    **{
        name: RUNTIME_SETTING
        for name in (
            "NOTIFICATIONS_ENABLED",
            "SMTP_HOST",
            "SMTP_PORT",
            "SMTP_USER",
            "SMTP_PASSWORD",
            "SMTP_FROM_EMAIL",
            "SMTP_USE_TLS",
        )
    },
}

INTERPOLATION = re.compile(r"(?<!\$)\$\{?([A-Za-z_][A-Za-z0-9_]*)")


def _load(filename: str) -> dict[str, Any]:
    return yaml.safe_load((ROOT / filename).read_text(encoding="utf-8"))


def _scalar(value: Any) -> str | None:
    if value is None or isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _environment(definition: Any) -> dict[str, str | None]:
    """Normalise a service's list or mapping environment to a mapping."""
    if not definition:
        return {}
    if isinstance(definition, list):
        pairs = (entry.split("=", 1) if "=" in entry else (entry, None) for entry in definition)
        return {name: value for name, value in pairs}
    return {name: _scalar(value) for name, value in definition.items()}


def _merged_environment(filenames: tuple[str, ...], service: str) -> dict[str, str | None]:
    """Merge one service's environment across overlays, by variable name as Compose does."""
    merged: dict[str, str | None] = {}
    for filename in filenames:
        definition = _load(filename).get("services", {}).get(service)
        if definition:
            merged.update(_environment(definition.get("environment")))
    return merged


def _setting_names() -> dict[str, frozenset[str]]:
    """Map each Settings field to the environment names that set it."""
    prefix = (Settings.model_config.get("env_prefix") or "").upper()
    names: dict[str, frozenset[str]] = {}
    for field_name, field in Settings.model_fields.items():
        alias = field.validation_alias or field.alias
        if alias is None:
            accepted = {prefix + field_name.upper()}
        elif isinstance(alias, str):
            accepted = {alias.upper()}
        else:
            choices = alias.choices if isinstance(alias, AliasChoices) else [alias]
            accepted = {
                (choice if isinstance(choice, str) else str(choice.path[0])).upper()
                for choice in choices
                if isinstance(choice, (str, AliasPath))
            }
        names[(prefix + field_name).upper()] = frozenset(accepted)
    return names


def _runtime_setting_names() -> set[str]:
    return {definition.env_attr.upper() for definition in SETTING_DEFINITIONS.values()}


def test_combinations_cover_every_compose_file_that_runs_the_backend() -> None:
    files_with_backend = {
        path.name
        for path in ROOT.glob("docker-compose*.yml")
        if "backend" in (_load(path.name).get("services") or {})
    }
    covered = {filename for filenames in COMBINATIONS.values() for filename in filenames}
    assert files_with_backend <= covered, (
        "Add these Compose files to a combination: " + ", ".join(sorted(files_with_backend - covered))
    )


@pytest.mark.parametrize("combination", list(COMBINATIONS))
def test_every_setting_is_passed_to_the_backend_or_allow_listed(combination: str) -> None:
    environment = _merged_environment(COMBINATIONS[combination], "backend")
    missing = sorted(
        setting
        for setting, accepted in _setting_names().items()
        if not accepted & environment.keys()
        and combination not in NOT_PASSED.get(setting, Omission("", frozenset())).combinations
    )
    assert not missing, (
        f"The {combination} backend ({' + '.join(COMBINATIONS[combination])}) does not receive "
        f"these settings: {', '.join(missing)}. Pass each one in the Compose environment, or add "
        "it to NOT_PASSED with the reason it is left out."
    )


@pytest.mark.parametrize("combination", list(COMBINATIONS))
def test_backend_receives_no_unknown_variables(combination: str) -> None:
    known = {name for accepted in _setting_names().values() for name in accepted} | NOT_SETTINGS.keys()
    unknown = sorted(set(_merged_environment(COMBINATIONS[combination], "backend")) - known)
    assert not unknown, (
        f"The {combination} backend receives variables that no setting reads: {', '.join(unknown)}"
    )


def test_allow_list_entries_have_reasons_and_are_still_needed() -> None:
    settings = _setting_names()
    unknown = sorted(set(NOT_PASSED) - settings.keys())
    assert not unknown, f"NOT_PASSED names settings that do not exist: {', '.join(unknown)}"
    for setting, omission in NOT_PASSED.items():
        assert omission.reason.strip(), f"{setting} needs a reason"
        assert omission.combinations, f"{setting} names no combination"
        assert omission.combinations <= ALL, f"{setting} names an unknown combination"
        stale = sorted(
            combination
            for combination in omission.combinations
            if settings[setting] & _merged_environment(COMBINATIONS[combination], "backend").keys()
        )
        assert not stale, f"{setting} is passed in {', '.join(stale)}: drop it from NOT_PASSED there"
    for name, reason in {**NOT_SETTINGS, **NOT_KEPT_BY_ACCEPTANCE_SCRIPT}.items():
        assert reason.strip(), f"{name} needs a reason"


def test_runtime_setting_reason_names_only_runtime_settings() -> None:
    claimed = {name for name, omission in NOT_PASSED.items() if omission.reason == RUNTIME_SETTING}
    claimed |= {name for name, reason in NOT_KEPT_BY_ACCEPTANCE_SCRIPT.items() if reason == RUNTIME_SETTING}
    not_runtime = sorted(claimed - _runtime_setting_names())
    assert not not_runtime, f"Not runtime settings: {', '.join(not_runtime)}"


def _acceptance_script() -> str:
    return (ROOT / ACCEPTANCE_SCRIPT).read_text(encoding="utf-8")


def _names_kept_by_acceptance_script() -> set[str]:
    script = _acceptance_script()
    written = set(re.findall(r"""printf ['"]([A-Z][A-Z0-9_]*)=""", script))
    carried = re.findall(r'^carried_setting_names="([^"]*)"', script, re.MULTILINE)
    assert carried, "carried_setting_names is missing from the acceptance script"
    names = {name for assignment in carried for name in assignment.split()}
    return written | (names - {"$carried_setting_names"})


def _services_started_by_acceptance_script(services: set[str]) -> set[str]:
    script = _acceptance_script().replace("\\\n", " ")
    started: set[str] = set()
    for line in script.splitlines():
        if re.match(r"\s*compose\s+(up|run)\b", line):
            started |= set(line.split()) & services
            if "$identity_services" in line:
                started.add("dex")
    return started


def _interpolations(value: Any) -> set[str]:
    if isinstance(value, str):
        return set(INTERPOLATION.findall(value))
    if isinstance(value, dict):
        return {name for item in value.values() for name in _interpolations(item)}
    if isinstance(value, list):
        return {name for item in value for name in _interpolations(item)}
    return set()


def _variables_read_by_services(filenames: tuple[str, ...], services: set[str]) -> set[str]:
    names: set[str] = set()
    for service in services:
        for filename in filenames:
            definition = _load(filename).get("services", {}).get(service) or {}
            names |= _interpolations({key: value for key, value in definition.items() if key != "environment"})
        names |= _interpolations(list(_merged_environment(filenames, service).values()))
    return names


def test_acceptance_script_keeps_every_variable_its_services_read() -> None:
    lost: set[str] = set()
    kept = _names_kept_by_acceptance_script()
    for combination in SERVER_COMBINATIONS:
        filenames = COMBINATIONS[combination]
        services = {name for filename in filenames for name in (_load(filename).get("services") or {})}
        started = _services_started_by_acceptance_script(services)
        assert {"backend", "delivery-worker", "migration", "autonomy-acceptance"} <= started
        lost |= _variables_read_by_services(filenames, started) - kept
    unexplained = sorted(lost - NOT_KEPT_BY_ACCEPTANCE_SCRIPT.keys())
    assert not unexplained, (
        f"{ACCEPTANCE_SCRIPT} rewrites server.env without these variables, so an operator's value "
        f"is lost on the next run: {', '.join(unexplained)}. Add each one to carried_setting_names, "
        "or to NOT_KEPT_BY_ACCEPTANCE_SCRIPT with the reason."
    )
    stale = sorted(NOT_KEPT_BY_ACCEPTANCE_SCRIPT.keys() - lost)
    assert not stale, f"Kept by the script or read by no service: {', '.join(stale)}"


def _docker_compose() -> str:
    docker = shutil.which("docker")
    if docker is None:
        pytest.skip("docker is unavailable")
    probe = subprocess.run([docker, "compose", "version"], capture_output=True, text=True, check=False)
    if probe.returncode != 0:
        pytest.skip("docker compose is unavailable")
    return docker


def _split_outside_interpolations(spec: str) -> list[str]:
    """Split a short-syntax spec on the colons that are not inside a ``${...}`` expression.

    ``${NAME:-default}`` and ``${NAME:?message}`` carry colons of their own, and
    ``$$`` is an escaped dollar sign that opens no expression.
    """
    parts: list[str] = []
    current: list[str] = []
    depth = 0
    index = 0
    while index < len(spec):
        character = spec[index]
        if spec.startswith("$$", index):
            current.append("$$")
            index += 2
            continue
        if spec.startswith("${", index):
            depth += 1
            current.append("${")
            index += 2
            continue
        if character == "}" and depth:
            depth -= 1
        elif character == ":" and not depth:
            parts.append("".join(current))
            current = []
            index += 1
            continue
        current.append(character)
        index += 1
    if depth:
        raise ValueError(f"unterminated ${{...}} expression in {spec!r}")
    parts.append("".join(current))
    return parts


NAMED_VOLUME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
BIND_PROPAGATION = frozenset({"shared", "slave", "private", "rshared", "rslave", "rprivate"})


def _long_volume(spec: str) -> dict[str, Any]:
    """Write a short-syntax service volume in long syntax, keeping ``${...}`` expressions whole."""
    parts = _split_outside_interpolations(spec)
    if len(parts) == 1:
        return {"type": "volume", "target": spec}
    if len(parts) > 3 or not all(parts):
        raise ValueError(f"not a short-syntax volume: {spec!r}")
    source, target, *rest = parts
    if NAMED_VOLUME.fullmatch(source):
        volume: dict[str, Any] = {"type": "volume", "source": source, "target": target}
    else:
        # Short syntax creates a missing host directory; long syntax must ask for it.
        volume = {"type": "bind", "source": source, "target": target, "bind": {"create_host_path": True}}
    for option in rest[0].split(",") if rest else ():
        if option in {"ro", "rw"}:
            volume["read_only"] = option == "ro"
        elif option in {"z", "Z"} and volume["type"] == "bind":
            volume["bind"]["selinux"] = option
        elif option in BIND_PROPAGATION and volume["type"] == "bind":
            volume["bind"]["propagation"] = option
        elif option == "nocopy" and volume["type"] == "volume":
            volume["volume"] = {"nocopy": True}
        else:
            raise ValueError(f"unsupported volume option {option!r} in {spec!r}")
    return volume


def _colon_inside_interpolation(spec: str) -> bool:
    return len(_split_outside_interpolations(spec)) != len(spec.split(":"))


SHORT_SYNTAX_ITEM = re.compile(r"(?P<lead>\s*-\s+)(?P<quote>[\"']?)(?P<value>.*?)(?P=quote)\s*")


def _compose_file_for_rendering(filename: str, directory: Path) -> str:
    """Return a Compose file that every supported Compose version reads without interpolation.

    Older Compose releases split a short-syntax volume on every colon when
    ``--no-interpolate`` leaves ``${NAME:-default}`` in place, and refuse the
    file. Such volumes are written in long syntax in a copy; every other byte,
    the environment included, stays as it is. A file without them is used as is.
    """
    original = _load(filename)
    expected = copy.deepcopy(original)
    rewrites: dict[str, dict[str, Any]] = {}
    for definition in (expected.get("services") or {}).values():
        volumes = (definition or {}).get("volumes") or []
        for index, entry in enumerate(volumes):
            if isinstance(entry, str) and _colon_inside_interpolation(entry):
                rewrites[entry] = volumes[index] = _long_volume(entry)
    if not rewrites:
        return filename
    lines = []
    for line in (ROOT / filename).read_text(encoding="utf-8").splitlines():
        item = SHORT_SYNTAX_ITEM.fullmatch(line)
        if item and item["value"] in rewrites:
            line = item["lead"] + json.dumps(rewrites[item["value"]])
        lines.append(line)
    rendering_file = directory / Path(filename).name
    rendering_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    rewritten = yaml.safe_load(rendering_file.read_text(encoding="utf-8"))
    assert rewritten == expected, f"Rewriting the volumes of {filename} changed more than the volumes"
    return str(rendering_file)


@pytest.mark.parametrize(
    ("spec", "parts"),
    [
        ("${WORKCHORD_TLS_CERT_DIR:-./certs}:/etc/workchord/tls:ro",
         ["${WORKCHORD_TLS_CERT_DIR:-./certs}", "/etc/workchord/tls", "ro"]),
        ("${DATABASE_TLS_CERT_DIR:?Mount database TLS certificates}:/etc/workchord/database-tls:ro",
         ["${DATABASE_TLS_CERT_DIR:?Mount database TLS certificates}", "/etc/workchord/database-tls", "ro"]),
        ("${DATABASE_BACKUP_DIR:-./backups}:/backups", ["${DATABASE_BACKUP_DIR:-./backups}", "/backups"]),
        ("${OUTER:-${INNER:-/srv/data}}:/data", ["${OUTER:-${INNER:-/srv/data}}", "/data"]),
        ("$HOME/certs:/certs:ro", ["$HOME/certs", "/certs", "ro"]),
        ("./deploy/site.conf:/etc/nginx/site.conf:ro", ["./deploy/site.conf", "/etc/nginx/site.conf", "ro"]),
        ("${WORKCHORD_HTTP_BIND:-127.0.0.1}:${WORKCHORD_HTTP_PORT:-80}:80",
         ["${WORKCHORD_HTTP_BIND:-127.0.0.1}", "${WORKCHORD_HTTP_PORT:-80}", "80"]),
        ("127.0.0.1:${POSTGRES_HOST_PORT:-5432}:5432", ["127.0.0.1", "${POSTGRES_HOST_PORT:-5432}", "5432"]),
        ("/literal/$${NOT:SUBSTITUTED}:/t", ["/literal/$${NOT", "SUBSTITUTED}", "/t"]),
        ("pgdata:/var/lib/postgresql/data", ["pgdata", "/var/lib/postgresql/data"]),
    ],
)
def test_short_syntax_split_keeps_interpolations_whole(spec: str, parts: list[str]) -> None:
    assert _split_outside_interpolations(spec) == parts


def test_short_syntax_split_rejects_an_unterminated_interpolation() -> None:
    with pytest.raises(ValueError, match="unterminated"):
        _split_outside_interpolations("${WORKCHORD_TLS_CERT_DIR:-./certs:/etc/workchord/tls:ro")


@pytest.mark.parametrize(
    ("spec", "volume"),
    [
        ("${WORKCHORD_TLS_CERT_DIR:-./certs}:/etc/workchord/tls:ro",
         {"type": "bind", "source": "${WORKCHORD_TLS_CERT_DIR:-./certs}", "target": "/etc/workchord/tls",
          "read_only": True, "bind": {"create_host_path": True}}),
        ("${DATABASE_TLS_CERT_DIR:?Mount database TLS certificates}:/etc/workchord/database-tls:ro",
         {"type": "bind", "source": "${DATABASE_TLS_CERT_DIR:?Mount database TLS certificates}",
          "target": "/etc/workchord/database-tls", "read_only": True, "bind": {"create_host_path": True}}),
        ("${DATABASE_BACKUP_DIR:-./backups}:/backups",
         {"type": "bind", "source": "${DATABASE_BACKUP_DIR:-./backups}", "target": "/backups",
          "bind": {"create_host_path": True}}),
        ("./certs:/etc/workchord/tls:rw,Z",
         {"type": "bind", "source": "./certs", "target": "/etc/workchord/tls", "read_only": False,
          "bind": {"create_host_path": True, "selinux": "Z"}}),
        ("pgdata:/var/lib/postgresql/data:nocopy",
         {"type": "volume", "source": "pgdata", "target": "/var/lib/postgresql/data", "volume": {"nocopy": True}}),
        ("/var/cache", {"type": "volume", "target": "/var/cache"}),
    ],
)
def test_short_syntax_volume_becomes_long_syntax(spec: str, volume: dict[str, Any]) -> None:
    assert _long_volume(spec) == volume


@pytest.mark.parametrize("spec", ["${A:-/a}:/b:ro:extra", "${A:-/a}::/b", "${A:-/a}:/b:delegated-ish"])
def test_short_syntax_volume_rejects_what_it_cannot_express(spec: str) -> None:
    with pytest.raises(ValueError):
        _long_volume(spec)


@pytest.mark.parametrize("combination", list(COMBINATIONS))
def test_rendering_copy_changes_only_volumes_with_colons_in_interpolations(
    combination: str, tmp_path: Path
) -> None:
    def environments(services: dict[str, Any]) -> dict[str, dict[str, str | None]]:
        return {name: _environment((definition or {}).get("environment")) for name, definition in services.items()}

    for filename in COMBINATIONS[combination]:
        rendered = _compose_file_for_rendering(filename, tmp_path)
        services = yaml.safe_load(Path(ROOT, rendered).read_text(encoding="utf-8")).get("services") or {}
        left = [entry for definition in services.values() for entry in (definition or {}).get("volumes") or []
                if isinstance(entry, str) and _colon_inside_interpolation(entry)]
        assert not left, f"{filename} still has short-syntax volumes older Compose cannot read: {left}"
        assert environments(services) == environments(_load(filename).get("services") or {})


def test_production_volumes_with_interpolated_defaults_are_rewritten(tmp_path: Path) -> None:
    filename = COMBINATIONS[PRODUCTION][0]
    rendered = yaml.safe_load(Path(_compose_file_for_rendering(filename, tmp_path)).read_text(encoding="utf-8"))
    assert {"type": "bind", "source": "${WORKCHORD_TLS_CERT_DIR:-./certs}", "target": "/etc/workchord/tls",
            "read_only": True, "bind": {"create_host_path": True}} in rendered["services"]["proxy"]["volumes"]
    assert "./deploy/nginx.production.conf.template:/etc/nginx/templates/default.conf.template:ro" in (
        rendered["services"]["proxy"]["volumes"]
    )


@pytest.mark.parametrize("combination", list(COMBINATIONS))
def test_normalised_environment_matches_the_compose_rendering(combination: str, tmp_path: Path) -> None:
    """Compose's own merge must agree with the one these tests rely on."""
    docker = _docker_compose()
    files = [argument for filename in COMBINATIONS[combination]
             for argument in ("-f", _compose_file_for_rendering(filename, tmp_path))]
    environment = {name: os.environ[name] for name in ("PATH", "HOME", "DOCKER_HOST", "DOCKER_CONFIG",
                                                        "DOCKER_CONTEXT") if name in os.environ}
    rendered = subprocess.run(
        [docker, "compose", "--project-directory", str(ROOT), "--project-name", "workchord-settings-check",
         *files, "--profile", "*", "config", "--no-interpolate", "--format", "json"],
        capture_output=True, text=True, check=False, cwd=ROOT, env=environment,
    )
    assert rendered.returncode == 0, rendered.stderr
    backend = json.loads(rendered.stdout)["services"]["backend"]
    assert _environment(backend.get("environment")) == _merged_environment(COMBINATIONS[combination], "backend")
