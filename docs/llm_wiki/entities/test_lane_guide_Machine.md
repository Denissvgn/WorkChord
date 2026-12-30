# Machine

**Location:** `scripts/ci/tests/test_lane_guide.py:53`
**Kind:** Class
**Bases:** —
**Module:** [test_lane_guide](../modules/test_lane_guide.md)

## Description

A primary checkout with an origin, in a folder whose path has a space.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(folder: Path, shell: str) -> None` | — | — |
| `git` | `(*arguments: str, cwd: Path \| None = None) -> str` | — | — |
| `run` | `(*parts: str, **environment: str) -> str` | — | Run the parts in one new shell in the primary checkout and return what it wrote. |
| `set_up` | `(name: str, tree: Path \| None = None) -> str` | — | The two set-up blocks, with the reader's own name and folder. |
| `lane` | `(name: str) -> Path` | — | Set up a lane and return its ``lane.env``. |
| `lanes_left` | `() -> set[str]` | — | — |
| `branches` | `() -> set[str]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Machine (scripts/ci/tests/test_lane_guide.py)"]
    n1["fresh_machine (scripts/ci/tests/test_lane_guide.py)"]
    n2["LaneGuideTests.assert_nothing_removed (scripts/ci/tests/test_lane_guide.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/test_lane_guide.md"
    click n1 "../modules/test_lane_guide.md"
    click n2 "../modules/test_lane_guide.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_lane_guide](../modules/test_lane_guide.md) | 7 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `fresh_machine` | call | [test_lane_guide](../modules/test_lane_guide.md) | 1 |
| `LaneGuideTests.assert_nothing_removed` | type_reference | [test_lane_guide](../modules/test_lane_guide.md) | — |
