# check_markdown_links

**Entry point:** `main` (`process`)
**Source:** [check_markdown_links](../modules/check_markdown_links.md)
**Modules touched:** [check_markdown_links](../modules/check_markdown_links.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as _git_revision
    participant p2 as _commit
    participant p3 as _git_paths
    participant p4 as broken_links
    participant p5 as range_sections
    participant p6 as _local_sections
    participant p7 as parse_args
    participant p8 as _checkout_relative
    participant p9 as _git
    participant p10 as _tree_modes
    participant p11 as _resolve_tree_path
    participant p12 as _tree_sections
    participant p13 as _checkout_root
    participant p14 as broken_sections
    participant p15 as _section_links
    participant p16 as parse_markdown
    participant p17 as Section
    participant p18 as _blocks
    participant p19 as _mask
    participant p20 as _slug
    participant p21 as _heading_text
    participant p22 as Document
    participant p23 as Path.cwd
    participant p24 as (…).exists (scripts/ci/check_markdown_links.py:main)
    participant p25 as print (scripts/ci/check_markdown_links.py:main)
    participant p26 as Path (scripts/ci/check_markdown_links.py:main)
    participant p27 as os.environ.get
    p0->>p1: _git_revision
    p0->>p2: _commit
    p0->>p3: _git_paths
    p0->>p4: broken_links
    p0->>p5: range_sections
    p0->>p6: _local_sections
    p0->>p7: parse_args
    p0->>p8: _checkout_relative
    p0->>p9: _git
    p4->>p10: _tree_modes
    p4->>p11: _resolve_tree_path
    p5->>p12: _tree_sections
    p4->>p13: _checkout_root
    p12->>p14: broken_sections
    p14->>p15: _section_links
    p15->>p16: parse_markdown
    p14->>p17: Section
    p16->>p18: _blocks
    p16->>p19: _mask
    p16->>p20: _slug
    p16->>p21: _heading_text
    p16->>p22: Document
    p0-->>p23: Path.cwd
    p0-->>p24: (…).exists (scripts/ci/check_markdown_links.py:main)
    p0-->>p25: print (scripts/ci/check_markdown_links.py:main)('Pass either paths or --base/--head, not both', file=sys.stderr)
    p0-->>p25: print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)
    p0-->>p25: print (scripts/ci/check_markdown_links.py:main)('Cannot find the repository root. Run from a checkout or pass explicit paths.', file=sys.stderr)
    p0-->>p26: Path (scripts/ci/check_markdown_links.py:main)(top_level)
    p0-->>p27: os.environ.get('BASE_SHA')
    p0-->>p27: os.environ.get('HEAD_SHA')
```

> Call sequence diagram shows 30 of 181 interactions; 151 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 50 (43 omitted); unresolved 1 of 91 (90 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/ci/check_markdown_links.py:parse_args` | 2 | - | external | 1 |
| `scripts/ci/check_markdown_links.py:parse_args` | 2 | - | unresolved | 4 |
| `scripts/ci/check_markdown_links.py:_git_revision` | 12 | - | external | 2 |
| `scripts/ci/check_markdown_links.py:_git_revision` | 12 | - | unresolved | 1 |
| `scripts/ci/check_markdown_links.py:_git_revision` | 12 | [scripts/ci/check_markdown_links.py](../modules/check_markdown_links.md) | internal | 1 |
| `scripts/ci/check_markdown_links.py:_git` | 15 | - | external | 1 |
| `scripts/ci/check_markdown_links.py:_commit` | 22 | [scripts/ci/check_markdown_links.py](../modules/check_markdown_links.md) | internal | 1 |
| `scripts/ci/check_markdown_links.py:main` | 1 | - | external | 12 |
> Omission summary shows 8 of 40 groups; 32 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 41; effect analysis evaluated: 37, partial: 1, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 38 source steps with known totals: observed: 254, emitted: 244, omitted: 10. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `35` | `25` | `10` |
| `parse_args` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path.cwd` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `print (scripts/ci/check_markdown_links.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).exists (scripts/ci/check_markdown_links.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `print (scripts/ci/check_markdown_links.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_git_revision` | `available` | `evaluated` | `available` | `10` | `10` | `0` |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. parse_args"]
    s3["3. argparse.ArgumentParser"]
    s4["4. parser.add_argument"]
    s5["5. parser.add_argument"]
    s6["6. parser.add_argument"]
    s7["7. parser.parse_args"]
    s8["8. Path.cwd"]
    s9["9. print (scripts/ci/check_markdown_links.py:main)"]
    s10["10. (…).exists (scripts/ci/check_markdown_links.py:main)"]
    s11["11. print (scripts/ci/check_markdown_links.py:main)"]
    s12["12. _git_revision"]
    s1 -->|"parse_args(argv)"| s2
    s2 -. "argparse.ArgumentParser(description='Check relative and section links in the Markdown files changed between two commits.')" .-> s3
    s2 -. "parser.add_argument('--base', default=None, help='base commit or ref; compare from its merge base with --head (default: BASE_SHA, else origin/main)')" .-> s4
    s2 -. "parser.add_argument('--head', default=None, help='head commit or ref (default: HEAD_SHA, else HEAD)')" .-> s5
    s2 -. "parser.add_argument('paths', nargs='*', help='Markdown paths to check instead of a commit range')" .-> s6
    s2 -. "parser.parse_args(argv)" .-> s7
    s1 -. "Path.cwd(data not statically known)" .-> s8
    s1 -. "print (scripts/ci/check_markdown_links.py:main)('Pass either paths or --base/--head, not both', file=sys.stderr)" .-> s9
    s1 -. "(…).exists (scripts/ci/check_markdown_links.py:main)(data not statically known)" .-> s10
    s1 -. "print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)" .-> s11
    s1 -->|"_git_revision(root, 'rev-parse', '--show-toplevel')"| s12
    b0["output print"]
    s1 -. "output print" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["output print"]
    s1 -. "output print" .-> b2
    b3["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b3
    b4["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b4
    b5["output print"]
    s1 -. "output print" .-> b5
    b6["output print"]
    s1 -. "output print" .-> b6
    b7["output print"]
    s1 -. "output print" .-> b7
    click s1 "../modules/check_markdown_links.md"
    click s2 "../modules/check_markdown_links.md"
    click s12 "../modules/check_markdown_links.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
    class b6 boundary
    class b7 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv: list[str]` | `sys`, `sys`, `sys`, `sys`, `sys`, `sys`, `subprocess`, `sys` | - | `1`, `1`, `1`, `1`, `1`, `1`, `1`, `1` |
| `parse_args` | `argv: list[str]` | - | - | `parser.parse_args(...)` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `Path.cwd` | - | - | - | - |
| `print (scripts/ci/check_markdown_links.py:main)` | - | - | - | - |
| `(…).exists (scripts/ci/check_markdown_links.py:main)` | - | - | - | - |
| `print (scripts/ci/check_markdown_links.py:main)` | - | - | - | - |
| `_git_revision` | `root: Path`, `args: str`, `quiet: bool` | `subprocess`, `subprocess`, `sys` | - | `...`, `None`, `None` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | parse_args | 573 | `parse_args(argv)` |
| parse_args | argparse.ArgumentParser | 563 | `argparse.ArgumentParser(description='Check relative and section links in the Markdown files changed between two commits.')` |
| parse_args | parser.add_argument | 564 | `parser.add_argument('--base', default=None, help='base commit or ref; compare from its merge base with --head (default: BASE_SHA, else origin/main)')` |
| parse_args | parser.add_argument | 566 | `parser.add_argument('--head', default=None, help='head commit or ref (default: HEAD_SHA, else HEAD)')` |
| parse_args | parser.add_argument | 568 | `parser.add_argument('paths', nargs='*', help='Markdown paths to check instead of a commit range')` |
| parse_args | parser.parse_args | 569 | `parser.parse_args(argv)` |
| main | Path.cwd | 574 | `Path.cwd(data not statically known)` |
| main | print (scripts/ci/check_markdown_links.py:main) | 578 | `print('Pass either paths or --base/--head, not both', file=sys.stderr)` |
| main | (…).exists (scripts/ci/check_markdown_links.py:main) | 580 | `(root / p).exists(data not statically known)` |
| main | print (scripts/ci/check_markdown_links.py:main) | 582 | `print(..., file=sys.stderr)` |
| main | _git_revision | 587 | `_git_revision(root, 'rev-parse', '--show-toplevel')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 578 |
| output | `print` | `main` | 582 |
| output | `print` | `main` | 589 |
| environment_read | `os.environ.get` | `main` | 592 |
| environment_read | `os.environ.get` | `main` | 593 |
| output | `print` | `main` | 596 |
| output | `print` | `main` | 602 |
| output | `print` | `main` | 609 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `parse_args` | `argparse.ArgumentParser` | 563 |
| unresolved_call | `parse_args` | `parser.add_argument` | 564 |
| unresolved_call | `parse_args` | `parser.add_argument` | 566 |
| unresolved_call | `parse_args` | `parser.add_argument` | 568 |
| unresolved_call | `parse_args` | `parser.parse_args` | 569 |
| external_call | `main` | `Path.cwd` | 574 |
| unresolved_call | `main` | `(root / p).exists` | 580 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
