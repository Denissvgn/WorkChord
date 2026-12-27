"""Give the directories of a test host names that are hard to cut out of a text, and look for them in what is saved.

``tests/conftest.py`` applies both fixtures to every test, so a test module needs no line for them. ``tmp_path`` is such
a directory in every module that uses a command that writes journals, or that takes a helper from a module that does.
After each test, every task journal and every portable release journal that it wrote is searched, wherever it lies and
even if it was written again or removed since. So is the text for the journal of every hold that such a test met. Saving a
journal in a directory without a distinctive name is an error, because the search could not find that name.
"""

from functools import cache
import json
import multiprocessing.util
import os
from pathlib import Path
import re
import tempfile

import pytest


# Every word is distinctive, so a part that is left of a path is found as well. ``INPUT`` repeats words of the
# command's own texts.
ROOT = "Quetzal's \"Ocelot\" (Zoë), Marmot"
HOME = "Narwhal, Æsir"
CHECKOUT = 'Pangolin "Dodo"'
STATE = "Kestrel (Lynx)"
PROFILES = "Wombat's Quokka"
HOOKS = "Lemur, (Ibis)"
REVIEWS = "Tapir \"Numbat\""
TEMPORARY = "Ünicorn's Gecko"
OWN_HOME = "Axolotl's (Okapi)"
INPUT = "JSON input"
WORDS = ("quetzal", "ocelot", "zoë", "marmot", "narwhal", "æsir", "pangolin", "dodo", "kestrel", "lynx", "wombat", "quokka",
         "lemur", "ibis", "tapir", "numbat", "ünicorn", "gecko", "axolotl",
         "okapi", "json input/")


def toml(path):
    """A path as it stands between the quotes of a profile."""
    return json.dumps(str(path), ensure_ascii=False)[1:-1]


def strings(value, name=""):
    """Every string of a decoded journal with the key that holds it."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield name, key
            yield from strings(item, key)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item, name)
    elif isinstance(value, str):
        yield name, value


def names_host(text):
    return any(word in text.casefold() for word in WORDS)


def is_portable(journal):
    """A task journal, a file of an advisory, or the journal of a release whose plan names its hooks by reference."""
    from app.cli.iteration_advisory import MARK
    from app.cli.iteration_release import portable

    try:
        return ("submission_payload" in journal or "supervisor" in journal or journal.get("kind") == MARK
                or portable(journal["plan"]))
    except (KeyError, TypeError, AttributeError):
        return False


def found_in(journal, name):
    """The texts of a portable journal that hold a part of a path of this host."""
    # The one path a journal keeps: a reviewer journal, relative to the operation journal.
    return [(name, key, text) for key, text in strings(journal) if key != "merge_review_journal" and names_host(text)]


def read(path):
    """The JSON value in a file, or None. A test can put anything in the place of a file, also a pipe that nobody writes to."""
    try:
        return json.loads(path.read_bytes()) if path.is_file() else None
    except (OSError, ValueError):
        return None


def journals_below(root):
    """The portable journals in a directory; processes that a test started write there."""
    return [(path, journal) for path in root.rglob("*.json") if is_portable(journal := read(path))]


def saved_host_names(root):
    return [row for path, journal in journals_below(root) for row in found_in(journal, path.name)]


TESTS = Path(__file__).resolve().parents[1]
WRITING = re.compile(r"\biteration_(?:advisory|publish|supervisor|release|delivery|review)\b|workchord-iteration")
PATHS_IN_PROFILES = "writes no task or release journal, and its fixtures put paths into profiles without quoting them"
# Test modules that name a writer but keep plain directories, each with the reason. A portable journal is an error there.
LEFT_OUT = {name: PATHS_IN_PROFILES for name in (
    "test_iteration_dispatch", "test_iteration_dispatch_merge_prerequisites", "test_iteration_hooks", "test_iteration_profiles")}


@cache
def writes_journals(module):
    """Whether a test module uses a command that writes journals, itself or through a test module that it names."""
    files, left, seen = {path.stem: path for path in TESTS.rglob("test_*.py")}, [module], set()
    while left:
        path = left.pop()
        source = path.read_text()
        if WRITING.search(source):
            return module.stem not in LEFT_OUT
        seen.add(path)
        left += {files[name] for name in re.findall(r"\btest_\w+", source) if name in files} - seen
    return False


@pytest.fixture(autouse=True)
def searched_journals(request, monkeypatch):
    """Search every journal that this test writes for the names of its directories."""
    difficult, saved, holds = writes_journals(request.path), [], []

    # Every writer finishes a complete file beside the journal and then gives it the journal's name.
    for name in ("replace", "link"):
        def finish(source, path, *args, real=getattr(os, name), **kwargs):
            if str(path).endswith(".json"):
                saved.append((Path(path), read(Path(source))))
            return real(source, path, *args, **kwargs)

        monkeypatch.setattr(os, name, finish)
    if difficult:
        from app.cli.iteration_ci import Hold

        create = Hold.__init__

        def created(hold, *args, **kwargs):
            create(hold, *args, **kwargs)
            holds.append(hold)

        monkeypatch.setattr(Hold, "__init__", created)
    root = request.getfixturevalue("tmp_path") if "tmp_path" in request.fixturenames else None
    yield
    journals = [(path, journal) for path, journal in saved if is_portable(journal)]
    journals += journals_below(root) if root is not None else []
    misplaced = [str(path) for path, _ in journals if not names_host(os.path.realpath(path))]
    assert not misplaced, ("Write journals below tmp_path in a module that names their writer, so that its directories have "
                           f"distinctive names: {misplaced}")
    leaks = [row for path, journal in journals for row in found_in(journal, path.name)]
    assert not leaks, f"A saved journal names a directory of this host: {leaks}"
    texts = [hold.journal_text for hold in holds if journals and names_host(str(hold.journal_text))]
    assert not texts, f"The text of a hold for the journal names a directory of this host: {texts}"


@pytest.fixture
def tmp_path(tmp_path, request, monkeypatch):
    if not writes_journals(request.path):
        return tmp_path
    root, temporary, home = (tmp_path / name for name in (ROOT, TEMPORARY, OWN_HOME))
    for directory in (root, temporary, home):
        directory.mkdir()
    # The process helpers keep one directory for all tests. Its sockets need a short path.
    multiprocessing.util.get_temp_dir()
    monkeypatch.setenv("TMPDIR", str(temporary))
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(tempfile, "tempdir", None)
    return root
