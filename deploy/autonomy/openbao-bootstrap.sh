#!/bin/sh
set -eu

: "${OPENBAO_DEV_ROOT_TOKEN:?OPENBAO_DEV_ROOT_TOKEN is required}"
: "${AUTONOMY_SIGNER_KEY:=workchord-server-acceptance}"
: "${AUTONOMY_SIGNER_TOKEN_FILE:=/run/workchord-autonomy/openbao-token}"
: "${AUTONOMY_TRUSTED_SIGNER_PUBLIC_KEY_FILE:=/run/workchord-autonomy/openbao-signer-public-key.b64}"

export BAO_ADDR="${BAO_ADDR:-http://openbao:8200}"
export BAO_TOKEN="$OPENBAO_DEV_ROOT_TOKEN"

attempt=0
until bao status >/dev/null 2>&1; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge 60 ]; then
        echo "OpenBao did not become ready" >&2
        exit 1
    fi
    sleep 1
done

umask 077
mkdir -p "$(dirname "$AUTONOMY_SIGNER_TOKEN_FILE")"
exec 9>"$AUTONOMY_SIGNER_TOKEN_FILE.lock"
flock -x 9

transit_mount_type() {
    mounts="$(bao secrets list)" || return 1
    printf '%s\n' "$mounts" | awk '$1 == "transit/" {print $2}'
}

mount_type="$(transit_mount_type)"
if [ -z "$mount_type" ]; then
    bao secrets enable transit >/dev/null
    mount_type="$(transit_mount_type)"
fi
if [ "$mount_type" != transit ]; then
    echo "Expected a Transit secrets engine at transit/" >&2
    exit 1
fi

signer_path="transit/keys/$AUTONOMY_SIGNER_KEY"
if ! signer_key_response="$(bao read -format=json "$signer_path" 2>&1)"; then
    if [ "$signer_key_response" != "No value found at $signer_path" ]; then
        echo "Unable to read the OpenBao Transit signer key" >&2
        exit 1
    fi
    bao write "$signer_path" \
        type=ed25519 \
        exportable=false \
        allow_plaintext_backup=false >/dev/null
    signer_key_response="$(bao read -format=json "$signer_path")"
fi

signer_public_key="$(
    printf '%s' "$signer_key_response" \
        | tr -d '\n' \
        | sed -n 's/.*"public_key"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p'
)"
if [ -z "$signer_public_key" ]; then
    echo "OpenBao signer public key was not returned" >&2
    exit 1
fi

bao policy write workchord-server-acceptance \
    /opt/workchord/openbao-acceptance-policy.hcl >/dev/null

# Previously issued tokens can finish an acceptance run within their short TTL.
acceptance_token="$(
    bao token create \
        -orphan \
        -no-default-policy \
        -ttl=15m \
        -explicit-max-ttl=30m \
        -policy=workchord-server-acceptance \
        -field=token
)"

publish_file() {
    mkdir -p "$(dirname "$1")"
    temporary="$(mktemp "$1.XXXXXX")"
    if ! printf '%s\n' "$3" >"$temporary" ||
        ! chmod "$2" "$temporary" || ! mv -f "$temporary" "$1"; then
        rm -f "$temporary"
        return 1
    fi
}

publish_file "$AUTONOMY_TRUSTED_SIGNER_PUBLIC_KEY_FILE" 0444 "$signer_public_key"
if [ -n "${AUTONOMY_TRUSTED_SIGNER_PUBLIC_KEY_OUTPUT:-}" ]; then
    publish_file "$AUTONOMY_TRUSTED_SIGNER_PUBLIC_KEY_OUTPUT" 0444 "$signer_public_key"
fi
publish_file "$AUTONOMY_SIGNER_TOKEN_FILE" 0600 "$acceptance_token"
