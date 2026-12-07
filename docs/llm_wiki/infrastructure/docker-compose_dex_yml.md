# docker-compose.dex.yml

**Path:** `docker-compose.dex.yml`

## Services

| Service | Image / Build | Ports | Depends On |
|---------|---------------|-------|------------|
| `dex` | `ghcr.io/dexidp/dex:v2.46.1@sha256:65b72ca0f4b0bf6d4ada84ec21da8851782563404ac7b8f926923d27ceced9ab` | `127.0.0.1:${WORKCHORD_DEX_HTTP_PORT:-5556}:5556` |  |
| `backend` | — |  |  |

### dex

- **Image:** `ghcr.io/dexidp/dex:v2.46.1@sha256:65b72ca0f4b0bf6d4ada84ec21da8851782563404ac7b8f926923d27ceced9ab`
- **Ports:** `127.0.0.1:${WORKCHORD_DEX_HTTP_PORT:-5556}:5556`
- **Volumes:** `{'type': 'bind', 'source': '${WORKCHORD_DEX_CONFIG_FILE:?Set WORKCHORD_DEX_CONFIG_FILE}', 'target': '/etc/dex/config.yaml', 'read_only': 'true'}`, `{'type': 'bind', 'source': '${WORKCHORD_DEX_TLS_DIR:?Set WORKCHORD_DEX_TLS_DIR}', 'target': '/etc/dex/tls', 'read_only': 'true'}`, `workchord_dex_data:/var/dex`
- **Environment:** `{'WORKCHORD_DEX_CLIENT_SECRET': '${OIDC_CLIENT_SECRET:?Set OIDC_CLIENT_SECRET}'}`
- **Command:** `['serve', '/etc/dex/config.yaml']`

### backend

- **Volumes:** `{'type': 'bind', 'source': '${WORKCHORD_DEX_CA_BUNDLE_FILE:?Set WORKCHORD_DEX_CA_BUNDLE_FILE}', 'target': '/etc/workchord/identity/ca-bundle.pem', 'read_only': 'true'}`
- **Environment:** `{'SSL_CERT_FILE': '/etc/workchord/identity/ca-bundle.pem'}`

## Networks

- `identity`

## Named Volumes

- `workchord_dex_data`

## Notes

_Add reviewed operational context here; generated sections are replaced from source observations._
