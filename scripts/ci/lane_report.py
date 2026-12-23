"""Report how much of its time limit a database lane used and where the time went.

The report never changes a result: it warns early, so that a lane is made faster
before it starts to time out.
"""

from collections import defaultdict
import os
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
