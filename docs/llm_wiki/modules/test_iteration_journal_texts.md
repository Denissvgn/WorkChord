# test_iteration_journal_texts Module

**Path:** `backend/tests/test_iteration_journal_texts.py`

## Description

Check the text a journal keeps of a hold or an outside failure, and that no other text of an exception is saved.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_ci`, `iteration_dispatch`, `iteration_publish`, `iteration_release`, `iteration_supervisor` |
| `app.cli.iteration_ci` | `Hold`, `journal_text`, `load_json`, `naming_files_beside`, `repeated` |
| `ast` | `ast` |
| `builtins` | `builtins` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `io` | `io` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pwd` | `pwd` |
| `pytest` | `pytest` |
| `re` | `re` |
| `socket` | `socket` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.support.host_names` | `CHECKOUT`, `HOME`, `HOOKS`, `INPUT`, `PROFILES`, `REVIEWS`, `ROOT`, `STATE`, `TEMPORARY`, `names_host`, `saved_host_names` |
| `tests.support.unusable_input` | `STATES`, `saved`, `shown`, `unusable` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_dispatch.py"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["backend/app/cli/iteration_release.py"]
    n4["backend/app/cli/iteration_supervisor.py"]
    n5["backend/tests/support/host_names.py"]
    n6["backend/tests/support/unusable_input.py"]
    n7["backend/tests/test_iteration_journal_texts.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n0
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n5 --> n0
    n5 --> n3
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_dispatch.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_release.md"
    click n4 "../modules/iteration_supervisor.md"
    click n5 "../modules/host_names.md"
    click n6 "../modules/unusable_input.md"
    click n7 "../modules/test_iteration_journal_texts.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_dispatch](../modules/iteration_dispatch.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [iteration_supervisor](../modules/iteration_supervisor.md) |
| Outbound | [host_names](../modules/host_names.md) |
| Outbound | [unusable_input](../modules/unusable_input.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Odd](../entities/Odd.md) | 155 | `OSError` | An error whose contents cannot be read. |
| [Lookups](../entities/Lookups.md) | 229 | — | Everything that asks this host for something fails and is written down, from the moment that ``start`` is called. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `spoken_exceptions` | `(source)` | — | The functions of a module that turn an exception into text or read a text from it. |
| `test_exceptions_become_saved_text_in_one_place_only` | `()` | — | — |
| `test_a_new_place_that_saves_the_text_of_an_exception_is_found` | `(use)` | `@pytest.mark.parametrize('use', ['str(exc)', 'f"failed: {exc}"', 'repr(exc)', 'exc.strerror', '"%s" % str(exc)'])` | — |
| `test_a_repeated_hold_is_read_like_an_exception` | `()` | — | — |
| `test_every_part_of_a_difficult_path_is_found` | `(tmp_path)` | — | — |
| `test_unusable_input_has_a_text_for_the_person_and_one_for_the_journal` | `(tmp_path, state, place, named)` | `@pytest.mark.parametrize('state', STATES)`, `@pytest.mark.parametrize('place,named', [('deliveries', True), ('deliveries/release-10.json.evidence', True), (HOME, False), ('deliveries/below', False), ('deliveries/other.evidence', False)])` | — |
| `test_file_is_named_only_by_a_command_that_said_where_its_journal_is` | `(tmp_path, monkeypatch)` | — | — |
| `test_command_that_starts_without_a_working_directory_names_absolute_paths_only` | `(tmp_path, monkeypatch)` | — | — |
| `with_contents` | `(exc, **contents)` | — | — |
| `request` | `(url = 'https://a.test/api/tasks/7?x=1')` | — | — |
| `lookups` | `()` | `@pytest.fixture` | — |
| `started` | `(request, tmp_path, monkeypatch)` | `@pytest.fixture(params=['', 'working directory removed'])` | A command that knows where its journals are; its working directory may be removed since. |
| `test_journal_keeps_our_own_text_or_only_facts_and_looks_nothing_up` | `(started, lookups, failure)` | `@pytest.mark.parametrize('failure', FAILURES)` | — |
| `record` | `()` | — | — |
| `refused` | `()` | — | — |
| `denied` | `(name = 'x')` | — | — |
| `attach` | `(root, fail)` | — | — |
| `scrub` | `(root, fail)` | — | — |
| `evidence` | `(root, fail)` | — | — |
| `test_place_that_makes_its_own_text_looks_nothing_up_after_the_failure` | `(started, lookups, place)` | `@pytest.mark.parametrize('place', RAISED)` | — |
| `test_unusable_file_is_reported_without_another_look_at_the_disk` | `(started, lookups, state)` | `@pytest.mark.parametrize('state', STATES)` | — |
| `test_qualification_that_fails_says_which_file_it_is` | `(tmp_path)` | — | — |
| `test_unusable_file_of_a_check_is_called_by_its_purpose_and_check` | `(tmp_path, monkeypatch, file, change, expected)` | `@pytest.mark.parametrize('file,change,expected', [('receipt.json', 'remove', f'{EXPORT}: the run evidence for {CHECK}'), ('receipt.json', 'change', f'CI qualification evidence digest mismatch in the run evidence for {CHECK}'), ('receipt.json', 'qualified', f'Cannot read the run evidence for {CHECK} (JSONDecodeError)'), ('upload-1/native-receipt.json', 'remove', f'{EXPORT}: the disposable runner receipt for {CHECK}'), ('upload-1/native-receipt.json', 'change', f'Cannot read the disposable runner receipt for {CHECK} (JSONDecodeError)'), ('upload-1/shard.json', 'remove', f'{EXPORT}: the database partition for {CHECK}'), ('upload-1/shard.json', 'change', f'Cannot read the database partition for {CHECK} (JSONDecodeError)')])` | — |
| `test_every_new_test_module_is_searched` | `(tmp_path)` | — | — |
| `test_failed_attachment_is_saved_without_the_checkout` | `(tmp_path, raises, text)` | `@pytest.mark.parametrize('raises,text', [(lambda root: Hold('git fetch failed; check host access'), 'git fetch failed; check host access'), (lambda root: FileNotFoundError(2, 'No such file or directory', str(root)), 'FileNotFoundError ENOENT'), (lambda root: subprocess.TimeoutExpired(['git', 'fetch', str(root)], 60), 'git fetch: no result after 60 seconds')])` | — |
