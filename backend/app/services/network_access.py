"""Build the generated "Network access" section from the configured public origin."""
from __future__ import annotations

import hashlib
import ipaddress
import re
from pathlib import Path
from urllib.parse import urlsplit

from cryptography import x509
from cryptography.hazmat.primitives import serialization
from cryptography.x509.oid import NameOID

from app.config import get_settings
from app.schemas.network_access import (
    FINGERPRINT_PATTERN,
    NetworkAccess,
    NetworkAccessCertificate,
    NetworkAccessPlatformSteps,
)


_LOOPBACK_NAMES = {"localhost", "localhost.localdomain"}
_MAX_CERTIFICATE_FILE_BYTES = 256 * 1024
_CERTIFICATE_BEGIN = b"-----BEGIN CERTIFICATE-----"
_PRIVATE_KEY_MARKER = b"PRIVATE KEY-----"
LOOPBACK_SUMMARY = (
    "Loopback only: this server has no LAN or public origin configured. "
    "127.0.0.1 and localhost reach the server only from the machine that runs it; "
    "a remote host must not use them."
)
_RESOLVES_TO = "The name must answer with the server's LAN address, not a public or IPv6 one."
_NO_RECORD = "If it does not resolve, ask the operator for the name record; a hosts line is the last resort:"


def _is_loopback_host(host: str) -> bool:
    lowered = host.strip("[]").lower().rstrip(".")
    if lowered in _LOOPBACK_NAMES or lowered.endswith(".localhost"):
        return True
    try:
        return ipaddress.ip_address(lowered).is_loopback
    except ValueError:
        return False


def _is_ip_literal(host: str) -> bool:
    try:
        ipaddress.ip_address(host.strip("[]"))
    except ValueError:
        return False
    return True


def _name_text(name: x509.Name) -> str | None:
    common = name.get_attributes_for_oid(NameOID.COMMON_NAME)
    org = name.get_attributes_for_oid(NameOID.ORGANIZATION_NAME)
    parts = [str(attr.value) for attr in (*common, *org)]
    return ", ".join(parts) if parts else (name.rfc4514_string() or None)


def read_public_certificate(path: str) -> NetworkAccessCertificate | None:
    """Read facts from the first public certificate in a PEM file.

    A file that holds a private key is refused unparsed, so a combined
    certificate-and-key file is never published.
    """
    if not path.strip():
        return None
    try:
        file = Path(path).expanduser()
        if not file.is_file() or file.stat().st_size > _MAX_CERTIFICATE_FILE_BYTES:
            return None
        data = file.read_bytes()
        if _PRIVATE_KEY_MARKER in data or _CERTIFICATE_BEGIN not in data:
            return None
        certificate = x509.load_pem_x509_certificate(data[data.index(_CERTIFICATE_BEGIN):])
        der = certificate.public_bytes(serialization.Encoding.DER)
    except (OSError, ValueError):
        return None
    return NetworkAccessCertificate(
        sha256_fingerprint=hashlib.sha256(der).hexdigest(),
        issuer=_name_text(certificate.issuer),
        subject=_name_text(certificate.subject),
        not_after=certificate.not_valid_after_utc.date().isoformat(),
        self_signed=certificate.issuer == certificate.subject,
        source="certificate_file",
    )


def _configured_certificate(path: str, fingerprint: str) -> NetworkAccessCertificate | None:
    from_file = read_public_certificate(path)
    if from_file is not None:
        return from_file
    normalized = re.sub(r"[^0-9a-fA-F]", "", fingerprint or "").lower()
    if FINGERPRINT_PATTERN.fullmatch(normalized):
        return NetworkAccessCertificate(
            sha256_fingerprint=normalized, source="configured_fingerprint"
        )
    return None


def _name_resolution_steps(host: str) -> list[NetworkAccessPlatformSteps]:
    unix_hosts = f"echo '<server-lan-address> {host}' | sudo tee -a /etc/hosts"
    return [
        NetworkAccessPlatformSteps(
            platform="macos",
            steps=[f"Check: dscacheutil -q host -a name {host}", _RESOLVES_TO, f"{_NO_RECORD} {unix_hosts}"],
        ),
        NetworkAccessPlatformSteps(
            platform="linux",
            steps=[f"Check: getent hosts {host}", _RESOLVES_TO, f"{_NO_RECORD} {unix_hosts}"],
        ),
        NetworkAccessPlatformSteps(
            platform="windows",
            steps=[
                f"Check: Resolve-DnsName {host} -Type A",
                _RESOLVES_TO,
                f"{_NO_RECORD} add '<server-lan-address> {host}' to "
                "C:\\Windows\\System32\\drivers\\etc\\hosts from an elevated editor.",
            ],
        ),
    ]


def _trust_steps(
    origin: str, host: str, port: int | None, fingerprint: str | None
) -> list[NetworkAccessPlatformSteps]:
    target = f"{host}:{port}" if port else f"{host}:443"
    verify = (
        f"Compare the certificate's SHA-256 fingerprint with {fingerprint} before trusting it."
        if fingerprint
        else "Ask the operator for the certificate's SHA-256 fingerprint and compare it before trusting it."
    )
    show = (
        f"Show what the server presents: openssl s_client -connect {target} -servername {host} "
        "</dev/null 2>/dev/null | openssl x509 -noout -fingerprint -sha256"
    )
    obtain = (
        "Get the public certificate file (or the CA certificate that issued it) from the operator; "
        "never a private key."
    )
    check = f"Check: curl -sS -o /dev/null -w '%{{http_code}}\\n' {origin}/health"
    return [
        NetworkAccessPlatformSteps(
            platform="macos",
            steps=[
                verify,
                show,
                obtain,
                "Install: sudo security add-trusted-cert -d -r trustRoot "
                "-k /Library/Keychains/System.keychain <certificate-file>",
                check,
            ],
        ),
        NetworkAccessPlatformSteps(
            platform="linux",
            steps=[
                verify,
                show,
                obtain,
                "Debian or Ubuntu: copy it to /usr/local/share/ca-certificates/<name>.crt, then run "
                "sudo update-ca-certificates. Fedora or RHEL: copy it to /etc/pki/ca-trust/source/anchors/, "
                "then run sudo update-ca-trust.",
                check,
            ],
        ),
        NetworkAccessPlatformSteps(
            platform="windows",
            steps=[
                verify,
                obtain,
                "Install from an elevated PowerShell: Import-Certificate -FilePath <certificate-file> "
                "-CertStoreLocation Cert:\\LocalMachine\\Root",
                f'Check: curl.exe -sS -o NUL -w "%{{http_code}}" {origin}/health',
            ],
        ),
        NetworkAccessPlatformSteps(
            platform="node",
            steps=[
                "Node does not use the system store by default. Set NODE_EXTRA_CA_CERTS=<path-to-certificate-file> "
                "before starting the client (this includes Claude Code and MCP clients run by Node).",
                "Never turn off verification with NODE_TLS_REJECT_UNAUTHORIZED=0.",
            ],
        ),
        NetworkAccessPlatformSteps(
            platform="python",
            steps=[
                "Point the client at the certificate: SSL_CERT_FILE=<path-to-certificate-file> for urllib and httpx, "
                "or REQUESTS_CA_BUNDLE=<path-to-certificate-file> for requests.",
                "The file must hold the CA certificate (or the self-signed certificate). "
                "Never pass verify=False.",
            ],
        ),
    ]


def build_network_access() -> NetworkAccess:
    """Describe how a remote host reaches this server, from the configured public origin only."""
    settings = get_settings()
    raw = (settings.public_base_url or "").strip()
    try:
        parts = urlsplit(raw)
        host = parts.hostname or ""
        port = parts.port
    except ValueError:
        parts, host, port = urlsplit(""), "", None
    if parts.scheme not in {"http", "https"} or not host or _is_loopback_host(host):
        return NetworkAccess(mode="loopback_only", summary=LOOPBACK_SUMMARY)
    shown_host = f"[{host}]" if ":" in host else host
    origin = f"{parts.scheme}://{shown_host}" + (f":{port}" if port else "")
    notes = [
        "Use this origin, not 127.0.0.1 or localhost: on a remote host those name that host itself.",
        "The server's loopback address stays for maintenance on the server machine only.",
    ]
    certificate = None
    trust: list[NetworkAccessPlatformSteps] = []
    if parts.scheme == "https":
        certificate = _configured_certificate(
            settings.public_tls_certificate_path, settings.public_tls_fingerprint_sha256
        )
        trust = _trust_steps(
            origin, shown_host, port, certificate.sha256_fingerprint if certificate else None
        )
        if certificate is None:
            notes.append(
                "The server does not know its certificate; ask the operator for the issuer and SHA-256 fingerprint."
            )
    else:
        notes.append("This origin is plain HTTP. Do not send an agent key over it outside a network you fully control.")
    return NetworkAccess(
        mode="lan",
        public_origin=origin,
        host=host,
        port=port,
        summary=f"Connect to {origin}. It is reachable from approved hosts on the same network, not from the internet.",
        certificate=certificate,
        name_resolution_steps=[] if _is_ip_literal(host) else _name_resolution_steps(shown_host),
        trust_steps=trust,
        notes=notes,
    )
