"""Check the text a journal keeps of a hold or an outside failure, and that no other text of an exception is saved."""

import ast
import builtins
import hashlib
import io
import json
import os
from pathlib import Path
import pwd
import re
import socket
import subprocess
import sys
from types import SimpleNamespace

import httpx
import pytest

from app.cli import iteration_ci, iteration_dispatch, iteration_publish, iteration_release, iteration_supervisor
from app.cli.iteration_ci import Hold, journal_text, load_json, naming_files_beside, repeated
from tests.support.host_names import (
    CHECKOUT, HOME, HOOKS, INPUT, PROFILES, REVIEWS, ROOT, STATE, TEMPORARY, names_host, saved_host_names,
)
from tests.support.unusable_input import STATES, saved, shown, unusable


CLI = Path(iteration_ci.__file__).parent
# The modules that write task journals and release journals.
WRITERS = ("iteration_ci", "iteration_publish", "iteration_supervisor", "iteration_release", "iteration_delivery")
# Where an exception may become text: the functions that make the text for a journal, and what is only shown.
ALLOWED = {
    ("iteration_ci", "_facts"), ("iteration_ci", "repeated"),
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


@pytest.mark.parametrize("state", STATES)
@pytest.mark.parametrize("place,named", [("deliveries", True), ("deliveries/release-10.json.evidence", True), (HOME, False),
                                         ("deliveries/below", False), ("deliveries/other.evidence", False)])
def test_unusable_input_has_a_text_for_the_person_and_one_for_the_journal(tmp_path, state, place, named):
    directory = tmp_path / "deliveries"
    with naming_files_beside(directory, [directory / "release-10.json"]), unusable(tmp_path / place / "a (b), c.json", state) as path:
        with pytest.raises(Hold) as held:
            load_json(path, "the submission packet")
        with pytest.raises(Hold) as unnamed:
            load_json(path)
    assert str(held.value) == str(unnamed.value) == shown(path, state)
    name = f" {path.name}" if named else ""
    assert journal_text(held.value) == saved(f"the submission packet{name}", state)
    assert journal_text(unnamed.value) == saved(f"a JSON input{name}", state)


def test_file_is_named_only_by_a_command_that_said_where_its_journal_is(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    given = Path("deliveries/x.json")

    def text(path):
        with pytest.raises(Hold) as held:
            load_json(path, "a decision")
        return journal_text(held.value)

    unnamed = "Cannot read a decision (FileNotFoundError ENOENT)"
    assert text(tmp_path / given) == text(given) == unnamed
    # Relative and absolute paths are the same file, and the disk is not asked about a link to the directory.
    (tmp_path / "link").symlink_to("deliveries")
    for directory in (Path("deliveries"), tmp_path / "deliveries"):
        with naming_files_beside(directory):
            for path in (given, tmp_path / given, tmp_path / "other/../deliveries/x.json"):
                assert text(path) == "Cannot read a decision x.json (FileNotFoundError ENOENT)"
            assert text(tmp_path / "link/x.json") == text(tmp_path / "deliveries") == unnamed
    # A journal that was given through a link lies beside the files of both directories.
    (tmp_path / "deliveries").mkdir()
    for directory in (tmp_path / "link", Path("link")):
        with naming_files_beside(directory):
            assert text(tmp_path / "link/x.json") == text(given) == "Cannot read a decision x.json (FileNotFoundError ENOENT)"
    assert text(given) == unnamed


def test_command_that_starts_without_a_working_directory_names_absolute_paths_only(tmp_path, monkeypatch):
    gone = tmp_path / "gone"
    gone.mkdir()
    monkeypatch.chdir(gone)
    gone.rmdir()
    try:
        with naming_files_beside(tmp_path):
            texts = [journal_text(PermissionError(13, "", path)) for path in (str(tmp_path / "x.json"), "x.json")]
    except OSError as failed:
        texts = failed
    assert texts == ["PermissionError EACCES for x.json", "PermissionError EACCES"]


class Odd(OSError):
    """An error whose contents cannot be read."""
    errno = filename = property(lambda self: 1 / 0)

    def __str__(self):
        raise ValueError("no text")


def with_contents(exc, **contents):
    for name, value in contents.items():
        setattr(exc, name, value)
    return exc


def request(url="https://a.test/api/tasks/7?x=1"):
    return httpx.Request("GET", url)


# Every kind of exception that a command turns into a text for a journal, and that text.
FAILURES = {
    "hold with its own text": (lambda root: Hold(f"cannot use {root}", journal_text="cannot use it"), "cannot use it"),
    "hold with a route": (lambda root: Hold("at /tasks/7/delivery-dependencies"), "at /tasks/7/delivery-dependencies"),
    "hold of a pull request": (lambda root: iteration_supervisor.PublicationConflict("changed"), "changed"),
    "hold of a claim": (lambda root: iteration_supervisor.Intervention("absent", "lost"), "absent"),
    "hold with an owner": (lambda root: iteration_release.Stop(f"see {root}", "pm", journal_text="see it"), "see it"),
    "hold without words": (lambda root: Hold(" "), "Hold"),
    "hold with something else": (lambda root: Hold(None), "Hold"),
    "file beside": (lambda root: PermissionError(13, "Permission denied", str(root / "deliveries/a (b).log")),
                    "PermissionError EACCES for a (b).log"),
    "relative file beside": (lambda root: PermissionError(13, "Permission denied", "deliveries/a.log"), "PermissionError EACCES for a.log"),
    "evidence": (lambda root: FileNotFoundError(2, "", str(root / "deliveries/release-10.json.evidence/x.json")),
                 "FileNotFoundError ENOENT for x.json"),
    "file with a purpose": (lambda root: with_contents(PermissionError(13, "", str(root / "x")), purpose="the qualification receipt"),
                            "PermissionError EACCES for the qualification receipt"),
    "evidence with a purpose": (lambda root: with_contents(PermissionError(13, "", str(root / "deliveries/x.json")), purpose="the deploy evidence"),
                                "PermissionError EACCES for the deploy evidence x.json"),
    "file below": (lambda root: PermissionError(13, "Permission denied", str(root / "deliveries/reviews/x.json")), "PermissionError EACCES"),
    "the directory": (lambda root: PermissionError(13, "Permission denied", str(root / "deliveries")), "PermissionError EACCES"),
    "file elsewhere": (lambda root: PermissionError(13, "Permission denied", str(root / "deliveries-2/x.json")), "PermissionError EACCES"),
    "relative file elsewhere": (lambda root: PermissionError(13, "Permission denied", "x.json"), "PermissionError EACCES"),
    "no file": (lambda root: OSError(28, "No space left on device"), "OSError ENOSPC"),
    "file number": (lambda root: OSError(9, "Bad file descriptor", 5), "OSError EBADF"),
    "file in bytes": (lambda root: OSError(9, "", os.fsencode(root / "deliveries/x.json")), "OSError EBADF"),
    "no error number": (lambda root: OSError(f"{root} is gone"), "OSError"),
    "unknown error number": (lambda root: OSError(99999, "", str(root)), "OSError"),
    "something else as error number": (lambda root: OSError([], str(root)), "OSError"),
    "contents that cannot be read": (lambda root: Odd(str(root)), "Odd"),
    "Git": (lambda root: subprocess.CalledProcessError(128, ["git", "clone", str(root)]), "git clone: exit code 128"),
    "Git with an option": (lambda root: subprocess.CalledProcessError(1, ("git", "-C", str(root))), "git -C: exit code 1"),
    "Git with a path": (lambda root: subprocess.CalledProcessError(1, ["git", str(root)]), "a command: exit code 1"),
    "Git alone": (lambda root: subprocess.CalledProcessError(1, ["git"]), "git: exit code 1"),
    "gh": (lambda root: subprocess.TimeoutExpired(["gh", "api", str(root)], 60), "gh api: no result after 60 seconds"),
    "short time": (lambda root: subprocess.TimeoutExpired(["gh", "pr"], 0.5), "gh pr: no result after 0.5 seconds"),
    "another program": (lambda root: subprocess.CalledProcessError(3, [str(root / "bin/tool"), "word"]), "a command: exit code 3"),
    "path object": (lambda root: subprocess.CalledProcessError(3, [root / "tool"]), "a command: exit code 3"),
    "command in one text": (lambda root: subprocess.TimeoutExpired(f"git fetch {root}", 5), "a command: no result after 5 seconds"),
    "command in bytes": (lambda root: subprocess.CalledProcessError(2, b"git fetch"), "a command: exit code 2"),
    "arguments in bytes": (lambda root: subprocess.CalledProcessError(2, [b"git", b"fetch"]), "a command: exit code 2"),
    "empty command": (lambda root: subprocess.CalledProcessError(1, []), "a command: exit code 1"),
    "no command": (lambda root: subprocess.CalledProcessError(1, None), "a command: exit code 1"),
    "no exit code": (lambda root: subprocess.CalledProcessError(None, ["git"]), "CalledProcessError"),
    "no time limit": (lambda root: subprocess.TimeoutExpired(["git"], str(root)), "TimeoutExpired"),
    "failed process": (lambda root: subprocess.SubprocessError(str(root)), "SubprocessError"),
    "no request": (lambda root: httpx.ConnectError(str(root)), "ConnectError"),
    "lost connection": (lambda root: httpx.ConnectError(str(root), request=request()), "ConnectError at /api/tasks/7"),
    "refused request": (lambda root: httpx.HTTPStatusError(str(root), request=request(), response=httpx.Response(503)), "HTTP 503 at /api/tasks/7"),
    "answer without request": (lambda root: httpx.HTTPStatusError(str(root), request=None, response=httpx.Response(503)), "HTTP 503"),
    "neither request nor answer": (lambda root: httpx.HTTPStatusError(str(root), request=None, response=None), "HTTPStatusError"),
    "wrong shape": (lambda root: KeyError(str(root)), "KeyError"),
    "wrong value": (lambda root: json.JSONDecodeError(str(root), "", 0), "JSONDecodeError"),
    "wrong encoding": (lambda root: UnicodeDecodeError("utf-8", os.fsencode(root), 0, 1, str(root)), "UnicodeDecodeError"),
}


class Lookups:
    """Everything that asks this host for something fails and is written down, from the moment that ``start`` is called."""

    NAMES = {
        builtins: ["open"], io: ["open"], socket: ["getaddrinfo", "gethostname", "create_connection"], pwd: ["getpwuid", "getpwnam"],
        os: ["open", "stat", "lstat", "listdir", "scandir", "readlink", "getcwd", "getcwdb", "access", "getenv", "getuid", "getlogin"],
        os.path: ["abspath", "realpath", "exists", "lexists", "isfile", "isdir", "islink", "samefile", "expanduser", "expandvars", "getmtime"],
        subprocess: ["run", "Popen"],
        Path: ["open", "read_bytes", "read_text", "stat", "lstat", "exists", "is_file", "is_dir", "is_symlink", "resolve", "absolute",
               "readlink", "iterdir", "glob", "rglob", "expanduser", "cwd", "home", "samefile"],
    }

    def __init__(self, patch):
        self.patch, self.made = patch, []

    def start(self):
        for owner, names in self.NAMES.items():
            for name in names:
                self.patch.setattr(owner, name, self._refuse(f"{owner.__name__}.{name}"))
        self.patch.setattr(os, "environ", type("Environment", (), {
            "__getattr__": lambda _, name: self._refuse(f"os.environ.{name}"), "__getitem__": self._refuse("os.environ")})())

    def _refuse(self, name):
        def refused(*args, **kwargs):
            self.made.append(name)
            raise OSError(5, f"{name} was asked")
        return refused

    def failing(self, make):
        """A function that fails like the operation it stands for. From then on nothing can be looked up."""
        def fail(*args, **kwargs):
            exc = make()
            self.start()
            raise exc
        return fail


@pytest.fixture
def lookups():
    with pytest.MonkeyPatch.context() as patch:
        yield Lookups(patch)


@pytest.fixture(params=["", "working directory removed"])
def started(request, tmp_path, monkeypatch):
    """A command that knows where its journals are; its working directory may be removed since."""
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "deliveries"
    with naming_files_beside(Path("deliveries"), [directory / "release-10.json"]):
        if request.param:
            os.chdir(work)
            work.rmdir()
        yield tmp_path


@pytest.mark.parametrize("failure", FAILURES)
def test_journal_keeps_our_own_text_or_only_facts_and_looks_nothing_up(started, lookups, failure):
    make, expected = FAILURES[failure]
    exc = make(started)
    unread = f"Read unavailable ({expected}); retry"
    lookups.start()
    try:
        text = journal_text(exc)
        hold = repeated(Hold, exc, before="Cannot attach (", after=")")
        following = [iteration_release.next_step(exc, journal_text)["blocker"],
                     iteration_supervisor._hold_step({"stage": "prepared", "actor_id": 1}, exc).blocker]
    except Exception as failed:
        text = f"no text, but {type(failed).__name__}"
    lookups.patch.undo()
    assert lookups.made == []
    assert text == expected and journal_text(hold) == f"Cannot attach ({expected})" and not names_host(text)
    try:
        said = str(exc)
    except Exception:
        said = type(exc).__name__
    assert str(hold) == f"Cannot attach ({said})"
    if isinstance(exc, Hold):
        assert following == [expected, expected]
    elif isinstance(exc, (OSError, subprocess.SubprocessError, httpx.HTTPError)):
        assert following == [f"{unread} the pass", f"{unread} reconciliation"]
    else:
        assert following == [f"An answer has an unexpected form ({type(exc).__name__})", expected]


def record():
    return {"schema_version": 2, "stage": "pr_confirmed", "actor_id": 16, "task_id": 7, "branch": "b", "base": "main", "head": "h",
            "prerequisite_merges": [], "supervisor": {"schema_version": 1, "operations": {}, "last_receipt": None, "fence": {"state": "live"}}}


def refused():
    return Hold(f"see {ROOT}", journal_text="see it")


def denied(name="x"):
    return lambda: PermissionError(13, "Permission denied", f"/{ROOT}/{name}")


def attach(root, fail):
    provider = type("Provider", (), {"published_branch_attached": fail})
    iteration_supervisor._attach_published_branch(provider, iteration_supervisor.Journal(root / "task.json", record()), root)


def scrub(root, fail):
    iteration_release._scrub(None, root / "deliveries/release-10.json.evidence/x.log")


def evidence(root, fail):
    context = type("Context", (), {"host": None, "plan": {"version": "1"}})
    iteration_release._hook_evidence(context, {}, "deploy", root / "deliveries/release-10.json.evidence/x.json", "c")


EXPORT = "CI qualification evidence must be a file inside the retained export"
# Every place that raises a hold with a text of its own for the journal, or marks an error with the purpose of a file:
# what fails there, what the place does, and the text.
RAISED = {
    "input": (Path, "read_bytes", denied(), lambda root, fail: load_json(root / "x", "a decision"), "Cannot read a decision (PermissionError EACCES)"),
    "input beside": (Path, "read_bytes", denied(), lambda root, fail: load_json(root / "deliveries/x.json", "a decision"),
                     "Cannot read a decision x.json (PermissionError EACCES)"),
    "input with odd error": (Path, "read_bytes", lambda: Odd(ROOT), lambda root, fail: load_json(root / "x"), "Cannot read a JSON input (Odd)"),
    "input of another shape": (json, "loads", lambda: ValueError(ROOT), lambda root, fail: load_json(root / "file"), "Cannot read a JSON input (ValueError)"),
    "Git": (subprocess, "run", lambda: subprocess.CalledProcessError(1, ["git", "remote", ROOT]), lambda root, fail: iteration_publish._git(root, "remote"),
            "Git inspection failed (git remote: exit code 1); check the checkout on the host that ran the command"),
    "Git without a checkout": (subprocess, "run", denied(), lambda root, fail: iteration_publish._git(root, "remote"),
                               "Git inspection failed (PermissionError EACCES); check the checkout on the host that ran the command"),
    "attachment": (None, None, denied(), attach, "Cannot attach the published branch: PermissionError EACCES"),
    "attachment refused": (None, None, refused, attach, "Cannot attach the published branch: see it"),
    "pull request": (iteration_publish, "validate_provider_candidate", refused, lambda root, fail: iteration_supervisor._validate_publication_pr({}, {}), "see it"),
    "prerequisites": (iteration_dispatch, "_merge_decision", refused,
                      lambda root, fail: iteration_supervisor._confirm_prerequisite_merges(
                          lambda path: [], None, {**record(), "repository": "acme/x"}),
                      "Prerequisite evidence changed (see it); the prerequisite owner (pm) must resolve it and the coordinator must reconcile "
                      "this run before publication"),
    "hook output": (Path, "read_bytes", denied(), scrub,
                    "The hook output x.log cannot be checked for credentials (PermissionError EACCES); restore access to it"),
    "evidence": (Path, "is_file", denied(), evidence, "PermissionError EACCES for the deploy evidence"),
    "qualification": (Path, "is_file", denied(), lambda root, fail: iteration_ci._member(root, "file", "the qualification receipt"),
                      "PermissionError EACCES for the qualification receipt"),
    "qualification file": (Path, "open", denied(), lambda root, fail: iteration_ci._verify_file(root, "file", "0", "the run evidence for Backend"),
                           "PermissionError EACCES for the run evidence for Backend"),
}


@pytest.mark.parametrize("place", RAISED)
def test_place_that_makes_its_own_text_looks_nothing_up_after_the_failure(started, lookups, place):
    owner, name, make, act, expected = RAISED[place]
    root = Path(os.path.realpath(started))
    (root / "file").write_text("{}")
    fail = lookups.failing(make)
    if owner:
        lookups.patch.setattr(owner, name, fail)
    text = None
    try:
        act(root, fail)
    except Exception as failed:
        text = journal_text(failed)
    lookups.patch.undo()
    assert lookups.made == [] and text == expected


@pytest.mark.parametrize("state", STATES)
def test_unusable_file_is_reported_without_another_look_at_the_disk(started, lookups, state):
    with unusable(started / HOME / "x.json", state) as path:
        read = Path.read_bytes

        def reads(file):
            # The file itself is read as it is. Whatever happens, nothing more is asked afterwards.
            try:
                return read(file)
            finally:
                lookups.start()

        lookups.patch.setattr(Path, "read_bytes", reads)
        exc = text = None
        try:
            load_json(path, "the merge authorization")
        except Exception as failed:
            exc, text = failed, journal_text(failed)
        lookups.patch.undo()
    assert lookups.made == []
    assert text == saved("the merge authorization", state) and str(exc) == shown(path, state)


def test_qualification_that_fails_says_which_file_it_is(tmp_path):
    (tmp_path / "file").write_text("{}")
    for act, said, kept in (
            (lambda: iteration_ci._member(tmp_path.resolve(), "left", "the qualification receipt"), EXPORT, f"{EXPORT}: the qualification receipt"),
            (lambda: iteration_ci._verify_file(tmp_path.resolve(), "file", "0", "the run evidence for Backend"),
             "CI qualification evidence digest mismatch for file", "CI qualification evidence digest mismatch in the run evidence for Backend")):
        with pytest.raises(Hold) as held:
            act()
        assert (str(held.value), journal_text(held.value)) == (said, kept)


CHECK = "Backend (sqlite, rest)"


@pytest.mark.parametrize("file,change,expected", [
    ("receipt.json", "remove", f"{EXPORT}: the run evidence for {CHECK}"),
    ("receipt.json", "change", f"CI qualification evidence digest mismatch in the run evidence for {CHECK}"),
    ("receipt.json", "qualified", f"Cannot read the run evidence for {CHECK} (JSONDecodeError)"),
    ("upload-1/native-receipt.json", "remove", f"{EXPORT}: the disposable runner receipt for {CHECK}"),
    ("upload-1/native-receipt.json", "change", f"Cannot read the disposable runner receipt for {CHECK} (JSONDecodeError)"),
    ("upload-1/shard.json", "remove", f"{EXPORT}: the database partition for {CHECK}"),
    ("upload-1/shard.json", "change", f"Cannot read the database partition for {CHECK} (JSONDecodeError)"),
])
def test_unusable_file_of_a_check_is_called_by_its_purpose_and_check(tmp_path, monkeypatch, file, change, expected):
    bundle = tmp_path.resolve()
    (bundle / "job/upload-1").mkdir(parents=True)
    uploads = ("upload-1/native-receipt.json", "upload-1/shard.json")
    for name in uploads:
        (bundle / "job" / name).write_text("{}")
    receipt = bundle / "job/receipt.json"
    receipt.write_text(json.dumps({"checks": [CHECK], "base_revision": "b", "workflow_job": "j", "commands": [], "artifacts": dict.fromkeys(uploads, "")}))
    if change == "remove":
        (bundle / "job" / file).unlink()
    elif change == "qualified" or file != "receipt.json":
        (bundle / "job" / file).write_text("{")
    sha256 = hashlib.sha256(receipt.read_bytes()).hexdigest() if receipt.exists() else ""
    if (file, change) == ("receipt.json", "change"):
        receipt.write_text("{")
    # Only the files are looked at here. What they have to say about the check is tested with a real export.
    check = SimpleNamespace(top_level_id="sqlite_shards", matrix={"scope": "sqlite", "shard": "rest"})
    plan = SimpleNamespace(identity="j", commands=[], uploads=["results"], native_outputs={"results": ("sqlite", None)})
    for name, result in {"project_ci_jobs": ("c", {CHECK: check}), "validate_ci_receipt": None, "committed_source_digest": "s",
                         "aggregate_components": {}, "execution_plan": plan}.items():
        monkeypatch.setattr(iteration_ci, name, lambda *args, result=result: result)
    monkeypatch.setattr(iteration_ci, "_completed_run", lambda path, head, source, name, purpose: load_json(path, purpose))
    monkeypatch.setattr(iteration_ci, "_verify_native_result", lambda path, head, source, name, selection, plan, purpose: load_json(path, purpose))
    with pytest.raises(Hold) as held:
        iteration_ci.verify_job_evidence({"revision": "h", "base_head": "b", "project": "p", "source_sha256": "s",
                                          "jobs": {CHECK: {"path": "job/receipt.json", "sha256": sha256}}}, bundle, tmp_path)
    assert journal_text(held.value) == expected


NEW_MODULE = '''
"""Written by a person who thinks of nothing but the writers."""
import os
from app.cli import iteration_publish, iteration_release, iteration_supervisor


def task():
    return {"schema_version": 2, "stage": "pr_confirmed", "actor_id": 16, "task_id": 7, "supervisor": {
        "schema_version": 1, "operations": {}, "last_receipt": None, "fence": {"state": "live"}}}


def test_supervisor(tmp_path, monkeypatch):
    monkeypatch.setattr(iteration_supervisor, "journal_text", str)
    journal = iteration_supervisor.Journal(tmp_path / "task.json", task())
    iteration_supervisor._remember_hold(journal, PermissionError(13, "", str(tmp_path / "x")), tmp_path)
    (tmp_path / "task.json").unlink()


def test_release(tmp_path):
    journal = {"plan": {"deployment": {"hooks": {"target": {}}}}, "stages": {}, "next": {"blocker": f"see {tmp_path}"}}
    iteration_release.Context(tmp_path / "release.json", journal, None, None, None).save()


def test_publish(tmp_path):
    iteration_publish._write_atomic(tmp_path / "task.json", {**task(), "blocked": str(tmp_path)})


def test_another_process(tmp_path):
    (tmp_path / "task.json").write_text(\'{"supervisor": {"blocked": "Marmot"}}\')


def test_place_without_a_name(tmp_path):
    iteration_publish._write_atomic(tmp_path.parent / "task.json", task())


def test_clean(tmp_path):
    iteration_publish._write_atomic(tmp_path / "task.json", task())
    iteration_publish._write_atomic(tmp_path.parent / "other.json", {"blocked": str(tmp_path)})
    os.mkfifo(tmp_path / "pipe.json")
'''


def test_every_new_test_module_is_searched(tmp_path):
    module = tmp_path / "test_new.py"
    module.write_text(NEW_MODULE)
    backend = Path(__file__).resolve().parents[1]
    result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "tests.conftest", "-p", "no:cacheprovider", "--rootdir", str(tmp_path),
                             "--basetemp", str(tmp_path.parent / "runs"), "-c", os.devnull, str(module)],
                            cwd=backend, capture_output=True, text=True, timeout=120,
                            env={**os.environ, "PYTHONPATH": os.pathsep.join([str(backend.parent), str(backend)])})
    failed = set(re.findall(r"^(?:ERROR|FAILED) .*::(\w+)", result.stdout, re.M))
    assert failed == {"test_supervisor", "test_release", "test_publish", "test_another_process", "test_place_without_a_name"}, result.stdout[-3000:]


@pytest.mark.parametrize("raises,text", [
    (lambda root: Hold("git fetch failed; check host access"), "git fetch failed; check host access"),
    (lambda root: FileNotFoundError(2, "No such file or directory", str(root)), "FileNotFoundError ENOENT"),
    (lambda root: subprocess.TimeoutExpired(["git", "fetch", str(root)], 60), "git fetch: no result after 60 seconds"),
])
def test_failed_attachment_is_saved_without_the_checkout(tmp_path, raises, text):
    class Provider:
        def published_branch_attached(self, root, record):
            raise raises(root)

    journal = iteration_supervisor.Journal(tmp_path / "task.json", record())
    with pytest.raises(iteration_supervisor.CheckoutAttachmentFailed) as failed:
        iteration_supervisor._attach_published_branch(Provider(), journal, tmp_path / HOME)
    iteration_supervisor._remember_hold(journal, failed.value, tmp_path / HOME)
    state = load_json(tmp_path / "task.json")["supervisor"]
    assert state["blocked"] == state["recheck"]["blocker"] == f"Cannot attach the published branch: {text}"
