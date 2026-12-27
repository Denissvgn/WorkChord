"""Let a scripted ``wait`` read the real application of a test, from the thread the command runs in."""

import asyncio
from urllib.parse import urlsplit


def read_application(world, client, headers):
    """Send each WorkChord read of ``world`` to the application, and note it like a scripted one."""
    loop = asyncio.get_running_loop()

    def get(origin, path, key, *, header):
        kind, _, rest = path[1:].partition("/")
        query = dict(part.split("=") for part in urlsplit(path).query.split("&")) if "?" in path else {}
        name = {"tasks": f"task:{rest}", "iterations": f"iteration:{rest.partition('/')[0]}"}.get(
            kind, ":".join(["quota", *query.values()]))
        world.reads.setdefault(name, []).append(world.now)
        world.on_read(name)
        response = asyncio.run_coroutine_threadsafe(client.get(f"/api{path}", headers=headers), loop).result(60)
        assert response.status_code == 200, response.text
        return response.json()
    world.get = get


async def call(world, capsys, *argv, **options):
    return await asyncio.to_thread(world.call, capsys, *argv, **options)
