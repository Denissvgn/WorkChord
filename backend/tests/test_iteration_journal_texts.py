"""Check the text a journal keeps of a hold or an outside failure, and that no other text of an exception is saved."""

import ast
import json
import os
from pathlib import Path
import subprocess

import httpx
import pytest

from app.cli import iteration_ci, iteration_supervisor
from app.cli.iteration_ci import Hold, journal_text, load_json, repeated
from tests.support.host_names import (
    CHECKOUT, HOME, HOOKS, INPUT, PROFILES, REVIEWS, ROOT, STATE, TEMPORARY, names_host, saved_host_names, tmp_path,
)


CLI = Path(iteration_ci.__file__).parent
# The modules that write task journals and release journals.
WRITERS = ("iteration_ci", "iteration_publish", "iteration_supervisor", "iteration_release", "iteration_delivery")
# Where an exception may become text: the two functions that make the text for a journal, and what is only shown.
ALLOWED = {
    ("iteration_ci", "journal_text"), ("iteration_ci", "repeated"),
    ("iteration_publish", "_git"),  # Brings its own text for the journal.
    ("iteration_publish", "_publish_candidate"), ("iteration_publish", "main"),
    ("iteration_delivery", "_read_journals"), ("iteration_delivery", "_read_plan"), ("iteration_delivery", "_check_server"),
    ("iteration_delivery", "deliver"),
    ("iteration_delivery", "confirm"),  # A Pause holds a locally defined code.
}


def spoken_exceptions(source):
    """The functions of a module that turn an exception into text or read a text from it."""
    found = set()

    def visit(node, function, caught):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # A hold that repeats another one is an exception that was not raised yet.
            made = {target.id for row in ast.walk(node) if isinstance(row, ast.Assign) and isinstance(row.value, ast.Call)
                    and isinstance(row.value.func, ast.Name) and row.value.func.id == "repeated" for target in row.targets}
            function, caught = node.name, caught | made | {row.arg for row in node.args.args if row.arg == "exc"}
        if isinstance(node, ast.ExceptHandler) and node.name:
            caught = caught | {node.name}
        value = None
        if isinstance(node, ast.FormattedValue):
            value = node.value
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"str", "repr", "format"}:
            value = node.args[0]
        elif isinstance(node, ast.Attribute) and node.attr in {"args", "strerror", "filename", "stderr", "stdout", "output", "cmd"}:
            value = node.value
        if isinstance(value, ast.IfExp):
            value = value.body
        if isinstance(value, ast.Name) and value.id in caught:
            found.add(function)
        for child in ast.iter_child_nodes(node):
            visit(child, function, caught)

    visit(ast.parse(source), "", frozenset())
    return found


def test_exceptions_become_saved_text_in_one_place_only():
    found = {(name, function) for name in WRITERS for function in spoken_exceptions((CLI / f"{name}.py").read_text())}
    assert found == ALLOWED


@pytest.mark.parametrize("use", ['str(exc)', 'f"failed: {exc}"', 'repr(exc)', 'exc.strerror', '"%s" % str(exc)'])
def test_a_new_place_that_saves_the_text_of_an_exception_is_found(use):
    assert spoken_exceptions(f"def save(state):\n    try:\n        pass\n    except OSError as exc:\n        state['blocker'] = {use}\n") == {"save"}


def test_a_repeated_hold_is_read_like_an_exception():
    assert spoken_exceptions("def save(state, exc):\n    held = repeated(Hold, exc)\n    state['blocked'] = str(held)\n") == {"save"}
    assert spoken_exceptions("def save(state, exc):\n    held = repeated(Hold, exc)\n    state['blocked'] = held.journal_text\n") == set()


def test_every_part_of_a_difficult_path_is_found(tmp_path):
    text = str(tmp_path / HOME / CHECKOUT / PROFILES / HOOKS / REVIEWS / TEMPORARY / STATE / INPUT / "file.json")
    for start in (index for index, letter in enumerate(text) if letter in " /'\"(),"):
        rest = text[start + 1:]
        assert names_host(rest) or rest in {"file.json", "input/file.json"}, rest
    journal = tmp_path / "task.json"
    journal.write_text(json.dumps({"supervisor": {"recheck": [{"blocker": f"Cannot read {STATE}/file.json"}]}}))
    assert saved_host_names(tmp_path) == [("task.json", "blocker", f"Cannot read {STATE}/file.json")]
    journal.write_text(json.dumps({"supervisor": {"merge_review_journal": f"../{REVIEWS}/file.json", "blocked": "task.json"}}))
    assert saved_host_names(tmp_path) == []
    assert all(names_host(name) for name in (ROOT, TEMPORARY))


@pytest.mark.parametrize("content,said,saved", [
    (None, "Cannot read JSON input {path}", "Cannot read JSON input a (b), c.json"),
    ("{", "Cannot read JSON input {path}", "Cannot read JSON input a (b), c.json"),
    ("5", "Expected a JSON object in {path}", "Expected a JSON object in a (b), c.json"),
])
def test_unreadable_input_has_a_text_for_the_person_and_one_for_the_journal(tmp_path, content, said, saved):
    path = tmp_path / HOME / "a (b), c.json"
    path.parent.mkdir()
    if content:
        path.write_text(content)
    with pytest.raises(Hold) as held:
        load_json(path)
    assert (str(held.value), held.value.journal_text) == (said.format(path=path), saved)


def failure(kind, *args, **kwargs):
    return lambda root: kind(*(str(value).replace("ROOT", str(root)) if isinstance(value, str) else value for value in args), **kwargs)


@pytest.mark.parametrize("error,saved", [
    (lambda root: Hold(f"cannot use {root}", journal_text="cannot use it"), "cannot use it"),
    (lambda root: Hold("at /tasks/7/delivery-dependencies"), "at /tasks/7/delivery-dependencies"),
    (failure(PermissionError, 13, "Permission denied", "ROOT/deliveries/evidence/a (b).log"),
     "PermissionError EACCES for evidence/a (b).log"),
    (failure(PermissionError, 13, "Permission denied", "ROOT/deliveries"), "PermissionError EACCES"),
    (failure(PermissionError, 13, "Permission denied", "ROOT/deliveries-2/x.json"), "PermissionError EACCES"),
    (failure(OSError, 28, "No space left on device"), "OSError ENOSPC"),
    (lambda root: OSError(9, "Bad file descriptor", 5), "OSError EBADF"),
    (failure(OSError, "ROOT is gone"), "OSError"),
    (failure(ValueError, "ROOT is wrong"), "ValueError"),
    (lambda root: subprocess.CalledProcessError(128, ["git", "clone", str(root)]), "git clone: exit code 128"),
    (lambda root: subprocess.CalledProcessError(1, [str(root / "bin/tool"), str(root)]), "tool: exit code 1"),
    (lambda root: subprocess.TimeoutExpired(["gh", "api", str(root)], 60), "gh api: no result after 60 seconds"),
    (failure(httpx.ConnectError, "ROOT"), "ConnectError"),
    (lambda root: httpx.ConnectError(str(root), request=httpx.Request("GET", "https://a.test/api/tasks/7?x=1")), "ConnectError at /api/tasks/7"),
    (lambda root: httpx.HTTPStatusError(str(root), request=httpx.Request("GET", "https://a.test/api/tasks/7"),
                                        response=httpx.Response(503)), "HTTP 503 at /api/tasks/7"),
])
def test_journal_keeps_our_own_text_or_only_facts(tmp_path, error, saved):
    exc = error(tmp_path)
    try:
        text = journal_text(exc, tmp_path / "deliveries")
    except Exception as failed:
        text = f"no text, but {failed!r}"
    assert text == saved
    hold = repeated(Hold, exc, before="Cannot attach (", after=")")
    assert str(hold) == f"Cannot attach ({exc})"
    assert hold.journal_text == f"Cannot attach ({journal_text(exc)})" and not names_host(hold.journal_text)


def test_relative_journal_directory_names_its_files_too(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    exc = PermissionError(13, "Permission denied", str(Path(os.path.abspath("deliveries")) / "x.json"))
    assert journal_text(exc, Path("deliveries")) == "PermissionError EACCES for x.json"
    try:
        text = journal_text(exc)
    except Exception as failed:
        text = f"no text, but {failed!r}"
    assert text == "PermissionError EACCES"


@pytest.mark.parametrize("raises,saved", [
    (lambda root: Hold("git fetch failed; check host access"), "git fetch failed; check host access"),
    (lambda root: FileNotFoundError(2, "No such file or directory", str(root)), "FileNotFoundError ENOENT"),
    (lambda root: subprocess.TimeoutExpired(["git", "fetch", str(root)], 60), "git fetch: no result after 60 seconds"),
])
def test_failed_attachment_is_saved_without_the_checkout(tmp_path, raises, saved):
    class Provider:
        def published_branch_attached(self, root, record):
            raise raises(root)

    record = {"schema_version": 2, "stage": "pr_confirmed", "actor_id": 16, "supervisor": {
        "schema_version": 1, "operations": {}, "last_receipt": None, "fence": {"state": "live"}}}
    journal = iteration_supervisor.Journal(tmp_path / "task.json", record)
    with pytest.raises(iteration_supervisor.CheckoutAttachmentFailed) as failed:
        iteration_supervisor._attach_published_branch(Provider(), journal, tmp_path / HOME)
    iteration_supervisor._remember_hold(journal, failed.value, tmp_path / HOME)
    state = load_json(tmp_path / "task.json")["supervisor"]
    assert state["blocked"] == state["recheck"]["blocker"] == f"Cannot attach the published branch: {saved}"
