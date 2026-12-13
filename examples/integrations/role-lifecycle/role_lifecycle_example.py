#!/usr/bin/env python3
"""Show which runner lifecycle operations a role may use on one WorkChord server.

An example to adapt, not part of the product. It only reads: it never writes to
WorkChord. It applies the shared runner lifecycle contract in
config/runner-lifecycle.json to what the server advertises, and prints one JSON
document with a status and a state for every operation of the role.

    status       meaning
    ready        every operation the role must have is available; fallbacks are listed
    rejected     the server answered but the role cannot proceed (another role, a
                 disabled actor, another API contract, a missing scope or feature)
    unavailable  the capability response could not be read

Run it from a checkout, offline, with saved responses:

    python3 role_lifecycle_example.py --role verifier --capabilities caps.json

or against a server, with the role's key in AGENT_API_KEY:

    AGENT_API_KEY=... python3 role_lifecycle_example.py --role worker \
        --base-url https://workchord.example.com

Exit status: 0 for ready, 2 for rejected, 3 for unavailable.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

CONTRACT_PATH = Path(__file__).resolve().parents[3] / "config" / "runner-lifecycle.json"
API_CONTRACT = "workchord-agent/v1"
ROLES = ("pm", "worker", "verifier")
EXIT_CODES = {"ready": 0, "rejected": 2, "unavailable": 3}


def load_contract(path: Path = CONTRACT_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def plan(
    role: str,
    capabilities: Any,
    server_features: Any,
    contract: dict[str, Any],
) -> dict[str, Any]:
    """Return the lifecycle plan for one role from the two advertisements."""
    if role not in ROLES:
        raise ValueError(f"role must be one of {', '.join(ROLES)}")
    if not isinstance(capabilities, dict) or not isinstance(capabilities.get("features"), list):
        return {"status": "unavailable", "role": role, "reason": "capabilities_unreadable", "operations": []}
    actor = capabilities.get("actor") if isinstance(capabilities.get("actor"), dict) else {}
    reasons = []
    if capabilities.get("api_contract") != API_CONTRACT:
        reasons.append("api_contract_mismatch")
    if actor.get("role") != role:
        reasons.append("role_mismatch")
    if actor.get("enabled") is not True or actor.get("lifecycle_state") != "active":
        reasons.append("actor_not_active")
    granted = set(capabilities.get("scopes") or [])
    contract_features = set(capabilities["features"])
    server = set(server_features) if isinstance(server_features, (list, tuple)) else None
    operations = []
    for operation in contract["operations"]:
        if role not in operation["roles"]:
            continue
        scopes = operation["scope_any"]
        advertised = {"agent_capabilities": contract_features, "server_features": server}.get(
            operation["advertised_by"], set()
        )
        if operation["id"] == "server-features" and server is None:
            state, reason = "skipped", "auth_me_unreadable"
        elif "admin" not in granted and (not set(operation.get("scope_all", [])) <= granted
                                         or scopes and not granted.intersection(scopes)):
            state, reason = "stop", "scope_missing"
        elif advertised is None or not set(operation["requires"]) <= advertised:
            state = {"stop": "stop", "fallback": "fallback", "skip": "skipped"}[operation["when_missing"]]
            reason = "not_advertised"
        else:
            state, reason = "available", None
        operations.append(
            {"id": operation["id"], "state": state, "reason": reason, "next": operation["fallback"] if state != "available" else None}
        )
    if any(item["state"] == "stop" for item in operations):
        reasons.append("required_operation_missing")
    return {
        "status": "rejected" if reasons else "ready",
        "role": role,
        "reasons": reasons,
        "operations": operations,
    }


def _get(url: str, key: str | None) -> Any:
    request = urllib.request.Request(url, headers={"X-Agent-API-Key": key} if key else {})
    with urllib.request.urlopen(request, timeout=20) as response:  # noqa: S310 - the operator names the server
        return json.loads(response.read())


def read_advertisements(base_url: str, key: str) -> tuple[Any, Any]:
    root = base_url.rstrip("/") + "/api"
    try:
        capabilities = _get(root + "/agent/capabilities", key)
    except (urllib.error.URLError, ValueError, OSError):
        capabilities = None
    try:
        server = _get(root + "/auth/me", None).get("features")
    except (urllib.error.URLError, ValueError, OSError, AttributeError):
        server = None
    return capabilities, server


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--role", choices=ROLES, required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--base-url", help="WorkChord origin; the role key comes from AGENT_API_KEY")
    source.add_argument("--capabilities", type=Path, help="Saved GET /api/agent/capabilities response")
    parser.add_argument("--server-features", type=Path, help="Saved GET /api/auth/me response (with --capabilities)")
    args = parser.parse_args(argv)
    if args.base_url:
        key = os.environ.get("AGENT_API_KEY")
        if not key:
            parser.error("set AGENT_API_KEY to the role's own agent key")
        capabilities, server = read_advertisements(args.base_url, key)
    else:
        capabilities = json.loads(args.capabilities.read_text(encoding="utf-8"))
        server = (
            json.loads(args.server_features.read_text(encoding="utf-8")).get("features")
            if args.server_features
            else None
        )
    result = plan(args.role, capabilities, server, load_contract())
    print(json.dumps(result, indent=2))
    return EXIT_CODES[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
