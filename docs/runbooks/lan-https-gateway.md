# Private-network HTTPS gateway

This optional gateway gives clients on one approved private network a stable
HTTPS address for a self-hosted WorkChord server. It is the host TLS reverse
proxy that [self-hosted server acceptance](self-hosted-server-acceptance.md)
recommends, packaged as a separate Compose project:

- [`docker-compose.lan-gateway.yml`](../../docker-compose.lan-gateway.yml): one
  Nginx container, pinned by digest, published on one host address and port;
- [`deploy/nginx.lan-gateway.conf.template`](../../deploy/nginx.lan-gateway.conf.template):
  TLS, canonical host handling and the client network rule, derived from the
  production template;
- [`deploy/lan-gateway.env.example`](../../deploy/lan-gateway.env.example): the
  settings, with documentation placeholders.

The gateway forwards every request to the existing loopback frontend
(`WORKCHORD_HTTP_BIND=127.0.0.1`), which keeps routing `/api`, MCP and the
discovery documents to the backend. It mounts no application volume and joins
no application network. PostgreSQL, the backend and the other internal services
keep their current bindings. Removing the gateway returns the server to the
loopback-only default.

## Before you start

1. Choose the name, the host address, the port and the client network. The
   host address must not change: reserve it on the router (DHCP reservation)
   rather than only on the host.
2. Make the name resolve to the host address for every client, for example with
   a local DNS record on the router. Publish only the address family you bind.
3. Obtain a certificate whose subject alternative names contain the name. A
   private certificate authority (for example `mkcert` or `step-ca`) is easier
   to roll out than a self-signed certificate once several clients join:
   clients then trust the CA certificate, never its key.
4. Confirm the port is free on the host:
   `lsof -nP -iTCP:<port> -sTCP:LISTEN`.
5. Use a native image for the host architecture. The default image is a
   multi-architecture index; check the platform you pulled with
   `docker image inspect <image> --format '{{.Architecture}}'`.

## Server settings

The gateway sends `Host: <name>:<port>` and `X-Forwarded-Proto: https`
upstream. The stock frontend passes the host with its port to the MCP mount, so
add that exact value to the server's MCP allowlist. In the self-hosted
`server.env` (values shown for the placeholders in the example file):

```dotenv
MCP_ALLOWED_HOSTS='["workchord.home.arpa:8443","workchord.home.arpa"]'
MCP_ALLOWED_ORIGINS='["https://workchord.home.arpa:8443"]'
CORS_ORIGINS='["https://workchord.home.arpa:8443"]'
PUBLIC_BASE_URL='https://workchord.home.arpa:8443'
```

The gateway replaces any `X-Forwarded-For` a client sends with the address it
received the request from, and the loopback frontend appends the gateway's
address. The backend reads that header from the right and records the first
address that is not in `TRUSTED_PROXY_IPS`. To record client addresses
instead of the gateway's, trust both hops:

```dotenv
TRUSTED_PROXY_IPS='["<frontend network subnet>","<gateway address>"]'
```

The frontend network subnet is the address range of the application's Compose
network (`docker network inspect <project>_workchord --format
'{{(index .IPAM.Config 0).Subnet}}'`). The gateway address is the one the
frontend logs for requests that arrive through the gateway
(`docker logs <frontend container>`; Docker Desktop shows `192.168.65.1`).
Without the gateway entry every network client is recorded as the gateway,
never as an address a client wrote. On a desktop engine, host-local clients
of the loopback port arrive from that same address, so their header is trusted
as well.

`PUBLIC_BASE_URL` is the one external origin the server writes into links it
generates for clients (for example the `server_url` of
`GET /api/agent/team-setup/starting-points`). Without it the server falls back
to the request's own origin, which behind the gateway would advertise plain
`http`. The three allowlists above must name the same origin: a client that
opens the advertised link has to pass the host, origin and CORS checks.

Both discovery documents are routed to the backend by the loopback frontend
and the production template, so the gateway needs no extra route:
`/.well-known/workchord/agent-connect.json` is public;
`/.well-known/workchord-agent-skills.json` answers a caller with the
`skills:read` scope, and everyone else with the normal access decision (`401`
or `403`, unless skill bundles are public). Check both through the gateway with
`curl --resolve <name>:<port>:<address> --cacert <cert>` and compare the
content type (`application/json`, never `text/html`). Web deep links such as
`/tasks` still load the frontend.

Keep the loopback entries as well if host-local tools use them, and keep
`WORKCHORD_HTTP_BIND=127.0.0.1`. Signed-in users on the network need managed
sign-in; see [identity and recovery](../identity-and-recovery.md). With the
local Dex provider, set `WORKCHORD_LAN_DEX_UPSTREAM` and the gateway also serves
the issuer path `/dex/`; without it `/dex/` answers 404. See
[managed sign-in on a private network](lan-managed-sign-in.md). Changing
`server.env` needs a recreate of the application services, which is a separate,
planned step: the gateway itself does not need it to start.

## Host-owned folder

Keep the gateway outside the release checkout so an upgrade never replaces it:

```text
<gateway folder>/
  docker-compose.lan-gateway.yml          # copied from the release
  deploy/nginx.lan-gateway.conf.template  # copied from the release
  lan-gateway.env                         # from the example, mode 600
  tls/fullchain.pem                       # certificate chain
  tls/privkey.pem                         # key, mode 600
```

Set `WORKCHORD_LAN_TLS_CERT_DIR` to the absolute path of `tls/`.

The container drops all capabilities, so its root user cannot bypass file
permissions. On a Linux engine, make the key readable by the container's root:
`sudo chown root:root tls/privkey.pem && sudo chmod 600 tls/privkey.pem` (or
group-readable, mode 640, by a group the operator controls). A key owned by a
non-root user with mode 600 fails at start with a permission error. Docker
Desktop file sharing maps ownership, so mode 600 for the operator works there.

## Host firewall first (desktop Docker engine)

Docker Desktop forwards published ports through its own proxy, so the gateway
sees an engine network address instead of the client's address. The
`allow <network>; deny all;` rule then cannot tell clients apart. Once
`WORKCHORD_LAN_ALLOWED_NETWORK` is set to that engine address (see the next
section), **the gateway admits every host that can reach the bind address**.
Without a host firewall rule, that is the whole network segment and anything
routed to it. On a desktop engine the firewall rule is therefore mandatory and
comes before the first `up -d`; it must also load at boot, before the engine
can start the gateway again.

On macOS, use a `pf` anchor below the stock `com.apple/*` anchor (no edit to
`/etc/pf.conf`; owner step, administrator rights). Name the interface that
carries the bind address (`route -n get <client address>` shows it); a rule on
the wrong interface filters nothing. The rules are IPv4 only, which is why the
gateway binds only an IPv4 address and no AAAA record is published.

```text
# /etc/pf.anchors/workchord-lan-gateway   (placeholders: interface, network, address, port)
pass  in quick on en0 inet proto tcp from 192.0.2.0/24 to 192.0.2.10 port 8443
block drop in quick on en0 inet proto tcp to 192.0.2.10 port 8443
```

Load it now and at every boot with a launch daemon. A daemon runs before any
user signs in, so the rule is in place before Docker Desktop (which starts at
sign-in) can publish the port again under `restart: unless-stopped`.

```xml
<!-- /Library/LaunchDaemons/local.workchord-lan-gateway.pf.plist (root:wheel, 644) -->
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>local.workchord-lan-gateway.pf</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/sh</string><string>-c</string>
    <string>/sbin/pfctl -E; /sbin/pfctl -a com.apple/workchord-lan-gateway -f /etc/pf.anchors/workchord-lan-gateway</string>
  </array>
  <key>RunAtLoad</key><true/>
</dict>
</plist>
```

```bash
sudo launchctl bootstrap system /Library/LaunchDaemons/local.workchord-lan-gateway.pf.plist
sudo pfctl -s info | grep Status                                  # Status: Enabled
sudo pfctl -a com.apple/workchord-lan-gateway -s rules            # both rules listed
```

Repeat the two checks after the next reboot, before relying on the gateway.

## Start and inspect

```bash
cd <gateway folder>
docker compose --project-name workchord-lan-gateway --env-file lan-gateway.env \
  -f docker-compose.lan-gateway.yml config --quiet
docker compose --project-name workchord-lan-gateway --env-file lan-gateway.env \
  -f docker-compose.lan-gateway.yml up -d
```

Compose refuses to start while any required setting is missing. Then check the
effective surface:

```bash
docker port workchord-lan-gateway-lan-gateway-1      # 8443/tcp -> <address>:<port> only
lsof -nP -iTCP -sTCP:LISTEN | grep -E ':<port>|:<loopback port>|:5432'
docker exec workchord-lan-gateway-lan-gateway-1 nginx -T | grep -E 'listen|server_name|allow|deny|proxy_set_header Host'
```

Expected: the gateway port listens only on the chosen host address, the
application frontend and PostgreSQL stay on `127.0.0.1`, and nothing listens on
`0.0.0.0` or `*` for these ports.

## Which address the gateway sees

Start with `WORKCHORD_LAN_ALLOWED_NETWORK` set to the approved client network.
Send one request from an approved client and read the `remote_addr` field:

```bash
docker logs --tail 5 workchord-lan-gateway-lan-gateway-1
```

- If it is the client's own address (Linux engines), the gateway rule enforces
  the network by itself; keep the setting.
- If it is an engine address and the request got `403` (Docker Desktop), set
  `WORKCHORD_LAN_ALLOWED_NETWORK=<that address>/32` and run
  `up -d --force-recreate`. From then on only the host firewall separates
  approved clients from the rest of the segment. If the engine later assigns a
  different address, the gateway refuses everyone again; read the log and
  update the setting.

The gateway, like the frontend behind it, keeps only critical nginx error
messages, because an error message quotes the request line with its query
string, and sign-in requests carry state and one-time codes there. Error detail
for sign-in paths is therefore reduced: a refused client or an unreachable
upstream is not described in the error log. Read the access log instead; its
`status` and `upstream_status` fields show a refusal (`403`) or an upstream
failure (`502`), and its `path` never includes the query string.

The error log is not free of query strings in every case. A critical message
raised while nginx handles a request, such as for a full disk, still quotes the
request line. Check an error-log line for `request:` before you pass it on.

## Client checks

From a client on the approved network, after trusting the certificate:

```bash
curl -sS -o /dev/null -w '%{http_code} %{ssl_verify_result}\n' https://<name>:<port>/health
```

Expect `200 0`. Open `https://<name>:<port>` in a browser to confirm the
application and its assets load. Do not record a check made with `curl -k`.
On the host itself, `curl --resolve <name>:<port>:<address> --cacert <cert>`
checks the same listener without depending on name resolution.

A negative check is required: from a host that can reach the bind address but
is outside the approved network (another subnet or VLAN, a guest network, or a
VPN client routed to it), `nc -vz -w 3 <address> <port>` must time out or be
refused. As an extra check only, not a replacement: temporarily load an anchor
that admits a single other address, confirm an approved client is now refused,
then reload the real anchor and confirm it is admitted again.

## Restart, update and removal

```bash
# restart in place
docker compose --project-name workchord-lan-gateway --env-file lan-gateway.env \
  -f docker-compose.lan-gateway.yml restart
# apply a changed setting or certificate path
docker compose --project-name workchord-lan-gateway --env-file lan-gateway.env \
  -f docker-compose.lan-gateway.yml up -d --force-recreate
# remove the gateway (no volumes to delete)
docker compose --project-name workchord-lan-gateway --env-file lan-gateway.env \
  -f docker-compose.lan-gateway.yml down
```

The container restarts on its own after a crash and when the engine starts
again (`restart: unless-stopped`). On a desktop engine that is safe only
because the launch daemon loads the firewall rule at boot, before the engine
starts. If the host address is not assigned when the
engine starts, the port cannot be published; run `up -d` again once the address
is back. A renewed certificate takes effect after `restart`.

## Rollback

`down` removes the gateway and its network and leaves the application stack
running on its loopback listener, which stays the supported default. Take the
gateway down before removing the firewall rule, never the other way round:

```bash
sudo launchctl bootout system/local.workchord-lan-gateway.pf
sudo rm /Library/LaunchDaemons/local.workchord-lan-gateway.pf.plist
sudo pfctl -a com.apple/workchord-lan-gateway -F all
```

If the MCP, origin or sign-in settings were changed for network clients,
restore the saved `server.env` and recreate the application services, then
confirm `http://127.0.0.1:<loopback port>/health`.

## Other engines

On a Linux engine, published ports keep the client address, so the gateway rule
enforces the network directly. A container on a bridge network cannot reach a
service bound to the host's `127.0.0.1`, so `host.docker.internal` does not
reach the loopback frontend there; point `WORKCHORD_LAN_UPSTREAM` at an
address the container can reach, or run the same template in a host Nginx.
