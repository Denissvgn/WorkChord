#!/usr/bin/env python3
"""Record a verified self-hosted deployment on its WorkChord release.

Reads an accepted self-hosted acceptance receipt, checks its digest, and sends
only an allow-list of safe facts to the release's deployment history: the
environment name, the source revision, the deployed time, the downtime, an
opaque recovery-point reference, the acceptance decision and the receipt
digest. The receipt itself, file paths and credentials are never sent. The
agent key is read from WORKCHORD_DEPLOYMENT_RECORD_API_KEY, never from argv.

The deployment's identity is its environment, revision and deployed time, so
running this again with the same arguments records nothing new.
"""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ACCEPTED_DECISION = "SELF-HOSTED-SERVER-ACCEPTED"
ENVIRONMENT_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$")
REVISION_PATTERN = re.compile(r"^[0-9a-f]{40}([0-9a-f]{24})?$")
DIGEST_PATTERN = re.compile(r"^[0-9a-f]{64}$")
RECOVERY_POINT_PATTERN = re.compile(r"^[a-z][a-z0-9-]{0,31}:[A-Za-z0-9][A-Za-z0-9._:+-]{0,166}$")
SECRET_MARKERS = ("password", "passwd", "secret", "token", "apikey", "api-key", "credential")
API_KEY_ENV = "WORKCHORD_DEPLOYMENT_RECORD_API_KEY"
PAYLOAD_FIELDS = (
    "environment",
    "source_revision",
    "deployed_at",
    "downtime_seconds",
    "recovery_point_reference",
    "acceptance_decision",
    "receipt_digest",
)


class RecordRefused(Exception):
    """The deployment cannot be recorded safely; nothing was sent."""


def receipt_digest(receipt):
    """Recompute the digest the acceptance run sealed into its receipt."""
    unsigned = {key: value for key, value in receipt.items() if key != "receipt_digest"}
    payload = json.dumps(unsigned, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))
    return sha256(payload.encode("utf-8")).hexdigest()


def recovery_point(value):
    if value is None or value == "":
        return None
    if not RECOVERY_POINT_PATTERN.fullmatch(value) or any(marker in value.lower() for marker in SECRET_MARKERS):
        raise RecordRefused(
            "The recovery-point reference is not a safe opaque reference. Set "
            "WORKCHORD_RECOVERY_POINT_REFERENCE to a 'kind:value' name such as "
            "'pitr:2026-11-25T10:00:00Z' or 'backup:nightly-20261125', without paths, "
            "URLs or credentials."
        )
    return value


def deployed_time(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RecordRefused("The deployed time is not an ISO 8601 time") from exc
    if parsed.tzinfo is None:
        raise RecordRefused("The deployed time must include a timezone")
    return parsed.astimezone(timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_payload(receipt, *, environment, deployed_at, downtime_seconds=None,
                  recovery_point_reference=None, expected_source_revision=None):
    """Return the allow-listed facts of one accepted deployment."""
    if not isinstance(receipt, dict) or receipt.get("decision") != ACCEPTED_DECISION:
        raise RecordRefused("Only an accepted acceptance receipt is recorded; this run did not pass")
    digest = receipt.get("receipt_digest")
    if not isinstance(digest, str) or not DIGEST_PATTERN.fullmatch(digest) or receipt_digest(receipt) != digest:
        raise RecordRefused("The receipt digest does not match the receipt")
    candidate = receipt.get("candidate")
    revision = candidate.get("source_revision") if isinstance(candidate, dict) else None
    if not isinstance(revision, str) or not REVISION_PATTERN.fullmatch(revision):
        raise RecordRefused("The receipt does not name a full source revision")
    if expected_source_revision is not None and revision != expected_source_revision:
        raise RecordRefused("The receipt was produced for a different source revision")
    if not ENVIRONMENT_PATTERN.fullmatch(environment or ""):
        raise RecordRefused("The environment must be a short name of letters, digits, '.', '_' or '-'")
    if downtime_seconds is not None and downtime_seconds < 0:
        raise RecordRefused("Downtime cannot be negative")
    payload = {
        "environment": environment,
        "source_revision": revision,
        "deployed_at": deployed_time(deployed_at),
        "downtime_seconds": downtime_seconds,
        "recovery_point_reference": recovery_point(recovery_point_reference),
        "acceptance_decision": "accepted",
        "receipt_digest": digest,
    }
    assert tuple(payload) == PAYLOAD_FIELDS
    return payload


def post(api_url, project_id, release_id, payload, api_key, timeout=30):
    """Send the payload; return the HTTP status and the recorded event."""
    url = f"{api_url.rstrip('/')}/projects/{project_id}/releases/{release_id}/deployments"
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json", "X-Agent-API-Key": api_key},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:500]
        raise RecordRefused(f"WorkChord refused the deployment record ({exc.code}): {body}") from exc
    except urllib.error.URLError as exc:
        raise RecordRefused(f"WorkChord could not be reached: {exc.reason}") from exc


def parser():
    argument_parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    argument_parser.add_argument("--receipt", type=Path, help="The accepted receipt (read locally, never sent)")
    argument_parser.add_argument("--api-url", required=True, help="The WorkChord API base, for example http://127.0.0.1:8480/api")
    argument_parser.add_argument("--project-id", type=int, required=True)
    argument_parser.add_argument("--release-id", type=int, required=True)
    argument_parser.add_argument("--environment", required=True)
    argument_parser.add_argument("--deployed-at", help="ISO 8601 time the service came back")
    argument_parser.add_argument("--downtime-seconds", type=int)
    argument_parser.add_argument("--recovery-point-reference")
    argument_parser.add_argument("--expected-source-revision")
    argument_parser.add_argument("--dry-run", action="store_true", help="Print the payload and send nothing")
    argument_parser.add_argument("--preflight", action="store_true",
                                 help="Check the settings before deploying; read no receipt and send nothing")
    return argument_parser


def preflight(args):
    """Refuse unsafe settings before anything is deployed."""
    if not ENVIRONMENT_PATTERN.fullmatch(args.environment or ""):
        raise RecordRefused("The environment must be a short name of letters, digits, '.', '_' or '-'")
    recovery_point(args.recovery_point_reference)
    if args.project_id <= 0 or args.release_id <= 0:
        raise RecordRefused("Use positive project and release IDs")
    if not args.api_url.startswith(("http://", "https://")):
        raise RecordRefused("The API URL must start with http:// or https://")
    parts = urllib.parse.urlsplit(args.api_url)
    if "@" in parts.netloc or parts.username is not None or parts.password is not None:
        raise RecordRefused("The API URL must not carry a user name or password; the key is read from "
                            f"{API_KEY_ENV}")
    if not args.dry_run and not os.environ.get(API_KEY_ENV, ""):
        raise RecordRefused(f"Set {API_KEY_ENV} to an agent key with write access to the release's project")


def main(argv=None):
    argument_parser = parser()
    args = argument_parser.parse_args(argv)
    if args.preflight:
        try:
            preflight(args)
        except RecordRefused as exc:
            print(f"Deployment recording is not configured safely: {exc}", file=sys.stderr)
            return 3
        return 0
    if args.receipt is None or args.deployed_at is None:
        argument_parser.error("--receipt and --deployed-at are required to record a deployment")
    try:
        preflight(args)
        receipt = json.loads(args.receipt.read_text(encoding="utf-8"))
        payload = build_payload(
            receipt,
            environment=args.environment,
            deployed_at=args.deployed_at,
            downtime_seconds=args.downtime_seconds,
            recovery_point_reference=args.recovery_point_reference,
            expected_source_revision=args.expected_source_revision,
        )
        if args.dry_run:
            print(json.dumps(payload, indent=2, sort_keys=True))
            return 0
        api_key = os.environ.get(API_KEY_ENV, "")
        if not api_key:
            raise RecordRefused(f"Set {API_KEY_ENV} to an agent key with write access to the release's project")
        status, recorded = post(args.api_url, args.project_id, args.release_id, payload, api_key)
    except (OSError, ValueError) as exc:
        print(f"Deployment not recorded: the receipt could not be read ({type(exc).__name__})", file=sys.stderr)
        return 2
    except RecordRefused as exc:
        print(f"Deployment not recorded: {exc}", file=sys.stderr)
        return 3
    outcome = "Recorded" if status == 201 else "Already recorded"
    print(f"{outcome} deployment {recorded.get('id')} of release {args.release_id} "
          f"to {payload['environment']} at {payload['deployed_at']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
