"""quota-capture in a process of its own, which can wait or end at the replace of the capture file."""

from __future__ import annotations

from contextlib import contextmanager
import io
import multiprocessing
import os
from types import SimpleNamespace

from app.cli import subscription_sources
from tests.support.quota_check_child import printed

ENDED = 9
HELD = "held"


def _capture(connection, argv, event, now, stop):
    """``stop`` is ``hold`` (wait for the parent just before the replace), ``before`` or ``after`` (end there)."""
    replace = os.replace

    def stopping(source, target):
        if stop == "before":
            os._exit(ENDED)
        if stop == "hold":
            connection.send(HELD)
            connection.recv()
        replace(source, target)
        if stop == "after":
            os._exit(ENDED)

    os.replace = stopping
    subscription_sources.now_utc = lambda: now
    subscription_sources.sys.stdin = SimpleNamespace(buffer=io.BytesIO(event))
    connection.send(printed(argv))


class Capture:
    def __init__(self, process, connection):
        self.process, self.connection = process, connection

    def message(self):
        """What the process says next, or nothing when it has ended."""
        assert self.connection.poll(120), "The capture in the other process does not answer"
        try:
            return self.connection.recv()
        except EOFError:
            return None

    def release(self):
        self.connection.send(None)

    def exit_code(self):
        self.process.join(60)
        return self.process.exitcode


@contextmanager
def capturing(argv: list[str], event: bytes, now, stop: str | None = None):
    context = multiprocessing.get_context("spawn")
    ours, theirs = context.Pipe()
    process = context.Process(target=_capture, args=(theirs, argv, event, now, stop), daemon=True)
    process.start()
    theirs.close()
    try:
        yield Capture(process, ours)
    finally:
        if process.is_alive():
            process.kill()
            process.join(60)
        ours.close()
