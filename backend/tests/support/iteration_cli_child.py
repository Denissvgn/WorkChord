"""Disposable pipe adapters for the installed iteration CLI subprocess."""

from __future__ import annotations

from datetime import datetime, timedelta
import json
from pathlib import Path
import runpy
import subprocess
import sys

import httpx

from app.cli import iteration_publish, iteration_supervisor
from app.cli.iteration_ci import Hold


def run(now, github_adapter, read_delays, intent_delay):
    """Execute the installed entry point with disposable-system I/O over pipes."""
    github = iteration_publish.GitHubCli

    def rpc(system, call, args):
        print("@fixture " + json.dumps([system, call, args], default=str), flush=True)
        reply = sys.stdin.readline()
        if not reply:
            raise RuntimeError("Fixture pipe closed")
        return json.loads(reply)

    class Provider:
        def __getattr__(self, name):
            def invoke(*args, **kwargs):
                result = rpc("provider", name, [args, kwargs])
                if result == "read_timeout":
                    raise subprocess.TimeoutExpired([name], 60)
                if isinstance(result, dict) and result.get("fixture_error") == "target_moved":
                    raise Hold("Provider rejected a moved target at dispatch")
                if isinstance(result, dict) and result.get("fixture_error") == "fetch_failed":
                    raise Hold("git fetch failed in the replacement checkout")
                return result
            return invoke

        def push(self, remote, branch, root, expected_head):
            def command(argv, **kwargs):
                result = rpc("provider", "push", [[remote, branch, str(root), expected_head], {}])
                if result == {"fixture_error": "timeout"}:
                    raise subprocess.TimeoutExpired(argv, kwargs["timeout"])
                return subprocess.CompletedProcess(argv, 0, stdout="")

            github(command_runner=command).push(remote, branch, Path(root), expected_head)

    def github_command(argv, **kwargs):
        result = rpc("github_cli", "command", argv)
        return subprocess.CompletedProcess(argv, 0, stdout=json.dumps(result))

    elapsed = 0

    if intent_delay:
        operation, seconds = intent_delay
        write_atomic = iteration_publish._write_atomic

        def delayed_write(path, record):
            nonlocal elapsed, seconds
            write_atomic(path, record)
            operations = record.get("supervisor", {}).get("operations", {})
            attempts = operations.get(operation, {}).get("attempts", [])
            if attempts and attempts[-1]["outcome"] == "in_flight":
                elapsed += seconds
                seconds = 0

        iteration_publish._write_atomic = delayed_write

    def request(message):
        nonlocal elapsed
        result = rpc("workchord", message.method,
                     [str(message.url), dict(message.headers), message.read().decode()])
        elapsed += read_delays.get(message.url.path, 0)
        if result == "read_timeout":
            raise httpx.ReadTimeout("Disposable read timeout", request=message)
        return httpx.Response(result[0], json=result[1], request=message)

    client = httpx.Client

    def disposable_client(**kwargs):
        return client(transport=httpx.MockTransport(request), **kwargs)

    if github_adapter:
        iteration_publish.GitHubCli = lambda **kwargs: github(command_runner=github_command, **kwargs)
    else:
        iteration_publish.GitHubCli = lambda **_: Provider()
    iteration_supervisor._now = lambda: datetime.fromisoformat(now) + timedelta(seconds=elapsed)
    iteration_supervisor._monotonic = lambda: elapsed
    httpx.Client = disposable_client
    runpy.run_path(str(Path(sys.executable).with_name("workchord-iteration")), run_name="__main__")


if __name__ == "__main__":
    run(**json.loads(sys.argv.pop(1)))
