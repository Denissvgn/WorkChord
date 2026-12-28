"""The frontend tests run in parts: every file exactly once, and a stop by a time limit says so."""

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import yaml

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[1]
sys.path.insert(0, str(SCRIPTS))
import run_disposable_checks as checks

PACKAGE = REPO / 'frontend/package.json'
REPORTER = SCRIPTS / 'vitest_progress_reporter.mjs'
FULL = ['src/a.test.ts', 'src/b.test.tsx', 'src/c.test.ts']
SHARDS = {1: ['src/a.test.ts'], 2: ['src/b.test.tsx'], 3: ['src/c.test.ts']}
# The files that the scripts run by pretest:run name, with Node's own test runner.
NODE_TESTS = ('src/navigation/legacyPaths.check.test.ts', 'src/navigation/scopeParams.check.test.ts',
              'scripts/check-query-feedback.test.mjs')


def fixture_repository(directory, files):
    """A repository root with only what the runner copies and checks."""
    root = Path(directory) / 'repo'
    for name in (*files, *NODE_TESTS):
        target = root / 'frontend' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('')
    shutil.copyfile(PACKAGE, root / 'frontend/package.json')
    return root


def option(argv, name):
    return next((item.partition('=')[2] for item in argv if str(item).startswith(name + '=')), None)


def junit_report(suites):
    """``suites`` maps a file to (tests, skipped), as vitest writes one suite per file."""
    body = ''.join(f'<testsuite name="{name}" tests="{tests}" failures="0" errors="0" skipped="{skipped}"/>'
                   for name, (tests, skipped) in suites.items())
    return f'<testsuites>{body}</testsuites>'


@contextlib.contextmanager
def runner(root, output, arguments, directory, environ=None):
    """Run main() against the fixture repository, away from the settings of a real CI job."""
    printed, summary = io.StringIO(), Path(directory) / 'summary.md'
    with patch.dict(os.environ, {'GITHUB_ACTIONS': 'true', 'GITHUB_STEP_SUMMARY': str(summary)}):
        os.environ.pop('WORKCHORD_CI_DEADLINE_EPOCH', None)
        os.environ.update(environ or {})
        # The run budget that the workflow asks for.
        command = ['checks', '--scope', 'frontend', *arguments, '--timeout-seconds', '900', '--output', str(output)]
        with patch.object(sys, 'argv', command), \
             patch.object(checks, 'ROOT', root), patch.object(checks, 'SHARED_FRONTEND_FILES', ()), \
             patch.object(checks, 'source_digest', return_value='unchanged'), \
             patch.object(subprocess, 'check_output', return_value='revision\n'), \
             contextlib.redirect_stdout(printed):
            result = SimpleNamespace()
            yield result
    result.printed = printed.getvalue()
    result.summary = summary.read_text() if summary.exists() else ''
    result.receipt = json.loads((output / 'receipt.json').read_text())
    part = output / 'part.json'
    result.part = json.loads(part.read_text()) if part.exists() else None


class Replaced(unittest.TestCase):
    """main() with RunReceipt.run replaced: it records each command and writes what vitest would write."""

    def run_part(self, *arguments, full=FULL, shards=SHARDS, suites=None, tree=(), seconds=None, used=0,
                 environ=None, times=None):
        calls = []

        def execute(run, label, argv, *, cwd, env, timeout, check=True):
            argv = [str(item) for item in argv]
            calls.append(SimpleNamespace(label=label, argv=argv, timeout=timeout, env=env))
            run.data['commands'].append({'label': label, 'argv': argv, 'status': 'passed', 'exit_code': 0,
                                         'duration_seconds': (seconds or {}).get(label, 1)})
            target, shard = option(argv, '--json'), option(argv, '--shard')
            index = int(shard.partition('/')[0]) if shard else None
            if target:
                names = full if index is None else shards[index]
                Path(target).write_text(json.dumps([{'file': str(Path(cwd) / name)} for name in names]))
            if label == 'frontend-tests':
                names = full if index is None else shards[index]
                ran = suites if suites is not None else {name: (2, 0) for name in names}
                Path(option(argv, '--outputFile')).write_text(junit_report(ran))
                Path(env['WORKCHORD_VITEST_PROGRESS']).write_text(''.join(
                    json.dumps({'event': event, 'file': name, 'state': state,
                                **({'seconds': (times or {}).get(name, 1)} if event == 'end' else {})}) + '\n'
                    for name in names for event, state in (('queued', 'queued'), ('end', 'passed'))))
                # Time that the run has spent so far; the budget itself stays.
                run.started -= used
                run.deadline -= used
            return 0

        with tempfile.TemporaryDirectory() as directory:
            root = fixture_repository(directory, [*full, *tree])
            output = Path(directory) / 'results'
            with patch.object(checks.RunReceipt, 'run', autospec=True, side_effect=execute), \
                 runner(root, output, arguments, directory, environ) as result:
                result.code = checks.main()
        result.calls = calls
        result.labels = [call.label for call in calls]
        return result

    def command(self, result, label):
        return next(call for call in result.calls if call.label == label)


class Parts(Replaced):
    def test_a_part_runs_its_third_and_its_one_other_step(self):
        result = self.run_part('--test-part', '2/3', '--also', 'build')
        self.assertEqual(result.code, 0, result.printed)
        self.assertEqual(result.labels, ['python-version', 'frontend-install', 'node-version', 'frontend-files',
                                         'frontend-files-1', 'frontend-files-2', 'frontend-files-3',
                                         'frontend-tests', 'frontend-build'])
        self.assertEqual(self.command(result, 'frontend-install').argv, ['npm', 'ci'])
        full = self.command(result, 'frontend-files').argv
        self.assertEqual(full[:5], ['npx', '--no-install', 'vitest', 'list', '--filesOnly'])
        self.assertIsNone(option(full, '--shard'))
        self.assertEqual([option(self.command(result, f'frontend-files-{k}').argv, '--shard') for k in (1, 2, 3)],
                         ['1/3', '2/3', '3/3'])
        tests = self.command(result, 'frontend-tests').argv
        self.assertEqual(tests[:7], ['npm', 'run', '--ignore-scripts', 'test:run', '--',
                                     '--shard=2/3', '--maxWorkers=2'])
        reporters = [item.partition('=')[2] for item in tests if item.startswith('--reporter=')]
        self.assertEqual([Path(name).name for name in reporters], ['default', REPORTER.name, 'junit'])
        self.assertEqual(Path(option(tests, '--outputFile')).name, 'frontend.xml')
        self.assertEqual(self.command(result, 'frontend-build').argv, ['npm', 'run', 'build'])
        self.assertEqual(result.part, {'part': 2, 'of': 3, 'also': 'build', 'files': ['src/b.test.tsx'],
                                       'tests': 2, 'skipped': 0})

    def test_the_other_two_jobs_are_lint_and_the_node_tests(self):
        for also, label, script in (('lint', 'frontend-lint', 'lint'),
                                    ('node-tests', 'frontend-node-tests', 'pretest:run')):
            result = self.run_part('--test-part', '1/3', '--also', also)
            self.assertEqual(result.code, 0, result.printed)
            self.assertEqual(result.labels[-2:], ['frontend-tests', label])
            self.assertEqual(self.command(result, label).argv, ['npm', 'run', script])

    def test_a_part_needs_its_other_step_and_a_real_number(self):
        for arguments in (['--test-part', '2/3'], ['--also', 'build'], ['--test-part', '4/3', '--also', 'lint'],
                          ['--test-part', '0/3', '--also', 'lint'], ['--test-part', '2', '--also', 'lint']):
            with self.subTest(arguments=arguments), contextlib.redirect_stderr(io.StringIO()) as errors:
                with self.assertRaises(SystemExit):
                    self.run_part(*arguments)
                self.assertIn('error:', errors.getvalue())

    def test_a_part_that_did_not_run_exactly_its_list_fails(self):
        for suites, name in (({'src/c.test.ts': (1, 0)}, 'src/b.test.tsx'),
                             ({'src/b.test.tsx': (1, 0), 'src/a.test.ts': (1, 0)}, 'src/a.test.ts')):
            with self.subTest(suites=list(suites)):
                result = self.run_part('--test-part', '2/3', '--also', 'build', suites=suites)
                self.assertEqual(result.code, 1)
                self.assertIn(name, ' '.join(result.receipt['artifact_errors']))
                self.assertIsNone(result.part)

    def test_a_file_whose_tests_are_all_skipped_counts_as_run(self):
        both = ['src/b.test.tsx', 'src/d.test.ts']
        result = self.run_part('--test-part', '2/3', '--also', 'build', full=[*FULL, 'src/d.test.ts'],
                               shards={**SHARDS, 2: both},
                               suites={'src/b.test.tsx': (2, 0), 'src/d.test.ts': (3, 3)})
        self.assertEqual(result.code, 0, result.printed)
        self.assertEqual(result.part['files'], both)
        self.assertEqual((result.part['tests'], result.part['skipped']), (5, 3))

    def test_a_new_test_file_that_no_runner_picks_up_fails_the_part(self):
        for name in ('src/navigation/new.check.test.ts', 'scripts/new.test.mjs', 'src/x.spec.ts'):
            with self.subTest(name=name):
                result = self.run_part('--test-part', '2/3', '--also', 'build', tree=[name])
                self.assertEqual(result.code, 1)
                self.assertIn(name, result.printed)
                self.assertIn(name, result.receipt['error'])
                self.assertNotIn('frontend-tests', result.labels)
                self.assertIsNone(result.part)
        # The files that pretest:run names are in the fixture tree of every run here.
        self.assertEqual(self.run_part('--test-part', '2/3', '--also', 'build').code, 0)

    def test_a_file_in_no_part_or_in_two_parts_fails_before_the_tests(self):
        cases = (('src/new.test.ts', [*FULL, 'src/new.test.ts'], SHARDS),
                 ('src/a.test.ts', FULL, {**SHARDS, 2: ['src/a.test.ts', 'src/b.test.tsx']}))
        for name, full, shards in cases:
            with self.subTest(name=name):
                result = self.run_part('--test-part', '2/3', '--also', 'build', full=full, shards=shards)
                self.assertEqual(result.code, 1)
                self.assertIn(name, result.printed)
                self.assertNotIn('frontend-tests', result.labels)
                self.assertNotIn('frontend-build', result.labels)
                self.assertIsNone(result.part)


class Warnings(Replaced):
    def warnings(self, result):
        return [line for line in result.printed.splitlines() if line.startswith('::warning')]

    def test_a_step_below_the_threshold_is_quiet(self):
        result = self.run_part('--test-part', '2/3', '--also', 'build', seconds={'frontend-tests': 323})
        self.assertEqual(self.warnings(result), [])

    def test_a_step_at_the_threshold_warns_once(self):
        for label, seconds, limit, also in (('frontend-tests', 324, 540, 'build'), ('frontend-lint', 180, 300, 'lint')):
            with self.subTest(label=label):
                result = self.run_part('--test-part', '2/3', '--also', also, seconds={label: seconds})
                self.assertEqual(result.code, 0)
                [line] = self.warnings(result)
                for text in (label, f'{seconds} s', f'{limit} s'):
                    self.assertIn(text, line)

    def test_the_run_budget_warns_and_says_when_the_job_deadline_cut_it(self):
        result = self.run_part('--test-part', '2/3', '--also', 'build', used=540)
        [line] = self.warnings(result)
        for text in ('run budget', '540 s', '900 s'):
            self.assertIn(text, line)
        self.assertNotIn('job deadline', line)

        deadline = str(time.time() + 500)
        result = self.run_part('--test-part', '2/3', '--also', 'build', used=300,
                               environ={'WORKCHORD_CI_DEADLINE_EPOCH': deadline})
        [line] = self.warnings(result)
        for text in ('run budget', '300 s', '500 s', 'job deadline had shortened'):
            self.assertIn(text, line)

    def test_the_job_summary_of_a_part_lists_its_slowest_files(self):
        both = ['src/a.test.ts', 'src/b.test.tsx']
        result = self.run_part('--test-part', '2/3', '--also', 'build', full=FULL, shards={**SHARDS, 1: [], 2: both},
                               times={'src/a.test.ts': 3, 'src/b.test.tsx': 40})
        self.assertLess(result.summary.index('src/b.test.tsx'), result.summary.index('src/a.test.ts'))
        self.assertIn('part 2/3', result.summary)


def fake_tools(directory, files, *, install=':', tests=':', build=':'):
    """Stand-ins for npm, npx and node on PATH; the shell parts are the commands of one step each."""
    tools = Path(directory) / 'bin'
    tools.mkdir()
    listed = ' '.join(files)
    scripts = {
        'node': 'echo v22.0.0',
        'npx': f'''for item in "$@"; do case "$item" in --json=*) out=${{item#--json=}};; esac; done
separator=''; printf '[' > "$out"
for name in {listed}; do printf '%s{{"file":"%s/%s"}}' "$separator" "$PWD" "$name" >> "$out"; separator=,; done
printf ']' >> "$out"''',
        'npm': f'''for item in "$@"; do case "$item" in --outputFile=*) report=${{item#--outputFile=}};; esac; done
case "$*" in
ci) {install} ;;
*test:run*) {tests} ;;
*build) {build} ;;
esac''',
    }
    for name, body in scripts.items():
        path = tools / name
        path.write_text(f'#!/bin/sh\n{body}\n')
        path.chmod(0o755)
    return tools


def progress(event, name, state):
    line = json.dumps({'event': event, 'file': name, 'state': state})
    return f"echo '{line}' >> \"$WORKCHORD_VITEST_PROGRESS\""


FOUR = ['src/passed.test.ts', 'src/failed.test.ts', 'src/running.test.ts', 'src/waiting.test.ts']
UNFINISHED = '\n'.join((
    progress('queued', 'src/passed.test.ts', 'queued'), progress('end', 'src/passed.test.ts', 'passed'),
    progress('queued', 'src/failed.test.ts', 'queued'), progress('end', 'src/failed.test.ts', 'failed'),
    progress('queued', 'src/running.test.ts', 'queued')))


def listed_under(text, heading):
    """The file names that follow a heading of the stop report, up to the next blank line or heading."""
    lines = text.splitlines()
    start = next(index for index, line in enumerate(lines) if line.lstrip('# ').startswith(heading))
    names = []
    for line in lines[start + 1:]:
        name = line.strip().strip('-` ')
        if not name.startswith('src/'):
            if names:
                break
            continue
        names.append(name)
    return names


class Stops(unittest.TestCase):
    """Real processes: the runner, its limits and its signals are not replaced."""

    def run_real(self, *, also='lint', files=FOUR, environ=None, limits=None, before=None, **steps):
        with tempfile.TemporaryDirectory() as directory:
            root = fixture_repository(directory, files)
            tools = fake_tools(directory, files, **steps)
            output = Path(directory) / 'results'
            environ = {'PATH': f"{tools}{os.pathsep}{os.environ['PATH']}", **(environ or {})}
            original = checks.RunReceipt.run

            def moved(run, label, *args, **kwargs):
                # Move the deadline instead of waiting for it.
                if label == before:
                    run.deadline = time.monotonic() + 3
                return original(run, label, *args, **kwargs)

            with patch.dict(checks.FRONTEND_LIMITS, limits or {}), \
                 patch.object(checks.RunReceipt, 'run', autospec=True, side_effect=moved), \
                 runner(root, output, ['--test-part', '1/1', '--also', also], directory, environ) as result:
                result.code = checks.main()
        result.errors = [line for line in result.printed.splitlines() if line.startswith('::error')]
        return result

    def assert_lists(self, text, *, running, waiting, failed):
        self.assertEqual(listed_under(text, 'Files running'), running)
        self.assertEqual(listed_under(text, 'Files not started'), waiting)
        self.assertEqual(listed_under(text, 'Files that had failed'), failed)
        self.assertNotIn('src/passed.test.ts', text.partition('Files running')[2])

    def test_a_stop_by_the_command_limit_names_it_and_the_unfinished_files(self):
        result = self.run_real(limits={'frontend-tests': 5}, tests=f'{UNFINISHED}\nsleep 60')
        self.assertEqual(result.code, 1)
        self.assertEqual(result.receipt['status'], 'timed_out')
        [error] = result.errors
        self.assertIn('frontend-tests', error)
        self.assertIn('command limit of 5 s', error)
        self.assertIn('command limit of 5 s', result.summary)
        for text in (result.printed, result.summary):
            self.assert_lists(text, running=['src/running.test.ts'],
                              waiting=['src/waiting.test.ts'], failed=['src/failed.test.ts'])
        self.assertEqual([line for line in result.printed.splitlines() if line.startswith('::warning')], [])

    def assert_budget_stop(self, result, step):
        self.assertEqual(result.receipt['status'], 'timed_out')
        [error] = result.errors
        self.assertRegex(error, r'run budget of \d+ s, set by the job deadline')
        self.assertIn(step, error)
        self.assertNotIn('command limit', error)
        self.assertEqual([line for line in result.printed.splitlines() if line.startswith('::warning')], [])

    def test_a_run_budget_that_ends_during_the_tests_lists_the_unfinished_files(self):
        result = self.run_real(before='frontend-tests', tests=f'{UNFINISHED}\nsleep 60')
        self.assert_budget_stop(result, 'during frontend-tests')
        self.assert_lists(result.summary, running=['src/running.test.ts'], waiting=['src/waiting.test.ts'],
                          failed=['src/failed.test.ts'])

    def test_a_run_budget_that_ends_after_the_tests_lists_no_unfinished_file(self):
        ended = '\n'.join(progress(event, name, state) for name in FOUR
                          for event, state in (('queued', 'queued'), ('end', 'passed')))
        suites = ''.join(f'<testsuite name="{name}" tests="1" failures="0" errors="0" skipped="0"/>' for name in FOUR)
        result = self.run_real(also='build', before='frontend-build', build='sleep 60',
                               tests=f"{ended}\nprintf '%s' '<testsuites>{suites}</testsuites>' > \"$report\"")
        self.assert_budget_stop(result, 'during frontend-build')
        self.assertIn('No file was unfinished', result.summary)
        self.assertNotIn('src/', result.summary.partition('No file was unfinished')[2])

    def test_a_run_budget_that_ends_before_the_tests_says_that_no_list_was_read(self):
        for label, result, step in (
                ('install', self.run_real(before='frontend-install', install='sleep 60'), 'during frontend-install'),
                ('stall', self.run_real(environ={'WORKCHORD_CI_DEADLINE_EPOCH': str(time.time())}),
                 'before the first step')):
            with self.subTest(label=label):
                self.assert_budget_stop(result, step)
                self.assertIn('list of test files was not yet read', result.summary)

    def test_a_cancelled_run_names_no_limit(self):
        result = self.run_real(tests=f'{UNFINISHED}\nkill -TERM "$PPID"\nsleep 60')
        self.assertEqual(result.receipt['status'], 'cancelled')
        self.assertEqual(result.errors, [])
        for text in (result.printed, result.summary):
            self.assertIn('cancelled', text)
            self.assertNotIn('limit of', text)
            self.assertNotIn('budget of', text)
            self.assertNotIn('Files running', text)

    def test_a_run_that_dies_without_a_report_lists_the_unfinished_files(self):
        result = self.run_real(tests=f'{UNFINISHED}\nkill -KILL $$')
        self.assertEqual(result.code, 1)
        self.assertEqual(result.receipt['status'], 'failed')
        [error] = result.errors
        self.assertIn('without a readable test report', error)
        self.assert_lists(result.summary, running=['src/running.test.ts'], waiting=['src/waiting.test.ts'],
                          failed=['src/failed.test.ts'])
        for text in (result.printed, result.summary):
            self.assertNotIn('limit of', text)
            self.assertNotIn('budget of', text)


class Reporter(unittest.TestCase):
    def test_each_line_is_written_before_the_call_returns(self):
        harness = f'''
import {{ readFileSync }} from 'node:fs';
import Reporter from {json.dumps(REPORTER.as_uri())};
const seen = [];
const read = () => seen.push(readFileSync(process.env.WORKCHORD_VITEST_PROGRESS, 'utf8'));
const file = (name, state) => ({{ relativeModuleId: name, state: () => state, diagnostic: () => ({{
    environmentSetupDuration: 100, prepareDuration: 200, collectDuration: 300, setupDuration: 400, duration: 500 }}) }});
const reporter = new Reporter();
reporter.onTestModuleQueued(file('src/one.test.ts', 'queued')); read();
reporter.onTestModuleEnd(file('src/one.test.ts', 'failed')); read();
reporter.onTestModuleQueued(file('src/two.test.ts', 'queued')); read();
process.stdout.write(JSON.stringify(seen));
'''
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'harness.mjs'
            path.write_text(harness)
            environ = {**os.environ, 'WORKCHORD_VITEST_PROGRESS': str(Path(directory) / 'progress.jsonl')}
            seen = json.loads(subprocess.run(['node', str(path)], env=environ, capture_output=True, text=True,
                                             check=True, timeout=30).stdout)
        lines = [[json.loads(line) for line in text.splitlines()] for text in seen]
        self.assertEqual([len(item) for item in lines], [1, 2, 3])
        self.assertEqual(lines[2], [
            {'event': 'queued', 'file': 'src/one.test.ts', 'state': 'queued'},
            {'event': 'end', 'file': 'src/one.test.ts', 'state': 'failed', 'seconds': 1.5},
            {'event': 'queued', 'file': 'src/two.test.ts', 'state': 'queued'}])


class WorkflowShape(Replaced):
    def setUp(self):
        self.jobs = yaml.safe_load((REPO / '.github/workflows/ci.yml').read_text())['jobs']
        self.job = self.jobs['frontend']

    def test_the_frontend_job_is_three_numbered_parts(self):
        job = self.job
        self.assertEqual(job['name'], 'Frontend checks (${{ matrix.part }} of 3)')
        self.assertEqual(job['strategy'], {'fail-fast': False, 'matrix': {'include': [
            {'part': 1, 'also': 'lint'}, {'part': 2, 'also': 'build'}, {'part': 3, 'also': 'node-tests'}]}})
        self.assertEqual(job['needs'], 'changes')
        self.assertEqual(job['if'], "needs.changes.outputs.docs_only != 'true'")
        self.assertNotIn('outputs', job)
        [run] = [step['run'] for step in job['steps'] if 'run_disposable_checks.py' in step.get('run', '')]
        self.assertIn('--test-part ${{ matrix.part }}/3 --also ${{ matrix.also }}', run)
        self.assertIn('WORKCHORD_CI_DEADLINE_EPOCH', job['steps'][0]['run'])
        [upload] = [step for step in job['steps'] if 'upload-artifact' in step.get('uses', '')]
        self.assertEqual(upload['if'], 'always()')
        self.assertEqual(upload['with']['name'], 'frontend-part-${{ matrix.part }}-${{ github.sha }}')
        self.assertNotIn('frontend_parts', self.jobs)
        self.assertNotIn('Frontend checks', [item.get('name') for item in self.jobs.values()])

    def test_no_limit_is_longer_than_before(self):
        self.assertEqual(checks.FRONTEND_LIMITS, {
            'frontend-install': 300, 'frontend-files': 60, 'frontend-tests': 540,
            'frontend-node-tests': 120, 'frontend-lint': 300, 'frontend-build': 300})
        self.assertEqual(self.job['timeout-minutes'], 20)
        self.assertEqual(len(self.job['strategy']['matrix']['include']), 3)
        [run] = [step['run'] for step in self.job['steps'] if 'run_disposable_checks.py' in step.get('run', '')]
        self.assertIn('--timeout-seconds 900', run)
        self.assertEqual(self.job['steps'][0]['env']['JOB_BUDGET_MINUTES'], '20')
        for also in ('lint', 'build', 'node-tests'):
            result = self.run_part('--test-part', '1/3', '--also', also)
            for call in result.calls:
                if call.label.startswith('frontend-'):
                    label = call.label.rstrip('123').rstrip('-')
                    self.assertEqual(call.timeout, checks.FRONTEND_LIMITS[label], call.label)


if __name__ == '__main__':
    unittest.main()
