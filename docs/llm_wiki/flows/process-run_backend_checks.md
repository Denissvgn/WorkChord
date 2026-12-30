# run_backend_checks

**Entry point:** `main` (`process`)
**Source:** [run_backend_checks](../modules/run_backend_checks.md)
**Modules touched:** [run_backend_checks](../modules/run_backend_checks.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as run_pytest_session
    participant p2 as run_checks
    participant p3 as run_helpers
    participant p4 as parse_args
    participant p5 as git
    participant p6 as selected_paths
    participant p7 as check_paths
    participant p8 as run_pytest
    participant p9 as CheckError
    participant p10 as coverage_notes
    participant p11 as exit_status
    participant p12 as print (scripts/ci/run_backend_checks.py:main)
    participant p13 as Path(…).resolve (scripts/ci/run_backend_checks.py:run_pytest_session)
    participant p14 as unittest.defaultTestLoader.discover
    participant p15 as argparse.ArgumentParser
    participant p16 as suite.countTestCases
    participant p17 as Path (scripts/ci/run_backend_checks.py:run_pytest_session)
    participant p18 as parser.add_subparsers
    participant p19 as print (scripts/ci/run_backend_checks.py:run_helpers)
    participant p20 as Path(…).resolve (scripts/ci/run_backend_ch….py:run_pytest_session, 1)
    participant p21 as modes.add_parser
    participant p22 as print (scripts/ci/run_backend_checks.py:run_checks)
    participant p23 as unittest.TextTestRunner(…).run
    participant p24 as explicit.add_argument
    participant p25 as shutil.which
    participant p26 as unittest.TextTestRunner
    participant p27 as str (scripts/ci/run_backend_checks.py:run_pytest_session)
    p0->>p1: run_pytest_session
    p0->>p2: run_checks
    p0->>p3: run_helpers
    p0->>p4: parse_args
    p2->>p5: git
    p2->>p6: selected_paths
    p2->>p7: check_paths
    p2->>p8: run_pytest
    p2->>p9: CheckError
    p1->>p10: coverage_notes
    p2->>p11: exit_status
    p0-->>p12: print (scripts/ci/run_backend_checks.py:main)(exc, file=sys.stderr)
    p1-->>p13: Path(…).resolve (scripts/ci/run_backend_checks.py:run_pytest_session)
    p0-->>p12: print (scripts/ci/run_backend_checks.py:main)(..., file=sys.stderr)
    p3-->>p14: unittest.defaultTestLoader.discover('scripts/ci/tests')
    p4-->>p15: argparse.ArgumentParser(description=__doc__)
    p3-->>p16: suite.countTestCases
    p1-->>p17: Path (scripts/ci/run_backend_checks.py:run_pytest_session)(__file__)
    p4-->>p18: parser.add_subparsers(dest='mode', required=True)
    p3-->>p19: print (scripts/ci/run_backend_checks.py:run_helpers)('No CI helper tests discovered in scripts/ci/tests.', file=sys.stderr)
    p1-->>p20: Path(…).resolve (scripts/ci/run_backend_ch….py:run_pytest_session, 1)
    p4-->>p21: modes.add_parser('pytest', help='run explicit paths relative to backend/')
    p2-->>p22: print (scripts/ci/run_backend_checks.py:run_checks)(..., flush=True)
    p3-->>p23: unittest.TextTestRunner(…).run(suite)
    p1-->>p17: Path (scripts/ci/run_backend_checks.py:run_pytest_session)(...)
    p4-->>p24: explicit.add_argument('paths', nargs='+', help='test paths or node IDs quote paths with spaces')
    p2-->>p25: shutil.which('node')
    p3-->>p26: unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult)
    p1-->>p27: str (scripts/ci/run_backend_checks.py:run_pytest_session)(...)
    p4-->>p21: modes.add_parser('selected', help="run the committed candidate's backend test selection")
```

> Call sequence diagram shows 30 of 116 interactions; 86 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 52 (41 omitted); unresolved 8 of 39 (31 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/ci/run_backend_checks.py:run_helpers` | 2 | - | external | 6 |
| `scripts/ci/run_backend_checks.py:run_helpers` | 2 | - | unresolved | 1 |
| `scripts/ci/run_backend_checks.py:run_pytest_session` | 15 | - | external | 7 |
| `scripts/ci/run_backend_checks.py:run_pytest_session` | 15 | - | unresolved | 3 |
| `scripts/ci/run_backend_checks.py:coverage_notes` | 28 | - | unresolved | 3 |
| `scripts/ci/run_backend_checks.py:coverage_notes` | 28 | - | external | 7 |
| `scripts/ci/run_backend_checks.py:parse_args` | 42 | - | unresolved | 5 |
| `scripts/ci/run_backend_checks.py:git` | 54 | - | external | 1 |
> Omission summary shows 8 of 20 groups; 12 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 26; effect analysis evaluated: 18, partial: 0, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 18 source steps with known totals: observed: 100, emitted: 100, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `12` | `12` | `0` |
| `run_helpers` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `unittest.defaultTestLoader.discover` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `suite.countTestCases` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `print (scripts/ci/run_backend_checks.py:run_helpers)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `unittest.TextTestRunner(…).run` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `unittest.TextTestRunner` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `print (scripts/ci/run_backend_checks.py:run_helpers)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (scripts/ci/run_backend_checks.py:run_helpers)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (scripts/ci/run_backend_checks.py:run_helpers)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (scripts/ci/run_backend_checks.py:run_helpers)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (scripts/ci/run_backend_checks.py:run_helpers)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. run_helpers"]
    s3["3. unittest.defaultTestLoader.discover"]
    s4["4. suite.countTestCases"]
    s5["5. print (scripts/ci/run_backend_checks.py:run_helpers)"]
    s6["6. unittest.TextTestRunner(…).run"]
    s7["7. unittest.TextTestRunner"]
    s8["8. print (scripts/ci/run_backend_checks.py:run_helpers)"]
    s9["9. len (scripts/ci/run_backend_checks.py:run_helpers)"]
    s10["10. len (scripts/ci/run_backend_checks.py:run_helpers)"]
    s11["11. len (scripts/ci/run_backend_checks.py:run_helpers)"]
    s12["12. len (scripts/ci/run_backend_checks.py:run_helpers)"]
    s1 -->|"run_helpers(data not statically known)"| s2
    s2 -. "unittest.defaultTestLoader.discover('scripts/ci/tests')" .-> s3
    s2 -. "suite.countTestCases(data not statically known)" .-> s4
    s2 -. "print (scripts/ci/run_backend_checks.py:run_helpers)('No CI helper tests discovered in scripts/ci/tests.', file=sys.stderr)" .-> s5
    s2 -. "unittest.TextTestRunner(…).run(suite)" .-> s6
    s2 -. "unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult)" .-> s7
    s2 -. "print (scripts/ci/run_backend_checks.py:run_helpers)(..., flush=True)" .-> s8
    s2 -. "len (scripts/ci/run_backend_checks.py:run_helpers)(result.failures)" .-> s9
    s2 -. "len (scripts/ci/run_backend_checks.py:run_helpers)(result.skipped)" .-> s10
    s2 -. "len (scripts/ci/run_backend_checks.py:run_helpers)(result.errors)" .-> s11
    s2 -. "len (scripts/ci/run_backend_checks.py:run_helpers)(result.expectedFailures)" .-> s12
    b0["output print"]
    s1 -. "output print" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["output print"]
    s2 -. "output print" .-> b2
    b3["output print"]
    s2 -. "output print" .-> b3
    click s1 "../modules/run_backend_checks.md"
    click s2 "../modules/run_backend_checks.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv` | `ROOT`, `CheckError`, `sys`, `sys` | - | `run_helpers(...)`, `run_pytest_session(...)`, `run_checks(...)`, `exc.status`, `2` |
| `run_helpers` | - | `sys` | - | `5`, `...` |
| `unittest.defaultTestLoader.discover` | - | - | - | - |
| `suite.countTestCases` | - | - | - | - |
| `print (scripts/ci/run_backend_checks.py:run_helpers)` | - | - | - | - |
| `unittest.TextTestRunner(…).run` | - | - | - | - |
| `unittest.TextTestRunner` | - | - | - | - |
| `print (scripts/ci/run_backend_checks.py:run_helpers)` | - | - | - | - |
| `len (scripts/ci/run_backend_checks.py:run_helpers)` | - | - | - | - |
| `len (scripts/ci/run_backend_checks.py:run_helpers)` | - | - | - | - |
| `len (scripts/ci/run_backend_checks.py:run_helpers)` | - | - | - | - |
| `len (scripts/ci/run_backend_checks.py:run_helpers)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | run_helpers | 241 | `run_helpers(data not statically known)` |
| run_helpers | unittest.defaultTestLoader.discover | 179 | `unittest.defaultTestLoader.discover('scripts/ci/tests')` |
| run_helpers | suite.countTestCases | 180 | `suite.countTestCases(data not statically known)` |
| run_helpers | print (scripts/ci/run_backend_checks.py:run_helpers) | 181 | `print('No CI helper tests discovered in scripts/ci/tests.', file=sys.stderr)` |
| run_helpers | unittest.TextTestRunner(…).run | 183 | `unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult).run(suite)` |
| run_helpers | unittest.TextTestRunner | 183 | `unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult)` |
| run_helpers | print (scripts/ci/run_backend_checks.py:run_helpers) | 184 | `print(..., flush=True)` |
| run_helpers | len (scripts/ci/run_backend_checks.py:run_helpers) | 184 | `len(result.failures)` |
| run_helpers | len (scripts/ci/run_backend_checks.py:run_helpers) | 185 | `len(result.skipped)` |
| run_helpers | len (scripts/ci/run_backend_checks.py:run_helpers) | 185 | `len(result.errors)` |
| run_helpers | len (scripts/ci/run_backend_checks.py:run_helpers) | 186 | `len(result.expectedFailures)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 248 |
| output | `print` | `main` | 251 |
| output | `print` | `run_helpers` | 181 |
| output | `print` | `run_helpers` | 184 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `run_helpers` | `unittest.defaultTestLoader.discover` | 179 |
| unresolved_call | `run_helpers` | `suite.countTestCases` | 180 |
| unresolved_call | `run_helpers` | `unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult).run` | 183 |
| external_call | `run_helpers` | `unittest.TextTestRunner` | 183 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
