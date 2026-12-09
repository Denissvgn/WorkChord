"""Contracts for the optional private-network HTTPS gateway."""

from __future__ import annotations

import ipaddress
import os
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[2]
COMPOSE_FILE = "docker-compose.lan-gateway.yml"
TEMPLATE_FILE = "deploy/nginx.lan-gateway.conf.template"
ENV_EXAMPLE_FILE = "deploy/lan-gateway.env.example"
TEMPLATE_VARIABLE = re.compile(r"\$\{([A-Z0-9_]+)\}")
DEX_VARIABLE = "WORKCHORD_LAN_DEX_UPSTREAM"


def _compose() -> dict:
    return yaml.safe_load((ROOT / COMPOSE_FILE).read_text(encoding="utf-8"))


def _gateway() -> dict:
    return _compose()["services"]["lan-gateway"]


def _template() -> str:
    return (ROOT / TEMPLATE_FILE).read_text(encoding="utf-8")


def _env_example() -> dict[str, str]:
    values: dict[str, str] = {}
    for line in (ROOT / ENV_EXAMPLE_FILE).read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            key, _, value = line.partition("=")
            values[key] = value
    return values


def test_gateway_is_a_separate_project_without_application_storage_or_networks() -> None:
    compose = _compose()
    assert compose["name"] == "workchord-lan-gateway"
    assert list(compose["services"]) == ["lan-gateway"]
    assert "volumes" not in compose
    assert list(compose["networks"]) == ["gateway"]
    assert compose["networks"]["gateway"].get("external") is not True

    gateway = _gateway()
    assert gateway["networks"] == ["gateway"]
    assert "depends_on" not in gateway
    assert gateway["restart"] == "unless-stopped"
    for mount in gateway["volumes"]:
        source, target, mode = mount.rsplit(":", 2)
        assert mode == "ro", mount
        assert not source.startswith("workchord"), mount
    assert gateway["volumes"][0] == (
        f"./{TEMPLATE_FILE}:/etc/nginx/templates/default.conf.template:ro"
    )


def test_gateway_publishes_one_required_address_and_port_only() -> None:
    gateway = _gateway()
    assert "expose" not in gateway
    assert gateway["ports"] == [
        "${WORKCHORD_LAN_BIND_ADDRESS:?Set the private host address to listen on}"
        ":${WORKCHORD_LAN_PORT:?Set the private HTTPS port}:8443/tcp"
    ]
    assert "network_mode" not in gateway


def test_gateway_uses_the_pinned_production_proxy_image_and_least_privilege() -> None:
    production_proxy = yaml.safe_load(
        (ROOT / "docker-compose.prod.yml").read_text(encoding="utf-8")
    )["services"]["proxy"]
    gateway = _gateway()

    default_image = gateway["image"].removeprefix("${WORKCHORD_LAN_PROXY_IMAGE:-").removesuffix("}")
    production_default = production_proxy["image"].removeprefix("${WORKCHORD_PROXY_IMAGE:-").removesuffix("}")
    assert default_image == production_default
    assert "@sha256:" in default_image

    assert gateway["read_only"] is True
    assert gateway["cap_drop"] == ["ALL"]
    assert "NET_BIND_SERVICE" not in gateway["cap_add"]
    assert "no-new-privileges:true" in gateway["security_opt"]


def test_template_substitutes_only_variables_the_compose_file_provides() -> None:
    environment = _gateway()["environment"]
    assert environment["NGINX_ENVSUBST_FILTER"] == "WORKCHORD_LAN_"

    used = set(TEMPLATE_VARIABLE.findall(_template()))
    assert used == {
        "WORKCHORD_LAN_SERVER_NAME",
        "WORKCHORD_LAN_PUBLIC_HOST",
        "WORKCHORD_LAN_ALLOWED_NETWORK",
        "WORKCHORD_LAN_UPSTREAM",
        DEX_VARIABLE,
    }
    assert used <= set(environment)
    for name in used - {DEX_VARIABLE}:
        assert ":?" in environment[name], name
    # The image substitutes only variables that are defined, and nginx refuses an
    # unsubstituted ${...}: the optional Dex upstream is always defined, empty
    # when the operator leaves it out.
    assert environment[DEX_VARIABLE] == "${WORKCHORD_LAN_DEX_UPSTREAM:-}"
    # The upstream Host carries the port clients type, so the MCP host
    # allowlist can match it exactly.
    assert environment["WORKCHORD_LAN_PUBLIC_HOST"].endswith(
        ":${WORKCHORD_LAN_PORT:?Set the private HTTPS port}"
    )


def test_template_admits_one_network_and_forwards_canonical_host_and_scheme() -> None:
    template = _template()

    assert template.count("listen 8443 ssl") == 2
    assert "listen 8443 ssl default_server;" in template
    assert "[::]" not in template
    assert "listen 80" not in template
    assert "return 444;" in template
    assert "server_name ${WORKCHORD_LAN_SERVER_NAME};" in template
    assert "allow ${WORKCHORD_LAN_ALLOWED_NETWORK};\n    deny all;" in template
    assert "ssl_protocols TLSv1.2 TLSv1.3;" in template

    assert "proxy_read_timeout" not in template
    assert template.count("proxy_pass ") == 2
    assert "proxy_pass http://workchord_loopback_gateway;" in template
    assert "server ${WORKCHORD_LAN_UPSTREAM};" in template
    # Both proxied locations send the canonical host and scheme and overwrite a
    # client-sent X-Forwarded-For: the gateway is the first hop.
    for header in (
        "proxy_set_header Host ${WORKCHORD_LAN_PUBLIC_HOST};",
        "proxy_set_header X-Forwarded-Host ${WORKCHORD_LAN_PUBLIC_HOST};",
        "proxy_set_header X-Forwarded-Proto https;",
        "proxy_set_header X-Forwarded-For $remote_addr;",
        "proxy_set_header X-Real-IP $remote_addr;",
    ):
        assert template.count(header) == 2, header
    assert "$proxy_add_x_forwarded_for" not in template
    assert "$http_host" not in template.split("upstream workchord_loopback_gateway", 1)[1]

    for private_path in ("/health/live", "/health/ready", "/metrics"):
        assert (
            f"location = {private_path} {{\n"
            "        return 404;\n"
            "    }"
        ) in template


def _location(template: str, selector: str) -> str:
    start = template.index(f"    location {selector} {{\n")
    return template[start:template.index("\n    }\n", start)]


def test_dex_location_forwards_the_issuer_path_only_when_an_upstream_is_set() -> None:
    dex = _location(_template(), "^~ /dex/")
    lines = [line.strip() for line in dex.splitlines()[1:]]
    # The empty check comes before anything that proxies.
    assert lines[:4] == [
        'set $workchord_lan_dex_upstream "${WORKCHORD_LAN_DEX_UPSTREAM}";',
        'if ($workchord_lan_dex_upstream = "") {',
        "return 404;",
        "}",
    ]
    # No URI part: the request path, /dex/..., reaches Dex unchanged.
    assert "proxy_pass http://$workchord_lan_dex_upstream;" in lines
    # A name is resolved per request, so the gateway starts while Dex is down.
    assert "resolver 127.0.0.11 valid=10s ipv6=off;" in lines
    assert "rewrite " not in dex
    # The access log keeps the path without the query string, which carries
    # sign-in state; no location adds a log of its own.
    assert '"path":"$uri"' in _template()
    assert "$request_uri" not in _template()
    assert "$args" not in _template()
    assert _template().count("access_log ") == 2


# Every nginx configuration that sees sign-in requests (callback codes and state
# travel in the query): the LAN gateway, the production gateway and the frontend.
SIGN_IN_GATEWAYS = (TEMPLATE_FILE, "deploy/nginx.production.conf.template", "frontend/nginx.conf")
# Variables that carry the query string: the request line, the full URI, the
# arguments and the referer (a callback page's own URL).
QUERY_VARIABLES = re.compile(r"\$(request|request_uri|args|query_string|arg_[a-z0-9_]+|http_referer)\b")


def _uncommented(path: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in (ROOT / path).read_text(encoding="utf-8").splitlines())


def _log_formats(config: str) -> dict[str, str]:
    return dict(re.findall(r"log_format\s+(\S+)\s+(?:escape=\S+\s+)?((?:'[^']*'\s*)+);", config))


@pytest.mark.parametrize("path", SIGN_IN_GATEWAYS)
def test_logs_cannot_write_the_query_of_a_sign_in_request(path: str) -> None:
    config = _uncommented(path)
    # nginx quotes the whole request line in error messages and cannot redact it,
    # so only critical messages are kept, for the whole configuration.
    assert re.findall(r"^[ \t]*(error_log\s+[^;]*;)", config, re.MULTILINE) == ["error_log /dev/stderr crit;"]
    formats = _log_formats(config)
    assert formats, f"{path} defines no log format"
    for name, body in formats.items():
        assert '"path":"$uri"' in body, name
        assert not QUERY_VARIABLES.search(body), name
    # Every access log names one of these formats, never the stock "combined" or "main".
    access_logs = re.findall(r"^[ \t]*access_log\s+(\S+)(?:\s+(\S+))?\s*;", config, re.MULTILINE)
    assert access_logs and all(log_format in formats for _, log_format in access_logs), access_logs


def test_query_check_catches_formats_that_keep_the_query() -> None:
    for variable in ("$request", "$request_uri", "$args", "$arg_code", "$query_string", "$http_referer"):
        assert QUERY_VARIABLES.search(f'"line":"{variable}"'), variable
    for variable in ("$request_id", "$request_method", "$request_time", "$uri"):
        assert not QUERY_VARIABLES.search(f'"line":"{variable}"'), variable


def test_env_example_covers_every_required_setting_with_placeholders_only() -> None:
    values = _env_example()
    required = set(re.findall(r"\$\{(WORKCHORD_LAN_[A-Z_]+):\?", (ROOT / COMPOSE_FILE).read_text()))
    assert required <= set(values)

    bind = ipaddress.ip_address(values["WORKCHORD_LAN_BIND_ADDRESS"])
    network = ipaddress.ip_network(values["WORKCHORD_LAN_ALLOWED_NETWORK"])
    documentation = ipaddress.ip_network("192.0.2.0/24")
    assert bind.version == 4 and bind in documentation
    assert network.subnet_of(documentation)
    assert not bind.is_unspecified
    assert values["WORKCHORD_LAN_SERVER_NAME"].endswith(".home.arpa")
    assert values["WORKCHORD_LAN_TLS_CERT_DIR"].startswith("/path/to/")
    # Dex stays off unless the operator sets it; the example names the value.
    assert DEX_VARIABLE not in values
    assert f"# {DEX_VARIABLE}=host.docker.internal:5556" in (
        (ROOT / ENV_EXAMPLE_FILE).read_text(encoding="utf-8").splitlines()
    )


def test_compose_renders_with_the_example_and_refuses_missing_settings(tmp_path: Path) -> None:
    docker = shutil.which("docker")
    if docker is None:
        pytest.skip("docker is unavailable")
    probe = subprocess.run(
        [docker, "compose", "version"], capture_output=True, text=True, check=False
    )
    if probe.returncode != 0:
        pytest.skip("docker compose is unavailable")

    def render(env_file: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                docker, "compose", "--project-directory", str(ROOT),
                "--env-file", str(env_file), "-f", str(ROOT / COMPOSE_FILE),
                "config", "--format", "json",
            ],
            capture_output=True, text=True, check=False, timeout=60,
            env={k: v for k, v in os.environ.items() if not k.startswith("WORKCHORD_LAN_")},
        )

    rendered = render(ROOT / ENV_EXAMPLE_FILE)
    assert rendered.returncode == 0, rendered.stderr
    service = yaml.safe_load(rendered.stdout)["services"]["lan-gateway"]
    assert service["ports"] == [
        {
            "mode": "ingress",
            "host_ip": "192.0.2.10",
            "target": 8443,
            "published": "8443",
            "protocol": "tcp",
        }
    ]
    assert service["environment"]["WORKCHORD_LAN_PUBLIC_HOST"] == "workchord.home.arpa:8443"
    assert service["environment"][DEX_VARIABLE] == ""

    with_dex = tmp_path / "with-dex.env"
    with_dex.write_text(
        (ROOT / ENV_EXAMPLE_FILE).read_text(encoding="utf-8")
        + f"{DEX_VARIABLE}=host.docker.internal:5556\n",
        encoding="utf-8",
    )
    rendered = render(with_dex)
    assert rendered.returncode == 0, rendered.stderr
    environment = yaml.safe_load(rendered.stdout)["services"]["lan-gateway"]["environment"]
    assert environment[DEX_VARIABLE] == "host.docker.internal:5556"

    empty = tmp_path / "empty.env"
    empty.write_text("", encoding="utf-8")
    refused = render(empty)
    assert refused.returncode != 0
    assert "Set the" in refused.stderr


def test_runbook_puts_the_host_firewall_before_the_first_start() -> None:
    runbook = (ROOT / "docs/runbooks/lan-https-gateway.md").read_text(encoding="utf-8")
    firewall = runbook.index("## Host firewall first")
    start = runbook.index("## Start and inspect")
    assert firewall < start
    section = runbook[firewall:start]
    assert "admits every host that can reach the bind address" in section
    assert "RunAtLoad" in section
    assert "inet proto tcp" in section
    assert "negative check is required" in runbook


def test_template_adds_no_location_that_could_shadow_discovery_or_deep_links() -> None:
    template = _template()
    locations = re.findall(r"^\s*location\s+(.+?)\s*\{", template, flags=re.MULTILINE)
    # Only the three private health paths, the Dex issuer path and the catch-all:
    # well-known documents, MCP, REST and web deep links all travel to the loopback
    # gateway unchanged. The Dex prefix takes nothing outside /dex/.
    assert sorted(locations) == sorted(
        ["= /health/live", "= /health/ready", "= /metrics", "^~ /dex/", "/"]
    )
    assert "try_files" not in template
    assert "index.html" not in template
    assert "rewrite " not in template


def test_stock_frontend_gateway_routes_discovery_before_the_app_shell() -> None:
    config = (ROOT / "frontend/nginx.conf").read_text(encoding="utf-8")
    shell = config.index("location / {")
    assert "try_files $uri $uri/ /index.html;" in config[shell:].split("}", 1)[0]
    for location in (
        "location ^~ /.well-known/workchord/ {",
        "location = /.well-known/workchord-agent-skills.json {",
    ):
        block = config[config.index(location):].split("}", 1)[0]
        assert "proxy_pass http://workchord_backend;" in block
        assert "try_files" not in block
        assert "X-Forwarded-Proto $workchord_forwarded_proto" in block
    # MCP keeps the client's port in Host so the allowlist matches name:port.
    mcp = config[config.index("location ~ ^/api/mcp"):].split("}", 1)[0]
    assert "proxy_set_header Host $http_host;" in mcp


def test_runbook_names_the_public_origin_next_to_the_host_and_origin_allowlists() -> None:
    runbook = (ROOT / "docs/runbooks/lan-https-gateway.md").read_text(encoding="utf-8")
    assert "PUBLIC_BASE_URL='https://workchord.home.arpa:8443'" in runbook
    assert "/.well-known/workchord/agent-connect.json" in runbook


def test_sign_in_runbook_routes_dex_through_the_gateway_without_a_hand_edit() -> None:
    runbook = (ROOT / "docs/runbooks/lan-managed-sign-in.md").read_text(encoding="utf-8")
    assert "```nginx" not in runbook
    assert "proxy_pass" not in runbook
    assert f"{DEX_VARIABLE}=host.docker.internal:5556" in runbook
    assert "up -d --force-recreate" in runbook
    # The same placeholder origin as the gateway runbook and its example settings.
    assert "workchord.lan" not in runbook
    assert "OIDC_ISSUER_URL='https://workchord.home.arpa:8443/dex'" in runbook


# --- Dex issuer path round trip -------------------------------------------

STUB_CONF = """
server {
    listen 80;
    location / {
        default_type text/plain;
        return 200 "service=frontend\\n";
    }
}
server {
    listen 5556;
    location / {
        default_type text/plain;
        return 200 "service=dex\\nhost=$http_host\\nproto=$http_x_forwarded_proto\\nxff=$http_x_forwarded_for\\nuri=$request_uri\\n";
    }
}
"""
SECRET_QUERY = "state=query-value-that-must-not-be-logged"


def _rendered_environment(env_file: Path) -> dict[str, str]:
    """The gateway environment exactly as Compose passes it to the container."""
    rendered = subprocess.run(
        [
            "docker", "compose", "--project-directory", str(ROOT),
            "--env-file", str(env_file), "-f", str(ROOT / COMPOSE_FILE),
            "config", "--format", "json",
        ],
        capture_output=True, text=True, check=False, timeout=60,
        env={k: v for k, v in os.environ.items() if not k.startswith("WORKCHORD_LAN_")},
    )
    assert rendered.returncode == 0, rendered.stderr
    return yaml.safe_load(rendered.stdout)["services"]["lan-gateway"]["environment"]


@pytest.fixture(scope="module")
def dex_gateways(tmp_path_factory: pytest.TempPathFactory):
    from tests.test_client_address_forwarding import (
        SERVER_NAME,
        _docker,
        _docker_available,
        _nginx_image,
        _write_certificate,
    )

    if not _docker_available():
        pytest.skip("Docker daemon is required to run nginx")
    probe = subprocess.run(["docker", "compose", "version"], capture_output=True, check=False)
    if probe.returncode != 0:
        pytest.skip("docker compose is unavailable")

    suffix = uuid.uuid4().hex[:10]
    image = _nginx_image()
    scratch = tmp_path_factory.mktemp("lan-dex")
    tls = scratch / "tls"
    _write_certificate(tls)
    network = f"lan-dex-{suffix}"
    upstreams = {"dex": "dex:5556", "plain": None, "down": "absent-dex:5556"}
    names = {role: f"lan-dex-{role}-{suffix}" for role in ("stub", "client", *upstreams)}
    _docker("network", "create", network)
    try:
        subnet = _docker("network", "inspect", network, "--format", "{{(index .IPAM.Config 0).Subnet}}")
        _docker(
            "run", "-d", "--name", names["stub"], "--network", network,
            "--network-alias", "frontend", "--network-alias", "dex",
            "-e", f"STUB_CONF={STUB_CONF}", image,
            "sh", "-c", 'printf "%s" "$STUB_CONF" > /etc/nginx/conf.d/default.conf && exec nginx -g "daemon off;"',
        )
        for role, upstream in upstreams.items():
            env_file = scratch / f"{role}.env"
            env_file.write_text(
                "\n".join(
                    [
                        f"WORKCHORD_LAN_SERVER_NAME={SERVER_NAME}",
                        "WORKCHORD_LAN_BIND_ADDRESS=192.0.2.10",
                        "WORKCHORD_LAN_PORT=8443",
                        f"WORKCHORD_LAN_ALLOWED_NETWORK={subnet}",
                        "WORKCHORD_LAN_UPSTREAM=frontend:80",
                        f"WORKCHORD_LAN_TLS_CERT_DIR={tls}",
                        *([f"{DEX_VARIABLE}={upstream}"] if upstream else []),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            environment = _rendered_environment(env_file)
            assert environment[DEX_VARIABLE] == (upstream or "")
            settings = [arg for key, value in environment.items() for arg in ("-e", f"{key}={value}")]
            _docker(
                "run", "-d", "--name", names[role], "--network", network, *settings,
                "-v", f"{ROOT / TEMPLATE_FILE}:/etc/nginx/templates/default.conf.template:ro",
                "-v", f"{tls}:/etc/workchord/tls:ro", image,
            )
        _docker(
            "run", "-d", "--name", names["client"], "--network", network,
            "-v", f"{tls}:/ca:ro", "--entrypoint", "sleep", image, "600",
        )
        addresses = {
            role: _docker("inspect", name, "--format", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}")
            for role, name in names.items()
        }

        def fetch(gateway: str, path: str) -> tuple[int, str]:
            output = _docker(
                "exec", names["client"], "curl", "-sS", "--max-time", "10",
                "--cacert", "/ca/fullchain.pem",
                "--resolve", f"{SERVER_NAME}:8443:{addresses[gateway]}",
                "-H", "X-Forwarded-For: 203.0.113.66",
                "-w", "\n%{http_code}", f"https://{SERVER_NAME}:8443{path}",
            )
            body, _, status = output.rpartition("\n")
            return int(status), body

        deadline = time.monotonic() + 60
        while True:
            try:
                for gateway in upstreams:
                    assert fetch(gateway, "/")[0] == 200
                break
            except AssertionError:
                if time.monotonic() > deadline:
                    for name in names.values():
                        subprocess.run(["docker", "logs", name])
                    raise
                time.sleep(0.5)
        yield fetch, names, addresses
    finally:
        subprocess.run(["docker", "rm", "-f", *names.values()], capture_output=True)
        subprocess.run(["docker", "network", "rm", network], capture_output=True)


def _seen(body: str) -> dict[str, str]:
    return dict(line.split("=", 1) for line in body.splitlines())


@pytest.mark.allow_network
def test_gateway_forwards_the_dex_issuer_path_with_canonical_host_and_scheme(dex_gateways) -> None:
    fetch, names, addresses = dex_gateways
    path = f"/dex/.well-known/openid-configuration?{SECRET_QUERY}"
    status, body = fetch("dex", path)
    assert status == 200, body
    seen = _seen(body)
    assert seen["service"] == "dex"
    assert seen["host"] == "workchord.home.arpa:8443"
    assert seen["proto"] == "https"
    # The client's spoofed header is replaced by the address the gateway saw.
    assert seen["xff"] == addresses["client"]
    assert seen["uri"] == path
    # Everything else still reaches the loopback frontend.
    assert _seen(fetch("dex", "/dexterity")[1])["service"] == "frontend"
    assert _seen(fetch("dex", "/api/auth/me")[1])["service"] == "frontend"

    logs = subprocess.run(
        ["docker", "logs", names["dex"]], capture_output=True, text=True, check=True
    )
    assert '"path":"/dex/.well-known/openid-configuration"' in logs.stdout
    assert SECRET_QUERY not in logs.stdout + logs.stderr


@pytest.mark.allow_network
def test_gateway_without_a_dex_upstream_answers_404_on_the_issuer_path(dex_gateways) -> None:
    fetch, _, _ = dex_gateways
    for path in ("/dex/.well-known/openid-configuration", f"/dex/auth?{SECRET_QUERY}"):
        status, body = fetch("plain", path)
        assert status == 404, body
        assert "service=" not in body
    assert _seen(fetch("plain", "/tasks")[1])["service"] == "frontend"


@pytest.mark.allow_network
def test_gateway_starts_and_serves_the_app_while_dex_cannot_be_resolved(dex_gateways) -> None:
    fetch, _, _ = dex_gateways
    assert _seen(fetch("down", "/")[1])["service"] == "frontend"
    status, body = fetch("down", "/dex/.well-known/openid-configuration")
    assert status == 502, body
