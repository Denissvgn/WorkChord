# LAN access endpoint plan

This runbook records the endpoint plan for giving approved machines on a private
home or office network one stable HTTPS name for a self-hosted WorkChord server.
It builds on [self-hosted server acceptance](self-hosted-server-acceptance.md)
(which recommends a host TLS reverse proxy in front of the loopback listener)
and [identity and recovery](../identity-and-recovery.md). It contains no secret
values: credentials stay in the deployment's own credential store and
`server.env`.

Nothing here changes a running server by itself. Activation on the live host
happens only after the same configuration has passed a separate rehearsal.

## Endpoint record

| Item | Value |
| --- | --- |
| Canonical name | `workchord.lan` |
| Port | `8443` (HTTPS) |
| Connect URL | `https://workchord.lan:8443` |
| IP family | IPv4 only. Do not publish an AAAA record and do not bind IPv6. |
| Allowed client network | `192.168.1.0/24` |
| Host interface and address | `en0`, `192.168.1.25` (gateway `192.168.1.1`) |
| Host-local maintenance address | `http://127.0.0.1:8480` |
| Independent test host | Ubuntu machine at `192.168.1.26` running Claude Code |

The connect URL is the only address given to LAN users and remote agents. The
host-local maintenance address stays bound to `127.0.0.1` and is used only on
the server machine for health checks, upgrades and rollback. A remote machine
cannot use it: `127.0.0.1` there is the remote machine itself.

Port `8443` was confirmed free on the host (no listener) before this plan was
written. Re-check with `lsof -nP -iTCP:8443 -sTCP:LISTEN` before activation.

## Address persistence (owner step)

The host address must not change. Create a DHCP reservation on the router for
the host's `en0` MAC address mapping to `192.168.1.25`. A static address on the
host alone is not enough if the router can hand the same address to another
device. Record the reservation in the router's own configuration.

Verify from the host:

```bash
ifconfig en0 | grep 'inet '
route -n get default | grep -E 'gateway|interface'
```

Expected: `inet 192.168.1.25`, gateway `192.168.1.1`, interface `en0`.

## Name resolution (owner step)

Resolution uses the router's DNS. Add one local DNS record on the router:

```text
workchord.lan   A   192.168.1.25
```

Add no AAAA record. The host and the peer must both use the router
(`192.168.1.1`) as their resolver, which is the DHCP default. `.lan` is not a
reserved special-use name, so it is not resolved by public DNS and the router
entry is required; browsers will not treat it as a search term as long as the
port or scheme is typed.

Verify from the host (macOS):

```bash
dscacheutil -q host -a name workchord.lan
dig +short workchord.lan @192.168.1.1
```

Verify from the independent test host (Ubuntu, `192.168.1.26`):

```bash
getent hosts workchord.lan          # system resolver path
dig +short workchord.lan @192.168.1.1   # router directly; install dnsutils if absent
resolvectl query workchord.lan      # which resolver answered
```

Expected: exactly `192.168.1.25` from each, and no IPv6 address. If the
system resolver disagrees with the router answer, the peer is using another
resolver or a cached negative answer; fix that before continuing. Do not work
around it with a hosts-file entry when recording the check: a hosts-file entry
does not prove that name resolution works for other clients.

## Certificate path

The certificate must name `workchord.lan` in its subject alternative names
(a common name alone is not accepted by current browsers and clients).

1. Staged rehearsal: a self-signed certificate for `workchord.lan` (and
   `192.168.1.25` as an IP SAN), generated with `openssl` and kept in a
   host-owned directory outside the repository. The peer trusts it by importing
   that one certificate. This proves the path but gives every client a manual
   trust step, so it is not used once more clients join.
2. Before more clients join: a small private certificate authority, for example
   `mkcert` or `step-ca`. Create the CA on the host, issue a leaf certificate for
   `workchord.lan`, and distribute only the CA certificate (never its key) to
   each client's trust store. Renew the leaf before expiry; keep the CA key
   offline or in the host credential store.

Trust distribution on the Ubuntu peer: copy the public CA (or self-signed)
certificate to `/usr/local/share/ca-certificates/workchord-lan.crt`, run
`sudo update-ca-certificates`, then check with
`curl -sS https://workchord.lan:8443/health`. Node-based clients (including
Claude Code) also need `NODE_EXTRA_CA_CERTS=/usr/local/share/ca-certificates/workchord-lan.crt`.
Never fix a trust failure with `curl -k` or `NODE_TLS_REJECT_UNAUTHORIZED=0`
when recording a check.

## Gateway design

Reuse the supported pattern: a host TLS reverse proxy in front of the loopback
frontend gateway. The production Nginx template in
`deploy/nginx.production.conf.template` shows the canonical host handling: it
forwards `Host` and `X-Forwarded-Host` as the canonical name and sets
`X-Forwarded-Proto https`. The LAN listener differs only in these ways:

- it listens on `192.168.1.25:8443` (not on all interfaces);
- it admits only `192.168.1.0/24` (`allow 192.168.1.0/24; deny all;`), and the
  host firewall also restricts port `8443` to that network;
- its upstream is the existing loopback frontend at `127.0.0.1:8480`.

The PostgreSQL publication (loopback only), the backend (internal only) and the
other internal services are not published on the LAN address.

Note that the loopback frontend forwards the `Host` header it receives. Because
the proxy sends `Host: workchord.lan:8443` (with the port), the MCP host
allowlist must include that exact value (see below).

## Compose project, volumes and configuration owner

The live server is the Compose project **`workchord-server`**. Facts verified
by inspecting the running containers (not changing them):

- working directory and configuration owner: the instance folder
  `~/.workchord/instances/local-8480`, a checkout of a release tag, with
  `docker-compose.yml`, `docker-compose.server.yml` and
  `docker-compose.credential-sink.yml` layered together;
- environment file (the single configuration owner for this deployment):
  `.runtime/autonomy/server.env` in that folder, mode `600`. It holds secrets;
  only variable names are listed here, never values;
- deployment history and rollback notes: `.runtime/autonomy/deployment-notes.md`
  in the same folder;
- the frontend is published at `127.0.0.1:8480` and PostgreSQL at
  `127.0.0.1:55432`; the backend, Valkey and the other services have no host
  publication;
- data volumes (volume identity), all prefixed with the project name:
  `workchord-server_workchord_postgresql18_data`,
  `workchord-server_workchord_postgresql_wal_archive`,
  `workchord-server_workchord_postgresql_backups`,
  `workchord-server_workchord_server_data`,
  `workchord-server_workchord_autonomy_evidence`,
  `workchord-server_workchord_autonomy_runtime`,
  `workchord-server_workchord_autonomy_valkey`.

A project with a different prefix (for example an older stopped stack) may
still hold volumes. Those are rollback material for an earlier upgrade and are
not the live data; confirm the volume prefix with
`docker inspect <container> --format '{{range .Mounts}}{{.Name}} {{end}}'`
before any backup or restore.

Settings in `server.env` that this plan will change on the live host, only
after rehearsal passes (variable names only):

- `WORKCHORD_AUTH_MODE` (currently `trusted_local`; LAN users need `managed`),
- `WORKCHORD_SESSION_COOKIE_SECURE`, `CORS_ORIGINS`, `MCP_ALLOWED_HOSTS`,
  `MCP_ALLOWED_ORIGINS`, and the `OIDC_*` settings (issuer, client id and
  secret, exact redirect URI),
- the gateway's own listener and certificate paths, which belong to the host
  proxy configuration and not to `server.env`.

`WORKCHORD_HTTP_BIND` stays `127.0.0.1`: the LAN listener is the proxy, not the
Compose frontend. Exact values for the final setup:

```dotenv
MCP_ALLOWED_HOSTS='["workchord.lan:8443","workchord.lan"]'
MCP_ALLOWED_ORIGINS='["https://workchord.lan:8443"]'
CORS_ORIGINS='["https://workchord.lan:8443"]'
```

Keep the loopback entries as well if host-local maintenance clients use them.

## Identity provider

A local OpenID Connect provider, for example Dex, runs next to the server on the
host and is reachable at an HTTPS issuer on a name the peer can resolve (for
example a second router DNS record such as `login.lan`, or a path on the same
name). WorkChord runs in managed mode for LAN users, with owner-created accounts
in the provider's static user list or local connector. The provider's client
secret and user password hashes live in the provider's configuration on the
host and in `server.env`; they are never written in the repository or in
reports.

The redirect URI must be exactly
`https://workchord.lan:8443/api/auth/callback`. Before the live switch, the
owner path for existing local users and approved client identities is checked on
the rehearsal as described in [identity and recovery](../identity-and-recovery.md)
(a trusted-local observer stops working when the workspace becomes managed, so
agents and observers are paired again).

## Independent test host

The second machine is an Ubuntu host at `192.168.1.26` that runs Claude Code. It
is a separate physical machine, so a success from it cannot be confused with a
success on the server or on a Docker neighbour. Verification there is run by
that Claude Code session from the instructions in the next section.

## Peer verification instructions

Give this block to the Claude Code session on the Ubuntu host. It is read-only
apart from installing the trusted certificate; it must not edit the server.

```text
Goal: confirm that this machine (192.168.1.26) can resolve and reach the
WorkChord LAN endpoint. Report the exact command output; do not use curl -k,
hosts-file entries, or NODE_TLS_REJECT_UNAUTHORIZED=0.

1. Network identity: `ip -4 addr show | grep 'inet 192.168.1.'` and
   `ip route get 192.168.1.25`. Record the interface and source address.
2. Name resolution: `getent hosts workchord.lan`, `dig +short workchord.lan
   @192.168.1.1`, `resolvectl query workchord.lan`. Expect only 192.168.1.25.
3. Reachability: `nc -vz -w 3 192.168.1.25 8443`. Then `nc -vz -w 3
   192.168.1.25 8480` and report that 8480 is NOT reachable (expected: refused
   or timed out, because it is host-local).
4. Certificate: `openssl s_client -connect workchord.lan:8443 -servername
   workchord.lan </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer
   -dates -ext subjectAltName`. Confirm the name workchord.lan is in the SAN.
5. Trust: after the owner provides the public certificate file, install it as
   /usr/local/share/ca-certificates/workchord-lan.crt, run
   `sudo update-ca-certificates`, then `curl -sS -o /dev/null -w '%{http_code}
   %{ssl_verify_result}\n' https://workchord.lan:8443/health` (expect 200 and 0).
6. Discovery: `curl -sS -i https://workchord.lan:8443/.well-known/workchord/agent-connect.json | head -20`.
   Record status and content type.
7. Signed-out behaviour: `curl -sS -i https://workchord.lan:8443/api/auth/me`.
   Record status and the auth mode reported; do not print any token.
8. Report: the client class (Ubuntu, Claude Code, curl version), every command's
   result, and any step that could not run and why.
```

## Owner checklist before the next steps can proceed

1. Router: add the DNS record `workchord.lan  A  192.168.1.25` (no AAAA).
2. Router: add a DHCP reservation of `192.168.1.25` for this host's `en0`.
3. Confirm the host and the Ubuntu peer use `192.168.1.1` as resolver.
4. Run the peer verification block above on the Ubuntu host (steps 1 to 3 do not
   need the certificate; steps 4 onward need the gateway staged).
5. Decide where the rehearsal self-signed certificate is stored, and copy its
   public part to the peer.
6. Approve the identity-provider choice (Dex) and create the LAN user accounts
   in its configuration.

## Rollback

Until the live switch, the server is untouched and the loopback-only
configuration is the known-good state. After a later activation, withdrawal is:
stop the LAN proxy, restore the saved `server.env` copy (the upgrade runbook
already writes one into `.runtime/autonomy/backup-*` before each change), restart
the application stack, and confirm `http://127.0.0.1:8480/health`. Take a base
backup first, as in [PostgreSQL backup and restore](postgresql-backup-restore.md).
