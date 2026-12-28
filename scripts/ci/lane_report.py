"""Report how much of its time limit a CI lane used and where the time went.

The report never changes a result: it warns early, so that a lane is made faster
before it starts to time out, and it says what a stopped frontend run had not finished.
"""

from collections import defaultdict
import json
import os
from pathlib import Path
import re
import time
import xml.etree.ElementTree as ET


WARN_FRACTION = 0.6
SLOWEST_FILES = 10


def file_times(junit):
    """Return (seconds, tests, file) rows from a JUnit report, slowest first."""
    totals = defaultdict(lambda: [0.0, 0])
    for case in ET.parse(junit).getroot().iter('testcase'):
        # A test class adds its own name after the module path.
        name = '.'.join(part for part in case.get('classname', '').split('.') if not part[:1].isupper())
        totals[name or 'unknown'][0] += float(case.get('time') or 0)
        totals[name or 'unknown'][1] += 1
    return sorted(((seconds, tests, name) for name, (seconds, tests) in totals.items()), reverse=True)


def report(lane, junit, seconds, limit, *, environ=os.environ):
    """Print the lane's time use, warn above the threshold and add a job summary."""
    used = seconds / limit
    headline = f'{lane}: {seconds / 60:.1f} of {limit / 60:.0f} minutes used ({used:.0%})'
    print(f'[lane-time] {headline}', flush=True)
    if used >= WARN_FRACTION:
        prefix = '::warning title=Backend lane is close to its time limit::' if environ.get('GITHUB_ACTIONS') == 'true' else 'WARNING: '
        print(f'{prefix}{headline}. Make its slowest files faster before it times out.', flush=True)
    try:
        rows = file_times(junit)[:SLOWEST_FILES]
    except (OSError, ET.ParseError, ValueError):
        rows = []  # A stopped lane leaves no usable report.
    summary = environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        lines = [f'### {headline}', '']
        if rows:
            lines += ['Test time summed over all workers.', '', '| Slowest files | Tests | Minutes |', '|---|---|---|']
            lines += [f'| `{name}` | {tests} | {spent / 60:.1f} |' for spent, tests, name in rows]
        else:
            lines.append('No usable test report was written, so the slowest files are unknown.')
        with open(summary, 'a', encoding='utf-8') as output:
            output.write('\n'.join(lines) + '\n\n')


def annotate(level, title, text, environ):
    """Print one line that GitHub shows on the run; ``level`` is ``warning`` or ``error``."""
    prefix = f'::{level} title={title}::' if environ.get('GITHUB_ACTIONS') == 'true' else f'{level.upper()}: '
    print(f'{prefix}{text}', flush=True)


def summarize(lines, environ):
    summary = environ.get('GITHUB_STEP_SUMMARY')
    if summary:
        with open(summary, 'a', encoding='utf-8') as output:
            output.write('\n'.join(lines) + '\n\n')


def read_progress(path):
    """The events that the frontend progress reporter wrote; a stop can leave the last line incomplete."""
    events = []
    try:
        lines = Path(path).read_text(encoding='utf-8').splitlines()
    except OSError:
        return events
    for line in lines:
        try:
            events.append(json.loads(line))
        except ValueError:
            continue
    return events


def has_report(junit):
    """A stopped or killed test run leaves no JUnit report, or an empty one."""
    try:
        ET.parse(junit)
    except (OSError, ET.ParseError):
        return False
    return True


def unfinished_lines(listed, events):
    """Lines that name the files a run had not finished, apart from those that had failed."""
    if listed is None:
        return ['The list of test files was not yet read.']
    queued = {event['file'] for event in events if event['event'] == 'queued'}
    ended = {event['file']: event['state'] for event in events if event['event'] == 'end'}
    groups = (('Files running at the stop', [name for name in listed if name in queued and name not in ended]),
              ('Files not started', [name for name in listed if name not in queued and name not in ended]),
              ('Files that had failed before the stop', [name for name in listed if ended.get(name) == 'failed']))
    lines = [] if groups[0][1] or groups[1][1] else ['No file was unfinished.']
    for heading, names in groups:
        if names:
            lines += ['', f'{heading} ({len(names)}):', '', *[f'- `{name}`' for name in names]]
    return lines


def slowest_lines(limit, seconds, part, events):
    """The slowest files of the tests step, from the times the progress reporter saw."""
    rows = sorted(((event['seconds'], event['file']) for event in events if 'seconds' in event), reverse=True)
    if not rows:
        return []
    name = f'frontend-tests, part {part}' if part else 'frontend-tests'
    lines = [f'### {name}: {seconds:.0f} of {limit:g} s used ({seconds / limit:.0%})', '',
             'Time per file, summed over all workers.', '', '| Slowest files | Seconds |', '|---|---|']
    return lines + [f'| `{file}` | {spent:.1f} |' for spent, file in rows[:SLOWEST_FILES]]


def report_frontend(run, *, limits, requested, listed, progress, junit, part, environ=os.environ):
    """Warn near a limit, and name the limit and the unfinished files after a stop.

    ``run`` is the receipt of the run, ``limits`` maps a command label to its seconds,
    ``requested`` is the run budget that was asked for, and ``listed`` holds the test
    files of this run once they were read.
    """
    status = run.data['status']
    records = {record['label']: record for record in run.data['commands']}
    budget = run.deadline - run.started
    shortened = budget < requested - 0.001
    events = read_progress(progress)
    cancelled = status == 'cancelled'
    stopped_by = run.data.get('stopped_by') if status == 'timed_out' else None
    stopped_step = next((label for label, record in records.items() if record['status'] == 'timed_out'), None)

    def limit_of(label):
        return limits.get(re.sub(r'-\d+$', '', label))

    tests = records.get('frontend-tests')
    if tests:
        summarize(slowest_lines(limits['frontend-tests'], tests.get('duration_seconds', 0), part, events), environ)

    if cancelled:
        text = 'The run was cancelled; no time limit stopped it.'
        print(text, flush=True)
        summarize([text], environ)
        return

    for label, record in records.items():
        limit, seconds = limit_of(label), record.get('duration_seconds', 0)
        if limit and record['status'] != 'timed_out' and seconds >= WARN_FRACTION * limit:
            annotate('warning', 'Frontend check is close to its time limit',
                     f'{label} took {seconds:.0f} s of its {limit:g} s limit ({seconds / limit:.0%}). '
                     'Make its slowest work faster or split it further before it is stopped.', environ)
    used = time.monotonic() - run.started
    if stopped_by != 'budget' and used >= WARN_FRACTION * budget:
        cut = (f' The job deadline had shortened the budget from {requested:g} s: look for a slow step before this one.'
               if shortened else '')
        annotate('warning', 'Frontend check is close to its time limit',
                 f'The run has used {used:.0f} s of its {budget:.0f} s run budget ({used / budget:.0%}).{cut}', environ)

    if stopped_by == 'command':
        title = 'Frontend check stopped by a time limit'
        limit = limit_of(stopped_step) or records[stopped_step]['timeout_seconds']
        headline = f'{stopped_step} was stopped by its command limit of {limit:g} s.'
    elif stopped_by == 'budget':
        title = 'Frontend check stopped by a time limit'
        where = (f'during {stopped_step}' if stopped_step
                 else f'after {list(records)[-1]}' if records else 'before the first step')
        source = 'the job deadline' if shortened else '--timeout-seconds'
        headline = f'The run was stopped {where} by its run budget of {budget:.0f} s, set by {source}.'
    elif tests and not has_report(junit):
        title = 'Frontend tests ended without a report'
        headline = 'frontend-tests ended without a readable test report.'
    else:
        return
    lines = unfinished_lines(listed, events)
    annotate('error', title, headline, environ)
    print('\n'.join(lines), flush=True)
    summarize([f'### {headline}', '', *lines], environ)
