"""Verify that the managed sign-in settings match the local Dex registration."""

import argparse
import os
from pathlib import Path

import yaml


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    args = parser.parse_args(argv)
    try:
        config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        parser.exit(2, "Could not read the Dex configuration.\n")
    if not isinstance(config, dict):
        parser.exit(2, "The Dex configuration must be a mapping.\n")
    issuer = os.environ.get("OIDC_ISSUER_URL")
    client_id = os.environ.get("OIDC_CLIENT_ID")
    redirect_uri = os.environ.get("OIDC_REDIRECT_URI")
    if not issuer or str(config.get("issuer", "")).rstrip("/") != issuer.rstrip("/"):
        parser.exit(2, "OIDC_ISSUER_URL does not match the Dex issuer.\n")
    if not client_id or not redirect_uri:
        parser.exit(2, "Set OIDC_CLIENT_ID and OIDC_REDIRECT_URI for managed sign-in.\n")
    clients = config.get("staticClients")
    if clients is None:
        print("Dex issuer verified. Client registration is managed by Dex storage.")
        return 0
    if not isinstance(clients, list):
        parser.exit(2, "Dex staticClients must be a list.\n")
    matches = [client for client in clients if isinstance(client, dict) and client.get("id") == client_id]
    if len(matches) != 1:
        parser.exit(2, "OIDC_CLIENT_ID must match one Dex static client.\n")
    redirects = matches[0].get("redirectURIs")
    if not isinstance(redirects, list) or redirect_uri not in redirects:
        parser.exit(2, "OIDC_REDIRECT_URI is not registered for the Dex client.\n")
    print("Dex issuer, client ID and redirect URI verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
