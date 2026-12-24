# lane_report Module

**Path:** `scripts/ci/lane_report.py`

## Description

Report how much of its time limit a database lane used and where the time went.

The report never changes a result: it warns early, so that a lane is made faster
before it starts to time out.

## Imports

| Source | Symbols |
|--------|---------|
| `collections` | `defaultdict` |
| `os` | `os` |
| `xml.etree.ElementTree` | `ET` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `file_times` | `(junit)` | — | Return (seconds, tests, file) rows from a JUnit report, slowest first. |
| `report` | `(lane, junit, seconds, limit, *, environ = os.environ)` | — | Print the lane's time use, warn above the threshold and add a job summary. |
