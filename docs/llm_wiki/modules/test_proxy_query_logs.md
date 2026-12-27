# test_proxy_query_logs Module

**Path:** `backend/tests/test_proxy_query_logs.py`

## Description

No log of a bundled proxy holds the query string of a request.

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

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `concurrent.futures` | `ThreadPoolExecutor` |
| `dataclasses` | `dataclass`, `field` |
| `functools` | `partial` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `select` | `select` |
| `ssl` | `ssl` |
| `subprocess` | `subprocess` |
| `tests.test_client_address_forwarding` | `SERVER_NAME`, `_docker`, `_docker_available`, `_nginx_image`, `_write_certificate` |
| `time` | `time` |
| `uuid` | `uuid` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/test_client_address_forwarding.py"]
    n1["backend/tests/test_proxy_query_logs.py"]
    n2["backend/tests/test_proxy_reason_headers.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/test_client_address_forwarding.md"
    click n1 "../modules/test_proxy_query_logs.md"
    click n2 "../modules/test_proxy_reason_headers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_proxy_reason_headers](../modules/test_proxy_reason_headers.md) |
| Outbound | [test_client_address_forwarding](../modules/test_client_address_forwarding.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Proxy](../entities/Proxy.md) | 53 | — | — |
| [Directive](../entities/Directive.md) | 135 | — | — |
| [Listener](../entities/test_proxy_query_logs_Listener.md) | 471 | — | — |
| [Probe](../entities/Probe.md) | 483 | — | — |
| [Run](../entities/Run.md) | 687 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_repository_files` | `(root: Path) -> set[str]` | — | The files under ``root`` that Git tracks, and new ones it does not ignore. |
| `proxy_configurations` | `(root: Path) -> list[str]` | — | Every file of the repository at ``root`` that configures an nginx listener. |
| `_configurations_to_read` | `() -> list[str]` | — | What the reading tests run on, asked for while the tests are collected. |
| `parse` | `(config: str) -> Directive` | — | The directives of an nginx configuration as a tree. |
| `_servers` | `(tree: Directive) -> list[Directive]` | — | — |
| `_formats` | `(tree: Directive) -> dict[str, set[str]]` | — | — |
| `unlogged_servers` | `(config: str) -> list[str]` | — | Server blocks that leave their access log to the image. |
| `unsafe_access_logs` | `(config: str) -> list[str]` | — | Access logs, and their formats, that can write a query string. |
| `unsafe_error_logs` | `(config: str) -> list[str]` | — | Error logs that would take the messages nginx quotes a request line in. |
| `_read` | `(path: str) -> str` | — | — |
| `test_every_proxy_configuration_of_the_repository_is_checked` | `() -> None` | — | — |
| `test_every_server_block_has_an_access_log_of_its_own` | `(path: str) -> None` | `@pytest.mark.parametrize('path', CONFIGURATIONS)` | — |
| `test_no_access_log_can_write_a_query_string` | `(path: str) -> None` | `@pytest.mark.parametrize('path', CONFIGURATIONS)` | — |
| `test_the_error_log_takes_only_critical_messages` | `(path: str) -> None` | `@pytest.mark.parametrize('path', CONFIGURATIONS)` | — |
| `_problems` | `(config: str) -> list[str]` | — | — |
| `test_the_reading_check_accepts_path_only_logs_and_no_log` | `() -> None` | — | — |
| `test_the_reading_check_refuses_what_could_write_a_query` | `(added: str, problem: str) -> None` | `@pytest.mark.parametrize(('added', 'problem'), [('server { listen 81; }', 'listen 81;'), ('server { listen 82; location / { access_log off; } }', 'listen 82;'), ('server { listen 83; access_log /dev/stdout; }', 'names no format'), ('server { listen 84; access_log /dev/stdout combined; }', 'names no format'), ('server { listen 85; access_log off; location / { access_log /x main; } }', 'names no format'), ('include /etc/nginx/extra.conf;', 'can bring in logs'), ('server { listen 86; access_log off; error_log /dev/stderr; }', 'below critical'), ('server { listen 87; access_log off; error_log /dev/stderr error; }', 'below critical'), *((f"log_format leak '{variable}';", 'log_format leak writes') for variable in ('$request', '$request_uri', '$args', '${query_string}', '$arg_code', '$http_referer', '$sent_http_location'))])` | — |
| `test_the_reading_check_refuses_a_file_without_an_error_log` | `() -> None` | — | — |
| `_git` | `(root: Path, *arguments: str, text: str = '') -> str` | — | — |
| `_write` | `(root: Path, name: str, text: str = _ADDED) -> None` | — | — |
| `repository` | `(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path` | `@pytest.fixture` | A repository with one tracked file, out of reach of the Git settings here. |
| `test_a_new_configuration_is_found_wherever_it_is_added` | `(repository: Path) -> None` | — | — |
| `test_an_ignored_copy_of_a_configuration_is_not_taken_for_one` | `(repository: Path) -> None` | — | — |
| `test_a_pytest_cache_is_not_taken_for_a_configuration` | `(repository: Path) -> None` | — | — |
| `test_a_tracked_configuration_counts_until_it_is_deleted` | `(repository: Path) -> None` | — | — |
| `test_a_configuration_in_a_merge_conflict_is_listed_once` | `(repository: Path) -> None` | — | — |
| `test_without_a_file_list_the_search_fails_and_says_why` | `(repository: Path, monkeypatch: pytest.MonkeyPatch, case: str, reason: str) -> None` | `@pytest.mark.parametrize(('case', 'reason'), [('no Git command', 'Git is needed'), ('no repository', 'not a git repository'), ('an ignored folder', 'it lists no file'), ('a listing that breaks off', 'broken off')])` | — |
| `test_without_a_file_list_the_reading_tests_read_the_listed_proxies` | `(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `_requests` | `(probe: Probe) -> str` | — | The bytes of one probe. The marker is only ever in a query string. |
| `_cases` | `(listener: Listener) -> list[str]` | — | — |
| `_exchange` | `(container: str, listener: Listener, request: bytes, *, tls: bool, hang_up: bool) -> bytes` | — | Send bytes to a listener and return what it answers. |
| `_send` | `(container: str, probe: Probe) -> None` | — | — |
| `_listeners` | `(rendered: str) -> list[Listener]` | — | Every port of the rendered configuration, by each of its names and another. |
| `_burst` | `(listener: Listener, number: int) -> str` | — | Enough requests at once to reach a request limit. |
| `_exec` | `(container: str, script: str) -> str` | — | Run a shell script in the container and return what it prints. |
| `_run` | `(path: str, directory: Path) -> Run` | — | Render one configuration without a network and send every probe to it. |
| `test_a_running_proxy_writes_no_query_string` | `(path: str, tmp_path: Path) -> None` | `@pytest.mark.allow_network`, `@pytest.mark.parametrize('path', sorted(PROXIES))` | — |
| `_assert_responses_and_log_fields` | `(path: str, result: Run) -> None` | — | Redirects, status codes and the fields operators read are the expected ones. |
