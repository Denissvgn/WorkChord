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
    participant p5 as parse_args
    participant p6 as _tree_modes
    participant p7 as _resolve_tree_path
    participant p8 as _git
    participant p9 as Path.cwd
    participant p10 as (…).exists (scripts/ci/check_markdown_links.py:main)
    participant p11 as print (scripts/ci/check_markdown_links.py:main)
    participant p12 as Path (scripts/ci/check_markdown_links.py:main)
    participant p13 as os.environ.get
    participant p14 as p.endswith
    participant p15 as p.startswith
    participant p16 as len
    participant p17 as argparse.ArgumentParser
    participant p18 as os.fsdecode (scripts/ci/check_markdown_links.py:_git_revision)
    participant p19 as os.fsdecode (scripts/ci/check_markdown_links.py:_git_paths)
    p0->>p1: _git_revision
    p0->>p2: _commit
    p0->>p3: _git_paths
    p0->>p4: broken_links
    p0->>p5: parse_args
    p4->>p6: _tree_modes
    p4->>p7: _resolve_tree_path
    p1->>p8: _git
    p0-->>p9: Path.cwd
    p0-->>p10: (…).exists (scripts/ci/check_markdown_links.py:main)
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)('Pass either paths or --base/--head, not both', file=sys.stderr)
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)('Cannot find the repository root. Run from a checkout or pass explicit paths.', file=sys.stderr)
    p0-->>p12: Path (scripts/ci/check_markdown_links.py:main)(top_level)
    p0-->>p13: os.environ.get('BASE_SHA')
    p0-->>p13: os.environ.get('HEAD_SHA')
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)('Could not determine the changed files. Fetch the shared history or pass explicit paths.', file=sys.stderr)
    p0-->>p14: p.endswith('.md')
    p0-->>p15: p.startswith(WIKI_PREFIX)
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)(problem, file=sys.stderr)
    p0-->>p16: len(checked)
    p0-->>p11: print (scripts/ci/check_markdown_links.py:main)(...)
    p0-->>p16: len(problems)
    p5-->>p17: argparse.ArgumentParser(description='Check relative links in the Markdown files changed between two commits.')
    p1-->>p18: os.fsdecode (scripts/ci/check_markdown_links.py:_git_revision)(...)
    p3-->>p19: os.fsdecode (scripts/ci/check_markdown_links.py:_git_paths)(name)
```

> Call sequence diagram shows 30 of 84 interactions; 54 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 19 of 29 (10 omitted); unresolved 3 of 37 (34 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/ci/check_markdown_links.py:parse_args` | 2 | - | unresolved | 4 |
| `scripts/ci/check_markdown_links.py:_git_revision` | 12 | - | unresolved | 1 |
| `scripts/ci/check_markdown_links.py:_git` | 15 | - | external | 1 |
| `scripts/ci/check_markdown_links.py:_git_revision` | 12 | - | external | 1 |
| `scripts/ci/check_markdown_links.py:_commit` | 22 | [scripts/ci/check_markdown_links.py](../modules/check_markdown_links.md) | internal | 1 |
| `scripts/ci/check_markdown_links.py:main` | 1 | [scripts/ci/check_markdown_links.py](../modules/check_markdown_links.md) | internal | 3 |
| `scripts/ci/check_markdown_links.py:_git_paths` | 30 | - | unresolved | 1 |
| `scripts/ci/check_markdown_links.py:_git_paths` | 30 | [scripts/ci/check_markdown_links.py](../modules/check_markdown_links.md) | internal | 1 |
> Omission summary shows 8 of 17 groups; 9 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 19; effect analysis evaluated: 18, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 19 source steps with known totals: observed: 142, emitted: 133, omitted: 9. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `34` | `25` | `9` |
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
    s2 -. "argparse.ArgumentParser(description='Check relative links in the Markdown files changed between two commits.')" .-> s3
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
| main | parse_args | 149 | `parse_args(argv)` |
| parse_args | argparse.ArgumentParser | 139 | `argparse.ArgumentParser(description='Check relative links in the Markdown files changed between two commits.')` |
| parse_args | parser.add_argument | 140 | `parser.add_argument('--base', default=None, help='base commit or ref; compare from its merge base with --head (default: BASE_SHA, else origin/main)')` |
| parse_args | parser.add_argument | 142 | `parser.add_argument('--head', default=None, help='head commit or ref (default: HEAD_SHA, else HEAD)')` |
| parse_args | parser.add_argument | 144 | `parser.add_argument('paths', nargs='*', help='Markdown paths to check instead of a commit range')` |
| parse_args | parser.parse_args | 145 | `parser.parse_args(argv)` |
| main | Path.cwd | 150 | `Path.cwd(data not statically known)` |
| main | print (scripts/ci/check_markdown_links.py:main) | 154 | `print('Pass either paths or --base/--head, not both', file=sys.stderr)` |
| main | (…).exists (scripts/ci/check_markdown_links.py:main) | 156 | `(root / p).exists(data not statically known)` |
| main | print (scripts/ci/check_markdown_links.py:main) | 158 | `print(..., file=sys.stderr)` |
| main | _git_revision | 163 | `_git_revision(root, 'rev-parse', '--show-toplevel')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 154 |
| output | `print` | `main` | 158 |
| output | `print` | `main` | 165 |
| environment_read | `os.environ.get` | `main` | 168 |
| environment_read | `os.environ.get` | `main` | 169 |
| output | `print` | `main` | 172 |
| output | `print` | `main` | 178 |
| output | `print` | `main` | 185 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `parse_args` | `argparse.ArgumentParser` | 139 |
| unresolved_call | `parse_args` | `parser.add_argument` | 140 |
| unresolved_call | `parse_args` | `parser.add_argument` | 142 |
| unresolved_call | `parse_args` | `parser.add_argument` | 144 |
| unresolved_call | `parse_args` | `parser.parse_args` | 145 |
| external_call | `main` | `Path.cwd` | 150 |
| unresolved_call | `main` | `(root / p).exists` | 156 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
