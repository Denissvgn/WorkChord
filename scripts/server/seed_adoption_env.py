#!/usr/bin/env python3
"""Seed the self-hosted server environment file from a running instance's file.

Adopting an existing database needs the same durable secrets the database and
the encrypted settings were created with. This script copies exactly those
(and the operator settings that `accept_self_hosted.sh` keeps) from the old
environment file into a new, private `server.env`, and generates fresh values for the identities that
the self-hosted layout adds. It never prints a value and never overwrites an
existing file. `accept_self_hosted.sh` then reads the file like any other
`server.env`.

`--migrate-env FILE` instead upgrades an existing `server.env` in place: it
replaces the settings of the earlier MinIO evidence store with freshly generated
evidence-store credentials, adds a readiness-detail token when the file has
none, and keeps every other line as it is.
"""

import argparse
import os
from pathlib import Path
import re
import secrets
import sys

# Created with the existing database or the stored settings; losing one is not recoverable.
CARRIED_REQUIRED = ['POSTGRES_PASSWORD', 'SETTINGS_ENCRYPTION_KEY', 'AGENT_BOOTSTRAP_API_KEY', 'WORKCHORD_ADMIN_API_KEY']
# Operator settings copied when the old file sets them: the same names, in the same order, as
# carried_setting_names in accept_self_hosted.sh, which keeps them across every rewrite of server.env.
# backend/tests/test_deployment_record.py fails when the two lists differ.
CARRIED_OPTIONAL = [
    'WORKCHORD_AUTH_MODE', 'MODEL_AWARE_ROUTING_MODE', 'AGENT_TEAM_CREDENTIAL_SINK_REF',
    'AGENT_SKILL_BUNDLES_PUBLIC', 'AGENT_SKILL_BUNDLE_TRUSTED_CHECKSUMS_SHA256', 'CORS_ORIGINS', 'PUBLIC_BASE_URL',
    'PUBLIC_TLS_CERTIFICATE_PATH', 'PUBLIC_TLS_FINGERPRINT_SHA256', 'AGENT_LAST_SEEN_INTERVAL_SECONDS',
    'TRUSTED_PROXY_IPS', 'OIDC_ISSUER_URL', 'OIDC_CLIENT_ID', 'OIDC_CLIENT_SECRET', 'OIDC_REDIRECT_URI',
    'WORKCHORD_DEX_CONFIG_FILE', 'WORKCHORD_DEX_TLS_DIR', 'WORKCHORD_DEX_CA_BUNDLE_FILE',
    'WORKCHORD_DEX_ISSUER_HOST', 'WORKCHORD_DEX_HTTP_PORT',
    # Session, retention, delivery, acceptance and WAL archive pruning tuning.
    'AUTH_SESSION_MAX_AGE_SECONDS', 'AUTH_SESSION_ABSOLUTE_MAX_AGE_SECONDS', 'AUTH_OBSERVER_SESSION_MAX_AGE_SECONDS',
    'AUTH_OBSERVER_ABSOLUTE_MAX_AGE_SECONDS', 'AUTH_STEP_UP_SECONDS', 'AUTH_AGENT_ADMIN_SESSION_SECONDS',
    'SESSION_MAX_AGE_SECONDS', 'SESSION_TOUCH_INTERVAL_SECONDS', 'SESSION_METADATA_RETENTION_DAYS',
    'SNAPSHOT_RETENTION_COUNT', 'SNAPSHOT_MAX_BYTES', 'AGENT_OBSERVATION_RETENTION_DAYS',
    'AGENT_OBSERVATION_HOURLY_LIMIT', 'ALLOW_PRIVATE_EGRESS_URLS', 'TIME_ENTRIES_ENABLED',
    'OUTBOUND_DELIVERY_POLL_SECONDS', 'OUTBOUND_DELIVERY_BATCH_SIZE', 'AUTONOMY_EVIDENCE_RETENTION_DAYS',
    'AUTONOMY_ACCEPTANCE_TIMEOUT_SECONDS', 'WAL_PRUNE_KEEP_BACKUPS', 'WAL_PRUNE_INTERVAL_SECONDS']
# Names in carried_setting_names that are deliberately not copied from the old file, each with
# its reason. Generated secrets such as WORKCHORD_READINESS_DETAIL_TOKEN are not in that list at
# all: generated_service_values() makes them fresh.
NOT_CARRIED_FROM_ACCEPTANCE = {}
# Settings the operator may add with --set; each is preserved by accept_self_hosted.sh.
SETTABLE = ['MCP_ALLOWED_HOSTS', 'MCP_ALLOWED_ORIGINS', *CARRIED_OPTIONAL]
# Settings of the earlier MinIO evidence store; migrate() replaces them.
LEGACY_EVIDENCE_STORE = ['MINIO_ROOT_USER', 'MINIO_ROOT_PASSWORD', 'AUTONOMY_MINIO_ACCESS_KEY',
    'AUTONOMY_MINIO_SECRET_KEY', 'AUTONOMY_MINIO_RETENTION']
NAME = re.compile(r'[A-Z][A-Z0-9_]*')


def read_env(path):
    values = {}
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        if len(value) >= 2 and value[0] == value[-1] and value[0] in '\'"':
            value = value[1:-1]
        values[key.strip()] = value
    return values


def quote(value):
    if "'" in value or '\n' in value:
        raise ValueError('A value with a quote or a newline cannot be written to the environment file')
    return value if re.fullmatch(r'[A-Za-z0-9_@%+=:,./-]*', value) else f"'{value}'"


def generated_service_values():
    """Values of the acceptance services that no stored data depends on."""
    hexed = secrets.token_hex
    return {'EVIDENCE_STORE_ROOT_ACCESS_KEY': 'wc' + hexed(8), 'EVIDENCE_STORE_ROOT_SECRET_KEY': hexed(24),
        'AUTONOMY_EVIDENCE_ACCESS_KEY': 'wcaccept' + hexed(8), 'AUTONOMY_EVIDENCE_SECRET_KEY': hexed(24),
        'WORKCHORD_READINESS_DETAIL_TOKEN': hexed(24)}


def build(old, settings, http_port, postgres_port, bind, session_cookie_secure):
    missing = [name for name in CARRIED_REQUIRED if not old.get(name)]
    if missing:
        raise ValueError('The old environment file lacks: ' + ', '.join(missing))
    hexed = lambda size: secrets.token_hex(size)
    values = {name: old[name] for name in CARRIED_REQUIRED}
    values.update({name: old[name] for name in CARRIED_OPTIONAL if old.get(name)})
    values.update({
        'WORKCHORD_MIGRATOR_PASSWORD': hexed(24), 'WORKCHORD_RUNTIME_PASSWORD': hexed(24),
        'WORKCHORD_BACKUP_PASSWORD': hexed(24), 'OPENBAO_DEV_ROOT_TOKEN': hexed(24),
        'WORKCHORD_HTTP_BIND': bind, 'WORKCHORD_HTTP_PORT': str(http_port), 'POSTGRES_HOST_PORT': str(postgres_port),
        'WORKCHORD_SESSION_COOKIE_SECURE': 'true' if session_cookie_secure else 'false'})
    values.update(generated_service_values())
    values.update({
        'DATABASE_MIGRATION_URL': f"postgresql+psycopg://workchord_migrator:{values['WORKCHORD_MIGRATOR_PASSWORD']}@postgres:5432/workchord",
        'DATABASE_RUNTIME_URL': f"postgresql+psycopg://workchord_runtime:{values['WORKCHORD_RUNTIME_PASSWORD']}@postgres:5432/workchord",
        'POSTGRES_BACKUP_URL': f"postgresql://workchord_backup:{values['WORKCHORD_BACKUP_PASSWORD']}@postgres:5432/workchord"})
    values['POSTGRES_DATABASE_URL'] = values['DATABASE_RUNTIME_URL']
    for item in settings:
        name, _, value = item.partition('=')
        if name not in SETTABLE or not value:
            raise ValueError(f'--set accepts NAME=VALUE for: {", ".join(SETTABLE)}')
        values[name] = value
    return values


def write(path, values):
    path = Path(path)
    if path.exists():
        raise FileExistsError('Refusing to overwrite an existing environment file')
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, 'w') as stream:
        for name in sorted(values):
            if not NAME.fullmatch(name):
                raise ValueError('Invalid variable name')
            stream.write(f'{name}={quote(values[name])}\n')


def migrate(path):
    """Replace earlier MinIO settings and add missing service values, in place."""
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError('The environment file to migrate must be a regular file')
    lines = path.read_text().splitlines()
    present = set(read_env(path))
    legacy = [name for name in LEGACY_EVIDENCE_STORE if name in present]
    added = {name: value for name, value in generated_service_values().items() if name not in present}
    if not legacy and not added:
        return [], []
    kept = [line for line in lines if line.strip().split('=', 1)[0].strip() not in LEGACY_EVIDENCE_STORE]
    kept += [f'{name}={quote(value)}' for name, value in added.items()]
    temporary = path.with_name(path.name + '.migrating')
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, 'w') as stream:
            stream.write('\n'.join(kept) + '\n')
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
    return legacy, sorted(added)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--old-env', type=Path)
    parser.add_argument('--output', type=Path, help='The new server.env (must not exist)')
    parser.add_argument('--migrate-env', type=Path, metavar='FILE',
        help='Upgrade an existing server.env in place instead of seeding a new one')
    parser.add_argument('--http-port', type=int, default=8080)
    parser.add_argument('--postgres-port', type=int, default=55432)
    parser.add_argument('--bind', default='127.0.0.1')
    parser.add_argument('--session-cookie-secure', action='store_true',
        help='Mark session cookies Secure; leave off only for loopback-only plain HTTP')
    parser.add_argument('--set', dest='settings', action='append', default=[], metavar='NAME=VALUE')
    args = parser.parse_args(argv)
    if args.migrate_env:
        if args.old_env or args.output or args.settings:
            parser.error('--migrate-env cannot be combined with --old-env, --output or --set')
        try:
            removed, added = migrate(args.migrate_env)
        except (ValueError, FileExistsError, OSError) as error:
            print(f'Refused: {error}', file=sys.stderr)
            return 1
        if not removed and not added:
            print(f'{args.migrate_env} needs no migration')
        else:
            print(f'Migrated {args.migrate_env}: removed {", ".join(removed) or "nothing"}; '
                f'added {", ".join(added) or "nothing"} (mode 600)')
        return 0
    if not args.old_env or not args.output:
        parser.error('--old-env and --output are required unless --migrate-env is given')
    try:
        values = build(read_env(args.old_env), args.settings, args.http_port, args.postgres_port, args.bind,
            args.session_cookie_secure)
        write(args.output, values)
    except (ValueError, FileExistsError, OSError) as error:
        print(f'Refused: {error}', file=sys.stderr)
        return 1
    print(f'Wrote {args.output} with {len(values)} variables (mode 600)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
