# host_names Module

**Path:** `backend/tests/support/host_names.py`

## Description

Give the directories of a test host names that are hard to cut out of a text, and look for them in what is saved.

``tests/conftest.py`` applies both fixtures to every test, so a test module needs no line for them. ``tmp_path`` is such
a directory in every module that uses a command that writes journals, or that takes a helper from a module that does.
After each test, every task journal and every portable release journal that it wrote is searched, wherever it lies and
even if it was written again or removed since. So is the text for the journal of every hold that such a test met. Saving a
journal in a directory without a distinctive name is an error, because the search could not find that name.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_advisory` | `MARK` |
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_release` | `portable` |
| `functools` | `cache` |
| `json` | `json` |
| `multiprocessing.util` | `multiprocessing.util` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `tempfile` | `tempfile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/support/host_names.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/host_names.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (11) |
| Outbound | `backend` (3) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `toml` | `(path)` | — | A path as it stands between the quotes of a profile. |
| `strings` | `(value, name = '')` | — | Every string of a decoded journal with the key that holds it. |
| `names_host` | `(text)` | — | — |
| `is_portable` | `(journal)` | — | A task journal, a file of an advisory, or the journal of a release whose plan names its hooks by reference. |
| `found_in` | `(journal, name)` | — | The texts of a portable journal that hold a part of a path of this host. |
| `read` | `(path)` | — | The JSON value in a file, or None. A test can put anything in the place of a file, also a pipe that nobody writes to. |
| `journals_below` | `(root)` | — | The portable journals in a directory; processes that a test started write there. |
| `saved_host_names` | `(root)` | — | — |
| `writes_journals` | `(module)` | `@cache` | Whether a test module uses a command that writes journals, itself or through a test module that it names. |
| `searched_journals` | `(request, monkeypatch)` | `@pytest.fixture(autouse=True)` | Search every journal that this test writes for the names of its directories. |
| `tmp_path` | `(tmp_path, request, monkeypatch)` | `@pytest.fixture` | — |
