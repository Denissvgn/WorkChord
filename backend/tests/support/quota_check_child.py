"""The quota check in a process of its own. The parent answers its requests over a pipe."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
import io
import os

import httpx

from app.cli import iteration_limits, iteration_publish

ENDED = 9
_client, _write = httpx.Client, iteration_limits.write_json_atomic


def at_time(now) -> type[datetime]:
    """The name ``datetime`` of the command's module. ``now_utc`` looks it up at each call."""
    class At(datetime):
        @classmethod
        def now(cls, tz=None):
            return now()

    return At


def answer(request: httpx.Request, reply) -> httpx.Response:
    status, data = reply
    if status is None:
        raise httpx.ReadTimeout("No answer", request=request)
    return httpx.Response(status, json=data, request=request)


def printed(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = iteration_publish.main(argv)
    return code, out.getvalue(), err.getvalue()


def _check(connection, argv, now, environment, end):
    """``end`` is where the process stops: (``answer``, 1), or (``before`` or ``after``, number of the write)."""
    os.environ.update(environment)
    writes = []

    def respond(request):
        connection.send(("request", request.method, request.url.raw_path.decode(),
                         request.headers["x-agent-api-key"], request.content))
        reply = connection.recv()
        if request.method == "POST" and end and end[0] == "answer":
            os._exit(ENDED)
        return answer(request, reply)

    def write(path, value):
        writes.append(path)
        if end == ("before", len(writes)):
            os._exit(ENDED)
        _write(path, value)
        if end == ("after", len(writes)):
            os._exit(ENDED)

    iteration_limits.datetime = at_time(lambda: now)
    iteration_limits.write_json_atomic = write
    httpx.Client = lambda **kwargs: _client(transport=httpx.MockTransport(respond), **kwargs)
    connection.send(("result", *printed(argv)))


def serve(connection) -> None:
    while (job := connection.recv()) is not None:
        _check(connection, **job)
