"""Start iteration CLI fixture processes without paying interpreter start-up each time.

A fresh interpreter spends over a second importing the CLI, and one supervisor
test can start a dozen of them. ``PreloadedCli`` forks each process from a
``multiprocessing`` fork server that has already imported the CLI. Every call
still gets its own operating-system process with its own pipes, so killing it
loses all of its memory, exactly like a separately started process.

``InterpreterCli`` starts a fresh interpreter. At least one test keeps using it
so that the ordinary start-up path stays covered.
"""

from __future__ import annotations

import _socket
import json
import multiprocessing
from multiprocessing.connection import Connection
import os
from pathlib import Path
import socket
import subprocess
import sys
from typing import Any
from unittest.mock import patch

BACKEND = Path(__file__).resolve().parents[2]
_CONTEXT = multiprocessing.get_context("forkserver")
# pytest is not preloaded: with it, the server would start the test clock, and its children would then differ
# from a CLI process that is started in the ordinary way.
_CONTEXT.set_forkserver_preload(["tests.support.iteration_cli_child"])


def _connect_unix_only(sock: socket.socket, address: Any) -> None:
    """Reach the local fork server while a test's network guard is active."""

    if sock.family != socket.AF_UNIX:
        raise AssertionError("The fork server is only reached over a Unix socket")
    _socket.socket.connect(sock, address)


def _run_child(streams: list[Connection], environment: dict[str, str], argv: list[str], settings: dict[str, Any]) -> None:
    for stream, descriptor in zip(streams, (0, 1, 2), strict=True):
        os.dup2(stream.fileno(), descriptor)
        stream.close()
    sys.stdin = open(0, encoding="utf-8", closefd=False)
    sys.stdout = open(1, "w", encoding="utf-8", closefd=False)
    sys.stderr = open(2, "w", encoding="utf-8", closefd=False)
    # The server started with the environment of an earlier test.
    os.environ.clear()
    os.environ.update(environment)
    os.chdir(BACKEND)
    sys.argv = ["workchord-iteration", *argv]

    from app.config import get_settings
    from tests.support.iteration_cli_child import run

    get_settings.cache_clear()
    run(**settings)


class PreloadedCli:
    """The part of the ``subprocess.Popen`` interface the supervisor fixture uses."""

    def __init__(self, settings: dict[str, Any], argv: list[str]) -> None:
        (stdin_read, stdin_write), (stdout_read, stdout_write), (stderr_read, stderr_write) = (
            os.pipe(), os.pipe(), os.pipe())
        child_ends = [Connection(stdin_read, writable=False), Connection(stdout_write, readable=False),
                      Connection(stderr_write, readable=False)]
        self.stdin = open(stdin_write, "w", encoding="utf-8")
        self.stdout = open(stdout_read, encoding="utf-8")
        self.stderr = open(stderr_read, encoding="utf-8")
        self._process = _CONTEXT.Process(target=_run_child, args=(child_ends, dict(os.environ), argv, settings))
        try:
            with patch.object(socket.socket, "connect", _connect_unix_only):
                self._process.start()
        except BaseException:
            for stream in (self.stdin, self.stdout, self.stderr):
                stream.close()
            raise
        finally:
            for end in child_ends:
                end.close()

    def poll(self) -> int | None:
        return self._process.exitcode

    def kill(self) -> None:
        self._process.kill()

    def wait(self, timeout: float | None = None) -> int:
        self._process.join(timeout)
        if self._process.exitcode is None:
            raise subprocess.TimeoutExpired("workchord-iteration", timeout or 0)
        return self._process.exitcode


class InterpreterCli(subprocess.Popen):
    """The same fixture process started in a fresh interpreter."""

    def __init__(self, settings: dict[str, Any], argv: list[str]) -> None:
        super().__init__(
            [sys.executable, "-m", "tests.support.iteration_cli_child", json.dumps(settings), *argv],
            cwd=BACKEND, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
