# LAN access endpoint plan

This runbook describes how to plan and verify one stable HTTPS name for a
self-hosted WorkChord server that approved machines on a private network
(home or office LAN) must reach. It builds on
[self-hosted server acceptance](self-hosted-server-acceptance.md), which
recommends a host TLS reverse proxy in front of the loopback listener, and on
[identity and recovery](../identity-and-recovery.md). It contains no secret
values: credentials stay in the deployment's own credential store and
`server.env`.

Nothing here changes a running server by itself. Activate on the live host only
after the same configuration has passed a separate rehearsal. Keep the concrete
values for your installation (real names, addresses, volume names) in a private
operator record outside the repository, not in this document.

## Placeholders

| Placeholder | Meaning |
| --- | --- |
| `<lan-name>` | Canonical private DNS name of the server |
| `<port>` | HTTPS port of the LAN listener |
| `<host-lan-address>` | The server host's stable IPv4 LAN address |
| `<interface>` | The host network interface that carries that address |
| `<gateway-address>` | The router, which is also the LAN DNS resolver |
| `<allowed-network>` | CIDR of the clients allowed to connect |
| `<peer-address>` | Address of the independent test host |
| `<loopback-port>` | The host-local port of the existing frontend publication |
| `<instance-dir>` | The folder that owns the deployment's Compose files and `server.env` |
| `<project>` | The real Compose project name |

## Endpoint record

Decide and write down, in the private operator record:

- the canonical name `<lan-name>` and port `<port>`; the connect URL is
  `https://<lan-name>:<port>`;
- the supported IP family (this runbook assumes IPv4 only: publish no AAAA
  record and bind no IPv6 listener);
- the allowed client network `<allowed-network>`;
- the host interface and address (`<interface>`, `<host-lan-address>`);
- the host-local maintenance address `http://127.0.0.1:<loopback-port>`;
- the independent test host `<peer-address>`.

The connect URL is the only address given to LAN users and remote agents. The
host-local maintenance address stays bound to `127.0.0.1` and is used only on
the server machine for health checks, upgrades and rollback. A remote machine
cannot use it: `127.0.0.1` there is the remote machine itself.

Confirm the chosen port is free before activation:

```bash
lsof -nP -iTCP:<port> -sTCP:LISTEN
```

## Address persistence

The host address must not change. Create a DHCP reservation on the router for
the host's `<interface>` MAC address mapping to `<host-lan-address>`. A static
address on the host alone is not enough if the router can hand the same address
to another device. This is an owner step on the router.

Verify on the host:

```bash
ifconfig <interface> | grep 'inet '
route -n get default | grep -E 'gateway|interface'
```

## Name resolution

Resolution uses the router's DNS. Add one local record on the router:

```text
<lan-name>   A   <host-lan-address>
```

Add no AAAA record. The host and every peer must use the router
(`<gateway-address>`) as resolver, which is the usual DHCP default. A
made-up top-level name is not resolved by public DNS, so the router entry is
required.

Verify on the host (macOS):

```bash
dscacheutil -q host -a name <lan-name>
dig +short <lan-name> @<gateway-address>
```

Verify on the independent test host (Linux):

```bash
getent hosts <lan-name>                       # system resolver path
dig +short <lan-name> @<gateway-address>      # the router directly
resolvectl query <lan-name>                   # which resolver answered
```

Expected: exactly `<host-lan-address>` from each, and no IPv6 address. If the
system resolver disagrees with the router answer, the peer uses another resolver
or a cached negative answer; fix that first. Do not work around it with a
hosts-file entry when recording the check: that does not prove name resolution
works for other clients.

## Certificate path

The certificate must name `<lan-name>` in its subject alternative names (a
common name alone is not accepted by current browsers and clients).

1. Rehearsal: a self-signed certificate for `<lan-name>` (add
   `<host-lan-address>` as an IP SAN), generated with `openssl`. Store the
   certificate and key under `<instance-dir>/.runtime/gateway/`, outside the
   repository, with the key at mode `600`. Only the public certificate goes to
   a peer. This proves the path but needs a manual trust step on each client.
2. Before more clients join: a small private certificate authority, for
   example `mkcert` or `step-ca`. Create the CA on the host, issue a leaf
   certificate for `<lan-name>`, and distribute only the CA certificate (never
   its key) to each client's trust store. Renew the leaf before expiry and keep
   the CA key offline or in the host credential store.

Trust on a Debian or Ubuntu peer: copy the public certificate to
`/usr/local/share/ca-certificates/workchord-lan.crt`, run
`sudo update-ca-certificates`, then check
`curl -sS https://<lan-name>:<port>/health`. Node-based clients (including
Claude Code) also need
`NODE_EXTRA_CA_CERTS=/usr/local/share/ca-certificates/workchord-lan.crt`. Never
fix a trust failure with `curl -k` or `NODE_TLS_REJECT_UNAUTHORIZED=0` when
recording a check.

## Gateway design

Reuse the supported pattern: a host TLS reverse proxy in front of the loopback
frontend gateway. `deploy/nginx.production.conf.template` shows the canonical
host handling: it forwards `Host` and `X-Forwarded-Host` as the canonical name
and sets `X-Forwarded-Proto https`. That template listens on 443 for any
interface, so a LAN listener needs these differences:

- listen on `<host-lan-address>:<port>` only, not on all interfaces;
- admit only `<allowed-network>` (`allow <allowed-network>; deny all;`), and
  restrict the same port to that network in the host firewall;
- proxy to the existing loopback frontend at `127.0.0.1:<loopback-port>`;
- send `Host: <lan-name>:<port>` so the application sees the canonical origin;
- send `X-Forwarded-For $remote_addr` (replace, never append, the client's
  header) and add the proxy's address, as the frontend sees it, to
  `TRUSTED_PROXY_IPS`.

The PostgreSQL publication (loopback only), the backend and the other internal
services are not published on the LAN address.

The loopback frontend forwards the `Host` header it receives, so the MCP host
allowlist must include the exact value the proxy sends.

## Compose project, volumes and configuration owner

Identify these from the running deployment, read-only, before any change:

```bash
docker ps --format '{{.Names}}\t{{.Ports}}\t{{.Label "com.docker.compose.project"}}'
docker inspect <container> --format \
  '{{index .Config.Labels "com.docker.compose.project.config_files"}} | {{index .Config.Labels "com.docker.compose.project.working_dir"}}'
docker inspect <container> --format '{{range .Mounts}}{{.Name}} {{end}}'
```

Record in the private operator record:

- the real Compose project `<project>`, which may differ from the repository
  folder name;
- the configuration owner: the `<instance-dir>` that holds the layered Compose
  files, `.runtime/autonomy/server.env` (secrets: record variable names only,
  mode `600`) and `.runtime/autonomy/deployment-notes.md`;
- the data volumes by exact name (volume identity). Stopped older projects can
  still hold similarly named volumes that are rollback material, not live data;
  confirm the prefix from the running container's mounts before any backup or
  restore;
- the host publications: expect only loopback ports for the frontend and the
  database.

Settings in `server.env` that change for LAN use (variable names only):

- `WORKCHORD_AUTH_MODE` (`managed` for LAN users),
- `WORKCHORD_SESSION_COOKIE_SECURE`, `CORS_ORIGINS`, `MCP_ALLOWED_HOSTS`,
  `MCP_ALLOWED_ORIGINS`, and the `OIDC_*` settings (issuer, client id and
  secret, exact redirect URI).

`WORKCHORD_HTTP_BIND` stays `127.0.0.1`: the LAN listener is the proxy, not the
Compose frontend. Exact settings for the final setup:

```dotenv
MCP_ALLOWED_HOSTS='["<lan-name>:<port>","<lan-name>"]'
MCP_ALLOWED_ORIGINS='["https://<lan-name>:<port>"]'
CORS_ORIGINS='["https://<lan-name>:<port>"]'
```

Keep loopback entries as well if host-local clients still use them.

## Identity provider

Run a local OpenID Connect provider (for example Dex) next to the server, with
an HTTPS issuer on a name the peer can resolve, and run WorkChord in managed
mode for LAN users with owner-created accounts. The provider's client secret and
password hashes live in the provider's configuration on the host and in
`server.env`; never in the repository or in reports.

The redirect URI must be exactly `https://<lan-name>:<port>/api/auth/callback`.
Before the live switch, rehearse how existing local users and approved client
identities reconnect, as described in
[managed sign-in on a private network](lan-managed-sign-in.md) and
[identity and recovery](../identity-and-recovery.md). A trusted-local observer
stops working when the workspace becomes managed, so observers pair again from
a signed-in person; agent keys keep working once their principal has a project
role. In managed mode the owner and operators administer the workspace with
their own accounts and confirm sensitive changes by signing in again at the
provider; local admin codes apply only in trusted-local mode, and the admin key
stays the break-glass credential. The server accepts the key from any address
that can reach it, so the key must never leave the host: use it only from the
host itself. The allowed network and the gateway limit who can reach the
server; they do not restrict the key.

## Independent test host

Use a separate physical machine on the allowed network, so a success cannot be
confused with a success on the server or a Docker neighbour. Hand the peer
verification block below to the Claude Code session (or operator) on that
machine.

## Peer verification instructions

Read-only apart from installing the trusted certificate; it must not edit the
server.

```text
Goal: confirm that this machine (<peer-address>) can resolve and reach the
WorkChord LAN endpoint. Report the exact command output; do not use curl -k,
hosts-file entries, or NODE_TLS_REJECT_UNAUTHORIZED=0.

1. Network identity: `ip -4 addr show` and `ip route get <host-lan-address>`.
   Record the interface and source address.
2. Name resolution: `getent hosts <lan-name>`, `dig +short <lan-name>
   @<gateway-address>`, `resolvectl query <lan-name>`. Expect only
   <host-lan-address>.
3. Reachability: `nc -vz -w 3 <host-lan-address> <port>`. Then
   `nc -vz -w 3 <host-lan-address> <loopback-port>` and report that it is NOT
   reachable (expected: refused or timed out, because it is host-local).
4. Certificate: `openssl s_client -connect <lan-name>:<port> -servername
   <lan-name> </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer
   -dates -ext subjectAltName`. Confirm <lan-name> is in the SAN.
5. Trust: after the operator provides the public certificate file, install it as
   /usr/local/share/ca-certificates/workchord-lan.crt, run
   `sudo update-ca-certificates`, then `curl -sS -o /dev/null -w '%{http_code}
   %{ssl_verify_result}\n' https://<lan-name>:<port>/health` (expect 200 and 0).
6. Discovery: `curl -sS -i
   https://<lan-name>:<port>/.well-known/workchord/agent-connect.json | head -20`.
   Record status and content type.
7. Signed-out behaviour: `curl -sS -i https://<lan-name>:<port>/api/auth/me`.
   Record status and the auth mode reported; do not print any token.
8. Report the client class (OS, tool, curl version), every command's result, and
   any step that could not run and why.
```

## Operator checklist

1. Router: add the DNS record for `<lan-name>` (A only).
2. Router: add the DHCP reservation for `<host-lan-address>`.
3. Confirm the host and the peer use `<gateway-address>` as resolver.
4. Run the peer verification block (steps 1 to 3 need no certificate; later
   steps need the gateway staged).
5. Store the rehearsal certificate and key under `.runtime/gateway/` and give
   the peer only the public certificate.
6. Approve the identity provider and create the LAN user accounts in its
   configuration.

## Rollback

Until the live switch, the server is untouched and the loopback-only
configuration is the known-good state. After an activation, withdraw LAN access
by stopping the LAN proxy, restoring the saved `server.env` copy (upgrades write
one into `.runtime/autonomy/backup-*` before each change), restarting the
application stack, and confirming `http://127.0.0.1:<loopback-port>/health`.
Take a base backup first, as in
[PostgreSQL backup and restore](postgresql-backup-restore.md).
