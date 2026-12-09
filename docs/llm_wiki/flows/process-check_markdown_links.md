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
    participant p1 as parse_args
    participant p2 as _commit_exists
    participant p3 as broken_links
    participant p4 as Path.cwd
    participant p5 as (…).exists
    participant p6 as print (scripts/ci/check_markdown_links.py:main)
    participant p7 as os.environ.get
    participant p8 as changed_paths
    participant p9 as p.endswith
    participant p10 as p.startswith
    participant p11 as len
    participant p12 as argparse.ArgumentParser
    participant p13 as subprocess.run
    participant p14 as relative.endswith
    participant p15 as parser.add_argument
    participant p16 as print (scripts/ci/check_markdown_links.py:_commit_exists)
    participant p17 as relative.startswith
    participant p18 as source.is_file
    participant p19 as LINK_PATTERN.findall
    participant p20 as parser.parse_args
    p0->>p1: parse_args
    p0->>p2: _commit_exists
    p0->>p3: broken_links
    p0-->>p4: Path.cwd
    p0-->>p5: (…).exists
    p0-->>p6: print (scripts/ci/check_markdown_links.py:main)('Pass either paths or --base/--head, not both', file=sys.stderr)
    p0-->>p6: print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)
    p0-->>p7: os.environ.get('BASE_SHA', '')
    p0-->>p7: os.environ.get('HEAD_SHA')
    p0-->>p6: print (scripts/ci/check_markdown_links.py:main)('No base commit: pass --base or set BASE_SHA', file=sys.stderr)
    p0-->>p6: print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)
    p0-->>p8: changed_paths(base, head)
    p0-->>p6: print (scripts/ci/check_markdown_links.py:main)('Could not determine the changed files', file=sys.stderr)
    p0-->>p6: print (scripts/ci/check_markdown_links.py:main)(problem, file=sys.stderr)
    p0-->>p9: p.endswith('.md')
    p0-->>p10: p.startswith(WIKI_PREFIX)
    p0-->>p6: print (scripts/ci/check_markdown_links.py:main)(...)
    p0-->>p11: len(checked)
    p0-->>p11: len(problems)
    p1-->>p12: argparse.ArgumentParser(description='Check relative links in the Markdown files changed between two commits.')
    p2-->>p13: subprocess.run([...], cwd=root, capture_output=True, timeout=30)
    p3-->>p14: relative.endswith('.md')
    p1-->>p15: parser.add_argument('--base', default=None, help='base commit or ref the diff is taken from the merge base with --head (default: BASE_SHA)')
    p2-->>p16: print (scripts/ci/check_markdown_links.py:_commit_exists)(..., file=sys.stderr)
    p3-->>p17: relative.startswith(WIKI_PREFIX)
    p1-->>p15: parser.add_argument('--head', default=None, help='head commit or ref (default: HEAD_SHA, else HEAD)')
    p3-->>p18: source.is_file
    p1-->>p15: parser.add_argument('paths', nargs='*', help='Markdown paths to check instead of a commit range')
    p3-->>p19: LINK_PATTERN.findall(source.read_text(...))
    p1-->>p20: parser.parse_args(argv)
```

> Call sequence diagram shows 30 of 37 interactions; 7 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 16 of 16 (0 omitted); unresolved 11 of 18 (7 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/ci/check_markdown_links.py:broken_links` | 21 | - | unresolved | 7 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 4; effect analysis evaluated: 3, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 40, emitted: 39, omitted: 1. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `23` | `22` | `1` |
| `parse_args` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Path.cwd` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `print (scripts/ci/check_markdown_links.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).exists` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `print (scripts/ci/check_markdown_links.py:main)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `os.environ.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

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
    s10["10. (…).exists"]
    s11["11. print (scripts/ci/check_markdown_links.py:main)"]
    s12["12. os.environ.get"]
    s1 -->|"parse_args(argv)"| s2
    s2 -. "argparse.ArgumentParser(description='Check relative links in the Markdown files changed between two commits.')" .-> s3
    s2 -. "parser.add_argument('--base', default=None, help='base commit or ref; the diff is taken from the merge base with --head (default: BASE_SHA)')" .-> s4
    s2 -. "parser.add_argument('--head', default=None, help='head commit or ref (default: HEAD_SHA, else HEAD)')" .-> s5
    s2 -. "parser.add_argument('paths', nargs='*', help='Markdown paths to check instead of a commit range')" .-> s6
    s2 -. "parser.parse_args(argv)" .-> s7
    s1 -. "Path.cwd(data not statically known)" .-> s8
    s1 -. "print (scripts/ci/check_markdown_links.py:main)('Pass either paths or --base/--head, not both', file=sys.stderr)" .-> s9
    s1 -. "(…).exists(data not statically known)" .-> s10
    s1 -. "print (scripts/ci/check_markdown_links.py:main)(..., file=sys.stderr)" .-> s11
    s1 -. "os.environ.get('BASE_SHA', '')" .-> s12
    b0["output print"]
    s1 -. "output print" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b2
    b3["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b3
    b4["output print"]
    s1 -. "output print" .-> b4
    b5["output print"]
    s1 -. "output print" .-> b5
    b6["output print"]
    s1 -. "output print" .-> b6
    b7["output print"]
    s1 -. "output print" .-> b7
    click s1 "../modules/check_markdown_links.md"
    click s2 "../modules/check_markdown_links.md"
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
| `main` | `argv: list[str]` | `sys`, `sys`, `sys`, `sys`, `sys`, `sys`, `WIKI_PREFIX` | - | `1`, `1`, `1`, `1`, `1`, `...` |
| `parse_args` | `argv: list[str]` | - | - | `parser.parse_args(...)` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `Path.cwd` | - | - | - | - |
| `print (scripts/ci/check_markdown_links.py:main)` | - | - | - | - |
| `(…).exists` | - | - | - | - |
| `print (scripts/ci/check_markdown_links.py:main)` | - | - | - | - |
| `os.environ.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | parse_args | 69 | `parse_args(argv)` |
| parse_args | argparse.ArgumentParser | 59 | `argparse.ArgumentParser(description='Check relative links in the Markdown files changed between two commits.')` |
| parse_args | parser.add_argument | 60 | `parser.add_argument('--base', default=None, help='base commit or ref; the diff is taken from the merge base with --head (default: BASE_SHA)')` |
| parse_args | parser.add_argument | 62 | `parser.add_argument('--head', default=None, help='head commit or ref (default: HEAD_SHA, else HEAD)')` |
| parse_args | parser.add_argument | 64 | `parser.add_argument('paths', nargs='*', help='Markdown paths to check instead of a commit range')` |
| parse_args | parser.parse_args | 65 | `parser.parse_args(argv)` |
| main | Path.cwd | 70 | `Path.cwd(data not statically known)` |
| main | print (scripts/ci/check_markdown_links.py:main) | 73 | `print('Pass either paths or --base/--head, not both', file=sys.stderr)` |
| main | (…).exists | 75 | `(root / p).exists(data not statically known)` |
| main | print (scripts/ci/check_markdown_links.py:main) | 77 | `print(..., file=sys.stderr)` |
| main | os.environ.get | 82 | `os.environ.get('BASE_SHA', '')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 73 |
| output | `print` | `main` | 77 |
| environment_read | `os.environ.get` | `main` | 82 |
| environment_read | `os.environ.get` | `main` | 83 |
| output | `print` | `main` | 85 |
| output | `print` | `main` | 89 |
| output | `print` | `main` | 93 |
| output | `print` | `main` | 97 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `parse_args` | `argparse.ArgumentParser` | 59 |
| unresolved_call | `parse_args` | `parser.add_argument` | 60 |
| unresolved_call | `parse_args` | `parser.add_argument` | 62 |
| unresolved_call | `parse_args` | `parser.add_argument` | 64 |
| unresolved_call | `parse_args` | `parser.parse_args` | 65 |
| external_call | `main` | `Path.cwd` | 70 |
| unresolved_call | `main` | `(root / p).exists` | 75 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
