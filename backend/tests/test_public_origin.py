"""Client-facing links use the configured external origin."""
from __future__ import annotations

import pytest
from starlette.requests import Request

from app.config import get_settings
from app.utils.public_origin import configured_public_origin, external_server_url


def _request(host: str = "workchord.home.arpa:8443", scheme: str = "http") -> Request:
    return Request(
        {
            "type": "http",
            "scheme": scheme,
            "server": ("backend", 8001),
            "path": "/api/agent/team-setup/starting-points",
            "headers": [(b"host", host.encode())],
            "query_string": b"",
        }
    )


@pytest.fixture
def public_base_url(monkeypatch: pytest.MonkeyPatch):
    def configure(value: str) -> None:
        monkeypatch.setenv("PUBLIC_BASE_URL", value)
        get_settings.cache_clear()

    yield configure
    monkeypatch.delenv("PUBLIC_BASE_URL", raising=False)
    get_settings.cache_clear()


def test_configured_origin_replaces_the_plain_http_request_origin(public_base_url) -> None:
    public_base_url("https://workchord.home.arpa:8443/")
    assert external_server_url(_request()) == "https://workchord.home.arpa:8443"


def test_configured_origin_drops_any_path_and_keeps_default_ports_implicit(public_base_url) -> None:
    public_base_url("https://workchord.home.arpa/app/index.html?x=1")
    assert configured_public_origin() == "https://workchord.home.arpa"


def test_unset_origin_falls_back_to_the_request_origin(public_base_url) -> None:
    public_base_url("")
    assert configured_public_origin() is None
    assert external_server_url(_request("localhost:8480")) == "http://localhost:8480"


@pytest.mark.parametrize(
    "value",
    ["workchord.home.arpa", "ftp://workchord.home.arpa", "https://user:pw@workchord.home.arpa", "https://host:notaport"],
)
def test_unusable_origin_is_ignored_rather_than_advertised(public_base_url, value: str) -> None:
    public_base_url(value)
    assert configured_public_origin() is None
    assert external_server_url(_request("localhost:8480")) == "http://localhost:8480"
