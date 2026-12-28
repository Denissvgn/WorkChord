"""The deployment record names every image, the source and the deployment it replaces."""
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

import pytest

# CI puts only backend/ on the path, and the order of collection must not decide what imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.server import seed_adoption_env as seed  # noqa: E402
from scripts.server import write_deployment_record as record  # noqa: E402


def _folder(tmp_path):
    folder = tmp_path / 'instance'
    (folder / 'backend').mkdir(parents=True)
    (folder / 'backend' / 'pyproject.toml').write_text('[project]\nname = "workchord"\nversion = "9.9.9"\n')
    return folder


def _fake_docker(images_rows, containers, volumes=()):
    """Answer the read-only docker calls the script makes."""
    inventory = {'abc': {'Id': 'sha256:aaa', 'RepoDigests': ['postgres@sha256:111'], 'Os': 'linux', 'Architecture': 'arm64'},
        'def': {'Id': 'sha256:bbb', 'RepoDigests': [], 'Os': 'linux', 'Architecture': 'arm64'}}

    def run(*args):
        if args[:2] == ('compose', '--project-name'):
            assert args[-3:] == ('images', '--format', 'json')
            return '\n'.join(json.dumps(row) for row in images_rows)
        if args[:2] == ('image', 'inspect'):
            return json.dumps([inventory[args[2]]])
        if args[0] == 'inspect':
            return json.dumps([containers[args[1]]])
        if args[:2] == ('volume', 'ls'):
            return '\n'.join(volumes)
        if args[:2] == ('ps', '-aq'):
            return '\n'.join(containers)
        raise AssertionError(args)
    return run


def _git(folder, *args):
    if args == ('rev-parse', 'HEAD'):
        return '1234567890abcdef'
    if args[0] == 'describe':
        return 'v9.9.9'
    return ''


def test_record_names_images_source_volumes_and_operator(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    rows = [{'ContainerName': 'workchord-server-backend-1', 'Repository': 'workchord-backend', 'Tag': '1234567890abcdef', 'ID': 'abc'},
        {'ContainerName': 'workchord-server-frontend-1', 'Repository': 'workchord-frontend', 'Tag': '1234567890abcdef', 'ID': 'def'}]
    containers = {'workchord-server-backend-1': {'Config': {'Labels': {record.SERVICE_LABEL: 'backend'}}},
        'workchord-server-frontend-1': {'Config': {'Labels': {record.SERVICE_LABEL: 'frontend'}}}}
    volumes = ['workchord-server_workchord_postgresql18_data', 'workchord-server_workchord_postgresql_wal_archive',
        'workchord-server_workchord_server_data']
    monkeypatch.setattr(record, 'docker', _fake_docker(rows, containers, volumes))
    monkeypatch.setattr(record, 'git', _git)
    output = tmp_path / 'record' / 'deployment-record.json'
    record.main(['--folder', str(folder), '--env-file', str(tmp_path / 'server.env'), '--operator', 'ops',
        '--credential-sink', str(tmp_path / 'sink'), '--output', str(output)])
    value = json.loads(output.read_text())
    assert value['schema_version'] == 1 and value['operator'] == 'ops'
    assert value['workchord_version'] == '9.9.9'
    assert value['source'] == {'revision': '1234567890abcdef', 'tag': 'v9.9.9', 'worktree_clean': True}
    assert value['compose_project'] == 'workchord-server' and value['folder'] == str(folder.resolve())
    assert value['database_volumes'] == {'data': 'workchord-server_workchord_postgresql18_data',
        'wal_archive': 'workchord-server_workchord_postgresql_wal_archive', 'backups': None}
    backend = next(item for item in value['services'] if item['service'] == 'backend')
    assert backend['image_id'] == 'sha256:aaa' and backend['repo_digests'] == ['postgres@sha256:111']
    assert backend['image'] == 'workchord-backend:1234567890abcdef'
    assert {item['service'] for item in value['services']} == {'backend', 'frontend'}
    assert value['replaces'] is None
    assert stat.S_IMODE(output.stat().st_mode) == 0o644
    assert 'password' not in output.read_text().lower()


def test_record_describes_the_replaced_project_and_archives_an_existing_record(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    rows = [{'ContainerName': 'workchord-server-backend-1', 'Repository': 'workchord-backend', 'Tag': 'x', 'ID': 'abc'}]
    containers = {'workchord-server-backend-1': {'Config': {'Labels': {record.SERVICE_LABEL: 'backend'}}},
        'old-backend-1': {'Name': '/old-backend-1', 'Image': 'def', 'Config': {'Image': 'sha256:bbb', 'Labels': {record.SERVICE_LABEL: 'backend'}}}}
    fake = _fake_docker(rows, containers, ['old_workchord_postgresql18_data'])

    def routed(*args):
        if args[:2] == ('ps', '-aq'):
            assert args[-1] == 'label=com.docker.compose.project=old'
            return 'old-backend-1'
        return fake(*args)
    monkeypatch.setattr(record, 'docker', routed)
    monkeypatch.setattr(record, 'git', _git)
    output = tmp_path / 'deployment-record.json'
    arguments = ['--folder', str(folder), '--env-file', str(tmp_path / 'e'), '--output', str(output), '--operator', 'ops']
    record.main(arguments + ['--replaces-project', 'old', '--replaces-revision', 'a79d60b8c', '--replaces-version', '1.8.0'])
    first = json.loads(output.read_text())
    assert first['replaces']['compose_project'] == 'old' and first['replaces']['source_revision'] == 'a79d60b8c'
    assert first['replaces']['services'][0]['image_id'] == 'sha256:bbb'
    assert first['replaces']['volumes'] == ['old_workchord_postgresql18_data']
    # A rerun on the same stack archives the first record but does not name it as replaced.
    record.main(arguments)
    second = json.loads(output.read_text())
    assert second['replaces'] == first['replaces']
    assert len(list((tmp_path / 'deployments').glob('*.json'))) == 1


def test_record_refuses_a_project_without_containers(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    monkeypatch.setattr(record, 'docker', _fake_docker([], {}))
    monkeypatch.setattr(record, 'git', _git)
    with pytest.raises(ValueError, match='No containers'):
        record.main(['--folder', str(folder), '--env-file', str(tmp_path / 'e'), '--output', str(tmp_path / 'r.json')])
    assert not (tmp_path / 'r.json').exists()


def test_dirty_worktree_and_missing_tag_are_reported(tmp_path, monkeypatch):
    def run(folder, *args):
        if args[0] == 'describe':
            raise subprocess.CalledProcessError(128, args)
        return 'deadbeef' if args[0] == 'rev-parse' else ' M file'
    monkeypatch.setattr(record, 'git', run)
    assert record.source_identity(tmp_path) == {'revision': 'deadbeef', 'tag': None, 'worktree_clean': False}


def test_seed_copies_durable_values_generates_new_identities_and_never_overwrites(tmp_path, capsys):
    old = tmp_path / 'old.env'
    old.write_text('# comment\nPOSTGRES_PASSWORD=pg\nSETTINGS_ENCRYPTION_KEY=key=\nAGENT_BOOTSTRAP_API_KEY=boot\n'
        'WORKCHORD_ADMIN_API_KEY=admin\nCORS_ORIGINS=["http://127.0.0.1:8480"]\nWEB_INTAKE_TOKEN=unrelated\n')
    output = tmp_path / 'server.env'
    assert seed.main(['--old-env', str(old), '--output', str(output), '--http-port', '8480',
        '--set', 'AGENT_LAST_SEEN_INTERVAL_SECONDS=60']) == 0
    assert 'pg' not in capsys.readouterr().out.replace(str(tmp_path), '')
    values = seed.read_env(output)
    assert values['POSTGRES_PASSWORD'] == 'pg' and values['SETTINGS_ENCRYPTION_KEY'] == 'key='
    assert values['CORS_ORIGINS'] == '["http://127.0.0.1:8480"]'
    assert values['WORKCHORD_HTTP_PORT'] == '8480' and values['WORKCHORD_SESSION_COOKIE_SECURE'] == 'false'
    assert values['AGENT_LAST_SEEN_INTERVAL_SECONDS'] == '60'
    assert 'WEB_INTAKE_TOKEN' not in values
    assert len(values['WORKCHORD_RUNTIME_PASSWORD']) == 48
    assert values['DATABASE_RUNTIME_URL'].startswith('postgresql+psycopg://workchord_runtime:')
    assert values['POSTGRES_BACKUP_URL'].endswith('@postgres:5432/workchord')
    assert stat.S_IMODE(output.stat().st_mode) == 0o600
    assert values['AUTONOMY_EVIDENCE_ACCESS_KEY'].startswith('wcaccept')
    assert values['EVIDENCE_STORE_ROOT_ACCESS_KEY'] != values['AUTONOMY_EVIDENCE_ACCESS_KEY']
    assert not any(name.startswith(('MINIO_', 'AUTONOMY_MINIO_')) for name in values)
    assert len(values['WORKCHORD_READINESS_DETAIL_TOKEN']) == 48
    assert seed.main(['--old-env', str(old), '--output', str(output)]) == 1


def test_seed_migrates_an_existing_server_env_in_place(tmp_path, capsys):
    env = tmp_path / 'server.env'
    env.write_text("POSTGRES_PASSWORD=pg\nMINIO_ROOT_USER=wcold\nMINIO_ROOT_PASSWORD=oldsecret\n"
        "AUTONOMY_MINIO_ACCESS_KEY=wcacceptold\nAUTONOMY_MINIO_SECRET_KEY=oldaccept\n"
        "MCP_ALLOWED_HOSTS='[\"localhost:*\"]'\n")
    env.chmod(0o640)
    assert seed.main(['--migrate-env', str(env)]) == 0
    output = capsys.readouterr().out
    assert 'oldsecret' not in output and 'MINIO_ROOT_USER' in output
    text = env.read_text()
    values = seed.read_env(env)
    assert 'MINIO' not in text
    assert "MCP_ALLOWED_HOSTS='[\"localhost:*\"]'" in text and values['POSTGRES_PASSWORD'] == 'pg'
    assert values['AUTONOMY_EVIDENCE_ACCESS_KEY'].startswith('wcaccept')
    assert len(values['EVIDENCE_STORE_ROOT_SECRET_KEY']) == 48
    assert len(values['WORKCHORD_READINESS_DETAIL_TOKEN']) == 48
    assert stat.S_IMODE(env.stat().st_mode) == 0o600
    assert seed.main(['--migrate-env', str(env)]) == 0
    assert 'needs no migration' in capsys.readouterr().out
    assert seed.read_env(env) == values
    assert sorted(path.name for path in tmp_path.iterdir()) == ['server.env']
    # A file already on the new store gains only the token, and keeps an existing one.
    env.write_text('POSTGRES_PASSWORD=pg\n' + ''.join(
        f'{name}={values[name]}\n' for name in values if name.startswith(('EVIDENCE_', 'AUTONOMY_EVIDENCE_'))))
    assert seed.main(['--migrate-env', str(env)]) == 0
    assert 'added WORKCHORD_READINESS_DETAIL_TOKEN (mode 600)' in capsys.readouterr().out
    token = seed.read_env(env)['WORKCHORD_READINESS_DETAIL_TOKEN']
    assert seed.main(['--migrate-env', str(env)]) == 0
    assert seed.read_env(env)['WORKCHORD_READINESS_DETAIL_TOKEN'] == token
    with pytest.raises(SystemExit):
        seed.main(['--migrate-env', str(env), '--output', str(tmp_path / 'other.env')])
    assert seed.main(['--migrate-env', str(tmp_path / 'missing.env')]) == 1


def test_seed_refuses_incomplete_old_files_and_unknown_settings(tmp_path):
    old = tmp_path / 'old.env'
    old.write_text('POSTGRES_PASSWORD=pg\n')
    assert seed.main(['--old-env', str(old), '--output', str(tmp_path / 'a.env')]) == 1
    assert not (tmp_path / 'a.env').exists()
    old.write_text('POSTGRES_PASSWORD=pg\nSETTINGS_ENCRYPTION_KEY=k\nAGENT_BOOTSTRAP_API_KEY=b\nWORKCHORD_ADMIN_API_KEY=a\n')
    assert seed.main(['--old-env', str(old), '--output', str(tmp_path / 'b.env'), '--set', 'POSTGRES_PASSWORD=x']) == 1
    assert seed.main(['--old-env', str(old), '--output', str(tmp_path / 'b.env'), '--set', 'UNKNOWN_SETTING=x']) == 1
    assert not (tmp_path / 'b.env').exists()


ACCEPTANCE_SCRIPT = Path(seed.__file__).with_name('accept_self_hosted.sh')


def _carried_by_acceptance_script(script):
    assignments = re.findall(r'^carried_setting_names="([^"]*)"', script, re.MULTILINE)
    assert assignments, 'carried_setting_names is missing from the acceptance script'
    return [name for value in assignments for name in value.split() if name != '$carried_setting_names']


def _carried_differences(script):
    acceptance = set(_carried_by_acceptance_script(script))
    seeded = set(seed.CARRIED_OPTIONAL)
    return sorted(acceptance - seeded - seed.NOT_CARRIED_FROM_ACCEPTANCE.keys()), sorted(seeded - acceptance)


def test_seed_carries_every_setting_the_acceptance_script_keeps():
    script = ACCEPTANCE_SCRIPT.read_text(encoding='utf-8')
    not_seeded, not_kept = _carried_differences(script)
    assert not not_seeded, ('accept_self_hosted.sh keeps these settings but seed_adoption_env.py does not copy '
        f'them, so an adoption loses them: {", ".join(not_seeded)}. Add each one to CARRIED_OPTIONAL, or to '
        'NOT_CARRIED_FROM_ACCEPTANCE with the reason.')
    assert not not_kept, f'Copied by the seed script but dropped by the next acceptance run: {", ".join(not_kept)}'
    for name, reason in seed.NOT_CARRIED_FROM_ACCEPTANCE.items():
        assert reason.strip() and name in _carried_by_acceptance_script(script), name
    assert len(seed.CARRIED_OPTIONAL) == len(set(seed.CARRIED_OPTIONAL))
    # A name added to the acceptance script alone is caught.
    grown = script.replace('carried_setting_names="WORKCHORD_AUTH_MODE ', 'carried_setting_names="NEW_SETTING WORKCHORD_AUTH_MODE ', 1)
    assert grown != script and _carried_differences(grown)[0] == ['NEW_SETTING']


def test_seed_copies_tuning_settings_and_accepts_every_carried_name_in_set(tmp_path):
    old = tmp_path / 'old.env'
    old.write_text('POSTGRES_PASSWORD=pg\nSETTINGS_ENCRYPTION_KEY=k\nAGENT_BOOTSTRAP_API_KEY=b\nWORKCHORD_ADMIN_API_KEY=a\n'
        'AUTH_SESSION_MAX_AGE_SECONDS=3600\nTIME_ENTRIES_ENABLED=true\nALLOW_PRIVATE_EGRESS_URLS=true\n')
    output = tmp_path / 'server.env'
    assert seed.main(['--old-env', str(old), '--output', str(output)]) == 0
    values = seed.read_env(output)
    assert values['AUTH_SESSION_MAX_AGE_SECONDS'] == '3600'
    assert values['TIME_ENTRIES_ENABLED'] == 'true' and values['ALLOW_PRIVATE_EGRESS_URLS'] == 'true'
    assert 'SESSION_MAX_AGE_SECONDS' not in values
    settings = [f'{name}=1' for name in _carried_by_acceptance_script(ACCEPTANCE_SCRIPT.read_text(encoding='utf-8'))]
    settings += ['MCP_ALLOWED_HOSTS=["localhost"]', 'MCP_ALLOWED_ORIGINS=["http://localhost"]']
    output = tmp_path / 'set.env'
    assert seed.main(['--old-env', str(old), '--output', str(output),
        *[argument for item in settings for argument in ('--set', item)]]) == 0
    values = seed.read_env(output)
    assert all(values[item.split('=', 1)[0]] == item.split('=', 1)[1] for item in settings)


def _receipt(tmp_path, **changes):
    from hashlib import sha256
    receipt = {'decision': 'SELF-HOSTED-SERVER-ACCEPTED', 'candidate': {'source_revision': 'a' * 40}, **changes}
    unsigned = json.dumps(receipt, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(',', ':'))
    receipt['receipt_digest'] = sha256(unsigned.encode()).hexdigest()
    path = tmp_path / 'latest.json'
    path.write_text(json.dumps(receipt))
    return path, receipt['receipt_digest']


def _stack(tmp_path, monkeypatch):
    rows = [{'ContainerName': 'workchord-server-backend-1', 'Repository': 'workchord-backend', 'Tag': 'x', 'ID': 'abc'}]
    containers = {'workchord-server-backend-1': {'Config': {'Labels': {record.SERVICE_LABEL: 'backend'}}}}
    monkeypatch.setattr(record, 'docker', _fake_docker(rows, containers))
    monkeypatch.setattr(record, 'git', _git)
    return _folder(tmp_path)


def test_record_names_the_accepted_receipt_and_keeps_the_previous_record_as_replaced(tmp_path, monkeypatch):
    folder = _stack(tmp_path, monkeypatch)
    receipt, digest = _receipt(tmp_path)
    output = tmp_path / 'record' / 'deployment-record.json'
    arguments = ['--folder', str(folder), '--env-file', str(tmp_path / 'server.env'), '--operator', 'ops',
        '--credential-sink', str(tmp_path / 'sink'), '--output', str(output), '--receipt', str(receipt)]
    record.main(arguments)
    first = json.loads(output.read_text())
    assert first['acceptance_receipt'] == {'path': str(receipt.resolve()), 'receipt_digest': digest,
        'decision': 'SELF-HOSTED-SERVER-ACCEPTED', 'source_revision': 'a' * 40}
    # A rerun without --receipt on the unchanged stack keeps the receipt and replaces nothing new.
    rerun = [item for item in arguments if item not in ('--receipt', str(receipt))]
    record.main(rerun)
    second = json.loads(output.read_text())
    assert second['acceptance_receipt'] == first['acceptance_receipt']
    assert second['replaces'] is None
    assert list((output.parent / 'deployments').iterdir())


def test_record_refuses_a_receipt_that_is_not_accepted_or_was_changed(tmp_path, monkeypatch):
    folder = _stack(tmp_path, monkeypatch)
    output = tmp_path / 'record' / 'deployment-record.json'
    base = ['--folder', str(folder), '--env-file', str(tmp_path / 'server.env'),
        '--credential-sink', str(tmp_path / 'sink'), '--output', str(output)]
    blocked, _ = _receipt(tmp_path, decision='blocked')
    with pytest.raises(ValueError, match='not an accepted receipt'):
        record.main([*base, '--receipt', str(blocked)])
    changed, _ = _receipt(tmp_path)
    changed.write_text(changed.read_text().replace('"candidate"', '"extra": 1, "candidate"'))
    with pytest.raises(ValueError, match='digest does not match'):
        record.main([*base, '--receipt', str(changed)])
    assert not output.exists()


def _running(monkeypatch, image):
    """A one-service stack whose backend runs image 'abc' (sha256:aaa) or 'def' (sha256:bbb)."""
    rows = [{'ContainerName': 'workchord-server-backend-1', 'Repository': 'workchord-backend', 'Tag': 'x', 'ID': image}]
    containers = {'workchord-server-backend-1': {'Name': '/workchord-server-backend-1', 'Image': image,
        'Config': {'Image': 'workchord-backend:x', 'Labels': {record.SERVICE_LABEL: 'backend'}}}}
    monkeypatch.setattr(record, 'docker', _fake_docker(rows, containers, ['workchord-server_workchord_postgresql18_data']))


def _record_arguments(folder, tmp_path, output):
    return ['--folder', str(folder), '--env-file', str(tmp_path / 'server.env'), '--operator', 'ops',
        '--credential-sink', str(tmp_path / 'sink'), '--output', str(output)]


def test_snapshot_taken_before_an_upgrade_is_named_as_the_replaced_deployment(tmp_path, monkeypatch, capsys):
    folder = _folder(tmp_path)
    monkeypatch.setattr(record, 'git', _git)
    output = tmp_path / 'record' / 'deployment-record.json'
    snapshot = tmp_path / 'record' / 'pre-upgrade-snapshot.json'
    arguments = _record_arguments(folder, tmp_path, output)
    _running(monkeypatch, 'def')
    record.main(arguments)
    old = json.loads(output.read_text())
    record.main(['--folder', str(folder), '--output', str(output), '--snapshot', str(snapshot)])
    taken = json.loads(snapshot.read_text())
    assert taken['kind'] == 'snapshot' and taken['compose_project'] == 'workchord-server'
    assert taken['services'][0]['image_id'] == 'sha256:bbb'
    assert taken['source_revision'] == old['source']['revision'] and taken['workchord_version'] == '9.9.9'
    assert 'Warning' not in capsys.readouterr().err
    _running(monkeypatch, 'abc')
    record.main(arguments + ['--replaces-snapshot', str(snapshot)])
    new = json.loads(output.read_text())
    replaced = new['replaces']
    assert replaced['kind'] == 'snapshot' and replaced['taken_at'] == taken['taken_at']
    assert replaced['compose_project'] == 'workchord-server'
    assert [item['image_id'] for item in replaced['services']] == ['sha256:bbb']
    assert replaced['volumes'] == ['workchord-server_workchord_postgresql18_data']
    assert 'stale' not in replaced and 'Warning' not in capsys.readouterr().err
    # The flags override what the snapshot says.
    record.main(arguments + ['--replaces-snapshot', str(snapshot), '--replaces-revision', 'feedbeef', '--replaces-version', '1.0.0'])
    overridden = json.loads(output.read_text())['replaces']
    assert overridden['kind'] == 'snapshot'
    assert (overridden['source_revision'], overridden['workchord_version']) == ('feedbeef', '1.0.0')


def test_snapshot_of_the_stack_running_now_or_of_nothing_replaces_nothing_new(tmp_path, monkeypatch):
    folder = _folder(tmp_path)
    monkeypatch.setattr(record, 'git', _git)
    output = tmp_path / 'deployment-record.json'
    snapshot = tmp_path / 'snapshot.json'
    monkeypatch.setattr(record, 'docker', _fake_docker([], {}))
    record.main(['--folder', str(folder), '--output', str(output), '--snapshot', str(snapshot)])
    assert json.loads(snapshot.read_text())['services'] == [] and not output.exists()
    _running(monkeypatch, 'abc')
    arguments = _record_arguments(folder, tmp_path, output) + ['--replaces-snapshot', str(snapshot)]
    record.main(arguments)
    assert json.loads(output.read_text())['replaces'] is None
    record.main(['--folder', str(folder), '--output', str(output), '--snapshot', str(snapshot)])
    record.main(arguments)
    assert json.loads(output.read_text())['replaces'] is None


def test_a_record_that_does_not_match_the_running_containers_is_marked_stale(tmp_path, monkeypatch, capsys):
    folder = _folder(tmp_path)
    monkeypatch.setattr(record, 'git', _git)
    output = tmp_path / 'deployment-record.json'
    arguments = _record_arguments(folder, tmp_path, output)
    _running(monkeypatch, 'def')
    record.main(arguments)
    old = json.loads(output.read_text())
    _running(monkeypatch, 'abc')
    # A snapshot of containers that the record does not describe warns and leaves the revision unknown.
    snapshot = tmp_path / 'snapshot.json'
    record.main(['--folder', str(folder), '--output', str(output), '--snapshot', str(snapshot)])
    assert 'does not match the running containers' in capsys.readouterr().err
    assert json.loads(snapshot.read_text())['source_revision'] is None
    # Without a snapshot the record is the replaced source: warned about, marked stale, and still written.
    record.main(arguments + ['--replaces-revision', 'feedbeef', '--replaces-version', '1.0.0'])
    assert 'marked stale' in capsys.readouterr().err
    new = json.loads(output.read_text())
    replaced = new['replaces']
    assert replaced['kind'] == 'record' and replaced['stale'] is True
    assert replaced['recorded_at'] == old['written_at']
    assert [item['image_id'] for item in replaced['services']] == ['sha256:bbb']
    assert (replaced['source_revision'], replaced['workchord_version']) == ('feedbeef', '1.0.0')
    assert new['services'][0]['image_id'] == 'sha256:aaa'


def test_acceptance_script_snapshots_before_the_build_and_names_the_snapshot(tmp_path):
    script = (Path(record.__file__).with_name('accept_self_hosted.sh')).read_text()
    snapshot = script.index('--snapshot "$pre_upgrade_snapshot"')
    assert snapshot < script.index('compose build backend frontend')
    assert snapshot < script.index('compose stop frontend delivery-worker backend')
    assert script.index('--replaces-snapshot "$pre_upgrade_snapshot"') > script.index('compose build backend frontend')
