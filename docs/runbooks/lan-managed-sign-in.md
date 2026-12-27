# Managed sign-in on a private network

This runbook moves a self-hosted WorkChord server from `trusted_local` to
managed sign-in when it becomes reachable from other machines on a private
home or office network. People sign in through a local OpenID Connect provider,
[Dex](https://dexidp.io/), that runs next to the server. It builds on
[identity and recovery](../identity-and-recovery.md) and
[self-hosted server acceptance](self-hosted-server-acceptance.md), and on the
[private-network HTTPS gateway](lan-https-gateway.md), which publishes both
WorkChord and the provider's issuer path on one origin.

It contains no secret values. The Dex configuration (client and user list), the
TLS key and the client secret live in host-owned files and in `server.env`,
never in the repository, a pull request or a report.

The examples use the canonical origin `https://workchord.home.arpa:8443`, the
placeholder name of the gateway. Replace it with the name, port and certificate
chosen for your network.

## What runs where

```text
browser ──HTTPS──> LAN gateway  https://workchord.home.arpa:8443
                      ├─ /dex/  ─> Dex plain HTTP      127.0.0.1:5556
                      └─ /      ─> WorkChord frontend  127.0.0.1:<http port>

backend ──HTTPS──> https://workchord.home.arpa:8443/dex  (inside the Compose "identity"
                   network, where workchord.home.arpa is an alias of the Dex container)
```

- `docker-compose.dex.yml` adds the `dex` service and connects the backend to
  an `identity` network. Layer it after `docker-compose.yml` and
  `docker-compose.server.yml`. `scripts/server/accept_self_hosted.sh` layers it
  whenever `WORKCHORD_DEX_CONFIG_FILE` is set, and keeps the `OIDC_*` and
  `WORKCHORD_DEX_*` settings when it rewrites `server.env`.
- Dex serves the same issuer URL twice: on plain HTTP published only on
  `127.0.0.1` (for the gateway), and on HTTPS inside the `identity` network
  with the same certificate the browser sees. WorkChord checks that the
  discovery document's issuer is exactly `OIDC_ISSUER_URL`, so the browser and
  the backend must reach one issuer string.
- The backend verifies that certificate through `SSL_CERT_FILE`, a bundle made
  of the public CAs the backend image ships plus your private CA. No other
  service trusts the private CA.
- The image is pinned by digest (multi-architecture index; the `linux/arm64`
  and `linux/amd64` images are both listed). Check the architecture after a
  pull with `docker image inspect <image> --format '{{.Architecture}}'`.

## Prepare the provider files (owner)

Keep these under the instance's own ignored runtime folder, for example
`.runtime/identity/` in the server checkout, mode `700`.

1. **Client secret.** `openssl rand -hex 32`. Store it only as
   `OIDC_CLIENT_SECRET` in `server.env`; Dex reads it from there.
2. **Configuration.** Copy `deploy/identity/dex-config.example.yaml` to
   `.runtime/identity/dex-config.yaml` and replace every `REPLACE_` value:
   the host in `issuer` and in the redirect URI, and one `staticPasswords`
   entry per person. If the canonical port is not `8443`, change the port in
   `issuer`, the redirect URI and `web.https` together.
3. **People.** For each person: an email (the sign-in name), a username (the
   display name WorkChord shows), a new `userID` from `uuidgen`, and a bcrypt
   hash created on the host with `htpasswd -nBC 12 "" | tr -d ':\n'`. Give the
   person their password directly. **Never change or reuse a `userID`**: it is
   the identity WorkChord links to. A changed `userID` signs in as a new,
   unprivileged account. Dex does not rate-limit or lock out failed password
   attempts for these static users, so use long random passwords (for example
   `openssl rand -base64 18`) and keep the gateway restricted to the private
   network, never published beyond it.
4. **TLS.** Put `fullchain.pem` (leaf then CA) and `privkey.pem` for the
   canonical name in `.runtime/identity/tls/`. Use the same certificate as the
   gateway. Dex runs as uid 1001, so the files must be readable inside the
   container.
5. **CA bundle for the backend.** Concatenate the public CA bundle of the
   backend image you run and your private CA certificate:

   ```bash
   docker run --rm --entrypoint sh "$BACKEND_IMAGE" -c 'cat "$(python -m certifi)"' \
     > .runtime/identity/ca-bundle.pem
   cat /path/to/private-ca.pem >> .runtime/identity/ca-bundle.pem
   ```

   Regenerate it after each upgrade so the public CAs stay current.

## Settings

Add to `server.env` (names only shown with example values; secrets elided):

```dotenv
WORKCHORD_AUTH_MODE='managed'
OIDC_ISSUER_URL='https://workchord.home.arpa:8443/dex'
OIDC_CLIENT_ID='workchord'
OIDC_CLIENT_SECRET='<from step 1>'
OIDC_REDIRECT_URI='https://workchord.home.arpa:8443/api/auth/callback'
CORS_ORIGINS='["https://workchord.home.arpa:8443"]'
MCP_ALLOWED_HOSTS='["workchord.home.arpa:8443","workchord.home.arpa","localhost:*","127.0.0.1:*","[::1]:*"]'
MCP_ALLOWED_ORIGINS='["https://workchord.home.arpa:8443","http://localhost:*","http://127.0.0.1:*"]'
PUBLIC_BASE_URL='https://workchord.home.arpa:8443'
WORKCHORD_DEX_CONFIG_FILE='<instance>/.runtime/identity/dex-config.yaml'
WORKCHORD_DEX_TLS_DIR='<instance>/.runtime/identity/tls'
WORKCHORD_DEX_CA_BUNDLE_FILE='<instance>/.runtime/identity/ca-bundle.pem'
WORKCHORD_DEX_ISSUER_HOST='workchord.home.arpa'
WORKCHORD_DEX_HTTP_PORT='5556'
```

Keep `WORKCHORD_SESSION_COOKIE_SECURE=true` and `WORKCHORD_HTTP_BIND=127.0.0.1`.
Keep the loopback MCP entries only if host-local agents use the maintenance
address. Do not set `OIDC_ALLOW_HTTP_LOOPBACK`.

The gateway serves the issuer path `/dex/` once its settings name Dex. Add to
the gateway's `lan-gateway.env` (see
[`deploy/lan-gateway.env.example`](../../deploy/lan-gateway.env.example)):

```dotenv
WORKCHORD_LAN_DEX_UPSTREAM=host.docker.internal:5556
```

Use the port of `WORKCHORD_DEX_HTTP_PORT`, as `host:port` without a scheme.
Docker Desktop reaches the host's `127.0.0.1` through `host.docker.internal`;
on a Linux engine use an address the gateway container can reach (see
[other engines](lan-https-gateway.md#other-engines)). The gateway sends the
canonical `Host` and `X-Forwarded-Proto: https` to Dex and resolves the name on
each request, so it starts and keeps serving WorkChord while Dex is down
(`/dex/` then answers 502). Without the setting `/dex/` answers 404. Its access
log records paths without query strings, which carry sign-in state and
one-time codes; keep it that way for any other proxy in front of
`/dex/` and `/api/auth/callback`. nginx quotes the whole request line, query
included, in its error messages, so the LAN gateway, the production gateway and
the frontend keep only critical error messages: error detail for sign-in paths
(and every other path) is reduced, and a failed sign-in request shows up as its
access-log line with `status` and `upstream_status` instead. A critical message
raised while nginx handles a request, such as for a full disk, still quotes the
line: treat these error logs as able to hold a code.

## Rehearse first

Run the same configuration on an isolated Compose project with its own name,
loopback ports and a fresh database before touching the server. Copy no live
data or secrets into it. Put a rehearsal gateway in front of it: the same
`docker-compose.lan-gateway.yml` with its own project name
(`--project-name workchord-lan-gateway-rehearsal`) and its own env file that
binds `127.0.0.1`, uses an unused port, points `WORKCHORD_LAN_UPSTREAM` and
`WORKCHORD_LAN_DEX_UPSTREAM` at the rehearsal ports and admits the address the
gateway sees ([which address the gateway sees](lan-https-gateway.md#which-address-the-gateway-sees)).
Use that port in the rehearsal's canonical origin, issuer and redirect URI.
Reach it with
`curl --resolve workchord.home.arpa:<port>:127.0.0.1 --cacert <rehearsal CA>`
or a browser started with a host-resolver rule, never with `-k`.

Record these outcomes, with cookies, codes and secrets omitted:

| Check | Expected |
| --- | --- |
| `GET /api/auth/me` signed out | `mode` `managed`, `configured` true, `authenticated` false |
| Private reads signed out (`/api/projects`, `/api/tasks/{id}`) | 401 |
| `GET /dex/.well-known/openid-configuration` | issuer is exactly `OIDC_ISSUER_URL`; `S256`; `RS256` |
| Sign in from the page | 303 to `/dex/auth`, provider form, 303 to `/api/auth/callback`, 303 back to the page on the canonical origin |
| Session cookie | `Secure`, `HttpOnly`, path `/api`; not visible to page scripts |
| Signed in without a role | sees no projects |
| After a project grant | sees that project only; other projects' records answer 404 |
| Browser write without `X-CSRF-Token`, or with another `Origin` | 403 |
| Sign-out | 200; later reads 401; the old cookie reports `session_revoked` |
| Owner links a profile or changes a workspace role without a recent re-authentication | 403 `step_up_required` with `elevate_url` |
| Owner opens `elevate_url` and signs in again at the provider | back on the page; `/api/auth/me` reports `elevated_until`; the change is accepted |
| Provider stopped | sign-in and re-authentication answer 503 `identity_provider_unavailable`; existing sessions keep reading and making ordinary changes, and the admin key keeps working |

## Live switch

1. **Backups.** Copy `server.env` into `.runtime/autonomy/backup-<timestamp>/`
   and take a base backup as in
   [PostgreSQL backup and restore](postgresql-backup-restore.md). Write the
   backup path and checksum into the deployment notes. On later changes, once
   Dex has run, also copy its data volume (`<project>_workchord_dex_data`,
   which holds `dex.db`) and keep `.runtime/identity/` with the backup:

   ```bash
   docker run --rm -v workchord-server_workchord_dex_data:/from:ro \
     -v "$PWD/.runtime/autonomy/backup-<timestamp>":/to "$DEX_IMAGE" \
     cp /from/dex.db /to/dex.db
   ```

   The volume holds only Dex's signing keys and its in-flight sign-in
   state. People, passwords and the client come from the configuration file.
   Losing the volume makes Dex create new signing keys and drops sign-ins that
   are in progress; people sign in again with the same `userID`, so their
   WorkChord accounts, roles and existing WorkChord sessions are unaffected.
2. **Settings.** Add the settings above to `server.env`, and
   `WORKCHORD_LAN_DEX_UPSTREAM` to the gateway's `lan-gateway.env`.
3. **Start.** Rerun `accept_self_hosted.sh` as for an upgrade, or apply the
   overlay directly:

   ```bash
   docker compose --project-name workchord-server --env-file .runtime/autonomy/server.env \
     -f docker-compose.yml -f docker-compose.server.yml [-f docker-compose.credential-sink.yml] \
     -f docker-compose.dex.yml --profile autonomy \
     up -d --wait --no-deps dex backend delivery-worker
   ```

   No frontend restart is needed after a backend recreate. The frontend
   gateway looks up the backend address at run time (a resolver, with the
   upstream set to `resolve`), so it recovers within about 10 seconds. Recreate
   the LAN gateway so it reads the new setting:

   ```bash
   docker compose --project-name workchord-lan-gateway --env-file lan-gateway.env \
     -f docker-compose.lan-gateway.yml up -d --force-recreate
   ```

   Check that `GET /dex/.well-known/openid-configuration` through the gateway
   reports the issuer `OIDC_ISSUER_URL`.
4. **Owner.** The owner signs in once at the canonical origin. From the host,
   with the admin key and no browser cookie, POST `/api/auth/bootstrap` with
   `{"principal_id":<the owner's id from /api/auth/me>}` on the host-local
   maintenance address (see the break-glass note under Recovery on keeping the
   key on the host). This works only while no enabled person holds the
   owner or operator role, and it cannot replace an existing owner. The owner
   can instead claim the workspace from their own session (POST
   `/api/auth/admin-claim`, see
   [the admin key](../identity-and-recovery.md#the-admin-key)). From then on
   the owner administers the workspace with their own account; the admin key
   stays for scripts and recovery.
5. **People.** Each person signs in once; the owner then grants project roles
   (PUT `/api/auth/project-members/{project_id}/{principal_id}`) and links the
   account to that person's existing work profile (PUT
   `/api/auth/principals/{principal_id}/profile`). Linking keeps their My Work
   queue, task ownership and history. Linking a profile, changing a workspace
   role and enabling or disabling an account are sensitive admin changes: the
   first one answers `step_up_required`, the owner signs in again at Dex
   through `elevate_url`, and the session may then make them for 15 minutes
   (`AUTH_STEP_UP_SECONDS`); see
   [confirm sensitive admin changes](../identity-and-recovery.md#confirm-sensitive-admin-changes).
   Dex reports the sign-in time (`auth_time`) that this check needs when
   WorkChord asks for a fresh sign-in.
6. **Agents and readers**, as below.
7. **Verify** the rehearsal table against the live origin.

## Reconnecting existing users and clients

| Before (trusted-local) | After (managed) |
| --- | --- |
| A browser that chose a person profile ("local, not verified") | Signs in through Dex. The owner links the new account to the same profile. The local choice is not carried over. |
| Agent API keys (REST `X-Agent-API-Key`, MCP `Authorization: Bearer`) | Keep working with the same key, but see only projects their principal is a member of. Grant each approved agent's principal a project role (the principal id is in `/api/auth/me` with the agent key). The owner or an operator grants the PM agent `manager` first; its key can then grant the other agents' roles, never its own. Remote agents use the canonical origin; MCP is under `/api/mcp`. |
| Observers (dashboards) paired from a local browser | Stop working (`authentication_required`). Pair them again from a signed-in person; they then read what that person can read. |
| A browser confirmed as a workspace admin with a local admin code | Local admin codes apply only in `trusted_local`. Admins are now the signed-in owner and operators, who confirm sensitive changes by signing in again at Dex. |
| Admin key | Unchanged, as the break-glass and automation credential. It works from any address that can reach the server, so it must never leave the host: send it only from the host itself, never from a browser or another machine. |

## Sign-in window and recovery

A sign-in must finish within 10 minutes of choosing **Sign in**. The Dex
sign-in page stays valid for `authRequests: 10m` in
`deploy/identity/dex-config.example.yaml`, and WorkChord's login attempt lasts
the same 10 minutes (`LOGIN_ATTEMPT_LIFETIME`, fixed in the server, not a
setting). If the page stays open longer, one of two things happens, depending on
when the password or submit step is finally used:

- **Dex shows its own error page** without returning to WorkChord, such as
  "User session error." or "User session has expired.". Dex drops the expired
  sign-in request, so it has nowhere to send the browser back.
- **WorkChord shows "Sign-in expired or belongs to another browser. Start
  again."** (`invalid_login_state`, 401), when Dex still returns the browser to
  WorkChord.

Both outcomes have the same recovery. Nothing on the server needs repair.

To recover, return to the canonical origin (`https://workchord.home.arpa:8443`
in these examples), choose **Sign in** again, and finish within 10 minutes. Do
not reuse an old Dex tab or a callback URL: each sign-in attempt works once.

## Recovery

- **Break-glass.** The admin key keeps operator access when sign-in is broken
  or the provider is down: list principals (GET `/api/auth/principals`),
  change memberships, disable or enable accounts. Requests made with the key
  need no re-authentication. The server does not restrict the key by source
  address: it works from any address that can reach the server, including
  through the gateway. Keep it in the host credential store and send it only
  from the host itself, to the host-local maintenance address. The gateway's
  network allowlist and the host firewall limit who can reach the server at
  all; they do not make the key safe to use from another machine. While Dex is down, signed-in admins cannot
  confirm sensitive changes; use the key, or set
  `WORKCHORD_ADMIN_STEP_UP_ENABLED=false` only until Dex is back (the server
  logs a warning while it is off).
- **A person is locked out or leaves.** PUT `/api/auth/principals/{id}` with
  `{"enabled":false,"reason":"..."}` revokes their sessions; their sign-in is
  then refused. Enabling again does not revive old sessions.
- **Forgotten password.** Replace that person's `hash` in the Dex
  configuration and restart the `dex` service. The `userID` stays, so the same
  WorkChord account and role return.
- **Lost owner identity.** If the owner's Dex entry is lost, create a new
  entry, sign in, then with the admin key PUT
  `/api/auth/workspace-members/{new_principal_id}` with
  `{"role":"owner","reason":"..."}`, relink the profile, and disable the old
  principal. Do not edit identity rows by name.
- **Provider down.** Signed-in sessions continue until they expire (eight
  hours by default); new sign-ins wait for Dex. Check `docker compose ... ps
  dex` and its logs.

## Rollback

The switch changes no schema; identity tables only gain rows.

1. While the managed `server.env` is still in place, stop and remove the
   `dex` container (`docker compose ... -f docker-compose.dex.yml rm -sf dex`)
   and remove `WORKCHORD_LAN_DEX_UPSTREAM` from `lan-gateway.env`, then
   recreate the gateway (`up -d --force-recreate`); `/dex/` answers 404 again.
2. Restore the saved `server.env` copy (it has no `WORKCHORD_DEX_CONFIG_FILE`,
   so the overlay is no longer layered), recreate `backend` and
   `delivery-worker` without the overlay. No frontend restart is needed; it
   recovers within about 10 seconds.
3. Confirm `GET /api/auth/me` reports `trusted_local`. Agent keys, observers
   paired before the switch and each browser's chosen profile work again. A
   browser that should administer the workspace confirms itself with a new
   local admin code (`python -m app.cli.local_admin_code` in the backend on
   the server).
4. Only if managed-mode writes must be undone, restore the base backup from
   step 1 of the switch with its matching image, as described in
   [identity and recovery](../identity-and-recovery.md#backup-and-deployment-rollback).
   Restore into an isolated target first and compare project, iteration, task,
   profile and agent identifiers and the agent credential digests with the
   running copy.
