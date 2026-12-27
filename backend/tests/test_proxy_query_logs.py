"""No log of a bundled proxy holds the query string of a request.

Sign-in requests carry state and one-time codes in the query. Two checks cover
every nginx configuration of the repository:

* The reading check parses the file. Every ``server`` block has an access log
  of its own, because a block without one uses the default log of the image,
  which writes the whole request line. Every log format writes only variables
  that cannot hold a query, and the error log takes only critical messages,
  because nginx quotes the request line in an error message.
* The runtime check renders the file in the pinned nginx image without a
  network, sends a marker to every listener, by name and by any other name,
  and searches everything the container wrote.

A new configuration fails the reading check until it is listed in
``PROXIES``, which is what puts it through the runtime check.
"""

from __future__ import annotations

import json
import os
import re
import select
import ssl
import subprocess
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path

import pytest

from tests.test_client_address_forwarding import (
    SERVER_NAME,
    _docker,
    _docker_available,
    _nginx_image,
    _write_certificate,
)


ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_TARGET = "/etc/nginx/templates/default.conf.template"
CONFIG_TARGET = "/etc/nginx/conf.d/default.conf"
# Addresses nothing answers on: a container without a network cannot reach them.
UNREACHABLE = "192.0.2.1"


@dataclass(frozen=True)
class Proxy:
    mounted_at: str
    environment: dict[str, str] = field(default_factory=dict)


PROXIES = {
    "deploy/nginx.production.conf.template": Proxy(
        TEMPLATE_TARGET,
        {"NGINX_ENVSUBST_FILTER": "WORKCHORD_SERVER_NAME", "WORKCHORD_SERVER_NAME": SERVER_NAME},
    ),
    "deploy/nginx.lan-gateway.conf.template": Proxy(
        TEMPLATE_TARGET,
        {
            "NGINX_ENVSUBST_FILTER": "WORKCHORD_LAN_",
            "WORKCHORD_LAN_SERVER_NAME": SERVER_NAME,
            "WORKCHORD_LAN_PUBLIC_HOST": f"{SERVER_NAME}:8443",
            "WORKCHORD_LAN_ALLOWED_NETWORK": "127.0.0.1/32",
            "WORKCHORD_LAN_UPSTREAM": f"{UNREACHABLE}:80",
            "WORKCHORD_LAN_DEX_UPSTREAM": f"{UNREACHABLE}:5556",
        },
    ),
    "frontend/nginx.conf": Proxy(CONFIG_TARGET),
}


# --- Finding and reading the configurations --------------------------------

# Sources and prose may quote a server block; they are not loaded by a proxy.
_SKIPPED_SUFFIXES = {".py", ".md", ".ts", ".tsx", ".js", ".mjs", ".json"}
_SERVER_BLOCK = re.compile(r"(?m)^[^#\n]*\bserver\s*\{")
_LISTEN = re.compile(r"(?m)^[^#\n]*\blisten\s+[^;\n]+;")


def _repository_files(root: Path) -> set[str]:
    """The files under ``root`` that Git tracks, and new ones it does not ignore.

    Caches and ignored copies may quote a server block, so the folder itself is
    not searched. The test fails where Git cannot list the files.
    """
    command = ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
    try:
        listing = subprocess.run(command, capture_output=True, check=False)
    except OSError as error:
        pytest.fail(f"Git is needed to list the files of {root}: {error}")
    # A set, because a file in a merge conflict is listed once for each side.
    names = {os.fsdecode(name) for name in listing.stdout.split(b"\0") if name}
    if listing.returncode or not names:
        reason = listing.stderr.decode(errors="replace").strip() or "it lists no file"
        pytest.fail(f"Git cannot list the files of {root}: {reason}")
    return names


def proxy_configurations(root: Path) -> list[str]:
    """Every file of the repository at ``root`` that configures an nginx listener."""
    found = []
    for name in _repository_files(root):
        path = root / name
        # A tracked file may be gone from the folder.
        if path.suffix in _SKIPPED_SUFFIXES or not path.is_file() or path.stat().st_size > 500_000:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if _SERVER_BLOCK.search(text) and _LISTEN.search(text):
            found.append(name)
    return sorted(found)


def _configurations_to_read() -> list[str]:
    """What the reading tests run on, asked for while the tests are collected.

    Without a file list they read the listed proxies, so that they never run on
    nothing. The listing test then fails and says why.
    """
    try:
        return proxy_configurations(ROOT)
    except pytest.fail.Exception:
        return sorted(PROXIES)


CONFIGURATIONS = _configurations_to_read()


@dataclass
class Directive:
    name: str
    arguments: list[str]
    children: list[Directive] | None = None

    def walk(self):
        yield self
        for child in self.children or []:
            yield from child.walk()


_TOKEN = re.compile(
    r"""(?P<space>\s+|\#[^\n]*)
      | (?P<quoted>'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*")
      | (?P<punctuation>[{};])
      | (?P<word>(?:\$\{[^}]*\}|[^\s{};'"])+)""",
    re.VERBOSE,
)


def parse(config: str) -> Directive:
    """The directives of an nginx configuration as a tree."""
    root = Directive("", [], [])
    open_blocks = [root]
    words: list[str] = []
    for match in _TOKEN.finditer(config):
        kind, value = match.lastgroup, match.group()
        if kind == "word":
            words.append(value)
        elif kind == "quoted":
            words.append(value[1:-1])
        elif value == ";" and words:
            open_blocks[-1].children.append(Directive(words[0], words[1:]))
            words = []
        elif value == "{":
            block = Directive(words[0], words[1:], [])
            open_blocks[-1].children.append(block)
            open_blocks.append(block)
            words = []
        elif value == "}":
            open_blocks.pop()
    assert open_blocks == [root] and not words, "unbalanced configuration"
    return root


def _servers(tree: Directive) -> list[Directive]:
    # ``server host:port;`` inside an upstream has no block.
    return [item for item in tree.walk() if item.name == "server" and item.children is not None]


# What a log format may write. Anything that is not listed is refused: the
# request line, the full URI, the arguments, the referrer (the address of a
# callback page) and the Location of a redirect all carry the query.
SAFE_VARIABLES = frozenset(
    {
        "body_bytes_sent",
        "http_host",
        "http_user_agent",
        "http_x_forwarded_for",
        "remote_addr",
        "request_id",
        "request_method",
        "request_time",
        "server_protocol",
        "status",
        "time_iso8601",
        "time_local",
        "upstream_response_time",
        "upstream_status",
        "uri",
    }
)
_VARIABLE = re.compile(r"\$\{?([A-Za-z0-9_]+)\}?")


def _formats(tree: Directive) -> dict[str, set[str]]:
    return {
        item.arguments[0]: set(_VARIABLE.findall("".join(item.arguments[1:])))
        for item in tree.walk()
        if item.name == "log_format"
    }


def unlogged_servers(config: str) -> list[str]:
    """Server blocks that leave their access log to the image."""
    return [
        " ".join(
            f"{child.name} {' '.join(child.arguments)};"
            for child in server.children
            if child.name in {"listen", "server_name"}
        )
        for server in _servers(parse(config))
        if not any(child.name == "access_log" for child in server.children)
    ]


def unsafe_access_logs(config: str) -> list[str]:
    """Access logs, and their formats, that can write a query string."""
    tree = parse(config)
    formats = _formats(tree)
    problems = [
        f"log_format {name} writes ${variable}"
        for name, variables in formats.items()
        for variable in sorted(variables - SAFE_VARIABLES)
    ]
    for item in tree.walk():
        if item.name == "access_log" and item.arguments[0] != "off":
            # Without a format name nginx writes "combined", with the request line.
            if len(item.arguments) < 2 or item.arguments[1] not in formats:
                problems.append(f"access_log {' '.join(item.arguments)} names no format of this file")
        if item.name == "include":
            problems.append(f"include {' '.join(item.arguments)} can bring in logs this check cannot read")
    return problems


def unsafe_error_logs(config: str) -> list[str]:
    """Error logs that would take the messages nginx quotes a request line in."""
    tree = parse(config)
    top_level = tree.children + [child for item in tree.children if item.name == "http" for child in item.children]
    problems = [
        f"error_log {' '.join(item.arguments)} takes messages below critical"
        for item in tree.walk()
        if item.name == "error_log" and item.arguments[1:] not in (["crit"], ["alert"], ["emerg"])
    ]
    if not any(item.name == "error_log" for item in top_level):
        problems.append("no error_log for the whole file: the image logs from notice upwards")
    return problems


def _read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_every_proxy_configuration_of_the_repository_is_checked() -> None:
    # A new configuration must be listed with the settings that render it.
    assert proxy_configurations(ROOT) == sorted(PROXIES)


@pytest.mark.parametrize("path", CONFIGURATIONS)
def test_every_server_block_has_an_access_log_of_its_own(path: str) -> None:
    assert unlogged_servers(_read(path)) == []


@pytest.mark.parametrize("path", CONFIGURATIONS)
def test_no_access_log_can_write_a_query_string(path: str) -> None:
    assert unsafe_access_logs(_read(path)) == []


@pytest.mark.parametrize("path", CONFIGURATIONS)
def test_the_error_log_takes_only_critical_messages(path: str) -> None:
    assert unsafe_error_logs(_read(path)) == []


SAFE_CONFIGURATION = """
error_log /dev/stderr crit;
log_format paths '$request_method $uri $status';
upstream app { server app:80; }
server {
    listen 80;  # server { listen 81; }
    server_name ${NAME};
    access_log /dev/stdout paths;
    return 308 https://${NAME}$request_uri;
}
"""


def _problems(config: str) -> list[str]:
    return unlogged_servers(config) + unsafe_access_logs(config) + unsafe_error_logs(config)


def test_the_reading_check_accepts_path_only_logs_and_no_log() -> None:
    assert _problems(SAFE_CONFIGURATION) == []
    assert _problems(SAFE_CONFIGURATION.replace("/dev/stdout paths", "off")) == []


@pytest.mark.parametrize(
    ("added", "problem"),
    [
        ("server { listen 81; }", "listen 81;"),
        # A log in a location does not cover the other requests of the server.
        ("server { listen 82; location / { access_log off; } }", "listen 82;"),
        ("server { listen 83; access_log /dev/stdout; }", "names no format"),
        ("server { listen 84; access_log /dev/stdout combined; }", "names no format"),
        ("server { listen 85; access_log off; location / { access_log /x main; } }", "names no format"),
        ("include /etc/nginx/extra.conf;", "can bring in logs"),
        ("server { listen 86; access_log off; error_log /dev/stderr; }", "below critical"),
        ("server { listen 87; access_log off; error_log /dev/stderr error; }", "below critical"),
        *(
            (f"log_format leak '{variable}';", "log_format leak writes")
            for variable in (
                "$request",
                "$request_uri",
                "$args",
                "${query_string}",
                "$arg_code",
                "$http_referer",
                "$sent_http_location",
            )
        ),
    ],
)
def test_the_reading_check_refuses_what_could_write_a_query(added: str, problem: str) -> None:
    problems = _problems(SAFE_CONFIGURATION + added)
    assert len(problems) == 1 and problem in problems[0], problems


def test_the_reading_check_refuses_a_file_without_an_error_log() -> None:
    config = SAFE_CONFIGURATION.replace("error_log /dev/stderr crit;", "")
    assert [problem.split(":")[0] for problem in _problems(config)] == ["no error_log for the whole file"]


# --- What is searched for configurations -----------------------------------

_ADDED = "server {\n    listen 80;\n}\n"


def _git(root: Path, *arguments: str, text: str = "") -> str:
    command = ["git", "-C", str(root), *arguments]
    return subprocess.run(command, input=text, capture_output=True, text=True, check=True).stdout


def _write(root: Path, name: str, text: str = _ADDED) -> None:
    (root / name).parent.mkdir(parents=True, exist_ok=True)
    (root / name).write_text(text, encoding="utf-8")


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository with one tracked file, out of reach of the Git settings here."""
    # A Git hook sets variables that would turn these commands onto its repository.
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "no-settings"))  # ignore rules of the user
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    root = tmp_path / "repository"
    _git(tmp_path, "init", "-q", "--template=", str(root))
    _write(root, "tracked", "no configuration\n")
    _git(root, "add", "tracked")
    return root


def test_a_new_configuration_is_found_wherever_it_is_added(repository: Path) -> None:
    for name in ("deploy/nginx.other.conf.template", "gateway.conf", "a/b/site", "två ord/prøxy.conf"):
        _write(repository, name)
    _write(repository, ".gitignore", "node_modules/\n")
    _write(repository, "node_modules/x/nginx.conf")
    _write(repository, "docs/proxy.md")
    _write(repository, "settings.conf", "listen = 1\n")
    assert proxy_configurations(repository) == [
        "a/b/site",
        "deploy/nginx.other.conf.template",
        "gateway.conf",
        "två ord/prøxy.conf",
    ]


def test_an_ignored_copy_of_a_configuration_is_not_taken_for_one(repository: Path) -> None:
    _write(repository, ".gitignore", "drafts/\n")
    _write(repository, "drafts/nginx.conf")
    _write(repository, "gateway.conf")
    assert proxy_configurations(repository) == ["gateway.conf"]


def test_a_pytest_cache_is_not_taken_for_a_configuration(repository: Path) -> None:
    # pytest ignores its own cache and keeps the test ids in it, and the ids of
    # this file quote server blocks.
    _write(repository, ".pytest_cache/.gitignore", "*\n")
    _write(repository, ".pytest_cache/v/cache/nodeids", '["test_one[server { listen 81; }]"]\n')
    _write(repository, "gateway.conf")
    assert proxy_configurations(repository) == ["gateway.conf"]


def test_a_tracked_configuration_counts_until_it_is_deleted(repository: Path) -> None:
    _write(repository, ".gitignore", "*.conf\n")
    _write(repository, "kept.conf")
    _write(repository, "deleted.conf")
    _git(repository, "add", "--force", "kept.conf", "deleted.conf")
    (repository / "deleted.conf").unlink()
    try:
        found = proxy_configurations(repository)
    except FileNotFoundError as error:
        pytest.fail(f"a deleted file that is still tracked breaks the search: {error}")
    assert found == ["kept.conf"]


def test_a_configuration_in_a_merge_conflict_is_listed_once(repository: Path) -> None:
    _write(repository, "gateway.conf")
    blob = _git(repository, "hash-object", "-w", "gateway.conf").strip()
    sides = "".join(f"100644 {blob} {stage}\tgateway.conf\n" for stage in (1, 2, 3))
    _git(repository, "update-index", "--index-info", text=sides)
    assert proxy_configurations(repository) == ["gateway.conf"]


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("no Git command", "Git is needed"),
        ("no repository", "not a git repository"),
        ("an ignored folder", "it lists no file"),
        ("a listing that breaks off", "broken off"),
    ],
)
def test_without_a_file_list_the_search_fails_and_says_why(
    repository: Path, monkeypatch: pytest.MonkeyPatch, case: str, reason: str
) -> None:
    root = repository.parent / "plain" if case == "no repository" else repository / "copy"
    _write(root, "gateway.conf")
    _write(repository, ".gitignore", "copy/\n")
    programs = repository.parent / "programs"
    if case == "no Git command":
        monkeypatch.setenv("PATH", str(programs))
    if case == "a listing that breaks off":
        _write(programs, "git", "#!/bin/sh\necho gateway.conf\necho 'fatal: broken off' >&2\nexit 128\n")
        (programs / "git").chmod(0o755)
        monkeypatch.setenv("PATH", str(programs))
    with pytest.raises(pytest.fail.Exception, match=reason):
        proxy_configurations(root)


def test_without_a_file_list_the_reading_tests_read_the_listed_proxies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PATH", str(tmp_path / "no-programs"))
    assert _configurations_to_read() == sorted(PROXIES)


# --- The rendered configurations in nginx ----------------------------------

OTHER_NAME = "other.invalid"
MARKER = "QUERYMARKER"
_LONG = "a" * 9000


@dataclass(frozen=True)
class Listener:
    port: int
    tls: bool
    host: str
    sni: str

    @property
    def scheme(self) -> str:
        return "https" if self.tls else "http"


@dataclass
class Probe:
    listener: Listener
    case: str
    number: int
    status: str = ""
    location: str = ""

    @property
    def path(self) -> str:
        # Under /api/ every configuration forwards the request and logs this path.
        return f"/api/probe-{self.number}"

    @property
    def marker(self) -> str:
        return f"{MARKER}-{self.number}"


def _requests(probe: Probe) -> str:
    """The bytes of one probe. The marker is only ever in a query string."""
    host, marker, path = probe.listener.host, probe.marker, probe.path
    query = f"?code={marker}&state={marker}"
    target = f"{path}{query}"
    page = f"/probe-{probe.number}"
    headers = f"Host: {host}\r\nConnection: close\r\n"
    referrer = f"Referer: {probe.listener.scheme}://{host}/api/auth/callback{query}\r\n"
    return {
        "app": f"GET {target} HTTP/1.1\r\n{headers}\r\n",
        "sign-in callback": f"GET /api/auth/callback{query} HTTP/1.1\r\n{headers}\r\n",
        "sign-in provider": f"GET /dex/auth{query} HTTP/1.1\r\n{headers}\r\n",
        "post": f"POST {target} HTTP/1.1\r\n{headers}Content-Length: 1\r\n\r\nx",
        "referrer of a page": f"GET {page} HTTP/1.1\r\n{headers}{referrer}\r\n",
        "referrer of an API call": f"GET {path} HTTP/1.1\r\n{headers}{referrer}\r\n",
        "refused path": f"GET /metrics{query} HTTP/1.1\r\n{headers}\r\n",
        "refused method": f"TRACE {target} HTTP/1.1\r\n{headers}\r\n",
        "body too large": f"POST {target} HTTP/1.1\r\n{headers}Content-Length: 99999999\r\n\r\n",
        "bad request line": f"GET {target} HTTP/1.1 extra\r\n{headers}\r\n",
        "bad method": f"g<t {target} HTTP/1.1\r\n{headers}\r\n",
        "bad header": f"GET {target} HTTP/1.1\r\n{headers}Bad\x01Header: 1\r\n\r\n",
        "no host": f"GET {target} HTTP/1.1\r\nConnection: close\r\n\r\n",
        "bad length": f"POST {target} HTTP/1.1\r\n{headers}Content-Length: x\r\n\r\n",
        "unknown coding": f"POST {target} HTTP/1.1\r\n{headers}Transfer-Encoding: gzip\r\n\r\n",
        "unknown version": f"GET {target} HTTP/9.9\r\n{headers}\r\n",
        "HTTP/0.9": f"GET {target}\r\n",
        "address too long": f"GET {target}&more={_LONG} HTTP/1.1\r\n{headers}\r\n",
        "header too long": f"GET {target} HTTP/1.1\r\n{headers}X-Long: {_LONG}\r\n\r\n",
        "referrer too long": f"GET {path} HTTP/1.1\r\n{headers}{referrer[:-2]}{_LONG}\r\n\r\n",
        "closed in the headers": f"GET {target} HTTP/1.1\r\nHost: {host}\r\n",
        "closed in the body": f"POST {target} HTTP/1.1\r\n{headers}Content-Length: 100\r\n\r\nx",
    }[probe.case]


def _cases(listener: Listener) -> list[str]:
    cases = [
        "app",
        "sign-in callback",
        "sign-in provider",
        "post",
        "referrer of a page",
        "referrer of an API call",
        "refused path",
        "refused method",
        "body too large",
        "bad request line",
        "bad method",
        "bad header",
        "no host",
        "bad length",
        "unknown coding",
        "unknown version",
        "HTTP/0.9",
        "address too long",
        "header too long",
        "referrer too long",
        "closed in the headers",
        "closed in the body",
    ]
    if listener.tls:
        cases.append("plain HTTP on the TLS port")
    return cases


def _exchange(container: str, listener: Listener, request: bytes, *, tls: bool, hang_up: bool) -> bytes:
    """Send bytes to a listener and return what it answers.

    The container has no network and no TLS tool, so TLS runs here in memory and
    ``nc`` inside the container carries the bytes to the listener. ``nc`` ends
    when the connection has been quiet for a second (``-w``), answered or not.
    """
    process = subprocess.Popen(
        ["docker", "exec", "-i", container, "nc", "-w", "1", "127.0.0.1", str(listener.port)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0,
    )
    deadline = time.monotonic() + 20

    def receive() -> bytes:
        ready, _, _ = select.select([process.stdout], [], [], max(0.0, deadline - time.monotonic()))
        return os.read(process.stdout.fileno(), 65536) if ready else b""

    answer = b""
    try:
        if not tls:
            process.stdin.write(request)
            if hang_up:
                process.stdin.close()
            return b"".join(iter(receive, b""))
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        incoming, outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
        connection = context.wrap_bio(incoming, outgoing, server_hostname=listener.sni or None)

        def send() -> None:
            data = outgoing.read()
            if data and not process.stdin.closed:
                process.stdin.write(data)

        def fill() -> None:
            data = receive()
            if data:
                incoming.write(data)
            else:
                incoming.write_eof()

        while True:
            try:
                connection.do_handshake()
                break
            except ssl.SSLWantReadError:
                send()
                fill()
        connection.write(request)
        send()
        if hang_up:
            process.stdin.close()
        while True:
            try:
                data = connection.read(65536)
                if not data:
                    return answer
                answer += data
            except ssl.SSLWantReadError:
                send()
                fill()
    except (BrokenPipeError, ssl.SSLError):
        return answer  # The listener closed the connection.
    finally:
        process.kill()
        process.wait()


def _send(container: str, probe: Probe) -> None:
    listener = probe.listener
    plain_on_tls = probe.case == "plain HTTP on the TLS port"
    request = _requests(Probe(listener, "app", probe.number) if plain_on_tls else probe)
    answer = _exchange(
        container, listener, request.encode("latin-1"),
        tls=listener.tls and not plain_on_tls, hang_up=probe.case.startswith("closed"),
    )
    for line in answer.decode("latin-1").split("\r\n\r\n")[0].split("\r\n"):
        if line.startswith("HTTP/"):
            probe.status = line.split()[1]
        elif line.startswith("Location: "):
            probe.location = line.split(" ", 1)[1]


def _listeners(rendered: str) -> list[Listener]:
    """Every port of the rendered configuration, by each of its names and another."""
    ports: dict[tuple[int, bool], list[str]] = {}
    for server in _servers(parse(rendered)):
        names = [
            name
            for child in server.children
            if child.name == "server_name"
            for name in child.arguments
            if name != "_"
        ]
        for child in server.children:
            if child.name == "listen":
                port = int(child.arguments[0].rsplit(":", 1)[-1])
                ports.setdefault((port, "ssl" in child.arguments), []).extend(names)
    listeners = []
    for (port, tls), names in sorted(ports.items()):
        assert names, f"port {port} has no server name to probe"
        for name in [*names, OTHER_NAME]:
            listeners.append(Listener(port, tls, name, name))
        if tls:
            # nginx picks the certificate by the TLS name and the server by Host,
            # and a client may send no TLS name at all.
            listeners.append(Listener(port, tls, names[0], OTHER_NAME))
            listeners.append(Listener(port, tls, OTHER_NAME, names[0]))
            listeners.append(Listener(port, tls, names[0], ""))
    return listeners


def _burst(listener: Listener, number: int) -> str:
    """Enough requests at once to reach a request limit."""
    url = f"{listener.scheme}://{listener.host}:{listener.port}/api/burst?code={MARKER}-{number}&n=[1-150]"
    return (
        "curl -sk -o /dev/null --max-time 10 --parallel --parallel-immediate --parallel-max 100"
        f" --resolve {listener.host}:{listener.port}:127.0.0.1 -w '%{{http_code}}\\n' '{url}' 2>/dev/null\n"
    )


@dataclass
class Run:
    probes: list[Probe]
    burst_statuses: set[str]
    denied_status: str
    stdout: str
    stderr: str
    files_with_marker: str

    def probe(self, case: str, scheme: str, host: str) -> Probe:
        return next(
            probe
            for probe in self.probes
            if probe.case == case
            and probe.listener.scheme == scheme
            and probe.listener.host == probe.listener.sni == host
        )


def _exec(container: str, script: str) -> str:
    """Run a shell script in the container and return what it prints."""
    result = subprocess.run(
        ["docker", "exec", "-i", container, "sh"],
        input=script,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=600,
        check=False,
    )
    return result.stdout


def _run(path: str, directory: Path) -> Run:
    """Render one configuration without a network and send every probe to it."""
    proxy = PROXIES[path]
    tls = directory / "tls"
    _write_certificate(tls)
    container = f"proxy-logs-{uuid.uuid4().hex[:10]}"
    settings = [arg for key, value in proxy.environment.items() for arg in ("-e", f"{key}={value}")]
    try:
        _docker(
            "run", "-d", "--name", container, "--network", "none",
            "--add-host", f"frontend:{UNREACHABLE}", "--add-host", f"backend:{UNREACHABLE}",
            *settings,
            "-v", f"{ROOT / path}:{proxy.mounted_at}:ro",
            "-v", f"{tls}:/etc/workchord/tls:ro",
            _nginx_image(),
        )
        # nginx writes its process id after it has opened every listener.
        deadline = time.monotonic() + 30
        while _exec(container, "test -s /run/nginx.pid && echo ready\n") != "ready\n":
            assert time.monotonic() < deadline, subprocess.run(["docker", "logs", container])
            time.sleep(0.2)
        listeners = _listeners(_exec(container, f"cat {CONFIG_TARGET}"))
        probes: list[Probe] = []
        for listener in listeners:
            for case in _cases(listener):
                probes.append(Probe(listener, case, len(probes) + 1))
        with ThreadPoolExecutor(max_workers=16) as pool:
            list(pool.map(partial(_send, container), probes))
        named = [listener for listener in listeners if listener.host == listener.sni != OTHER_NAME]
        burst_statuses: set[str] = set()
        for number, listener in enumerate(named, len(probes) + 1):
            burst_statuses.update(_exec(container, _burst(listener, number)).split())
        # A client outside the allowed network, where a configuration has one.
        first = named[0]
        denied_status = _exec(
            container,
            "curl -sk -o /dev/null --max-time 10 --interface 127.0.0.2 -w '%{http_code}'"
            f" --resolve {first.host}:{first.port}:127.0.0.1"
            f" '{first.scheme}://{first.host}:{first.port}/denied?code={MARKER}-denied'\n",
        )
        time.sleep(1)  # The last connections end when their client has gone.
        logs = subprocess.run(
            ["docker", "logs", container], capture_output=True, text=True, errors="replace", check=True
        )
        # The files written since nginx started, such as a log beside the two streams.
        files = _exec(
            container,
            f"find / -xdev -type f -newer /run/nginx.pid -exec grep -l {MARKER} {{}} + 2>/dev/null\n",
        )
    finally:
        subprocess.run(["docker", "rm", "-f", container], capture_output=True)
    return Run(probes, burst_statuses, denied_status, logs.stdout, logs.stderr, files)


@pytest.mark.allow_network
@pytest.mark.parametrize("path", sorted(PROXIES))
def test_a_running_proxy_writes_no_query_string(path: str, tmp_path: Path) -> None:
    # One run for each configuration: the assertions share it.
    if not _docker_available():
        pytest.skip("Docker daemon is required to run nginx")
    result = _run(path, tmp_path)
    # Without this a silent proxy, or a search of the wrong output, would pass.
    missing = [
        str(probe.listener)
        for probe in result.probes
        if probe.case == "app" and not re.search(rf"{probe.path}(?!\d)", result.stdout)
    ]
    assert not missing, f"{path} wrote no access line for: {missing}"
    leaked = [
        f"{probe.case} to {probe.listener}: {line[:300]}"
        for probe in result.probes
        for line in (result.stdout + result.stderr).splitlines()
        if re.search(rf"{probe.marker}(?!\d)", line)
    ]
    assert not leaked, f"{path}: {len(leaked)} leaks, for example\n" + "\n".join(leaked[:20])
    # The bursts and the refused client, then the files.
    assert MARKER not in result.stdout + result.stderr, path
    assert result.files_with_marker == "", path
    _assert_responses_and_log_fields(path, result)


def _assert_responses_and_log_fields(path: str, result: Run) -> None:
    """Redirects, status codes and the fields operators read are the expected ones."""

    def status(case: str, scheme: str, host: str) -> str:
        return result.probe(case, scheme, host).status

    def line(probe: Probe) -> str:
        return next(
            text for text in result.stdout.splitlines() if re.search(rf"{probe.path}(?!\d)", text)
        )

    def json_line(probe: Probe, keys: list[str]) -> None:
        entry = json.loads(line(probe))
        assert list(entry) == keys
        assert entry["path"] == probe.path and entry["method"] == "GET"
        assert str(entry["status"]) == probe.status

    if path == "deploy/nginx.production.conf.template":
        redirect = result.probe("app", "http", SERVER_NAME)
        assert redirect.status == "308"
        # The redirect keeps the query; only the log leaves it out.
        assert redirect.location == (
            f"https://{SERVER_NAME}{redirect.path}?code={redirect.marker}&state={redirect.marker}"
        )
        assert status("app", "http", OTHER_NAME) == ""  # closed without an answer
        assert status("app", "https", OTHER_NAME) == ""
        assert status("app", "https", SERVER_NAME) == "502"
        assert status("refused path", "https", SERVER_NAME) == "404"
        assert "503" in result.burst_statuses
        json_line(
            result.probe("app", "https", SERVER_NAME),
            ["timestamp", "request_id", "method", "path", "status", "upstream_status",
             "request_seconds", "upstream_seconds", "bytes"],
        )
        # The servers that only redirect or drop keep the client address in the
        # line they had, without the query and without the referrer.
        for scheme, host, answer in (
            ("http", SERVER_NAME, "308"),
            ("http", OTHER_NAME, "444"),
            ("https", OTHER_NAME, "444"),
        ):
            probe = result.probe("app", scheme, host)
            assert re.fullmatch(
                rf'127\.0\.0\.1 - - \[[^\]]+\] "GET {probe.path} HTTP/1\.1" {answer} \d+ "-" "-" "-"',
                line(probe),
            ), line(probe)
    elif path == "deploy/nginx.lan-gateway.conf.template":
        assert status("app", "https", SERVER_NAME) == "502"
        assert status("app", "https", OTHER_NAME) == ""
        assert status("sign-in provider", "https", SERVER_NAME) == "502"
        assert status("refused path", "https", SERVER_NAME) == "404"
        assert result.denied_status == "403"
        json_line(
            result.probe("app", "https", SERVER_NAME),
            ["timestamp", "request_id", "remote_addr", "host", "method", "path", "status",
             "upstream_status", "request_seconds", "bytes"],
        )
    else:
        assert status("referrer of a page", "http", "localhost") == "200"
        assert status("referrer of a page", "http", OTHER_NAME) == "200"
        assert status("refused path", "http", "localhost") == "404"
        assert status("sign-in callback", "http", "localhost") == "502"
        json_line(
            result.probe("app", "http", "localhost"),
            ["timestamp", "request_id", "remote_addr", "method", "path", "status",
             "upstream_status", "request_seconds", "bytes"],
        )
