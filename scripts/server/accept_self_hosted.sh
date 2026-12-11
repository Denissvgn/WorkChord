#!/bin/sh
set -eu

script_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
repository_root="$(CDPATH= cd -- "$script_dir/../.." && pwd)"
cd "$repository_root"

for command_name in docker git openssl; do
    if ! command -v "$command_name" >/dev/null 2>&1; then
        echo "Required command is unavailable: $command_name" >&2
        exit 1
    fi
done

if ! docker compose version >/dev/null 2>&1; then
    echo "Docker Compose v2 is required" >&2
    exit 1
fi

worktree_status="$(git status --porcelain --untracked-files=normal)"
if [ -n "$worktree_status" ]; then
    echo "Refusing to build an acceptance receipt from a dirty checkout:" >&2
    printf '%s\n' "$worktree_status" >&2
    exit 1
fi

project_name="${WORKCHORD_COMPOSE_PROJECT:-workchord-server}"
runtime_dir="${WORKCHORD_ACCEPTANCE_RUNTIME_DIR:-$repository_root/.runtime/autonomy}"

# Optional: record the accepted deployment on its WorkChord release. Set the
# release, its project and the API base; the agent key is read from
# WORKCHORD_DEPLOYMENT_RECORD_API_KEY by the helper and never passed in argv.
# The settings are checked now, before anything is deployed.
record_deployment=false
deployment_not_recorded_status=75
if [ -n "${WORKCHORD_DEPLOYMENT_RELEASE_ID:-}" ]; then
    record_deployment=true
    deployment_environment="${WORKCHORD_DEPLOYMENT_ENVIRONMENT:-$project_name}"
    recovery_point_reference="${WORKCHORD_RECOVERY_POINT_REFERENCE:-${WORKCHORD_MIGRATION_BACKUP_REFERENCE:-}}"
    set -- \
        --api-url "${WORKCHORD_DEPLOYMENT_RECORD_URL:?Set WORKCHORD_DEPLOYMENT_RECORD_URL to record the deployment}" \
        --project-id "${WORKCHORD_DEPLOYMENT_PROJECT_ID:?Set WORKCHORD_DEPLOYMENT_PROJECT_ID to record the deployment}" \
        --release-id "$WORKCHORD_DEPLOYMENT_RELEASE_ID" \
        --environment "$deployment_environment"
    if [ -n "$recovery_point_reference" ]; then
        set -- "$@" --recovery-point-reference "$recovery_point_reference"
    fi
    python3 "$script_dir/record_release_deployment.py" "$@" --preflight
    set --
fi
isolated=false
if [ "$project_name" != "workchord-server" ] || [ "$runtime_dir" != "$repository_root/.runtime/autonomy" ]; then
    isolated=true
    python3 "$script_dir/isolated_rehearsal.py" verify --runtime-root "$runtime_dir" --project "$project_name"
fi
report_dir="$runtime_dir/reports"
env_file="$runtime_dir/server.env"
mkdir -p "$report_dir"
chmod 700 "$runtime_dir" "$report_dir"
if [ "$isolated" = "false" ]; then chmod 700 "$repository_root/.runtime"; fi

if [ -f "$report_dir/latest.json" ]; then
    previous_stem="$report_dir/previous-$(date -u +%Y%m%dT%H%M%SZ)-$$"
    previous_receipt="$previous_stem.json"
    mv "$report_dir/latest.json" "$previous_receipt"
    if [ -f "$report_dir/trusted-signer-public-key.b64" ]; then
        mv "$report_dir/trusted-signer-public-key.b64" \
            "$previous_stem.trusted-signer-public-key.b64"
    fi
    echo "Archived the previous receipt at $previous_receipt"
fi

server_database_volume_exists=false
if docker volume inspect \
    "${project_name}_workchord_postgresql18_data" >/dev/null 2>&1; then
    server_database_volume_exists=true
fi

if [ "$server_database_volume_exists" = "true" ] && [ ! -f "$env_file" ]; then
    echo "Refusing to generate new credentials for an existing server database." >&2
    echo "Restore .runtime/autonomy/server.env from backup and rerun." >&2
    echo "If the server data is intentionally disposable, remove the stack and" >&2
    echo "volumes with the documented Docker Compose teardown before rerunning." >&2
    exit 1
fi

if [ "$server_database_volume_exists" = "true" ]; then
    missing_durable_values=""
    for durable_name in \
        POSTGRES_PASSWORD \
        WORKCHORD_MIGRATOR_PASSWORD \
        WORKCHORD_RUNTIME_PASSWORD \
        WORKCHORD_BACKUP_PASSWORD \
        OPENBAO_DEV_ROOT_TOKEN \
        SETTINGS_ENCRYPTION_KEY \
        AGENT_BOOTSTRAP_API_KEY \
        WORKCHORD_ADMIN_API_KEY
    do
        durable_value="$(
            sed -n "s/^${durable_name}=//p" "$env_file"
        )"
        if [ -z "$durable_value" ]; then
            missing_durable_values="$missing_durable_values $durable_name"
        fi
    done
    if [ -n "$missing_durable_values" ]; then
        echo "Refusing to rotate missing durable server values:$missing_durable_values" >&2
        echo "Restore the complete server.env or perform an explicit reviewed rotation." >&2
        exit 1
    fi
fi

if [ -f "$env_file" ]; then
    # The file is generated below with shell-safe alphanumeric/base64 values.
    # shellcheck disable=SC1090
    . "$env_file"
fi

# Optional operator settings that survive every rewrite of the environment file.
carried_setting_names="WORKCHORD_AUTH_MODE MODEL_AWARE_ROUTING_MODE AGENT_TEAM_CREDENTIAL_SINK_REF AGENT_SKILL_BUNDLES_PUBLIC AGENT_SKILL_BUNDLE_TRUSTED_CHECKSUMS_SHA256 CORS_ORIGINS PUBLIC_BASE_URL PUBLIC_TLS_CERTIFICATE_PATH PUBLIC_TLS_FINGERPRINT_SHA256 AGENT_LAST_SEEN_INTERVAL_SECONDS TRUSTED_PROXY_IPS OIDC_ISSUER_URL OIDC_CLIENT_ID OIDC_CLIENT_SECRET OIDC_REDIRECT_URI WORKCHORD_DEX_CONFIG_FILE WORKCHORD_DEX_TLS_DIR WORKCHORD_DEX_CA_BUNDLE_FILE WORKCHORD_DEX_ISSUER_HOST WORKCHORD_DEX_HTTP_PORT"
# Session, retention, delivery, acceptance and WAL archive pruning tuning, kept the same way.
carried_setting_names="$carried_setting_names AUTH_SESSION_MAX_AGE_SECONDS AUTH_SESSION_ABSOLUTE_MAX_AGE_SECONDS AUTH_OBSERVER_SESSION_MAX_AGE_SECONDS AUTH_OBSERVER_ABSOLUTE_MAX_AGE_SECONDS AUTH_STEP_UP_SECONDS AUTH_AGENT_ADMIN_SESSION_SECONDS SESSION_MAX_AGE_SECONDS SESSION_TOUCH_INTERVAL_SECONDS SESSION_METADATA_RETENTION_DAYS SNAPSHOT_RETENTION_COUNT SNAPSHOT_MAX_BYTES AGENT_OBSERVATION_RETENTION_DAYS AGENT_OBSERVATION_HOURLY_LIMIT ALLOW_PRIVATE_EGRESS_URLS TIME_ENTRIES_ENABLED OUTBOUND_DELIVERY_POLL_SECONDS OUTBOUND_DELIVERY_BATCH_SIZE AUTONOMY_EVIDENCE_RETENTION_DAYS AUTONOMY_ACCEPTANCE_TIMEOUT_SECONDS WAL_PRUNE_KEEP_BACKUPS WAL_PRUNE_INTERVAL_SECONDS"
# Not kept on purpose: a maintenance window (MAINTENANCE_*) and the step-up
# recovery switch (WORKCHORD_ADMIN_STEP_UP_ENABLED) apply to one run from the
# shell, and e-mail is set under Settings. backend/tests/test_compose_settings_coverage.py
# checks that every variable the services read is written here or listed there.

# An optional credential sink in the server's own folder: a private directory
# that is mounted into the backend. It is created here, never by Docker.
sink_overlay=""
if [ -n "${WORKCHORD_CREDENTIAL_SINK_HOST_DIR:-}" ]; then
    sink_overlay="-f docker-compose.credential-sink.yml"
    mkdir -p "$WORKCHORD_CREDENTIAL_SINK_HOST_DIR"
    chmod 700 "$WORKCHORD_CREDENTIAL_SINK_HOST_DIR"
fi

# An optional local OpenID Connect provider (Dex) for managed sign-in, through
# docker-compose.dex.yml. Its configuration, TLS files and CA bundle are
# host-owned files outside the repository.
identity_overlay=""
identity_services=""
if [ -n "${WORKCHORD_DEX_CONFIG_FILE:-}" ]; then
    identity_overlay="-f docker-compose.dex.yml"
    identity_services="dex"
fi

random_hex() {
    openssl rand -hex "$1"
}

: "${POSTGRES_PASSWORD:=$(random_hex 24)}"
: "${WORKCHORD_MIGRATOR_PASSWORD:=$(random_hex 24)}"
: "${WORKCHORD_RUNTIME_PASSWORD:=$(random_hex 24)}"
: "${WORKCHORD_BACKUP_PASSWORD:=$(random_hex 24)}"
# The evidence-store credentials are not bound to stored data: the store takes
# its root identity at startup and its bootstrap re-applies the acceptance
# identity. Settings named after the earlier MinIO store are dropped when the
# file is rewritten below.
: "${EVIDENCE_STORE_ROOT_ACCESS_KEY:=wc$(random_hex 8)}"
: "${EVIDENCE_STORE_ROOT_SECRET_KEY:=$(random_hex 24)}"
: "${AUTONOMY_EVIDENCE_ACCESS_KEY:=wcaccept$(random_hex 8)}"
: "${AUTONOMY_EVIDENCE_SECRET_KEY:=$(random_hex 24)}"
: "${OPENBAO_DEV_ROOT_TOKEN:=$(random_hex 24)}"
# Shared by the backend and the acceptance job only; it unlocks the detailed
# readiness payload that managed mode otherwise withholds.
: "${WORKCHORD_READINESS_DETAIL_TOKEN:=$(random_hex 24)}"
: "${SETTINGS_ENCRYPTION_KEY:=$(openssl rand -base64 32 | tr '/+' '_-')}"
: "${AGENT_BOOTSTRAP_API_KEY:=wcboot_$(random_hex 24)}"
: "${WORKCHORD_ADMIN_API_KEY:=wcadmin_$(random_hex 24)}"
: "${WORKCHORD_HTTP_BIND:=127.0.0.1}"
: "${WORKCHORD_HTTP_PORT:=8080}"
: "${POSTGRES_HOST_PORT:=55432}"
: "${WORKCHORD_ALLOW_INSECURE_HTTP:=false}"
: "${WORKCHORD_SESSION_COOKIE_SECURE:=true}"
default_mcp_allowed_hosts='["localhost:*","127.0.0.1:*","[::1]:*"]'
default_mcp_allowed_origins='["http://localhost:*","http://127.0.0.1:*"]'
: "${MCP_ALLOWED_HOSTS:=$default_mcp_allowed_hosts}"
: "${MCP_ALLOWED_ORIGINS:=$default_mcp_allowed_origins}"

if [ "$WORKCHORD_HTTP_BIND" != "127.0.0.1" ] \
    && [ "$WORKCHORD_ALLOW_INSECURE_HTTP" != "true" ]; then
    echo "Refusing a non-loopback plaintext bind. Terminate TLS at a reverse proxy" >&2
    echo "or set WORKCHORD_ALLOW_INSECURE_HTTP=true for an explicitly trusted network." >&2
    exit 1
fi
if [ "$WORKCHORD_HTTP_BIND" != "127.0.0.1" ] \
    && { [ "$MCP_ALLOWED_HOSTS" = "$default_mcp_allowed_hosts" ] \
        || [ "$MCP_ALLOWED_ORIGINS" = "$default_mcp_allowed_origins" ]; }
then
    echo "Refusing a non-loopback bind with loopback-only MCP allowlists." >&2
    echo "Set exact MCP_ALLOWED_HOSTS and HTTPS MCP_ALLOWED_ORIGINS values." >&2
    exit 1
fi

WORKCHORD_SOURCE_REVISION="$(git rev-parse HEAD)"
WORKCHORD_ACCEPTANCE_REPORT_DIR="$report_dir"
DATABASE_MIGRATION_URL="postgresql+psycopg://workchord_migrator:${WORKCHORD_MIGRATOR_PASSWORD}@postgres:5432/workchord"
DATABASE_RUNTIME_URL="postgresql+psycopg://workchord_runtime:${WORKCHORD_RUNTIME_PASSWORD}@postgres:5432/workchord"
POSTGRES_DATABASE_URL="$DATABASE_RUNTIME_URL"
POSTGRES_BACKUP_URL="postgresql://workchord_backup:${WORKCHORD_BACKUP_PASSWORD}@postgres:5432/workchord"

umask 077
temporary_env="$env_file.tmp"
{
    printf 'WORKCHORD_IMAGE_PREFIX=%s\n' "${WORKCHORD_IMAGE_PREFIX:-workchord}"
    printf 'STRICT_MUTATION_VERSIONS=%s\n' "${STRICT_MUTATION_VERSIONS:-false}"
    printf 'WORKCHORD_SOURCE_REVISION=%s\n' "$WORKCHORD_SOURCE_REVISION"
    printf 'WORKCHORD_ACCEPTANCE_REPORT_DIR=%s\n' "$WORKCHORD_ACCEPTANCE_REPORT_DIR"
    printf 'WORKCHORD_HTTP_BIND=%s\n' "$WORKCHORD_HTTP_BIND"
    printf 'WORKCHORD_HTTP_PORT=%s\n' "$WORKCHORD_HTTP_PORT"
    printf 'POSTGRES_HOST_PORT=%s\n' "$POSTGRES_HOST_PORT"
    printf 'POSTGRES_PASSWORD=%s\n' "$POSTGRES_PASSWORD"
    printf 'WORKCHORD_MIGRATOR_PASSWORD=%s\n' "$WORKCHORD_MIGRATOR_PASSWORD"
    printf 'WORKCHORD_RUNTIME_PASSWORD=%s\n' "$WORKCHORD_RUNTIME_PASSWORD"
    printf 'WORKCHORD_BACKUP_PASSWORD=%s\n' "$WORKCHORD_BACKUP_PASSWORD"
    printf 'DATABASE_MIGRATION_URL=%s\n' "$DATABASE_MIGRATION_URL"
    printf 'DATABASE_RUNTIME_URL=%s\n' "$DATABASE_RUNTIME_URL"
    printf 'POSTGRES_DATABASE_URL=%s\n' "$POSTGRES_DATABASE_URL"
    printf 'POSTGRES_BACKUP_URL=%s\n' "$POSTGRES_BACKUP_URL"
    printf 'EVIDENCE_STORE_ROOT_ACCESS_KEY=%s\n' "$EVIDENCE_STORE_ROOT_ACCESS_KEY"
    printf 'EVIDENCE_STORE_ROOT_SECRET_KEY=%s\n' "$EVIDENCE_STORE_ROOT_SECRET_KEY"
    printf 'AUTONOMY_EVIDENCE_ACCESS_KEY=%s\n' "$AUTONOMY_EVIDENCE_ACCESS_KEY"
    printf 'AUTONOMY_EVIDENCE_SECRET_KEY=%s\n' "$AUTONOMY_EVIDENCE_SECRET_KEY"
    printf 'OPENBAO_DEV_ROOT_TOKEN=%s\n' "$OPENBAO_DEV_ROOT_TOKEN"
    printf 'WORKCHORD_READINESS_DETAIL_TOKEN=%s\n' "$WORKCHORD_READINESS_DETAIL_TOKEN"
    printf 'SETTINGS_ENCRYPTION_KEY=%s\n' "$SETTINGS_ENCRYPTION_KEY"
    printf 'AGENT_BOOTSTRAP_API_KEY=%s\n' "$AGENT_BOOTSTRAP_API_KEY"
    printf 'WORKCHORD_ADMIN_API_KEY=%s\n' "$WORKCHORD_ADMIN_API_KEY"
    printf 'WORKCHORD_ALLOW_INSECURE_HTTP=%s\n' "$WORKCHORD_ALLOW_INSECURE_HTTP"
    printf 'WORKCHORD_SESSION_COOKIE_SECURE=%s\n' "$WORKCHORD_SESSION_COOKIE_SECURE"
    printf "MCP_ALLOWED_HOSTS='%s'\n" "$MCP_ALLOWED_HOSTS"
    printf "MCP_ALLOWED_ORIGINS='%s'\n" "$MCP_ALLOWED_ORIGINS"
    if [ -n "$sink_overlay" ]; then
        printf 'WORKCHORD_CREDENTIAL_SINK_HOST_DIR=%s\n' "$WORKCHORD_CREDENTIAL_SINK_HOST_DIR"
    fi
    for carried_name in $carried_setting_names; do
        eval "carried_value=\${$carried_name:-}"
        if [ -n "$carried_value" ]; then
            case "$carried_value" in
                *"'"*) echo "Refusing a quote inside $carried_name" >&2; exit 1 ;;
            esac
            printf "%s='%s'\n" "$carried_name" "$carried_value"
        fi
    done
} >"$temporary_env"
mv "$temporary_env" "$env_file"
chmod 600 "$env_file"

compose() {
    if [ "$isolated" = "true" ]; then
        python3 "$script_dir/isolated_rehearsal.py" verify --runtime-root "$runtime_dir" --project "$project_name"
    fi
    if [ "$isolated" = "true" ] && [ -f "$runtime_dir/ownership.compose.json" ]; then
        set -- -f "$runtime_dir/ownership.compose.json" "$@"
    fi
    docker compose \
        --project-name "$project_name" \
        --env-file "$env_file" \
        -f docker-compose.yml \
        -f docker-compose.server.yml \
        $sink_overlay \
        $identity_overlay \
        --profile autonomy \
        "$@"
}

if [ "$isolated" = "true" ]; then
    compose --profile '*' config --format json >"$runtime_dir/resolved.compose.json"
    python3 "$script_dir/isolated_rehearsal.py" override --runtime-root "$runtime_dir" <"$runtime_dir/resolved.compose.json"
    rm "$runtime_dir/resolved.compose.json"
fi
compose config --quiet
# Record the images that run now, before the build and the stop replace them,
# so the deployment record names the deployment that was actually replaced.
# A failure only loses that detail; the upgrade continues.
pre_upgrade_snapshot="$runtime_dir/pre-upgrade-snapshot.json"
rm -f "$pre_upgrade_snapshot"
if ! python3 "$script_dir/write_deployment_record.py" \
    --folder "$repository_root" \
    --project "$project_name" \
    --output "$runtime_dir/deployment-record.json" \
    --snapshot "$pre_upgrade_snapshot"; then
    rm -f "$pre_upgrade_snapshot"
    echo "Could not record the running images before the upgrade; the deployment record will name the previous record instead." >&2
fi
if [ "$isolated" = "true" ]; then compose pull postgres; fi
compose pull openbao evidence-store evidence-store-bootstrap valkey $identity_services
compose build backend frontend
if [ -n "$identity_overlay" ]; then
    compose run --rm --no-deps --entrypoint python \
        --volume "$WORKCHORD_DEX_CONFIG_FILE:/tmp/workchord-dex-config.yaml:ro" backend \
        -m app.cli.validate_dex_registration /tmp/workchord-dex-config.yaml
fi
if [ "$isolated" = "true" ]; then
    compose config --images >"$runtime_dir/images.txt"
    python3 "$script_dir/isolated_rehearsal.py" images --runtime-root "$runtime_dir" <"$runtime_dir/images.txt"
fi
# wal-archive-retention prunes the WAL archive that postgres fills; without it
# the archive grows until the disk is full.
compose up --detach --wait --wait-timeout 180 postgres wal-archive-retention openbao evidence-store valkey $identity_services
downtime_started_at="$(date -u +%s)"
compose stop frontend delivery-worker backend
compose run --rm --no-deps database-bootstrap
# An existing database needs the recovery point the operator verified first.
if [ -n "${WORKCHORD_MIGRATION_BACKUP_REFERENCE:-}" ]; then
    compose run --rm --no-deps migration \
        python -m app.cli.upgrade --no-repairs \
        --external-backup-reference "$WORKCHORD_MIGRATION_BACKUP_REFERENCE"
else
    compose run --rm --no-deps migration
fi
compose run --rm --no-deps database-security
compose run --rm --no-deps repair
compose run --rm --no-deps openbao-bootstrap
compose run --rm --no-deps evidence-store-accounts
compose run --rm --no-deps evidence-store-bootstrap
compose up --detach --wait --wait-timeout 240 --no-deps \
    backend delivery-worker frontend
if ! compose ps --status running --services | grep -qx 'wal-archive-retention'; then
    echo "The wal-archive-retention service is not running, so the WAL archive is never pruned." >&2
    echo "Read its logs in Compose project $project_name before rerunning acceptance." >&2
    exit 1
fi
service_restored_at="$(date -u +%s)"
deployed_at="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
pending_name="pending-${WORKCHORD_SOURCE_REVISION}-$$.json"
pending_container_path="/var/lib/workchord/acceptance/$pending_name"
pending_host_path="$report_dir/$pending_name"
compose run --rm --no-deps autonomy-acceptance \
    workchord-server-acceptance \
    --output "$pending_container_path"
compose run --rm --no-deps autonomy-acceptance \
    workchord-server-acceptance \
    --verify-receipt "$pending_container_path"
mv "$pending_host_path" "$report_dir/latest.json"

# Rewrite the deployment record of this instance now that the receipt is
# verified and in place. It names the snapshot taken before the upgrade as the
# deployment it replaces; the previous record is archived.
# A failure is reported like a deployment that could not be recorded on its
# release: the deployment is running and accepted, only the record is missing.
deployment_record_failed=false
set -- \
    --folder "$repository_root" \
    --project "$project_name" \
    --env-file "$env_file" \
    --compose-file docker-compose.yml \
    --compose-file docker-compose.server.yml
if [ -n "$sink_overlay" ]; then
    set -- "$@" --compose-file docker-compose.credential-sink.yml
fi
if [ -n "$identity_overlay" ]; then
    set -- "$@" --compose-file docker-compose.dex.yml
fi
if [ "$isolated" = "true" ] && [ -f "$runtime_dir/ownership.compose.json" ]; then
    set -- "$@" --compose-file "$runtime_dir/ownership.compose.json"
fi
set -- "$@" \
    --credential-sink "${WORKCHORD_CREDENTIAL_SINK_HOST_DIR:-$runtime_dir/credential-sink}" \
    --output "$runtime_dir/deployment-record.json" \
    --receipt "$report_dir/latest.json"
if [ -f "$pre_upgrade_snapshot" ]; then
    set -- "$@" --replaces-snapshot "$pre_upgrade_snapshot"
fi
if ! python3 "$script_dir/write_deployment_record.py" "$@"; then
    deployment_record_failed=true
    echo "The deployment was accepted but its deployment record was not written." >&2
    echo "Rerun scripts/server/write_deployment_record.py with:" >&2
    echo "  $*" >&2
fi

if [ "$record_deployment" = "true" ]; then
    set -- \
        --api-url "$WORKCHORD_DEPLOYMENT_RECORD_URL" \
        --project-id "$WORKCHORD_DEPLOYMENT_PROJECT_ID" \
        --release-id "$WORKCHORD_DEPLOYMENT_RELEASE_ID" \
        --environment "$deployment_environment" \
        --deployed-at "$deployed_at" \
        --downtime-seconds "$((service_restored_at - downtime_started_at))" \
        --expected-source-revision "$WORKCHORD_SOURCE_REVISION"
    if [ -n "$recovery_point_reference" ]; then
        set -- "$@" --recovery-point-reference "$recovery_point_reference"
    fi
    if ! python3 "$script_dir/record_release_deployment.py" \
        --receipt "$report_dir/latest.json" "$@"; then
        echo "The deployment was accepted but not recorded on release $WORKCHORD_DEPLOYMENT_RELEASE_ID." >&2
        echo "Rerun record_release_deployment.py with --receipt $report_dir/latest.json and:" >&2
        echo "  $*" >&2
        echo "The same arguments record the same deployment once." >&2
        # A distinct status: the deployment is running and accepted; only the
        # record on the release is missing.
        exit "$deployment_not_recorded_status"
    fi
fi

if [ "$deployment_record_failed" = "true" ]; then
    exit "$deployment_not_recorded_status"
fi

echo "WorkChord is running at http://${WORKCHORD_HTTP_BIND}:${WORKCHORD_HTTP_PORT}"
echo "Acceptance receipt: $report_dir/latest.json"
echo "Trusted signer public key: $report_dir/trusted-signer-public-key.b64"
