#!/usr/bin/env python3
"""Enroll one PM installation and prepare a private REST or MCP session key."""

import argparse
import json
import os
import re
import secrets
import stat
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def private_read(path):
    with path.open(encoding="utf-8") as file:
        info = os.fstat(file.fileno())
        if not stat.S_ISREG(info.st_mode) or os.name == "posix" and info.st_mode & 0o077:
            raise ValueError(f"{path} must be a private regular file (mode 0600)")
        data = file.read(32769)
        if len(data) > 32768:
            raise ValueError(f"{path} exceeds the private credential file size limit")
        return data.strip()


def private_write(path, data):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            file.write(data + "\n")
            file.flush()
            os.fsync(file.fileno())
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def request(server, path, key, payload=None):
    origin = urlsplit(server)
    if origin.scheme not in {"https", "http"} or not origin.hostname or origin.username is not None or origin.query or origin.fragment:
        raise ValueError("Use the WorkChord server URL from the Team handoff")
    req = Request(
        server.rstrip("/") + "/api/agent/me/pm-harnesses" + path,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"X-Agent-API-Key": key, "Content-Type": "application/json"},
    )
    try:
        with build_opener(NoRedirect()).open(req, timeout=30) as reply:
            return json.load(reply)
    except HTTPError as exc:
        try:
            detail = json.load(exc).get("detail", {})
        except (ValueError, AttributeError):
            detail = {}
        code = detail.get("code") if isinstance(detail, dict) else None
        if isinstance(code, str) and re.fullmatch(r"[a-z0-9_]{1,100}", code):
            raise ValueError(f"WorkChord refused the request ({exc.code}, {code}).") from None
        raise ValueError(f"WorkChord refused the request ({exc.code}).") from None
    except URLError as exc:
        raise ValueError("Could not reach WorkChord. Check the URL and retry the same command.") from exc


def installation_path(identifier):
    if not isinstance(identifier, str) or re.fullmatch(r"[a-f0-9]{32}", identifier) is None:
        raise ValueError("The enrollment file or connection has an invalid installation ID")
    return "/" + identifier


def enroll(args):
    pm_key = private_read(args.pm_key_file)
    if pm_key.startswith("{"):
        pm_key = json.loads(pm_key)["api_key"]
    grant = json.loads(private_read(args.grant_file))
    identifier = grant["actor_key"]
    path = installation_path(identifier)
    if args.connection_file.resolve() in {args.pm_key_file.resolve(), args.grant_file.resolve()}:
        raise ValueError("Choose a separate output file for the harness connection")
    if args.connection_file.exists():
        connection = json.loads(private_read(args.connection_file))
        if (connection["server"], connection["id"]) != (args.server, identifier):
            raise ValueError("Choose a new connection file for this installation")
    else:
        connection = {"server": args.server, "id": identifier, "credential": "wcpm-i." + secrets.token_hex(32)}
        private_write(args.connection_file, json.dumps(connection))
    request(args.server, path + "/enroll", pm_key, {
        "grant": grant["api_key"], "credential": connection["credential"], "handoff_digest": args.handoff_digest,
    })
    print(f"Enrolled {identifier}. Connection saved to {args.connection_file}.")


def activate(args, connection):
    if args.session_file.resolve() == args.connection_file.resolve():
        raise ValueError("Choose a separate output file for the session key")
    attempt = connection.get("activation")
    if attempt is None or attempt["expected_generation"] != args.expected_generation:
        attempt = {"expected_generation": args.expected_generation, "credential": "wcpm-s." + secrets.token_hex(32)}
        connection["activation"] = attempt
        private_write(args.connection_file, json.dumps(connection))
    writer = request(connection["server"], installation_path(connection["id"]) + "/activate", connection["credential"], attempt)
    private_write(args.session_file, attempt["credential"])
    print(f"Writing session {writer['generation']} expires at {writer['expires_at']}.")
    print(f"Start the harness with the key file {args.session_file}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    register = commands.add_parser("enroll", help="Enroll using the PM key and the private grant file")
    register.add_argument("--server", required=True)
    register.add_argument("--pm-key-file", required=True, type=Path)
    register.add_argument("--grant-file", required=True, type=Path)
    register.add_argument("--handoff-digest", required=True)
    commands.add_parser("status", help="Read the current writing session and its generation")
    takeover = commands.add_parser("activate", help="Take control at the generation shown by status")
    takeover.add_argument("--expected-generation", required=True, type=int)
    takeover.add_argument("--session-file", required=True, type=Path)
    for subcommand in (register, commands.choices["status"], takeover):
        subcommand.add_argument("--connection-file", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == "enroll":
            enroll(args)
            return
        connection = json.loads(private_read(args.connection_file))
        if args.command == "activate":
            activate(args, connection)
        else:
            print(json.dumps(request(connection["server"], "", connection["credential"]), indent=2))
    except json.JSONDecodeError:
        parser.exit(1, "The connection file or server response is not valid JSON.\n")
    except (OSError, KeyError, TypeError):
        parser.exit(1, "Could not read or write the required private file, or the server returned an incomplete response.\n")
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
