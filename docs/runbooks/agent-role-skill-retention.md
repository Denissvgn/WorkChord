# Agent role-skill release retention

The role-skill builder can retain each complete verified generation before it
replaces the build output. The archive store must be on durable storage that
survives application image replacement and must be available to the service
through `WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR`.

Set the same store path for the build and the WorkChord backend. Build into the
existing release directory so the builder can verify and retain its current
contents before publishing the next generation:

```sh
export WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR=/var/lib/workchord/agent-skill-archive
.venv/bin/python scripts/build_agent_skills.py build \
  --output-dir /app/agent-skill-artifacts
```

The builder stores the complete catalog, checksum index, and every archive in
a generation directory named by the checksum-index digest. It stages and
verifies the copy before an atomic rename. Repeating a build is safe: an
identical generation is reused, while a same-name version with different
metadata or digests, an incomplete release, or an unsafe store entry stops the
build. Keep the archive store mounted readably by the backend and writable by
the release builder; it must not be the disposable container filesystem.

The backend resolves exact `name` and `version` requests from the current
release and verified retained generations. Historic artifacts do not change
ordinary build output or installation state. A damaged retained generation is
isolated from current and unrelated role reads; requests for its damaged pin
fail with a recovery diagnostic. Restore the complete generation from trusted
retained bytes, then retry the same exact pin. If no trusted bytes exist, use
the original immutable release or an independently verified backup. Never
rebuild a missing historical version from current source or substitute the
latest catalog entry.

The store is not a trust authority by itself. A role handoff must retain its
acknowledged package name, version, and archive SHA-256 separately. Cold
clients must use the builder's handoff-bound startup command with the
unmodified runtime handoff JSON. It resolves the package and server origin
from `skill_package` and `server_url`, fetches the REST manifest and archives
with `X-Agent-API-Key`, checks manifest identity and archive SHA-256 against
the acknowledged package before installation, and fails closed. The archive
format is selected by the matching acknowledged digest, so a ZIP pin remains
a ZIP install even though `install-handoff` defaults to `tar.gz`:

```sh
WORKCHORD_AGENT_API_KEY='<runtime secret>' .venv/bin/python scripts/build_agent_skills.py install-handoff \
  --handoff /path/to/runtime-handoff.json \
  --dest /var/lib/workchord/agent-skills
```

The command retries transient download failures up to three times. It does not
fall back to the mutable catalog or another version. The server's `skills:read`
scope gates private manifest and download routes.
