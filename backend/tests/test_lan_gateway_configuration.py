"""Contracts for the optional private-network HTTPS gateway."""

from __future__ import annotations

import ipaddress
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[2]
COMPOSE_FILE = "docker-compose.lan-gateway.yml"
TEMPLATE_FILE = "deploy/nginx.lan-gateway.conf.template"
ENV_EXAMPLE_FILE = "deploy/lan-gateway.env.example"
TEMPLATE_VARIABLE = re.compile(r"\$\{([A-Z0-9_]+)\}")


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
    }
    assert used <= set(environment)
    for name in used:
        assert ":?" in environment[name], name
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
    assert template.count("proxy_pass ") == 1
    assert "proxy_pass http://workchord_loopback_gateway;" in template
    assert "server ${WORKCHORD_LAN_UPSTREAM};" in template
    assert "proxy_set_header Host ${WORKCHORD_LAN_PUBLIC_HOST};" in template
    assert "proxy_set_header X-Forwarded-Host ${WORKCHORD_LAN_PUBLIC_HOST};" in template
    assert "proxy_set_header X-Forwarded-Proto https;" in template
    # The gateway is the first hop: it overwrites a client-sent X-Forwarded-For
    # instead of appending to it.
    assert "proxy_set_header X-Forwarded-For $remote_addr;" in template
    assert "proxy_set_header X-Real-IP $remote_addr;" in template
    assert "$proxy_add_x_forwarded_for" not in template
    assert "$http_host" not in template.split("upstream workchord_loopback_gateway", 1)[1]

    for private_path in ("/health/live", "/health/ready", "/metrics"):
        assert (
            f"location = {private_path} {{\n"
            "        return 404;\n"
            "    }"
        ) in template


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
    # Only the three private health paths and the catch-all: well-known documents,
    # MCP, REST and web deep links all travel to the loopback gateway unchanged.
    assert sorted(locations) == sorted(
        ["= /health/live", "= /health/ready", "= /metrics", "/"]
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
