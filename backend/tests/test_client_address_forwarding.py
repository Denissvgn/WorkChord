"""A client cannot choose the address the server records for it.

Every recorded client address (browser sessions, sign-in, intake) comes from
``get_client_ip``. It reads X-Forwarded-For only when the immediate peer is in
TRUSTED_PROXY_IPS, and then from the right, skipping trusted proxies. The
gateways in front of the backend either replace the header (the first hop) or
append the address they received the request from (the stock frontend, which
can sit behind another gateway).

The round-trip tests run the real gateway configurations in nginx with a stub
backend that echoes what it receives, and feed that through ``get_client_ip``.
"""

from __future__ import annotations

import datetime
import json
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID
from starlette.requests import Request
from starlette.responses import Response

from app.config import get_settings
from app.services import session_service
from app.services.session_service import get_client_ip, get_current_session


ROOT = Path(__file__).resolve().parents[2]
FRONTEND_CONF = ROOT / "frontend/nginx.conf"
PRODUCTION_TEMPLATE = ROOT / "deploy/nginx.production.conf.template"
LAN_TEMPLATE = ROOT / "deploy/nginx.lan-gateway.conf.template"
FRONTEND_DOCKERFILE = ROOT / "Dockerfile.frontend"

CLIENT = "198.51.100.23"
SPOOFED = "203.0.113.66"
PROXY = "10.0.0.5"
OUTER_PROXY = "10.0.0.9"


def _request(peer: str | None, headers: list[tuple[str, str]] = ()) -> Request:
    return Request(
        {
            "type": "http",
            "method": "GET",
            "path": "/",
            "query_string": b"",
            "headers": [(name.lower().encode("latin-1"), value.encode("latin-1")) for name, value in headers],
            "client": (peer, 50000) if peer is not None else None,
        }
    )


@pytest.fixture
def trust(monkeypatch: pytest.MonkeyPatch):
    def configure(*networks: str) -> None:
        monkeypatch.setenv("TRUSTED_PROXY_IPS", json.dumps(list(networks)))
        get_settings.cache_clear()

    yield configure
    get_settings.cache_clear()


@pytest.fixture
def warning_state():
    session_service.reset_untrusted_proxy_warning()
    yield session_service
    session_service.reset_untrusted_proxy_warning()


@pytest.fixture
def session_logger_enabled():
    # Alembic's fileConfig, run by a migration test earlier in the same process,
    # disables loggers that already exist; this test reads this module's log.
    logger = session_service.logger
    disabled = logger.disabled
    logger.disabled = False
    yield logger
    logger.disabled = disabled


async def test_untrusted_private_proxy_sets_the_warning_once_without_changing_the_address(
    trust, warning_state, session_logger_enabled, caplog: pytest.LogCaptureFixture
) -> None:
    trust()
    caplog.set_level("WARNING", logger=session_service.__name__)
    assert warning_state.untrusted_proxy_warnings() == []
    request = _request(PROXY, [("X-Forwarded-For", CLIENT)])
    assert await get_client_ip(request) == PROXY
    assert await get_client_ip(request) == PROXY
    warnings = warning_state.untrusted_proxy_warnings()
    assert len(warnings) == 1 and "TRUSTED_PROXY_IPS" in warnings[0]["message"]
    logged = [record for record in caplog.records if "TRUSTED_PROXY_IPS" in record.getMessage()]
    assert len(logged) == 1 and logged[0].levelname == "WARNING"
    # Neither the client nor the proxy address reaches the log or the warning.
    assert not any(address in record.getMessage() for record in caplog.records for address in (CLIENT, PROXY))
    assert CLIENT not in json.dumps(warnings) and PROXY not in json.dumps(warnings)


async def test_untrusted_proxy_warning_needs_a_private_untrusted_peer_and_the_header(trust, warning_state) -> None:
    trust(PROXY)
    assert await get_client_ip(_request(PROXY, [("X-Forwarded-For", CLIENT)])) == CLIENT
    trust("10.0.0.0/24")
    assert await get_client_ip(_request(PROXY, [("X-Forwarded-For", CLIENT)])) == CLIENT
    trust()
    # A public peer, and a private peer without the header, are ordinary direct clients.
    # (The documentation ranges of CLIENT and SPOOFED count as private, so use a public address.)
    assert await get_client_ip(_request("8.8.8.8", [("X-Forwarded-For", SPOOFED)])) == "8.8.8.8"
    assert await get_client_ip(_request(PROXY)) == PROXY
    assert await get_client_ip(_request(PROXY, [("X-Real-IP", CLIENT)])) == PROXY
    assert await get_client_ip(_request(None, [("X-Forwarded-For", CLIENT)])) == "unknown"
    assert warning_state.untrusted_proxy_warnings() == []
    # A private peer outside the listed networks still warns.
    trust(OUTER_PROXY)
    assert await get_client_ip(_request(PROXY, [("X-Forwarded-For", CLIENT)])) == PROXY
    assert warning_state.untrusted_proxy_warnings()


async def test_direct_client_headers_are_ignored(trust) -> None:
    trust(PROXY)
    request = _request(CLIENT, [("X-Forwarded-For", SPOOFED), ("X-Real-IP", SPOOFED)])
    assert await get_client_ip(request) == CLIENT


async def test_no_trusted_proxies_means_the_peer_is_the_client(trust) -> None:
    trust()
    assert await get_client_ip(_request(PROXY, [("X-Forwarded-For", CLIENT)])) == PROXY


async def test_one_proxy_reports_the_client(trust) -> None:
    trust(PROXY)
    assert await get_client_ip(_request(PROXY, [("X-Forwarded-For", CLIENT)])) == CLIENT


async def test_spoofed_entry_left_of_the_appended_address_is_ignored(trust) -> None:
    trust(PROXY)
    request = _request(PROXY, [("X-Forwarded-For", f"{SPOOFED}, {CLIENT}")])
    assert await get_client_ip(request) == CLIENT


async def test_spoofed_trusted_looking_entries_cannot_reach_further_left(trust) -> None:
    # A client that names a trusted proxy in its own header gets nothing: the
    # walk stops at the first untrusted entry, which is the client's own address.
    trust(PROXY, OUTER_PROXY)
    request = _request(PROXY, [("X-Forwarded-For", f"{SPOOFED}, {OUTER_PROXY}, {CLIENT}")])
    assert await get_client_ip(request) == CLIENT


async def test_two_trusted_proxies_report_the_client_and_drop_its_spoof(trust) -> None:
    trust(PROXY, OUTER_PROXY)
    request = _request(PROXY, [("X-Forwarded-For", f"{SPOOFED}, {CLIENT}, {OUTER_PROXY}")])
    assert await get_client_ip(request) == CLIENT


async def test_untrusted_middle_hop_is_recorded_instead_of_anything_it_forwarded(trust) -> None:
    trust(PROXY)
    request = _request(PROXY, [("X-Forwarded-For", f"{SPOOFED}, {CLIENT}, {OUTER_PROXY}")])
    assert await get_client_ip(request) == OUTER_PROXY


async def test_trusted_networks_match_by_cidr(trust) -> None:
    trust("10.0.0.0/24")
    request = _request(PROXY, [("X-Forwarded-For", f"{SPOOFED}, {CLIENT}, {OUTER_PROXY}")])
    assert await get_client_ip(request) == CLIENT


async def test_every_header_line_is_read_and_the_last_one_wins(trust) -> None:
    trust(PROXY)
    request = _request(PROXY, [("X-Forwarded-For", SPOOFED), ("X-Forwarded-For", CLIENT)])
    assert await get_client_ip(request) == CLIENT


async def test_malformed_entry_falls_back_to_the_nearest_vouched_address(trust) -> None:
    trust(PROXY, OUTER_PROXY)
    assert await get_client_ip(_request(PROXY, [("X-Forwarded-For", f"{CLIENT}, not-an-ip")])) == PROXY
    request = _request(PROXY, [("X-Forwarded-For", f"{SPOOFED}, unknown, {OUTER_PROXY}")])
    assert await get_client_ip(request) == OUTER_PROXY
    assert await get_client_ip(_request(PROXY, [("X-Forwarded-For", "")])) == PROXY


async def test_chain_of_trusted_proxies_only_reports_the_furthest_one(trust) -> None:
    trust(PROXY, OUTER_PROXY)
    assert await get_client_ip(_request(PROXY, [("X-Forwarded-For", OUTER_PROXY)])) == OUTER_PROXY


async def test_real_ip_header_is_used_only_without_forwarded_for(trust) -> None:
    trust(PROXY)
    assert await get_client_ip(_request(PROXY, [("X-Real-IP", CLIENT)])) == CLIENT
    assert await get_client_ip(_request(PROXY, [("X-Real-IP", "bogus")])) == PROXY
    request = _request(PROXY, [("X-Real-IP", SPOOFED), ("X-Forwarded-For", CLIENT)])
    assert await get_client_ip(request) == CLIENT


async def test_ipv6_and_ipv4_mapped_addresses(trust) -> None:
    trust("2001:db8::/64", PROXY)
    request = _request("2001:db8::5", [("X-Forwarded-For", f"{SPOOFED}, 2001:db8:1::0:7")])
    assert await get_client_ip(request) == "2001:db8:1::7"
    mapped_peer = _request(f"::ffff:{PROXY}", [("X-Forwarded-For", f"{SPOOFED}, ::ffff:{CLIENT}")])
    assert await get_client_ip(mapped_peer) == CLIENT


async def test_missing_or_unparseable_peer_is_returned_as_is(trust) -> None:
    trust(PROXY)
    assert await get_client_ip(_request(None, [("X-Forwarded-For", SPOOFED)])) == "unknown"
    assert await get_client_ip(_request("testclient", [("X-Forwarded-For", SPOOFED)])) == "testclient"


async def test_browser_session_records_the_client_not_the_spoof(trust, monkeypatch, db_session) -> None:
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "trusted_local")
    trust(PROXY)
    request = _request(PROXY, [("X-Forwarded-For", f"{SPOOFED}, {CLIENT}")])
    session = await get_current_session(request, Response(), db_session)
    assert session.ip_address == CLIENT


# --- Gateway configurations -------------------------------------------------


def _forwarded_for_values(config: str) -> list[str]:
    return re.findall(r"proxy_set_header X-Forwarded-For (\S+);", config)


def test_first_hop_gateways_replace_the_client_header() -> None:
    for path in (PRODUCTION_TEMPLATE, LAN_TEMPLATE):
        config = path.read_text(encoding="utf-8")
        values = _forwarded_for_values(config)
        assert values and set(values) == {"$remote_addr"}, path
        assert config.count("proxy_pass ") == len(values), path
        assert "$proxy_add_x_forwarded_for" not in config, path


def test_frontend_gateway_appends_on_every_backend_route() -> None:
    config = FRONTEND_CONF.read_text(encoding="utf-8")
    values = _forwarded_for_values(config)
    assert values and set(values) == {"$proxy_add_x_forwarded_for"}
    assert config.count("proxy_pass ") == len(values)
    assert config.count("proxy_set_header X-Real-IP $remote_addr;") == len(values)


# --- Round trips through nginx ---------------------------------------------


def _docker_available() -> bool:
    if shutil.which("docker") is None:
        return False
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=10).returncode == 0
    except subprocess.TimeoutExpired:
        return False


needs_docker = pytest.mark.skipif(not _docker_available(), reason="Docker daemon is required to run nginx")


def _docker(*args: str) -> str:
    result = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=300, check=False)
    assert result.returncode == 0, f"docker {' '.join(args)}: {result.stderr}"
    return result.stdout.strip()


def _nginx_image() -> str:
    match = re.search(r"^ARG NGINX_IMAGE=(\S+)$", FRONTEND_DOCKERFILE.read_text(), re.M)
    assert match, "Dockerfile.frontend must pin NGINX_IMAGE"
    return match.group(1)


SERVER_NAME = "workchord.home.arpa"
STUB_BACKEND_CONF = """
server {
    listen 8001;
    location / {
        default_type text/plain;
        return 200 "peer=$remote_addr\\nxff=$http_x_forwarded_for\\n";
    }
}
"""


def _write_certificate(directory: Path) -> None:
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, SERVER_NAME)])
    now = datetime.datetime.now(datetime.timezone.utc)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(days=1))
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(SERVER_NAME)]), critical=False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )
    directory.mkdir()
    (directory / "fullchain.pem").write_bytes(certificate.public_bytes(serialization.Encoding.PEM))
    (directory / "privkey.pem").write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )


class Topology:
    def __init__(self, names: dict[str, str], addresses: dict[str, str]) -> None:
        self.names = names
        self.addresses = addresses

    def fetch(self, url: str, *, via: str | None = None) -> tuple[str, str]:
        """Send a spoofed X-Forwarded-For from the client; return what the backend saw."""
        parts = urlsplit(url)
        port = parts.port or (443 if parts.scheme == "https" else 80)
        resolve = ["--resolve", f"{SERVER_NAME}:{port}:{self.addresses[via]}"] if via else []
        output = _docker(
            "exec", self.names["client"], "curl", "-sS", "--fail", "--max-time", "10",
            "--cacert", "/ca/fullchain.pem", *resolve,
            "-H", f"X-Forwarded-For: {SPOOFED}", "-H", f"X-Real-IP: {SPOOFED}", url,
        )
        assert output.startswith("peer="), output
        seen = dict(line.split("=", 1) for line in output.splitlines())
        return seen["peer"], seen["xff"]


@pytest.fixture(scope="module")
def topology(tmp_path_factory: pytest.TempPathFactory):
    suffix = uuid.uuid4().hex[:10]
    image = _nginx_image()
    tls = tmp_path_factory.mktemp("client-address") / "tls"
    _write_certificate(tls)
    network = f"client-address-{suffix}"
    names = {role: f"client-address-{role}-{suffix}" for role in ("backend", "frontend", "lan", "production", "client")}
    _docker("network", "create", network)
    try:
        subnet = _docker("network", "inspect", network, "--format", "{{(index .IPAM.Config 0).Subnet}}")
        _docker(
            "run", "-d", "--name", names["backend"], "--network", network, "--network-alias", "backend",
            "-e", f"STUB_CONF={STUB_BACKEND_CONF}", image,
            "sh", "-c", 'printf "%s" "$STUB_CONF" > /etc/nginx/conf.d/default.conf && exec nginx -g "daemon off;"',
        )
        _docker(
            "run", "-d", "--name", names["frontend"], "--network", network, "--network-alias", "frontend",
            "-v", f"{FRONTEND_CONF}:/etc/nginx/conf.d/default.conf:ro", image,
        )
        _docker(
            "run", "-d", "--name", names["lan"], "--network", network,
            "-e", "NGINX_ENVSUBST_FILTER=WORKCHORD_LAN_",
            "-e", f"WORKCHORD_LAN_SERVER_NAME={SERVER_NAME}",
            "-e", f"WORKCHORD_LAN_PUBLIC_HOST={SERVER_NAME}:8443",
            "-e", f"WORKCHORD_LAN_ALLOWED_NETWORK={subnet}",
            "-e", "WORKCHORD_LAN_UPSTREAM=frontend:80",
            "-e", "WORKCHORD_LAN_DEX_UPSTREAM=",
            "-v", f"{LAN_TEMPLATE}:/etc/nginx/templates/default.conf.template:ro",
            "-v", f"{tls}:/etc/workchord/tls:ro", image,
        )
        _docker(
            "run", "-d", "--name", names["production"], "--network", network,
            "-e", "NGINX_ENVSUBST_FILTER=WORKCHORD_SERVER_NAME",
            "-e", f"WORKCHORD_SERVER_NAME={SERVER_NAME}",
            "-v", f"{PRODUCTION_TEMPLATE}:/etc/nginx/templates/default.conf.template:ro",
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
        result = Topology(names, addresses)
        deadline = time.monotonic() + 60
        while True:
            try:
                result.fetch("http://frontend/api/ready")
                result.fetch(f"https://{SERVER_NAME}:8443/api/ready", via="lan")
                result.fetch(f"https://{SERVER_NAME}/api/ready", via="production")
                break
            except AssertionError:
                if time.monotonic() > deadline:
                    for name in names.values():
                        subprocess.run(["docker", "logs", name])
                    raise
                time.sleep(0.5)
        yield result
    finally:
        subprocess.run(["docker", "rm", "-f", *names.values()], capture_output=True)
        subprocess.run(["docker", "network", "rm", network], capture_output=True)


async def _recorded(peer: str, forwarded_for: str) -> str:
    request = _request(peer, [("X-Forwarded-For", forwarded_for), ("X-Real-IP", SPOOFED)])
    return await get_client_ip(request)


@needs_docker
@pytest.mark.allow_network
async def test_frontend_gateway_as_first_hop_records_the_client(topology: Topology, trust) -> None:
    peer, forwarded_for = topology.fetch("http://frontend/api/sessions")
    assert peer == topology.addresses["frontend"]
    assert forwarded_for == f"{SPOOFED}, {topology.addresses['client']}"
    trust(topology.addresses["frontend"])
    assert await _recorded(peer, forwarded_for) == topology.addresses["client"]


@needs_docker
@pytest.mark.allow_network
async def test_lan_gateway_drops_the_spoof_and_the_client_is_recorded(topology: Topology, trust) -> None:
    peer, forwarded_for = topology.fetch(f"https://{SERVER_NAME}:8443/api/sessions", via="lan")
    assert peer == topology.addresses["frontend"]
    assert forwarded_for == f"{topology.addresses['client']}, {topology.addresses['lan']}"
    trust(topology.addresses["frontend"], topology.addresses["lan"])
    assert await _recorded(peer, forwarded_for) == topology.addresses["client"]
    # Until the gateway is trusted the server records the gateway, never the spoof.
    trust(topology.addresses["frontend"])
    assert await _recorded(peer, forwarded_for) == topology.addresses["lan"]


@needs_docker
@pytest.mark.allow_network
async def test_production_gateway_drops_the_spoof_on_both_backend_paths(topology: Topology, trust) -> None:
    trust(topology.addresses["production"], topology.addresses["frontend"])

    peer, forwarded_for = topology.fetch(f"https://{SERVER_NAME}/api/sessions", via="production")
    assert peer == topology.addresses["production"]
    assert forwarded_for == topology.addresses["client"]
    assert await _recorded(peer, forwarded_for) == topology.addresses["client"]

    # A path the production gateway leaves to the frontend, such as /api-status,
    # still reaches the backend through the frontend's /api prefix: two hops.
    peer, forwarded_for = topology.fetch(f"https://{SERVER_NAME}/api-status", via="production")
    assert peer == topology.addresses["frontend"]
    assert forwarded_for == f"{topology.addresses['client']}, {topology.addresses['production']}"
    assert await _recorded(peer, forwarded_for) == topology.addresses["client"]
