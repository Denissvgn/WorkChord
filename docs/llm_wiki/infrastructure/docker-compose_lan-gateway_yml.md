# docker-compose.lan-gateway.yml

**Path:** `docker-compose.lan-gateway.yml`

## Services

| Service | Image / Build | Ports | Depends On |
|---------|---------------|-------|------------|
| `lan-gateway` | `${WORKCHORD_LAN_PROXY_IMAGE:-nginx:1.28.3-alpine3.23@sha256:a8b39bd9cf0f83869a2162827a0caf6137ddf759d50a171451b335cecc87d236}` | `${WORKCHORD_LAN_BIND_ADDRESS:?Set the private host address to listen on}:${WORKCHORD_LAN_PORT:?Set the private HTTPS port}:8443/tcp` |  |

### lan-gateway

- **Image:** `${WORKCHORD_LAN_PROXY_IMAGE:-nginx:1.28.3-alpine3.23@sha256:a8b39bd9cf0f83869a2162827a0caf6137ddf759d50a171451b335cecc87d236}`
- **Ports:** `${WORKCHORD_LAN_BIND_ADDRESS:?Set the private host address to listen on}:${WORKCHORD_LAN_PORT:?Set the private HTTPS port}:8443/tcp`
- **Volumes:** `./deploy/nginx.lan-gateway.conf.template:/etc/nginx/templates/default.conf.template:ro`, `${WORKCHORD_LAN_TLS_CERT_DIR:?Set the host directory holding fullchain.pem and privkey.pem}:/etc/workchord/tls:ro`
- **Environment:** `{'NGINX_ENVSUBST_FILTER': 'WORKCHORD_LAN_', 'WORKCHORD_LAN_SERVER_NAME': '${WORKCHORD_LAN_SERVER_NAME:?Set the canonical private name in the certificate}', 'WORKCHORD_LAN_PUBLIC_HOST': '${WORKCHORD_LAN_SERVER_NAME:?Set the canonical private name in the certificate}:${WORKCHORD_LAN_PORT:?Set the private HTTPS port}', 'WORKCHORD_LAN_ALLOWED_NETWORK': '${WORKCHORD_LAN_ALLOWED_NETWORK:?Set the approved client network in CIDR form}', 'WORKCHORD_LAN_UPSTREAM': '${WORKCHORD_LAN_UPSTREAM:?Set the loopback frontend address as seen from the gateway}', 'WORKCHORD_LAN_DEX_UPSTREAM': '${WORKCHORD_LAN_DEX_UPSTREAM:-}'}`

## Networks

- `gateway`

## Notes

_Add reviewed operational context here; generated sections are replaced from source observations._
