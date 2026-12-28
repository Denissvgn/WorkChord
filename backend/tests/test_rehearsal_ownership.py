"""Isolation cannot adopt operator paths, names, architectures or unrelated resources."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import pytest

# CI puts only backend/ on the path, and the order of collection must not decide what imports.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.server import isolated_rehearsal as isolation  # noqa: E402


@pytest.fixture
def owned_root():
    # The runtime path guard refuses a space before any later check, so these paths
    # cannot sit below TMPDIR or tmp_path. Each test gets its own private directory.
    with tempfile.TemporaryDirectory(prefix='workchord-rehearsal-test-', dir='/tmp') as created:
        yield Path(created)


def refusal(message):
    return pytest.raises(ValueError, match=f'^{re.escape(message)}$')


def test_prepare_refuses_existing_and_operator_paths(owned_root, monkeypatch):
    monkeypatch.setattr(isolation, 'resources', lambda project: {'containers': [], 'networks': [], 'volumes': []})
    with refusal('The operator runtime must remain separate'):
        isolation.prepare(isolation.ROOT / '.runtime/autonomy', 'workchord-rehearsal-safe', 'linux/arm64')
    with refusal('Use fresh runtime and project identities; existing resources are never adopted'):
        isolation.prepare(owned_root, 'workchord-rehearsal-safe', 'linux/arm64')
    with refusal('Use a unique rehearsal project and absolute fresh runtime path'):
        isolation.prepare(owned_root / 'fresh', 'workchord-server', 'linux/arm64')
    assert list(owned_root.iterdir()) == []


def test_a_path_with_a_space_is_refused_before_anything_is_created_or_started(owned_root, monkeypatch):
    def reached(*args):
        pytest.fail('The path guard let the call reach Docker')
    monkeypatch.setattr(isolation, 'resources', reached)
    monkeypatch.setattr(isolation, 'docker', reached)
    with refusal('Use a shell-safe absolute runtime path without spaces or control characters'):
        isolation.prepare(owned_root / 'with space' / 'fresh', 'workchord-rehearsal-safe', 'linux/arm64')
    assert list(owned_root.iterdir()) == []


def test_platform_and_fixed_external_names_fail_before_launch(owned_root, monkeypatch):
    monkeypatch.setattr(isolation, 'resources', lambda project: {'containers': [], 'networks': [], 'volumes': []})
    monkeypatch.setattr(isolation, 'docker', lambda *args: 'aarch64')
    with refusal('The selected platform must match the native Docker engine'):
        isolation.prepare(owned_root / 'fresh', 'workchord-rehearsal-safe', 'linux/amd64')
    assert list(owned_root.iterdir()) == []
    marker = {'owner': 'owned', 'project': 'workchord-rehearsal-safe', 'platform': 'linux/arm64'}
    with refusal('External resources cannot be adopted by a rehearsal'):
        isolation.ownership_override(marker, {'volumes': {'data': {'external': True}}})
    with refusal('A fixed container name would escape isolation'):
        isolation.ownership_override(marker, {'services': {'backend': {'container_name': 'workchord-server-backend'}}})
    result = isolation.ownership_override(marker, {'services': {'backend': {'build': {'context': '.'}}}, 'volumes': {'data': {}}, 'networks': {'app': {}}})
    assert result['services']['backend']['platform'] == 'linux/arm64'
    assert result['services']['backend']['build']['platforms'] == ['linux/arm64']
    assert result['volumes']['data']['name'] == 'workchord-rehearsal-safe_data'


def test_cleanup_removes_only_matching_identities_and_keeps_failure_evidence(tmp_path, monkeypatch):
    marker = {'owner': 'owned', 'project': 'workchord-rehearsal-safe', 'runtime_root': str(tmp_path.resolve()), 'platform': 'linux/arm64'}
    path = tmp_path / isolation.MARKER; path.write_text(json.dumps(marker)); path.chmod(0o600)
    inventory = {'containers': [{'id': 'owned-container', 'owner': 'owned'}, {'id': 'unrelated-container', 'owner': 'someone-else'}],
        'networks': [], 'volumes': [{'id': 'owned-volume', 'owner': 'owned'}]}
    monkeypatch.setattr(isolation, 'resources', lambda project: inventory)
    calls = []
    def remove(*args):
        calls.append(args)
        if args[-1] == 'owned-volume': raise subprocess.CalledProcessError(1, args)
        inventory['containers'] = [row for row in inventory['containers'] if row['id'] != args[-1]]
    monkeypatch.setattr(isolation, 'docker', remove)
    result = isolation.cleanup(tmp_path)
    assert ('rm', '-f', 'unrelated-container') not in calls
    assert result['unrelated_retained'] == [{'kind': 'containers', 'id': 'unrelated-container'}]
    assert result['failures'] == [{'kind': 'volumes', 'id': 'owned-volume', 'exit_code': 1}]
    assert (tmp_path / 'cleanup-results.json').is_file()
