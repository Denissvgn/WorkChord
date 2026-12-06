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
```

Keep the loopback entries as well if host-local tools use them, and keep
`WORKCHORD_HTTP_BIND=127.0.0.1`. Signed-in users on the network need managed
sign-in; see [identity and recovery](../identity-and-recovery.md). Changing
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

From a client on the approved network, after trusting the certificate:

```bash
curl -sS -o /dev/null -w '%{http_code} %{ssl_verify_result}\n' https://<name>:<port>/health
```

Expect `200 0`. Open `https://<name>:<port>` in a browser to confirm the
application and its assets load. Do not record a check made with `curl -k`.
On the host itself, `curl --resolve <name>:<port>:<address> --cacert <cert>`
checks the same listener without depending on name resolution.

## Client network on a desktop Docker engine

Docker Desktop forwards published ports through its own proxy, so the gateway
sees the engine's network address instead of the client's. The
`allow <network>; deny all;` rule then refuses every client, which fails
closed. Check the address the gateway sees in its log:

```bash
docker logs --tail 5 workchord-lan-gateway-lan-gateway-1   # "remote_addr" field
```

If it is the client's own address, the gateway rule enforces the network. If it
is an engine address, set `WORKCHORD_LAN_ALLOWED_NETWORK` to that address as a
`/32` and enforce the client network in the host firewall instead. On macOS a
`pf` anchor below the stock `com.apple/*` anchor does this without editing
`/etc/pf.conf` (owner step, needs administrator rights):

```text
# /etc/pf.anchors/workchord-lan-gateway
pass  in quick on en0 proto tcp from 192.0.2.0/24 to 192.0.2.10 port 8443
block drop in quick on en0 proto tcp to 192.0.2.10 port 8443
```

```bash
sudo pfctl -a com.apple/workchord-lan-gateway -f /etc/pf.anchors/workchord-lan-gateway
sudo pfctl -E
sudo pfctl -a com.apple/workchord-lan-gateway -s rules
```

Rules loaded this way do not survive a reboot; load them from a launchd job if
the gateway must stay restricted after a restart. Check from a client outside
the network (or with the rule temporarily narrowed) that the port is refused.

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
again (`restart: unless-stopped`). If the host address is not assigned when the
engine starts, the port cannot be published; run `up -d` again once the address
is back. A renewed certificate takes effect after `restart`.

## Rollback

`down` removes the gateway and its network and leaves the application stack
running on its loopback listener, which stays the supported default. Remove the
firewall anchor with `sudo pfctl -a com.apple/workchord-lan-gateway -F all`.
If the MCP, origin or sign-in settings were changed for network clients,
restore the saved `server.env` and recreate the application services, then
confirm `http://127.0.0.1:<loopback port>/health`.

## Other engines

On a Linux engine, published ports keep the client address, so the gateway rule
enforces the network directly. A container on a bridge network cannot reach a
service bound to the host's `127.0.0.1`, so `host.docker.internal` does not
reach the loopback frontend there; point `WORKCHORD_LAN_UPSTREAM` at an
address the container can reach, or run the same template in a host Nginx.
