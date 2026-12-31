"""Native orchestration preserves isolation, real result requirements and cleanup."""

import json
import os
from pathlib import Path
import shutil
import socket
from types import SimpleNamespace
import subprocess
import sys
import tempfile
import unittest
import venv
import xml.etree.ElementTree as ET
from unittest.mock import Mock, patch

import yaml

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[1]
sys.path.insert(0, str(SCRIPTS))
import postgres_runtime
import run_android_checks as android
import run_disposable_checks as checks

SHARED_FRONTEND_FILES = checks.SHARED_FRONTEND_FILES


class WorkflowContracts(unittest.TestCase):
    def test_package_installers_prepare_bounded_signed_apt_sources_first(self):
        action = yaml.safe_load((REPO / '.github/actions/native-postgres/action.yml').read_text())
        script = action['runs']['steps'][0]['run']
        self.assertLess(script.index('sudo python3 scripts/ci/apt_runtime.py'), script.index('sudo apt-get update'))
        client = yaml.safe_load((REPO / '.github/workflows/client-baseline.yml').read_text())
        script = next(step['run'] for step in client['jobs']['delivery']['steps']
                      if step.get('name') == 'Install backend and browser dependencies')
        self.assertLess(script.index('sudo python3 scripts/ci/apt_runtime.py'), script.index('install-deps chromium'))

    def test_android_cleartext_is_restricted_to_debug_loopback_hosts(self):
        root = REPO / 'android-companion/app/src'
        main = ET.parse(root / 'main/res/xml/network_security_config.xml').getroot()
        self.assertEqual(main.find('base-config').attrib['cleartextTrafficPermitted'], 'false')
        self.assertEqual(main.findall('domain-config'), [])
        debug = ET.parse(root / 'debug/res/xml/network_security_config.xml').getroot()
        self.assertEqual(debug.find('base-config').attrib['cleartextTrafficPermitted'], 'false')
        self.assertEqual({domain.text for domain in debug.findall('domain-config/domain')}, {'10.0.2.2', '127.0.0.1', 'localhost'})
        self.assertTrue(all(domain.attrib['includeSubdomains'] == 'false' for domain in debug.findall('domain-config/domain')))

    def test_automatic_workflows_do_not_pull_or_build_images(self):
        for path in (REPO / '.github/workflows').glob('*.yml'):
            document = yaml.safe_load(path.read_text())
            triggers = document.get('on', document.get(True, {}))
            if not any(name in triggers for name in ('pull_request', 'push', 'pull_request_target', 'workflow_call')):
                continue
            for job in document['jobs'].values():
                self.assertNotIn('services', job, str(path))
                self.assertNotIn('container', job, str(path))
                for step in job.get('steps', []):
                    self.assertFalse(step.get('uses', '').startswith('docker://'))
                    script = step.get('run', '')
                    self.assertNotIn('accept_self_hosted.sh', script)
                    self.assertNotRegex(script, r'docker\s+(?:build|pull|run|create)\b')
        action = yaml.safe_load((REPO / '.github/actions/native-postgres/action.yml').read_text())
        self.assertEqual(action['runs']['using'], 'composite')
        self.assertTrue(all('docker' not in step.get('run', '') for step in action['runs']['steps']))

    def test_deployment_acceptance_remains_explicit_and_checks_twice(self):
        document = yaml.safe_load((REPO / '.github/workflows/deployment-acceptance.yml').read_text())
        self.assertEqual(set(document.get('on', document.get(True))), {'workflow_dispatch'})
        steps = document['jobs']['server-acceptance']['steps']
        self.assertEqual(sum(step.get('run', '').count('./scripts/server/accept_self_hosted.sh') for step in steps), 2)
        self.assertTrue(any(step.get('if') == 'always()' and 'down' in step.get('run', '') for step in steps))

    def test_all_workflow_and_composite_scripts_parse_as_bash(self):
        paths = list((REPO / '.github/workflows').glob('*.yml')) + list((REPO / '.github/actions').glob('*/action.yml'))
        for path in paths:
            document = yaml.safe_load(path.read_text())
            groups = document.get('jobs', {'composite': document.get('runs', {})}).values()
            for group in groups:
                for step in group.get('steps', []):
                    script = step.get('run')
                    if script:
                        result = subprocess.run(['bash', '-n'], input=script, text=True, capture_output=True)
                        self.assertEqual(result.returncode, 0, f'{path}: {result.stderr}')

    def test_workflow_split_and_required_gate_cover_every_job(self):
        workflow = yaml.safe_load((REPO / '.github/workflows/ci.yml').read_text())
        jobs = workflow['jobs']
        gate = jobs['build']
        self.assertEqual(set(gate['needs']), set(jobs) - {'build'})
        self.assertEqual(gate['if'], 'always()')
        for scope in ("sqlite", "postgresql"):
            shards = jobs[scope + "_shards"]
            self.assertEqual([(row["scope"], row["shard"]) for row in shards["strategy"]["matrix"]["include"]],
                             [(scope, "heavy"), (scope, "rest")])
            self.assertFalse(shards["strategy"]["fail-fast"])
            self.assertEqual(jobs[scope]["needs"], ["changes", scope + "_shards"])
            gate_script = jobs[scope]["steps"][0]["run"]
            for result, heavy, rest, expected in (("success", "a"*64, "a"*64, 0),
                                                  ("success", "a"*64, "b"*64, 1),
                                                  ("success", "", "", 1), ("failure", "a"*64, "a"*64, 1)):
                self.assertEqual(subprocess.run(["bash", "-c", gate_script],
                                 env={**os.environ, "SHARDS": result, "HEAVY": heavy, "REST": rest}).returncode, expected)
        client = yaml.safe_load((REPO / '.github/workflows/client-baseline.yml').read_text())
        self.assertEqual(set(client.get('on', client.get(True))), {'workflow_call', 'workflow_dispatch'})
        delivery = client['jobs']['delivery']
        self.assertFalse(delivery['strategy']['fail-fast'])
        self.assertEqual({item['access'] for item in delivery['strategy']['matrix']['include']}, {'managed', 'trusted-local'})
        script = next(step['run'] for step in delivery['steps'] if step.get('name') == 'Run the pinned native runtimes')
        self.assertIn('--browser-only', script)
        self.assertNotIn('--full-backend', script)
        self.assertFalse(any('native-postgres' in step.get('uses', '') for step in delivery['steps']))
        # Android checks are deferred: automatic CI skips them; they run only on a manual dispatch.
        self.assertEqual(client['jobs']['android']['if'], "github.event_name == 'workflow_dispatch' && inputs.android_checks")
        self.assertFalse(client['on' if 'on' in client else True]['workflow_dispatch']['inputs']['android_checks']['default'])
        command = gate['steps'][0]['run']
        def evaluate(values):
            return subprocess.run(['bash', '-e', '-c', command], env={**os.environ, 'CHECK_RESULTS': json.dumps(values)}, capture_output=True).returncode
        full_jobs = {'packaging', 'sqlite_shards', 'postgresql_shards', 'sqlite', 'postgresql', 'frontend', 'clients'}
        self.assertEqual(set(gate['needs']), full_jobs | {'changes', 'docs'})
        for job in full_jobs:
            prefix = "always() && " if job in ("sqlite", "postgresql") else ""
            self.assertEqual(jobs[job]['if'], prefix + "needs.changes.outputs.docs_only != 'true'")
        self.assertEqual(jobs['docs']['if'], "needs.changes.outputs.docs_only == 'true'")
        def scope(docs_only):
            return {'result': 'success', 'outputs': {'docs_only': 'true' if docs_only else 'false'}}
        full = {'changes': scope(False), 'docs': {'result': 'skipped'}, **{name: {'result': 'success'} for name in full_jobs}}
        docs = {'changes': scope(True), 'docs': {'result': 'success'}, **{name: {'result': 'skipped'} for name in full_jobs}}
        self.assertEqual(evaluate(full), 0)
        self.assertEqual(evaluate(docs), 0)
        for name in full_jobs:
            for status in ('failure', 'cancelled', 'skipped'):
                with self.subTest(mode='full', name=name, status=status):
                    self.assertNotEqual(evaluate({**full, name: {'result': status}}), 0)
            with self.subTest(mode='docs', name=name, status='success'):
                self.assertNotEqual(evaluate({**docs, name: {'result': 'success'}}), 0)
        for status in ('failure', 'cancelled', 'skipped'):
            with self.subTest(mode='docs', name='docs', status=status):
                self.assertNotEqual(evaluate({**docs, 'docs': {'result': status}}), 0)
        with self.subTest(mode='full', name='docs', status='success'):
            self.assertNotEqual(evaluate({**full, 'docs': {'result': 'success'}}), 0)
        for status in ('failure', 'cancelled', 'skipped'):
            with self.subTest(name='changes', status=status):
                self.assertNotEqual(evaluate({**full, 'changes': {'result': status, 'outputs': {}}}), 0)
        self.assertNotEqual(evaluate({}), 0)

    def test_scope_job_reads_actions_and_names_match_the_classifier(self):
        sys.path.insert(0, str(REPO / 'scripts/ci'))
        import classify_change_scope as classifier
        jobs = yaml.safe_load((REPO / '.github/workflows/ci.yml').read_text())['jobs']
        self.assertEqual(jobs['changes']['permissions'], {'contents': 'read', 'actions': 'read'})
        self.assertEqual(yaml.safe_load((REPO / '.github/workflows/ci.yml').read_text())['permissions'], {'contents': 'read'})
        self.assertEqual(jobs['build']['name'], classifier.GATE_JOB)
        self.assertEqual(jobs['packaging']['name'], classifier.FULL_JOB)
        self.assertEqual(jobs['docs']['name'], classifier.DOCS_JOB)
        env = next(step for step in jobs['changes']['steps'] if step.get('id') == 'scope')['env']
        self.assertEqual(env['GITHUB_TOKEN'], '${{ github.token }}')
        self.assertEqual(env['GITHUB_WORKFLOW_REF'], '${{ github.workflow_ref }}')
        self.assertEqual(env['BASE_SHA'], '${{ github.event.pull_request.base.sha || github.event.before }}')

    def test_runs_outside_pull_requests_wait_and_are_never_replaced(self):
        # Each commit of main keeps its own run. With one waiting place, the next push would
        # cancel the waiting run; GitHub rejects a long queue together with cancel-in-progress.
        workflow = yaml.safe_load((REPO / '.github/workflows/ci.yml').read_text())
        self.assertEqual(workflow['concurrency'].get('queue'),
                         "${{ github.event_name == 'pull_request' && 'single' || 'max' }}")

    def test_only_pull_request_runs_are_cancelled_by_newer_runs(self):
        # A newer push to main must not cancel a full run of an earlier push;
        # otherwise a documentation-only push could leave code unverified on main.
        for name in ('ci.yml', 'client-baseline.yml'):
            workflow = yaml.safe_load((REPO / '.github/workflows' / name).read_text())
            self.assertEqual(
                workflow['concurrency']['cancel-in-progress'],
                "${{ github.event_name == 'pull_request' }}",
                name,
            )

    def test_runners_reserve_time_before_toolchain_setup(self):
        ci = yaml.safe_load((REPO / '.github/workflows/ci.yml').read_text())['jobs']
        client = yaml.safe_load((REPO / '.github/workflows/client-baseline.yml').read_text())['jobs']
        for job in [ci['sqlite_shards'], ci['postgresql_shards'], ci['frontend'], client['delivery'], client['android']]:
            self.assertIn('WORKCHORD_CI_DEADLINE_EPOCH', job['steps'][0]['run'])
            self.assertIn('- 180', job['steps'][0]['run'])
            self.assertTrue(any(step.get('if') == 'always()' and 'upload-artifact' in step.get('uses', '') for step in job['steps']))


class NativeChecks(unittest.TestCase):
    def test_connection_parameters_cannot_override_the_loopback_host(self):
        for url in ('postgresql://fixture@127.0.0.1/postgres?host=remote.example',
                    'postgresql://fixture@localhost/production', 'https://localhost/postgres'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                checks.validate_admin_url(url)
        checks.validate_admin_url('postgresql+psycopg://fixture@127.0.0.1:55432/postgres')

    def test_port_preflight_rejects_listeners_but_accepts_closed_connections(self):
        with socket.socket() as server, socket.socket() as client:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(('127.0.0.1', 0))
            port = server.getsockname()[1]
            server.listen()
            with self.assertRaises(OSError):
                checks.require_free_browser_ports((port,))
            client.connect(('127.0.0.1', port))
            connection, _ = server.accept()
            connection.close()
            self.assertEqual(client.recv(1), b'')
        checks.require_free_browser_ports((port,))

    def test_incomplete_browser_evidence_cannot_pass(self):
        for managed, payload in [(True, {'status': 'passed', 'steps': ['one']}),
                                 (False, {'status': 'passed', 'reloadVerified': True})]:
            with self.subTest(managed=managed), tempfile.TemporaryDirectory() as directory:
                output = Path(directory)
                name = 'managed-browser.json' if managed else 'browser.json'
                (output / name).write_text(json.dumps(payload))
                run = SimpleNamespace(output=output, data={})
                checks.validate_results(run, ['browser'], managed)
                self.assertTrue(run.data['artifact_errors'])

    def test_application_secrets_are_not_inherited(self):
        with patch.dict(os.environ, {'PATH': '/tools', 'HOME': '/user', 'DATABASE_URL': 'production',
            'OIDC_CLIENT_SECRET': 'private', 'VITE_PRIVATE_KEY': 'private',
            'POSTGRES_ADMIN_URL': 'postgresql://fixture@localhost/postgres'}, clear=True):
            environment = checks.runtime_environment()
        self.assertNotIn('DATABASE_URL', environment)
        self.assertNotIn('OIDC_CLIENT_SECRET', environment)
        self.assertNotIn('VITE_PRIVATE_KEY', environment)
        self.assertEqual(environment['HOME'], '/user')
        self.assertIn('localhost', environment['NO_PROXY'])

    def test_browser_worker_uses_harness_interpreter_outside_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            environment = root / 'isolated python'
            venv.EnvBuilder(with_pip=False).create(environment)
            python = str(environment / 'bin/python')
            worker = root / 'app/cli/worker.py'
            worker.parent.mkdir(parents=True)
            worker.write_text('import json, os, sys\nprint(json.dumps({"prefix": sys.prefix, '
                              '"args": sys.argv[1:], "role": os.environ["DATABASE_PROCESS_ROLE"]}))\n')
            # A PATH lookup must fail even though the explicit interpreter works.
            poison = root / 'path'
            poison.mkdir()
            (poison / 'python').write_text('#!/bin/sh\nexit 87\n')
            (poison / 'python').chmod(0o755)
            helper = (SCRIPTS / 'browser_worker.mjs').as_uri()
            command = [shutil.which('node'), '--input-type=module', '-e',
                       f'import {{ dispatchInbox }} from {json.dumps(helper)}; '
                       'process.stdout.write((await dispatchInbox()).stdout);']
            def dispatch(runner, label, argv, **kwargs):
                if label != 'browser':
                    return 0
                self.assertTrue((Path(kwargs['cwd']) / 'browser_worker.mjs').is_file())
                env = {**kwargs['env'], 'PATH': str(poison), 'PYTHONPATH': str(root)}
                self.assertEqual(env['WORKCHORD_BROWSER_PYTHON'], python)
                result = subprocess.run(command, env=env, text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), {
                    'prefix': str(environment), 'args': ['--once'], 'role': 'delivery_worker'})
                for override, message in [({'WORKCHORD_BROWSER_PYTHON': ''}, 'absolute Python'),
                                          ({'WORKCHORD_BROWSER_PYTHON': 'python'}, 'absolute Python'),
                                          ({'WORKCHORD_FIXTURE_NONCE': ''}, 'owned disposable'),
                                          ({'DATABASE_URL': 'sqlite+aiosqlite:///production.db'}, 'owned disposable')]:
                    rejected = subprocess.run(command, env={**env, **override}, text=True, capture_output=True, timeout=10)
                    self.assertNotEqual(rejected.returncode, 0)
                    self.assertIn(message, rejected.stderr)
                (runner.output / 'managed-browser.json').write_text(json.dumps({
                    'status': 'passed', 'steps': ['worker dispatched'], 'pageErrors': []}))
                return 0
            with patch.object(sys, 'executable', python), \
                 patch.object(sys, 'argv', ['checks', '--browser-only', '--managed-browser', '--output', str(root / 'results')]), \
                 patch.object(checks, 'source_digest', return_value='unchanged'), \
                 patch.object(checks.RunReceipt, 'run', autospec=True, side_effect=dispatch), \
                 patch.object(checks.RunReceipt, 'start'), patch.object(checks, 'require_free_browser_ports'):
                code = checks.main()
                self.assertEqual(code, 0, (root / 'results/receipt.json').read_text())

    def run_backend(self, *, write_results, remote=False, scope=None):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'results'
            calls = []
            def execute(runner, label, argv, **kwargs):
                calls.append(argv)
                runner.data['commands'].append({'label': label, 'status': 'passed', 'exit_code': 0})
                self.assertNotIn('docker', argv)
                if write_results:
                    for value in argv:
                        if str(value).startswith('--junitxml='):
                            Path(str(value).partition('=')[2]).write_text('<testsuite tests="3" failures="0" errors="0" skipped="0"/>')
                    if label == 'frontend-tests':
                        self.frontend_workspace = {
                            path: (Path(kwargs['cwd']).parent / path).is_file() for path in SHARED_FRONTEND_FILES}
                        (output / 'frontend.xml').write_text('<testsuite tests="3" failures="0" errors="0" skipped="0"/>')
                    if label == 'browser':
                        (output / 'browser.json').write_text(json.dumps({'status': 'passed', 'reloadVerified': True, 'writeStatus': 201, 'independentReadStatus': 200}))
                return 0
            # The runner's warnings and errors of these made-up runs stay off the CI job that runs the tests.
            environment = {'POSTGRES_ADMIN_URL': 'postgresql://fixture@' + ('remote.example' if remote else '127.0.0.1') + '/postgres',
                           'GITHUB_ACTIONS': '', 'GITHUB_STEP_SUMMARY': ''}
            with patch.dict(os.environ, environment), patch.object(sys, 'argv', ['checks', *(['--scope', scope] if scope else ['--backend-only']), '--output', str(output)]), \
                 patch.object(checks, 'source_digest', return_value='unchanged'), \
                 patch.object(subprocess, 'check_output', return_value='revision\n'), \
                 patch.object(checks.RunReceipt, 'run', autospec=True, side_effect=execute), \
                 patch.object(checks.RunReceipt, 'start'), patch.object(checks, 'require_free_browser_ports'):
                result = checks.main()
            self.part_written = (output / 'part.json').exists()
            return result, json.loads((output / 'receipt.json').read_text()), calls

    def test_empty_results_cannot_be_reported_as_success(self):
        code, receipt, _ = self.run_backend(write_results=False)
        self.assertEqual(code, 1)
        self.assertEqual(receipt['status'], 'failed')
        self.assertEqual(len(receipt['artifact_errors']), 2)

    def test_both_database_results_are_required_and_recorded(self):
        code, receipt, calls = self.run_backend(write_results=True)
        self.assertEqual(code, 0)
        self.assertEqual(set(receipt['junit']), {'sqlite.xml', 'postgresql.xml'})
        self.assertEqual(receipt['environment'], 'native-processes')
        self.assertEqual(len([argv for argv in calls if 'pytest' in argv]), 2)

    def test_remote_database_is_rejected_before_any_command(self):
        code, receipt, calls = self.run_backend(write_results=True, remote=True)
        self.assertEqual(code, 1)
        self.assertIn('loopback', receipt['error'])
        self.assertEqual(calls, [])


    def test_sqlite_scope_needs_no_postgresql_server(self):
        code, receipt, calls = self.run_backend(write_results=True, remote=True, scope='sqlite')
        self.assertEqual(code, 0)
        self.assertEqual(receipt['checks'], ['sqlite'])
        self.assertEqual(set(receipt['junit']), {'sqlite.xml'})
        self.assertEqual(len([argv for argv in calls if 'pytest' in argv]), 1)

    def test_frontend_scope_does_not_run_backend_checks(self):
        code, receipt, calls = self.run_backend(write_results=True, remote=True, scope='frontend')
        self.assertEqual(code, 0)
        self.assertEqual(set(receipt['junit']), {'frontend.xml'})
        self.assertTrue(any('test:run' in argv and '--maxWorkers=2' in argv for argv in calls))
        self.assertFalse(any('pytest' in argv for argv in calls))

    def test_an_unsplit_frontend_run_runs_every_test_and_step_once(self):
        code, _, calls = self.run_backend(write_results=True, remote=True, scope='frontend')
        self.assertEqual(code, 0)
        calls = [[str(item) for item in argv] for argv in calls]
        [tests] = [argv for argv in calls if 'test:run' in argv]
        # npm runs the hooks of the script, so the tests of Node's own runner run before vitest.
        self.assertEqual(tests[:4], ['npm', 'run', 'test:run', '--'])
        self.assertFalse(any(item == '--ignore-scripts' or item.startswith('--shard') for item in tests))
        self.assertTrue(any(item.endswith('vitest_progress_reporter.mjs') for item in tests))
        self.assertIn(['npm', 'run', 'lint'], calls)
        self.assertIn(['npm', 'run', 'build'], calls)
        [listing] = [argv for argv in calls if '--filesOnly' in argv]
        self.assertFalse(any(item.startswith('--shard') for item in listing))
        self.assertFalse(self.part_written)

        code, receipt, _ = self.run_backend(write_results=False, remote=True, scope='frontend')
        self.assertEqual(code, 1)
        self.assertIn('frontend.xml', ' '.join(receipt['artifact_errors']))

    def test_frontend_workspace_holds_the_shared_files_tests_read(self):
        code, _, _ = self.run_backend(write_results=True, remote=True, scope='frontend')
        self.assertEqual(code, 0)
        self.assertEqual({path for path, present in self.frontend_workspace.items() if not present}, set())

    def test_browser_scope_does_not_repeat_unit_suites(self):
        code, receipt, calls = self.run_backend(write_results=True, remote=True, scope='browser')
        self.assertEqual(code, 0)
        self.assertEqual(receipt['junit'], {})
        self.assertEqual(receipt['browser_report'], 'browser.json')
        self.assertFalse(any('pytest' in argv or 'test:run' in argv or 'lint' in argv or 'build' in argv for argv in calls))
        code, receipt, _ = self.run_backend(write_results=False, scope='browser')
        self.assertEqual(code, 1)
        self.assertIn('browser.json', receipt['artifact_errors'][0])


class PostgresOwnership(unittest.TestCase):
    def test_unowned_cluster_cannot_be_stopped(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(subprocess, 'run') as run:
            with patch.object(sys, 'argv', ['pg', 'stop', '--data-dir', directory, '--bin-dir', '/tools']), self.assertRaises(SystemExit):
                postgres_runtime.main()
            run.assert_not_called()

    def test_start_uses_builtin_locale_and_removes_password_file(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / 'new cluster'
            calls = []
            def execute(argv, **kwargs):
                calls.append(argv)
                if Path(argv[0]).name == 'initdb':
                    data.mkdir()
                    password = Path(next(value.split('=', 1)[1] for value in argv if value.startswith('--pwfile=')))
                    self.assertEqual(password.stat().st_mode & 0o777, 0o600)
                    self.assertEqual(password.read_text(), 'fixture-only\n')
                return subprocess.CompletedProcess(argv, 0)
            with patch.dict(os.environ, {'WORKCHORD_CI_POSTGRES_PASSWORD': 'fixture-only'}), \
                 patch.object(sys, 'argv', ['pg', 'start', '--data-dir', str(data), '--bin-dir', '/tools']), \
                 patch.object(subprocess, 'check_output', return_value='postgres (PostgreSQL) 18.4 (Ubuntu package)'), \
                 patch.object(subprocess, 'run', side_effect=execute):
                self.assertEqual(postgres_runtime.main(), 0)
            self.assertIn('--locale-provider=builtin', calls[0])
            self.assertIn('--builtin-locale=PG_UNICODE_FAST', calls[0])
            self.assertIn(postgres_runtime.DISPOSABLE_SETTINGS, calls[1][calls[1].index('-o') + 1])
            self.assertTrue((data / postgres_runtime.MARKER).is_file())
            self.assertEqual(list(Path(directory).glob('workchord-pg-password-*')), [])


class AndroidArtifacts(unittest.TestCase):
    def check_run(self, *, results=True, apk=True, gradle_code=0, skip_release=False):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / 'android-companion'
            wrapper = project / 'gradle/wrapper'
            wrapper.mkdir(parents=True)
            shutil.copyfile(REPO / 'android-companion/gradle/wrapper/gradle-wrapper.jar', wrapper / 'gradle-wrapper.jar')
            (project / 'gradlew').write_text('fixture wrapper')
            sdk = root / 'sdk'
            (sdk / 'platforms/android-34').mkdir(parents=True)
            (sdk / 'platforms/android-34/android.jar').write_bytes(b'fixture')
            (sdk / 'build-tools/34.0.0').mkdir(parents=True)
            output = root / 'results'
            def execute(runner, label, argv, **kwargs):
                runner.data['commands'].append({'label': label, 'status': 'failed' if label == 'gradle' and gradle_code else 'passed', 'exit_code': gradle_code if label == 'gradle' else 0})
                if label == 'java-version':
                    (output / 'java-version.log').write_text('openjdk version "17.0.16"')
                    return 0
                self.assertNotIn('docker', argv)
                self.assertIn('testDebugUnitTest', argv)
                self.assertIn('testReleaseUnitTest', argv)
                self.assertIn('assembleDebug', argv)
                cwd = Path(kwargs['cwd'])
                if results:
                    for variant in ('Debug', 'Release'):
                        xml = cwd / f'app/build/test-results/test{variant}UnitTest/TEST-fixture.xml'
                        xml.parent.mkdir(parents=True)
                        skipped = int(skip_release and variant == 'Release')
                        xml.write_text(f'<testsuite tests="1" failures="0" errors="0" skipped="{skipped}"/>')
                if apk:
                    artifact = cwd / 'app/build/outputs/apk/debug/app-debug.apk'
                    artifact.parent.mkdir(parents=True)
                    artifact.write_bytes(b'fixture apk')
                return gradle_code
            def stdout(argv, **kwargs):
                return 'openjdk version "17.0.16"\n' if '-version' in argv else 'revision\n'
            with patch.dict(os.environ, {'ANDROID_HOME': str(sdk)}), patch.object(android, 'ROOT', root), \
                 patch.object(android, 'source_digest', return_value='unchanged'), \
                 patch.object(sys, 'argv', ['android', '--output', str(output)]), \
                 patch.object(android.RunReceipt, 'run', autospec=True, side_effect=execute), patch.object(subprocess, 'check_output', side_effect=stdout):
                code = android.main()
            return code, json.loads((output / 'receipt.json').read_text())

    def test_native_gradle_keeps_results_and_apk(self):
        code, receipt = self.check_run()
        self.assertEqual(code, 0)
        self.assertEqual(receipt['junit']['tests'], 2)
        self.assertFalse(receipt['integration_coverage'])
        self.assertIn('apk/app-debug.apk', receipt['artifacts'])

    def test_missing_outputs_and_failed_gradle_do_not_pass(self):
        for options in ({'results': False}, {'apk': False}, {'gradle_code': 1}, {'skip_release': True}):
            with self.subTest(options=options):
                code, receipt = self.check_run(**options)
                self.assertEqual(code, 1)
                self.assertEqual(receipt['status'], 'failed')


class ReleaseQualificationContracts(unittest.TestCase):
    def test_qualification_flags_are_explicit_and_paired(self):
        for arguments in (['--release-qualification'], ['--qualification-inputs', '/tmp/input.json']):
            with patch.object(sys, 'argv', ['android', *arguments]), self.assertRaises(SystemExit) as error:
                android.main()
            self.assertEqual(error.exception.code, 2)

    def test_required_case_parser_rejects_skips_failures_and_missing_cases(self):
        from android_qualification import executed_case
        name, method = 'com.workchord.android.LiveCompanionTest', 'requiredScenario'
        def result(end):
            return f'INSTRUMENTATION_STATUS: class={name}\nINSTRUMENTATION_STATUS: test={method}\nINSTRUMENTATION_STATUS_CODE: 1\nINSTRUMENTATION_STATUS: class={name}\nINSTRUMENTATION_STATUS: test={method}\nINSTRUMENTATION_STATUS_CODE: {end}\nINSTRUMENTATION_CODE: -1\n'
        self.assertEqual(executed_case(result(0), name, method), {'classname': name, 'name': method})
        for stream in [result(-1), result(-2), result(-3), result(-4), result(0).replace(method, 'other'), 'INSTRUMENTATION_CODE: -1\n', result(0).replace('INSTRUMENTATION_CODE: -1', 'INSTRUMENTATION_CODE: 0')]:
            with self.subTest(stream=stream), self.assertRaises(ValueError):
                executed_case(stream, name, method)

    def test_release_manifest_forbids_cleartext_backup_and_debug(self):
        from android_qualification import manifest_flags
        secure = '\n'.join(f'android:{name}(0x123)=(type 0x12)0x0' for name in ('allowBackup','usesCleartextTraffic','debuggable'))
        self.assertFalse(any(manifest_flags(secure).values()))
        for name in ('allowBackup','usesCleartextTraffic','debuggable'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                manifest_flags(secure.replace(f'android:{name}(0x123)=(type 0x12)0x0', f'android:{name}(0x123)=(type 0x12)0xffffffff'))
        with self.assertRaises(ValueError): manifest_flags('')

    def test_inventory_contains_every_declared_live_and_storage_scenario(self):
        from android_qualification import required_cases
        cases = required_cases(REPO/'android-companion')
        self.assertEqual(len(cases), len(set(cases)))
        names = {method for _,method in cases}
        self.assertTrue({'browserApprovalCanonicalEvidenceConflictAndReadRecovery',
            'reopenedProcessRestoresAuthorizedDraftAndRevocationClearsPrivateView',
            'networkInterruptionLocksCurrentWorkAndRecoversLocalInputs',
            'actualWebEditorAndNativeDraftProduceRecoverableConflict',
            'exactReleaseConfigurationRejectsCleartextAndNetworkLogging'}.issubset(names))

    def test_unowned_or_production_inputs_cannot_reach_device_operations(self):
        from android_qualification import load_inputs
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'input.json'
            for data in [{}, {'schema_version':1,'owner_nonce':'a'*32,'device_serial':'physical-device'},
                         {'schema_version':1,'owner_nonce':'a'*32,'device_serial':'emulator-5554','signing_mode':'production'}]:
                path.write_text(json.dumps(data))
                with patch.dict(os.environ, {'WORKCHORD_ANDROID_QUALIFICATION_OWNER':'a'*32}), self.assertRaises(ValueError), patch.object(subprocess,'check_output') as device:
                    load_inputs(path,'b'*64,'c'*40)
                device.assert_not_called()


if __name__ == '__main__':
    unittest.main()
