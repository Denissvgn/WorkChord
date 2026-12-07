"""Print a single-use code that confirms a trusted-local browser as workspace admin.

Run on the server machine (or with ``docker compose exec``): having the code
proves access to the machine. The code is valid for five minutes, once. Enter it
in the browser, which sends it to ``POST /api/auth/local-admin/confirm``.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from typing import Optional

from app.config import get_settings


def build_parser() -> argparse.ArgumentParser:
    return argparse.ArgumentParser(
        prog="python -m app.cli.local_admin_code",
        description="Print a single-use code that confirms this trusted-local workspace's browser as admin.",
    )


async def issue(session_factory=None) -> tuple[str, object]:
    """Store a new code and return it with its expiry."""
    from app.commands import command_transaction
    from app.services.admin_elevation import mint_local_admin_code
    if session_factory is None:
        from app.database import async_session_maker as session_factory
    async with session_factory() as db:
        async with command_transaction(db):
            return await mint_local_admin_code(db)


async def _run() -> int:
    settings = get_settings()
    if settings.workchord_auth_mode != "trusted_local":
        print("Local admin codes apply only with WORKCHORD_AUTH_MODE=trusted_local. "
              "In a managed workspace an owner grants admin access to a signed-in person.", file=sys.stderr)
        return 2
    if settings.maintenance_mode != "off":
        print(f"Local admin codes cannot be issued in {settings.maintenance_mode} mode.", file=sys.stderr)
        return 2
    from app.database import close_database
    try:
        code, expires = await issue()
    finally:
        await close_database()
    print(code)
    print(f"Valid once until {expires.isoformat(timespec='seconds')} (five minutes). Enter it in the browser to confirm admin access.",
          file=sys.stderr)
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    build_parser().parse_args(argv)
    return asyncio.run(_run())


if __name__ == "__main__":
    raise SystemExit(main())
