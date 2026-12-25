"""Give the directories of a test host names that are hard to cut out of a text, and look for them in what is saved.

A module that imports ``tmp_path`` from here runs every test in such directories. Afterwards no task journal and no
portable release journal may hold any of them, and neither may the journal text of any hold that the test met.
"""

import json
import multiprocessing.util
import tempfile

import pytest

from app.cli.iteration_ci import Hold
from app.cli.iteration_release import portable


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
    """A task journal, or the journal of a release whose plan names its hooks by reference."""
    try:
        return "submission_payload" in journal or "supervisor" in journal or portable(journal["plan"])
    except (KeyError, TypeError, AttributeError):
        return False


def saved_host_names(root):
    """The texts of portable journals below a directory that hold a part of a path of this host."""
    found = []
    for path in root.rglob("*.json"):
        try:
            journal = json.loads(path.read_bytes())
        except (OSError, ValueError):
            continue
        if is_portable(journal):
            # The one path a journal keeps: a reviewer journal, relative to the operation journal.
            found += [(path.name, key, text) for key, text in strings(journal)
                      if key != "merge_review_journal" and (names_host(text) or str(root) in text)]
    return found


@pytest.fixture
def tmp_path(tmp_path, monkeypatch):
    root, temporary, home = (tmp_path / name for name in (ROOT, TEMPORARY, OWN_HOME))
    for directory in (root, temporary, home):
        directory.mkdir()
    # The process helpers keep one directory for all tests. Its sockets need a short path.
    multiprocessing.util.get_temp_dir()
    monkeypatch.setenv("TMPDIR", str(temporary))
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setattr(tempfile, "tempdir", None)
    holds, create = [], Hold.__init__

    def created(hold, *args, **kwargs):
        create(hold, *args, **kwargs)
        holds.append(hold)

    monkeypatch.setattr(Hold, "__init__", created)
    yield root
    assert saved_host_names(root) == []
    assert [hold.journal_text for hold in holds if names_host(hold.journal_text)] == []
