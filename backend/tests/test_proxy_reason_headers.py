"""The bundled proxies take the header line of the longest reason.

2000 characters that take four bytes each become about 10 700 bytes of base64url, more than the 8 KB that nginx takes
for a header line unless it is told otherwise. Each configuration says ``large_client_header_buffers 4 16k`` outside
its server blocks, so that the default server of an address takes such a line too. The reading check looks for the
line; the runtime check sends one through each configuration, by its server name, in the pinned nginx image.
"""

from __future__ import annotations

import base64
import subprocess
import time
import uuid
from pathlib import Path

import pytest

from tests.test_client_address_forwarding import (
    FRONTEND_CONF,
    LAN_TEMPLATE,
    PRODUCTION_TEMPLATE,
    SERVER_NAME,
    _docker,
    _nginx_image,
    _write_certificate,
    needs_docker,
)
from tests.test_proxy_query_logs import parse

CONFIGURATIONS = (FRONTEND_CONF, PRODUCTION_TEMPLATE, LAN_TEMPLATE)
REASON = "🚀" * 2000
VALUE = base64.urlsafe_b64encode(REASON.encode("utf-8")).rstrip(b"=").decode("ascii")
# The application takes any header line; this stand-in has to be told to.
STUB_BACKEND_CONF = """
large_client_header_buffers 4 32k;
server {
    listen 8001;
    location / {
        default_type text/plain;
        return 200 "$http_x_agent_rationale_base64";
    }
}
"""


@pytest.mark.parametrize("configuration", CONFIGURATIONS, ids=[path.name for path in CONFIGURATIONS])
def test_each_configuration_widens_the_header_buffers_outside_its_servers(configuration: Path):
    top = [(item.name, item.arguments) for item in parse(configuration.read_text(encoding="utf-8")).children]
    assert ("large_client_header_buffers", ["4", "16k"]) in top


@pytest.fixture(scope="module")
def proxies(tmp_path_factory: pytest.TempPathFactory):
    """The three configurations in front of a stand-in backend, and a client, on one network."""
    suffix = uuid.uuid4().hex[:10]
    image = _nginx_image()
    tls = tmp_path_factory.mktemp("reason-headers") / "tls"
    _write_certificate(tls)
    network = f"reason-headers-{suffix}"
    names = {role: f"reason-headers-{role}-{suffix}" for role in ("backend", "frontend", "lan", "production", "client")}
    _docker("network", "create", network)
    try:
        subnet = _docker("network", "inspect", network, "--format", "{{(index .IPAM.Config 0).Subnet}}")
        _docker(
            "run", "-d", "--name", names["backend"], "--network", network, "--network-alias", "backend",
            "-e", f"STUB_CONF={STUB_BACKEND_CONF}", image,
            "sh", "-c", 'printf "%s" "$STUB_CONF" > /etc/nginx/conf.d/default.conf && exec nginx -g "daemon off;"',
        )
        _docker("run", "-d", "--name", names["frontend"], "--network", network, "--network-alias", "frontend",
                "-v", f"{FRONTEND_CONF}:/etc/nginx/conf.d/default.conf:ro", image)
        _docker(
            "run", "-d", "--name", names["lan"], "--network", network,
            "-e", "NGINX_ENVSUBST_FILTER=WORKCHORD_LAN_", "-e", f"WORKCHORD_LAN_SERVER_NAME={SERVER_NAME}",
            "-e", f"WORKCHORD_LAN_PUBLIC_HOST={SERVER_NAME}:8443", "-e", f"WORKCHORD_LAN_ALLOWED_NETWORK={subnet}",
            "-e", "WORKCHORD_LAN_UPSTREAM=frontend:80", "-e", "WORKCHORD_LAN_DEX_UPSTREAM=",
            "-v", f"{LAN_TEMPLATE}:/etc/nginx/templates/default.conf.template:ro", "-v", f"{tls}:/etc/workchord/tls:ro", image,
        )
        _docker(
            "run", "-d", "--name", names["production"], "--network", network,
            "-e", "NGINX_ENVSUBST_FILTER=WORKCHORD_SERVER_NAME", "-e", f"WORKCHORD_SERVER_NAME={SERVER_NAME}",
            "-v", f"{PRODUCTION_TEMPLATE}:/etc/nginx/templates/default.conf.template:ro",
            "-v", f"{tls}:/etc/workchord/tls:ro", image,
        )
        _docker("run", "-d", "--name", names["client"], "--network", network, "-v", f"{tls}:/ca:ro",
                "--entrypoint", "sleep", image, "600")
        addresses = {
            role: _docker("inspect", name, "--format", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}")
            for role, name in names.items()
        }
        deadline = time.monotonic() + 60
        while True:
            try:
                for role in ("frontend", "lan", "production"):
                    _send(names, addresses, role, "ready")
                break
            except AssertionError:
                if time.monotonic() > deadline:
                    for name in names.values():
                        subprocess.run(["docker", "logs", name])
                    raise
                time.sleep(0.5)
        yield names, addresses
    finally:
        subprocess.run(["docker", "rm", "-f", *names.values()], capture_output=True)
        subprocess.run(["docker", "network", "rm", network], capture_output=True)


def _send(names: dict[str, str], addresses: dict[str, str], role: str, value: str) -> str:
    """Send the reason headers to one proxy by its server name; return what the backend received."""
    url, host, port = {
        "frontend": (f"http://{addresses['frontend']}/api/reason", "localhost", None),
        "lan": (f"https://{SERVER_NAME}:8443/api/reason", None, 8443),
        "production": (f"https://{SERVER_NAME}/api/reason", None, 443),
    }[role]
    arguments = ["exec", names["client"], "curl", "-sS", "--fail", "--max-time", "20", "--cacert", "/ca/fullchain.pem"]
    if port:
        arguments += ["--resolve", f"{SERVER_NAME}:{port}:{addresses[role]}"]
    if host:
        arguments += ["-H", f"Host: {host}"]
    # curl sends a header with an empty value when its name ends in a semicolon.
    return _docker(*arguments, "-H", "X-Agent-Rationale;", "-H", f"X-Agent-Rationale-Base64: {value}", url)


@needs_docker
@pytest.mark.allow_network
@pytest.mark.parametrize("role", ["frontend", "lan", "production"])
def test_the_longest_reason_reaches_the_backend(proxies, role):
    assert len(VALUE) == 10_667
    names, addresses = proxies
    assert _send(names, addresses, role, VALUE) == VALUE
