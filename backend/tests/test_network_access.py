"""The generated network-access section follows the configured public origin only."""
from __future__ import annotations

import datetime as dt
import hashlib
from pathlib import Path

import httpx
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from app.config import get_settings
from app.main import app as main_app
from app.schemas.agent_team_setup import AgentTeamRuntimeHandoff, ensure_agent_team_secret_free
from app.services.network_access import build_network_access


def _certificate_pem(tmp_path: Path, *, with_key: bool = False) -> tuple[Path, str]:
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name(
        [
            x509.NameAttribute(NameOID.COMMON_NAME, "Example Home CA"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Example Household"),
        ]
    )
    now = dt.datetime.now(dt.UTC)
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now)
        .not_valid_after(now + dt.timedelta(days=30))
        .sign(key, hashes.SHA256())
    )
    pem = certificate.public_bytes(serialization.Encoding.PEM)
    if with_key:
        pem += key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    path = tmp_path / "server.pem"
    path.write_bytes(pem)
    digest = hashlib.sha256(certificate.public_bytes(serialization.Encoding.DER)).hexdigest()
    return path, digest


def _configure(monkeypatch: pytest.MonkeyPatch, **values: str) -> None:
    settings = get_settings()
    for name in ("public_base_url", "public_tls_certificate_path", "public_tls_fingerprint_sha256"):
        monkeypatch.setattr(settings, name, values.get(name, ""))


@pytest.mark.parametrize(
    "origin",
    [
        "",
        "http://127.0.0.1:8480",
        "https://localhost:8443",
        "http://[::1]:8480",
        "not a url",
        "http://127.1:8480",
        "http://127.255.0.9",
        "http://0.0.0.0:8480",
        "http://[::]:8480",
        "http://[::ffff:127.0.0.1]:8480",
    ],
)
def test_without_a_lan_origin_the_section_says_loopback_only(
    monkeypatch: pytest.MonkeyPatch, origin: str
) -> None:
    _configure(monkeypatch, public_base_url=origin)

    access = build_network_access()

    assert access.mode == "loopback_only"
    assert access.summary.startswith("Loopback only")
    assert access.public_origin is None
    assert access.certificate is None
    assert access.trust_steps == [] and access.name_resolution_steps == []


@pytest.mark.parametrize(
    "origin",
    [
        "https://workchord.home.arpa:8443",
        "https://workchord.lan",
        "https://box.local:8443",
        "https://wc.internal",
        "https://workchord",
        "https://10.1.2.3:8443",
        "https://192.0.2.10",
        "https://172.20.0.5",
        "https://100.64.1.1",
        "https://[fd12:3456::1]:8443",
    ],
)
def test_private_origins_are_lan(monkeypatch: pytest.MonkeyPatch, origin: str) -> None:
    _configure(monkeypatch, public_base_url=origin)

    access = build_network_access()

    assert access.mode == "lan"
    assert "not from the internet" in access.summary


def test_public_origin_gets_neutral_text_and_conditional_trust(monkeypatch: pytest.MonkeyPatch) -> None:
    _configure(monkeypatch, public_base_url="https://workchord.example.com")

    access = build_network_access()

    assert access.mode == "public"
    assert access.public_origin == "https://workchord.example.com"
    assert "internet" not in access.summary
    text = " ".join(step for item in access.name_resolution_steps for step in item.steps)
    assert "public DNS" in text and "/etc/hosts" not in text and "LAN" not in text
    for item in access.trust_steps:
        assert item.steps[0].startswith("Install trust only if your client does not already trust")


def test_python_trust_builds_a_combined_bundle_and_fingerprint_has_both_forms(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    path, digest = _certificate_pem(tmp_path)
    _configure(
        monkeypatch,
        public_base_url="https://workchord.home.arpa",
        public_tls_certificate_path=str(path),
    )

    access = build_network_access()

    python = next(item for item in access.trust_steps if item.platform == "python")
    assert any("certifi" in step and "<bundle-file>" in step for step in python.steps)
    assert not any("SSL_CERT_FILE=<path-to-certificate-file>" in step for step in python.steps)
    assert access.certificate is not None
    colon = ":".join(digest.upper()[i : i + 2] for i in range(0, 64, 2))
    assert access.certificate.sha256_fingerprint_openssl == colon
    assert colon in " ".join(step for item in access.trust_steps for step in item.steps)


def test_lan_origin_lists_url_certificate_and_per_os_steps(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    path, digest = _certificate_pem(tmp_path)
    _configure(
        monkeypatch,
        public_base_url="https://workchord.home.arpa:8443/",
        public_tls_certificate_path=str(path),
    )

    access = build_network_access()

    assert access.mode == "lan"
    assert access.public_origin == "https://workchord.home.arpa:8443"
    assert access.certificate is not None
    assert access.certificate.sha256_fingerprint == digest
    assert access.certificate.issuer == "Example Home CA, Example Household"
    assert access.certificate.self_signed is True
    assert {item.platform for item in access.trust_steps} == {
        "macos", "linux", "windows", "node", "python"
    }
    assert {item.platform for item in access.name_resolution_steps} == {"macos", "linux", "windows"}
    text = access.model_dump_json()
    assert digest in text
    assert "workchord.home.arpa" in text
    assert "NODE_TLS_REJECT_UNAUTHORIZED=0" in text  # only as a warning
    assert "curl -k" not in text
    assert "PRIVATE KEY" not in text


def test_configured_fingerprint_is_normalised_and_used_without_a_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fingerprint = "AB:" * 31 + "AB"
    _configure(
        monkeypatch,
        public_base_url="https://lan.example.test",
        public_tls_fingerprint_sha256=fingerprint,
    )

    certificate = build_network_access().certificate

    assert certificate is not None
    assert certificate.sha256_fingerprint == "ab" * 32
    assert certificate.issuer is None
    assert certificate.source == "configured_fingerprint"


def test_a_file_that_holds_a_private_key_is_ignored_and_never_published(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    path, _ = _certificate_pem(tmp_path, with_key=True)
    _configure(
        monkeypatch,
        public_base_url="https://lan.example.test:8443",
        public_tls_certificate_path=str(path),
    )

    access = build_network_access()

    assert access.certificate is None
    assert any("does not know its certificate" in note for note in access.notes)
    assert "PRIVATE KEY" not in access.model_dump_json()


def test_unreadable_certificate_path_falls_back_without_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _configure(
        monkeypatch,
        public_base_url="https://lan.example.test",
        public_tls_certificate_path=str(tmp_path / "missing.pem"),
    )

    assert build_network_access().certificate is None


def test_ip_literal_origin_has_no_name_resolution_steps(monkeypatch: pytest.MonkeyPatch) -> None:
    _configure(monkeypatch, public_base_url="https://192.0.2.10:8443")

    access = build_network_access()

    assert access.mode == "lan"
    assert access.name_resolution_steps == []


def test_http_origin_has_no_trust_steps_and_warns(monkeypatch: pytest.MonkeyPatch) -> None:
    _configure(monkeypatch, public_base_url="http://workchord.home.arpa:8480")

    access = build_network_access()

    assert access.trust_steps == []
    assert any("plain HTTP" in note for note in access.notes)


def test_handoff_accepts_the_section_as_secret_free(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    path, _ = _certificate_pem(tmp_path)
    _configure(
        monkeypatch,
        public_base_url="https://workchord.home.arpa:8443",
        public_tls_certificate_path=str(path),
    )

    ensure_agent_team_secret_free(build_network_access().model_dump(mode="json"))
    assert "network_access" in AgentTeamRuntimeHandoff.model_fields


@pytest.mark.asyncio
@pytest.mark.parametrize("lan", [False, True])
async def test_agent_connect_document_carries_the_section(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, lan: bool
) -> None:
    from app.routers import agent_connect
    from app.services.agent_skill_bundle_service import AgentSkillBundleService

    path, digest = _certificate_pem(tmp_path)
    if lan:
        _configure(
            monkeypatch,
            public_base_url="https://workchord.home.arpa:8443",
            public_tls_certificate_path=str(path),
        )
    else:
        _configure(monkeypatch)

    async def empty_service() -> AgentSkillBundleService:
        return AgentSkillBundleService(tmp_path / "none")

    main_app.dependency_overrides[agent_connect.get_agent_connect_bundle_service] = empty_service
    try:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=main_app), base_url="http://workchord.test"
        ) as client:
            response = await client.get("/.well-known/workchord/agent-connect.json")
    finally:
        main_app.dependency_overrides.pop(agent_connect.get_agent_connect_bundle_service, None)

    assert response.status_code == 200
    access = response.json()["network_access"]
    if lan:
        assert access["mode"] == "lan"
        assert access["public_origin"] == "https://workchord.home.arpa:8443"
        assert access["certificate"]["sha256_fingerprint"] == digest
    else:
        assert access["mode"] == "loopback_only"
        assert access["certificate"] is None
