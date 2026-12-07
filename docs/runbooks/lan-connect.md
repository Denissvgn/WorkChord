# Connect to a WorkChord server on a private network

This guide is for two readers: the **operator** who runs a self-hosted
WorkChord server and makes it reachable on a home or office network, and the
**LAN user** (a person, or an agent runtime on another machine) who connects to
it. It is portable: every value is a placeholder, so it applies to any host
engine, name-resolution method and certificate source. It contains no secret
values. Credentials and certificate material stay in the places named below.

It builds on, and does not repeat:

- [self-hosted server acceptance](self-hosted-server-acceptance.md), which
  recommends a host TLS reverse proxy in front of the loopback listener;
- [identity and recovery](../identity-and-recovery.md), for sign-in modes,
  ownership and backup;
- the generic endpoint plan, [LAN access endpoint plan](lan-access.md), and the
  packaged gateway, [private-network HTTPS gateway](lan-https-gateway.md). If a
  link does not resolve in your checkout, that runbook is not in your release
  yet.

## Placeholders

| Placeholder | Meaning |
| --- | --- |
| `<lan-name>` | The private DNS name of the server, for example `workchord.home.arpa` |
| `<port>` | HTTPS port of the LAN listener |
| `<origin>` | `https://<lan-name>:<port>`, the only address given to remote hosts |
| `<server-lan-address>` | The server host's stable IPv4 address on the network, for example `192.0.2.10` |
| `<allowed-network>` | CIDR of the clients allowed to connect, for example `192.0.2.0/24` |
| `<loopback-port>` | The host-local port of the server's frontend, default `8080` |
| `<instance-dir>` | The folder that owns the deployment's Compose files and `server.env` |
| `<certificate-file>` | The public certificate (or CA certificate) file, never a key |
| `<agent-key-file>` | An owner-only file that holds one agent's key |

`192.0.2.0/24` and `.home.arpa` are reserved for documentation and home
networks (RFC 5737, RFC 8375); replace them with your own values in a private
operator record that is not part of any repository.

## Two addresses, two jobs

| | Loopback address | LAN origin |
| --- | --- | --- |
| Value | `http://127.0.0.1:<loopback-port>` | `<origin>` |
| Reachable from | Only the server machine | Approved hosts on `<allowed-network>` |
| Used for | Health checks, upgrades, rollback, break-glass | People, browsers, REST, MCP and agent runtimes |
| TLS | No (plain HTTP on the host) | Yes, from the reverse proxy |

On any other machine `127.0.0.1` and `localhost` mean that machine itself. A
remote client given a loopback address connects to nothing, or to a different
service. Give remote hosts only `<origin>`.

## Operator guide

### 1. Find the source of the active configuration

Identify the running deployment read-only before changing anything:

```bash
docker ps --format '{{.Names}}\t{{.Ports}}\t{{.Label "com.docker.compose.project"}}'
docker inspect <container> --format \
  '{{index .Config.Labels "com.docker.compose.project.config_files"}} | {{index .Config.Labels "com.docker.compose.project.working_dir"}}'
docker inspect <container> --format '{{range .Mounts}}{{.Name}} {{end}}'
```

Record in a private operator record:

- the real Compose project name (it can differ from the repository folder);
- the configuration owner `<instance-dir>`: the Compose files plus
  `.runtime/autonomy/server.env`, which holds secrets (record variable names
  only; mode `600`);
- the data volumes by exact name; stopped older projects can hold similarly
  named volumes that are rollback material, not live data;
- the host publications. Only loopback ports should be published for the
  frontend and the database.

The settings that change for LAN use are in `server.env` (names only here):
`PUBLIC_BASE_URL`, `WORKCHORD_AUTH_MODE`, `WORKCHORD_SESSION_COOKIE_SECURE`,
`CORS_ORIGINS`, `MCP_ALLOWED_HOSTS`, `MCP_ALLOWED_ORIGINS`, and the `OIDC_*`
settings. `WORKCHORD_HTTP_BIND` stays `127.0.0.1`: the LAN listener is the
proxy, not the Compose frontend.

```dotenv
PUBLIC_BASE_URL=https://<lan-name>:<port>
MCP_ALLOWED_HOSTS='["<lan-name>:<port>","<lan-name>"]'
MCP_ALLOWED_ORIGINS='["https://<lan-name>:<port>"]'
CORS_ORIGINS='["https://<lan-name>:<port>"]'
```

Keep the loopback entries as well if host-local tools still use them.

### 2. Prepare a backup and recovery record

Do this before the first change and again before every activation.

1. Copy `server.env` to a dated backup next to it (upgrades also write one
   under `.runtime/autonomy/backup-*`). Mode `600`.
2. Take a database backup as in
   [PostgreSQL backup and restore](postgresql-backup-restore.md), and an
   application snapshot as described in
   [identity and recovery](../identity-and-recovery.md#backup-and-deployment-rollback).
3. Write the recovery record: the Compose project, `<instance-dir>`, the volume
   names, the backup locations, the image identifiers now running, the
   loopback health URL, and who may run each step. Store it outside the
   repository.
4. Confirm the loopback health check passes now, so that you know what
   "restored" looks like:
   `curl -sS http://127.0.0.1:<loopback-port>/health`.

### 3. Choose how clients find the server (name resolution)

The server needs one stable name that resolves to `<server-lan-address>` for
every client, plus an address that does not change. Reserve
`<server-lan-address>` on the router (a DHCP reservation), not only on the
host. Publish an IPv4 record only if the listener is IPv4-only.

| Choice | Works when | Needs | Weakness |
| --- | --- | --- | --- |
| Router local DNS record | The router lets you add local records and clients use it as resolver | One record `<lan-name> A <server-lan-address>` | Many consumer routers cannot do this |
| mDNS (`<host>.local`) | Clients are on one link; macOS, most Linux (Avahi) and recent Windows resolve it | The server host announces its name | Not routed across subnets or VLANs; Node and containers often skip it; some corporate Wi-Fi blocks multicast |
| Per-client hosts entry | You control every client | One line per client in the hosts file | Each client is manual and can drift; not proof that name resolution works for others |
| Local DNS server (dnsmasq, Unbound, Pi-hole) or split DNS | The router cannot host records, or clients are on several networks | A small resolver, advertised by DHCP, with `<lan-name>` and forwarding for the rest | One more service to keep running |
| Address only (`https://<server-lan-address>:<port>`) | A throwaway rehearsal | A certificate with an IP address in its SAN | The address must never change; no name to renew trust against |

How to tell which one a network supports, from a client on that network:

```bash
# Which resolver answers, and does it know a name you control?
resolvectl status          # Linux (systemd-resolved)
scutil --dns | head -20    # macOS
ipconfig /all              # Windows: DNS Servers

# Ask the router directly. A real answer means it holds local records.
dig +short <lan-name> @<gateway-address>

# mDNS: does the .local name answer?
dns-sd -G v4 <host>.local         # macOS
avahi-resolve -n <host>.local     # Linux
ping -4 <host>.local              # Windows
```

Decision: use a router record if `dig` against the router returns the address
after you add it; else use mDNS if every client is on one link and none is a
Node or container workload; else run a local DNS server; use hosts entries
only for a handful of machines you administer. Avoid the single label `.local`
for a name served by DNS, because it collides with mDNS; `.home.arpa` is
reserved for this use.

Verify (expected: exactly `<server-lan-address>`, and no IPv6 address):

```bash
getent hosts <lan-name>          # Linux
dscacheutil -q host -a name <lan-name>   # macOS
Resolve-DnsName <lan-name> -Type A       # Windows PowerShell
```

### 4. Choose the certificate

The certificate must name `<lan-name>` in its subject alternative names (a
common name alone is rejected by current clients). If clients may use the bare
address, add `<server-lan-address>` as an IP SAN.

| Choice | Best for | Trust to distribute | Cost |
| --- | --- | --- | --- |
| Self-signed per host (`openssl`) | One or two clients, a rehearsal | The certificate itself, on every client | Renewal means redistributing it |
| A small local CA (`mkcert`, `step-ca`) | A household or small team | The **CA certificate** once per client; leaf renewals need no client change | You protect the CA key; keep it offline |
| An organisation CA | A company network | Usually already trusted by managed machines | Ask the CA owner; may need a signing request |
| A public name with a public CA certificate | A name you own in public DNS | Nothing to install | The name leaks to public logs; not a private-only name |

Store the certificate chain and the key on the host in a folder outside the
repository, the key at mode `600`. Give clients only the public certificate or
the CA certificate. Never a key, and never the CA key.

Tell the server what its certificate is so its generated handoffs can name the
issuer and SHA-256 fingerprint (see "What the server generates" below). In
`server.env`, set one of:

```dotenv
# A PEM file the server can read that holds the public certificate. A file
# that also holds a private key is ignored.
PUBLIC_TLS_CERTIFICATE_PATH=<path-inside-the-container-to-the-public-cert>
# Or just the fingerprint (hex, colons optional):
PUBLIC_TLS_FINGERPRINT_SHA256=<sha256-fingerprint>
```

`PUBLIC_TLS_CERTIFICATE_PATH` is read by the backend, so it is a path inside
the backend container, not on the host. Mount the public certificate (never the
key) read-only with a Compose override file in `<instance-dir>` that you layer
after the deployment's own Compose files, for example:

```yaml
services:
  backend:
    volumes:
      - <host-path-to-public-cert>:/run/workchord/public-cert.pem:ro
```

and set `PUBLIC_TLS_CERTIFICATE_PATH=/run/workchord/public-cert.pem`. The file
must be readable by the backend's user inside the container. If you would
rather not add a mount, set `PUBLIC_TLS_FINGERPRINT_SHA256` instead.

Print the fingerprint of the certificate clients will see (run on any client):

```bash
openssl s_client -connect <lan-name>:<port> -servername <lan-name> </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -fingerprint -sha256 -ext subjectAltName
```

### 5. Choose the host engine and enforce the network

The reverse proxy listens on `<server-lan-address>:<port>` only (never
`0.0.0.0`) and proxies to the loopback frontend, sending
`Host: <lan-name>:<port>` and `X-Forwarded-Proto: https`. The packaged
[gateway](lan-https-gateway.md) does exactly this.

| Host engine | Client address seen by the proxy | Who enforces `<allowed-network>` |
| --- | --- | --- |
| Linux engine (native Docker or Podman) | The real client address | The proxy `allow`/`deny` rule and the host firewall, both |
| Docker Desktop (macOS, Windows) | An engine address, not the client's | **The host firewall only.** The proxy rule cannot tell clients apart; load the firewall rule before the first start |
| Proxy installed directly on the host (nginx, Caddy) | The real client address | The proxy rule and the host firewall |

Host firewall, by platform (replace the placeholders; load at boot):

- Linux with `ufw`: `sudo ufw allow from <allowed-network> to <server-lan-address> port <port> proto tcp`, then a default deny for that port.
- Linux with `nftables`: accept `ip saddr <allowed-network> ip daddr <server-lan-address> tcp dport <port>`, then drop other traffic to that port.
- macOS: a `pf` anchor loaded at boot that passes `<allowed-network>` to the port and blocks the rest.
- Windows: a Windows Defender Firewall inbound rule for the port with `RemoteAddress` set to `<allowed-network>`.

IPv4 only: bind the listener to the IPv4 address, publish no AAAA record, and
open no IPv6 listener. Confirm the port is free first:
`lsof -nP -iTCP:<port> -sTCP:LISTEN`.

### 6. Restart, activate and withdraw

**Activate** (after a rehearsal with the same configuration on an isolated
host, and after the backup in step 2):

1. Edit `server.env` in `<instance-dir>` as in step 1 and set the certificate
   facts from step 4.
2. Recreate the application services so they read it (a `server.env` change
   needs a recreate, not just a restart), using the deployment's own Compose
   files in `<instance-dir>`.
3. Start the LAN proxy or gateway.
4. On the server: `curl -sS http://127.0.0.1:<loopback-port>/health` still
   passes. On a peer: the checks in the next section pass.
5. Switch the workspace to managed sign-in for LAN users if it was not already
   (see [managed sign-in on a private network](lan-managed-sign-in.md) and
   [identity and recovery](../identity-and-recovery.md)); trusted-local
   observers pair again, and agent keys need a project role for their
   principal.

**Restart** the application stack the same way as step 2. The proxy is a
separate project and keeps running.

**Withdraw back to loopback only:**

1. Stop the LAN proxy or gateway.
2. Remove the firewall rule for `<port>` (after the proxy is gone).
3. Restore the saved `server.env` copy (or remove `PUBLIC_BASE_URL` and the
   LAN entries), and recreate the application services.
4. Confirm `curl -sS http://127.0.0.1:<loopback-port>/health` and that
   `<origin>` no longer answers from a peer.
5. If data changed while LAN access was active and you must roll the
   application back too, restore from the step 2 backup as described in
   [identity and recovery](../identity-and-recovery.md#backup-and-deployment-rollback);
   never point a restore at the live database.

## What the server generates

When `PUBLIC_BASE_URL` names a non-loopback host, the Team page's runtime
handoff (Team, Connect) and the public agent-connect document
(`<origin>/.well-known/workchord/agent-connect.json`) carry a `network_access`
section built from that setting alone:

- the URL to use, and whether it is a private-network (`lan`) or `public` origin (a public name gets neutral resolution text and no hosts-line advice);
- the certificate issuer and SHA-256 fingerprint, when the server knows them
  (from `PUBLIC_TLS_CERTIFICATE_PATH` or `PUBLIC_TLS_FINGERPRINT_SHA256`);
- short name-resolution and trust steps for macOS, Linux, Windows, Node and
  Python.

When no such origin is configured, or it is a loopback or unspecified address (`127.0.0.0/8` in any form, `0.0.0.0`, `::`), the section says
`loopback_only`, with no origin, no certificate and no steps. It never holds a
private key or secret; a certificate file that contains a key is ignored.
Check the fingerprint it shows against the one printed in step 4 before
trusting a certificate.

## LAN user guide

### 1. Find the canonical URL

Ask the operator for `<origin>`, or read it from the agent-connect document or
the Team, Connect handoff. Use that exact name and port. If a page or setting
says `127.0.0.1` or `localhost`, it is the server's own address; replace it
with `<origin>` on your machine.

### 2. Make the name resolve

Check it resolves to the server's LAN address (see step 3 above for the check
on your system). If it does not, ask the operator for the network's name
record. Add a hosts line only as a last resort, on your own machine:

- macOS and Linux: `echo '<server-lan-address> <lan-name>' | sudo tee -a /etc/hosts`
- Windows (elevated editor): add `<server-lan-address> <lan-name>` to
  `C:\Windows\System32\drivers\etc\hosts`

### 3. Establish trust

Only if needed: Install trust only if your client does not already trust the issuer: run the check in step 4 first, and skip the install if it succeeds. (A server on a public name with a public CA certificate needs none.)
1. Get `<certificate-file>` (the certificate or the CA certificate) from the
   operator, and the expected SHA-256 fingerprint through a separate channel.
2. Compare the fingerprint of what the server presents with it (the command in
   operator step 4). `openssl x509 -fingerprint -sha256` prints uppercase hex pairs separated by colons; the server's handoff shows both that form and plain lowercase hex, which are the same value. Stop if they differ.
3. Install it once:
   - macOS: `sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain <certificate-file>`
   - Debian or Ubuntu: copy to `/usr/local/share/ca-certificates/<name>.crt`, then `sudo update-ca-certificates`
   - Fedora or RHEL: copy to `/etc/pki/ca-trust/source/anchors/`, then `sudo update-ca-trust`
   - Windows (elevated PowerShell): `Import-Certificate -FilePath <certificate-file> -CertStoreLocation Cert:\LocalMachine\Root`
   - Node clients (including Claude Code and MCP clients run by Node), which do not read the system store: `NODE_EXTRA_CA_CERTS=<certificate-file>`
   - Python clients: those variables replace the default roots, so do not point them at the certificate alone. Build a combined bundle, `cat "$(python -c 'import certifi; print(certifi.where())')" <certificate-file> > <bundle-file>`, then set `SSL_CERT_FILE=<bundle-file>` (httpx, urllib) or `REQUESTS_CA_BUNDLE=<bundle-file>` (requests)
4. Check: `curl -sS -o /dev/null -w '%{http_code} %{ssl_verify_result}\n' <origin>/health` returns `200 0`.

Never fix a trust failure with `curl -k`, `verify=False` or
`NODE_TLS_REJECT_UNAUTHORIZED=0`; each hides exactly the failure that trust
setup exists to catch.

### 4. Sign in

Open `<origin>` in a browser and use the sign-in the operator provides.
Credentials come from the operator or the identity provider; this guide holds
none. If you are pairing a read-only observer, the operator gives you a pairing
code in the product, not a password.

### 5. Configure an authorized remote client (REST, MCP, agent runtime)

An agent has its own actor and key; it never uses a person's session or the
bootstrap or admin key. The operator creates the actor and delivers its
one-time key to where the runtime reads it (a key variable, a key file named by
`AGENT_API_KEY_FILE`, or `${XDG_CONFIG_HOME:-~/.config}/workchord/<role-skill>.key`);
a key file holds only the key, lives outside every repository, and is mode
`600`. Read `<origin>/.well-known/workchord/agent-connect.json` for the
exact paths and the role's scopes.

- REST: base `<origin>/api`; send the key in the `X-Agent-API-Key` header.
  Check: `curl -sS -H "X-Agent-API-Key: $(cat <agent-key-file>)" <origin>/api/agent/capabilities`.
- MCP over HTTP: `<origin>/api/mcp` with `Authorization: Bearer <key>`. The
  server's MCP allowlist must include `<lan-name>:<port>` and `<origin>`; a
  refusal naming the host means the operator's allowlist is missing it.
- Agent runtime: follow the Team, Connect handoff. Its `server_url` and
  `network_access` are the origin and trust to use, and the runtime
  acknowledges the handoff before normal work.

## Recover from ordinary failures

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Discovery document not found or the wrong host answers | The path was tried on the loopback address, or the name resolves elsewhere | Request `<origin>/.well-known/workchord/agent-connect.json`; compare `getent hosts <lan-name>` with `<server-lan-address>` |
| Name does not resolve | The network has no record for it, or the client uses another resolver, or a cached negative answer | Check with `dig +short <lan-name> @<gateway-address>`; ask the operator for the record; flush the cache; use the hosts line last |
| Resolves to an IPv6 address or a public address | A stray AAAA record or split-horizon gap | Remove the AAAA record; the name must return the IPv4 LAN address only |
| Connection refused or times out | Wrong port, listener down, or the host firewall blocks your address | `nc -vz -w 3 <server-lan-address> <port>`; ask the operator to check the proxy and the firewall rule for your address |
| Certificate not trusted | The certificate or CA is not in this client's store, or the runtime uses its own store (Node, Python) | Install trust as in step 3, and set `NODE_EXTRA_CA_CERTS` or `SSL_CERT_FILE` for runtimes |
| Name mismatch in the certificate | The certificate lacks `<lan-name>` or you used the bare address | Use the exact `<lan-name>`; the operator reissues with the right SAN |
| Certificate expired or fingerprint changed | The leaf was renewed or replaced | Compare the new fingerprint with the operator's; with a CA, no client change is needed |
| Sign-in fails or loops | `OIDC_REDIRECT_URI` differs from `<origin>/api/auth/callback`, a cookie is not secure over HTTP, or the provider is unreachable | Operator checks the redirect URI and `WORKCHORD_SESSION_COOKIE_SECURE`; use `<origin>`, not an address |
| 401 or 403 from a client | Wrong or missing key, or a missing scope | Re-read the key source in the connect document; ask the operator to check the actor and scopes |
| MCP refused with a host or origin error | Allowlist lacks the exact host | The operator adds `<lan-name>:<port>` and `<origin>` to `MCP_ALLOWED_HOSTS` and `MCP_ALLOWED_ORIGINS`, then recreates the services |
| Everything worked, then stopped | The address changed, the proxy stopped, or LAN access was withdrawn | Operator checks the loopback health URL, the proxy, and the reservation |

## Checklist

Operator: locate the configuration owner; back up; choose name resolution,
certificate and host-engine enforcement; set `server.env`; recreate services;
start the proxy; verify from an independent machine; keep the recovery record.

LAN user: use `<origin>`; resolve the name; verify the fingerprint; install
trust; sign in; configure the client with its own key; never disable
verification.
