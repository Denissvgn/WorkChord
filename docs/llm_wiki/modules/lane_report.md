# lane_report Module

**Path:** `scripts/ci/lane_report.py`

## Description

Report how much of its time limit a CI lane used and where the time went.

The report never changes a result: it warns early, so that a lane is made faster
before it starts to time out, and it says what a stopped frontend run had not finished.

## Imports

| Source | Symbols |
|--------|---------|
| `collections` | `defaultdict` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `time` | `time` |
| `xml.etree.ElementTree` | `ET` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `file_times` | `(junit)` | — | Return (seconds, tests, file) rows from a JUnit report, slowest first. |
| `report` | `(lane, junit, seconds, limit, *, environ = os.environ)` | — | Print the lane's time use, warn above the threshold and add a job summary. |
| `annotate` | `(level, title, text, environ)` | — | Print one line that GitHub shows on the run; ``level`` is ``warning`` or ``error``. |
| `summarize` | `(lines, environ)` | — | — |
| `read_progress` | `(path)` | — | The events that the frontend progress reporter wrote; a stop can leave the last line incomplete. |
| `has_report` | `(junit)` | — | A stopped or killed test run leaves no JUnit report, or an empty one. |
| `unfinished_lines` | `(listed, events)` | — | Lines that name the files a run had not finished, apart from those that had failed. |
| `slowest_lines` | `(limit, seconds, part, events)` | — | The slowest files of the tests step, from the times the progress reporter saw. |
| `report_frontend` | `(run, *, limits, requested, listed, progress, junit, part, environ = os.environ)` | — | Warn near a limit, and name the limit and the unfinished files after a stop. |
