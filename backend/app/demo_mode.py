"""The demo workspace: a throwaway server whose admin credential is published on purpose.

The credential below is not a secret. It is printed in the documentation so that
a person or an agent can sign in to a disposable demo server and look at every
admin state. Three things keep it away from a real server:

* the settings refuse to load when the configured admin key is this value and
  ``WORKCHORD_DEMO_MODE`` is not ``true``, so such a server never starts;
* the key check refuses it again whenever demo mode is off;
* a server in demo mode refuses to start on a database that does not carry the
  demo marker, a ``system_settings`` row only the demo seed writes.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession

DEMO_ADMIN_API_KEY = "workchord-demo-admin-key-published-not-a-secret"
DEMO_MARKER_KEY = "demo_workspace"
DEMO_MARKER_CATEGORY = "demo"


class DemoWorkspaceRefusal(RuntimeError):
    """A demo seed or a demo-mode start was refused; the message says why."""


def is_demo_admin_key(value: str) -> bool:
    return value == DEMO_ADMIN_API_KEY


async def has_demo_marker(db: "AsyncSession") -> bool:
    from sqlalchemy import select
    # Imported here: the settings module and the start command import this one without the database stack.
    from app.models.system_settings import SystemSetting

    row = await db.scalar(select(SystemSetting.id).where(SystemSetting.key == DEMO_MARKER_KEY))
    return row is not None


async def assert_demo_database(db: "AsyncSession") -> None:
    """Refuse to serve in demo mode from a database that was not seeded as a demo."""
    if not await has_demo_marker(db):
        raise DemoWorkspaceRefusal(
            "WORKCHORD_DEMO_MODE=true needs a database seeded by the demo workspace command; "
            "this database carries no demo marker."
        )
