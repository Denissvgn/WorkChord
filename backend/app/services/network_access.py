"""Build the generated "Network access" section from the configured public origin."""
from __future__ import annotations

import hashlib
import ipaddress
import re
import socket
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
_SHARED_ADDRESS_SPACE = ipaddress.ip_network("100.64.0.0/10")
_UNIQUE_LOCAL = ipaddress.ip_network("fc00::/7")
_PRIVATE_SUFFIXES = (".local", ".lan", ".home.arpa", ".internal", ".localdomain", ".home", ".intranet")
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


def _parse_ip(host: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    text = host.strip("[]")
    try:
        return ipaddress.ip_address(text)
    except ValueError:
        pass
    try:  # shorthand and numeric IPv4 forms such as 127.1 or 0x7f.1
        return ipaddress.IPv4Address(socket.inet_aton(text))
    except (OSError, ValueError):
        return None


def _is_loopback_host(host: str) -> bool:
    """Loopback and unspecified addresses name this machine, never a remote server."""
    lowered = host.strip("[]").lower().rstrip(".")
    if lowered in _LOOPBACK_NAMES or lowered.endswith(".localhost"):
        return True
    address = _parse_ip(lowered)
    if address is None:
        return False
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped is not None:
        address = address.ipv4_mapped
    return address.is_loopback or address.is_unspecified


def _is_ip_literal(host: str) -> bool:
    return _parse_ip(host) is not None


def _is_private_host(host: str) -> bool:
    """True for a name or address that only a private network can resolve or route."""
    lowered = host.strip("[]").lower().rstrip(".")
    address = _parse_ip(lowered)
    if address is not None:
        return (
            address.is_private
            or address.is_link_local
            or address in _SHARED_ADDRESS_SPACE
            or address in _UNIQUE_LOCAL
        )
    return "." not in lowered or lowered.endswith(_PRIVATE_SUFFIXES)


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


def _name_resolution_steps(host: str, *, private: bool) -> list[NetworkAccessPlatformSteps]:
    if private:
        expect = "The name must answer with the server's address on this network, not a public or IPv6 one."
        fallback = "If it does not resolve, ask the operator for the name record; a hosts line is the last resort:"
    else:
        expect = "The name is public: any resolver that serves public DNS should answer. If it does not, check your DNS settings."
        fallback = ""
    unix_hosts = f"{fallback} echo '<server-address> {host}' | sudo tee -a /etc/hosts" if private else ""
    windows_hosts = (
        f"{fallback} add '<server-address> {host}' to C:\\Windows\\System32\\drivers\\etc\\hosts "
        "from an elevated editor."
        if private
        else ""
    )
    return [
        NetworkAccessPlatformSteps(
            platform="macos",
            steps=[s for s in (f"Check: dscacheutil -q host -a name {host}", expect, unix_hosts.strip()) if s],
        ),
        NetworkAccessPlatformSteps(
            platform="linux",
            steps=[s for s in (f"Check: getent hosts {host}", expect, unix_hosts.strip()) if s],
        ),
        NetworkAccessPlatformSteps(
            platform="windows",
            steps=[s for s in (f"Check: Resolve-DnsName {host} -Type A", expect, windows_hosts.strip()) if s],
        ),
    ]


def _trust_steps(
    origin: str, host: str, port: int | None, certificate: NetworkAccessCertificate | None
) -> list[NetworkAccessPlatformSteps]:
    target = f"{host}:{port}" if port else f"{host}:443"
    conditional = (
        "Install trust only if your client does not already trust this issuer: run the Check step first, "
        "and skip the install if it succeeds."
    )
    if certificate is not None:
        verify = (
            "Compare the certificate's SHA-256 fingerprint with "
            f"{certificate.sha256_fingerprint_openssl} (the form `openssl x509 -fingerprint -sha256` prints: "
            f"uppercase, colon-separated; the same value as {certificate.sha256_fingerprint}) before trusting it."
        )
    else:
        verify = "Ask the operator for the certificate's SHA-256 fingerprint and compare it before trusting it."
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
                conditional,
                check,
                verify,
                show,
                obtain,
                "Install: sudo security add-trusted-cert -d -r trustRoot "
                "-k /Library/Keychains/System.keychain <certificate-file>",
            ],
        ),
        NetworkAccessPlatformSteps(
            platform="linux",
            steps=[
                conditional,
                check,
                verify,
                show,
                obtain,
                "Debian or Ubuntu: copy it to /usr/local/share/ca-certificates/<name>.crt, then run "
                "sudo update-ca-certificates. Fedora or RHEL: copy it to /etc/pki/ca-trust/source/anchors/, "
                "then run sudo update-ca-trust.",
            ],
        ),
        NetworkAccessPlatformSteps(
            platform="windows",
            steps=[
                conditional,
                f'Check: curl.exe -sS -o NUL -w "%{{http_code}}" {origin}/health',
                verify,
                obtain,
                "Install from an elevated PowerShell: Import-Certificate -FilePath <certificate-file> "
                "-CertStoreLocation Cert:\\LocalMachine\\Root",
            ],
        ),
        NetworkAccessPlatformSteps(
            platform="node",
            steps=[
                conditional,
                "Node does not use the system store by default. If it must trust this issuer, set "
                "NODE_EXTRA_CA_CERTS=<path-to-certificate-file> before starting the client (this adds to the "
                "built-in roots; it includes Claude Code and MCP clients run by Node).",
                "Never turn off verification with NODE_TLS_REJECT_UNAUTHORIZED=0.",
            ],
        ),
        NetworkAccessPlatformSteps(
            platform="python",
            steps=[
                conditional,
                "SSL_CERT_FILE and REQUESTS_CA_BUNDLE replace the default roots, so do not point them at the "
                "certificate alone. Build a combined bundle: "
                "cat \"$(python -c 'import certifi; print(certifi.where())')\" <certificate-file> > <bundle-file>",
                "Then set SSL_CERT_FILE=<bundle-file> for urllib and httpx, or REQUESTS_CA_BUNDLE=<bundle-file> "
                "for requests. Never pass verify=False.",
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
    private = _is_private_host(host)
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
        trust = _trust_steps(origin, shown_host, port, certificate)
        if certificate is None:
            notes.append(
                "The server does not know its certificate; ask the operator for the issuer and SHA-256 fingerprint."
            )
    else:
        notes.append("This origin is plain HTTP. Do not send an agent key over it outside a network you fully control.")
    summary = (
        f"Connect to {origin}. It is a private-network origin: reachable from approved hosts on that network, "
        "not from the internet."
        if private
        else f"Connect to {origin}."
    )
    return NetworkAccess(
        mode="lan" if private else "public",
        public_origin=origin,
        host=host,
        port=port,
        summary=summary,
        certificate=certificate,
        name_resolution_steps=[] if _is_ip_literal(host) else _name_resolution_steps(shown_host, private=private),
        trust_steps=trust,
        notes=notes,
    )
