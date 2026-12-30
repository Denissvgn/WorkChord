# LaneGuideTests

**Location:** `scripts/ci/tests/test_lane_guide.py:130`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_lane_guide](../modules/test_lane_guide.md)

**Decorators:** `@unittest.skipUnless(INSTALLED, 'needs bash or zsh')`

## Description

_Auto-generated from `LaneGuideTests` in `scripts/ci/tests/test_lane_guide.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `assert_nothing_removed` | `(machine: Machine, output: str, lanes: set[str]) -> None` | — | — |
| `test_a_lane_is_removed_from_the_shell_that_set_it_up` | `()` | — | — |
| `test_a_lane_is_removed_from_a_new_terminal_with_the_printed_line` | `()` | — | — |
| `test_a_refused_set_up_leaves_nothing_to_clean_up` | `()` | — | — |
| `test_unset_empty_and_mixed_up_settings_remove_nothing` | `()` | — | — |
| `test_git_keeps_a_worktree_with_untracked_work` | `()` | — | — |
| `test_the_port_lookup_leaves_out_the_reserved_ports` | `()` | — | — |
| `test_the_checks_keep_the_id_of_their_own_container` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LaneGuideTests (scripts/ci/tests/test_lane_guide.py)"]
    n1["unittest.TestCase"]
    n0 --> n1
    click n0 "../modules/test_lane_guide.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_lane_guide](../modules/test_lane_guide.md) | 8 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |
