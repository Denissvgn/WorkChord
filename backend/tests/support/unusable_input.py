"""Put a file into every state in which a command cannot read a JSON object from it."""

from contextlib import contextmanager


BROKEN = {"not UTF-8": b'{"a": "\xff"}', "not JSON": b"{", "not an object": b"[]"}
# The state, and what is wrong with the file as a journal tells it.
STATES = {
    "missing": "FileNotFoundError ENOENT", "a directory": "IsADirectoryError EISDIR", "not readable": "PermissionError EACCES",
    "directory not searchable": "PermissionError EACCES", "link to itself": "OSError ELOOP", "name too long": "OSError ENAMETOOLONG",
    "NUL in the path": "ValueError", "not UTF-8": "UnicodeDecodeError", "not JSON": "JSONDecodeError", "not an object": None,
}


def saved(called, state):
    """The text for the journal: what the file is for, with its name if it may be named, and what is wrong with it."""
    return f"Cannot read {called} ({STATES[state]})" if STATES[state] else f"Expected a JSON object in {called}"


def shown(path, state):
    return f"Cannot read JSON input {path}" if STATES[state] else f"Expected a JSON object in {path}"


@contextmanager
def unusable(path, state):
    """Give the path of a file in this state, as close to the wanted path as the state allows. Remove it afterwards."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if state == "name too long":
        path = path.with_name("n" * 300 + ".json")
    elif state == "NUL in the path":
        path = path.with_name(f"\0{path.name}")
    elif state == "a directory":
        path.mkdir()
    elif state == "link to itself":
        path.symlink_to(path)
    elif state != "missing":
        path.write_bytes(BROKEN.get(state, b"{}"))
    closed = {"not readable": path, "directory not searchable": path.parent}.get(state, path.parent)
    mode = closed.stat().st_mode
    if state in {"not readable", "directory not searchable"}:
        # The names in the directory can still be listed.
        closed.chmod(0o600 if closed == path.parent else 0)
    try:
        yield path
    finally:
        closed.chmod(mode)
        if state == "a directory":
            path.rmdir()
        elif state not in {"missing", "name too long", "NUL in the path"}:
            path.unlink()
