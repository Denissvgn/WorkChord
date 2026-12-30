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
    participant p2 as run_check_plan
    participant p3 as run_checks
    participant p4 as run_helpers
    participant p5 as parse_args
    participant p6 as git
    participant p7 as prepare_environment
    participant p8 as selected_paths
    participant p9 as check_paths
    participant p10 as recorded
    participant p11 as clean
    participant p12 as exit_status
    participant p13 as CheckError
    participant p14 as coverage_notes
    participant p15 as narrowing
    participant p16 as present_tools
    participant p17 as print (scripts/ci/run_backend_checks.py:main)
    participant p18 as args.checkout.resolve
    participant p19 as unittest.defaultTestLoader.discover
    participant p20 as Path(…).resolve (scripts/ci/run_backend_checks.py:run_pytest_session)
    participant p21 as tempfile.TemporaryDirectory (scripts/ci/run_backend_checks.py:run_check_plan)
    participant p22 as argparse.ArgumentParser
    participant p23 as suite.countTestCases
    participant p24 as Path (scripts/ci/run_backend_checks.py:run_pytest_session)
    participant p25 as parser.add_subparsers
    participant p26 as print (scripts/ci/run_backend_checks.py:run_helpers)
    participant p27 as Path(…).resolve (scripts/ci/run_backend_ch….py:run_pytest_session, 1)
    participant p28 as Path(…).resolve (scripts/ci/run_backend_checks.py:run_check_plan)
    participant p29 as modes.add_parser
    p0->>p1: run_pytest_session
    p0->>p2: run_check_plan
    p0->>p3: run_checks
    p0->>p4: run_helpers
    p0->>p5: parse_args
    p3->>p6: git
    p2->>p7: prepare_environment
    p3->>p8: selected_paths
    p3->>p9: check_paths
    p3->>p10: recorded
    p10->>p11: clean
    p2->>p12: exit_status
    p3->>p13: CheckError
    p1->>p14: coverage_notes
    p10->>p15: narrowing
    p10->>p16: present_tools
    p0-->>p17: print (scripts/ci/run_backend_checks.py:main)(exc, file=sys.stderr)
    p0-->>p18: args.checkout.resolve
    p0-->>p17: print (scripts/ci/run_backend_checks.py:main)(..., file=sys.stderr)
    p4-->>p19: unittest.defaultTestLoader.discover('scripts/ci/tests')
    p1-->>p20: Path(…).resolve (scripts/ci/run_backend_checks.py:run_pytest_session)
    p2-->>p21: tempfile.TemporaryDirectory (scripts/ci/run_backend_checks.py:run_check_plan)(prefix='workchord-check-plan-')
    p5-->>p22: argparse.ArgumentParser(description=__doc__)
    p4-->>p23: suite.countTestCases
    p1-->>p24: Path (scripts/ci/run_backend_checks.py:run_pytest_session)(__file__)
    p5-->>p25: parser.add_subparsers(dest='mode', required=True)
    p4-->>p26: print (scripts/ci/run_backend_checks.py:run_helpers)('No CI helper tests discovered in scripts/ci/tests.', file=sys.stderr)
    p1-->>p27: Path(…).resolve (scripts/ci/run_backend_ch….py:run_pytest_session, 1)
    p2-->>p28: Path(…).resolve (scripts/ci/run_backend_checks.py:run_check_plan)
    p5-->>p29: modes.add_parser('pytest', help='run explicit paths relative to backend/')
```

> Call sequence diagram shows 30 of 178 interactions; 148 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 75 (68 omitted); unresolved 7 of 69 (62 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/ci/run_backend_checks.py:run_helpers` | 2 | - | unresolved | 3 |
| `scripts/ci/run_backend_checks.py:run_helpers` | 2 | - | external | 14 |
| `scripts/ci/run_backend_checks.py:run_pytest_session` | 23 | - | external | 9 |
| `scripts/ci/run_backend_checks.py:run_pytest_session` | 23 | - | unresolved | 3 |
| `scripts/ci/run_backend_checks.py:coverage_notes` | 36 | - | unresolved | 3 |
| `scripts/ci/run_backend_checks.py:coverage_notes` | 36 | - | external | 7 |
| `scripts/ci/run_backend_checks.py:prepare_environment` | 52 | - | external | 12 |
| `scripts/ci/run_backend_checks.py:prepare_environment` | 52 | - | unresolved | 10 |
> Omission summary shows 8 of 30 groups; 22 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 35; effect analysis evaluated: 26, partial: 0, unavailable: 9. Counts include steps omitted from the displayed trace.

Collector observations for 26 source steps with known totals: observed: 144, emitted: 144, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `run_helpers` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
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
    s1 -->|"run_helpers(...)"| s2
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
| `main` | `argv` | `ROOT`, `CheckError`, `sys`, `sys` | - | `run_helpers(...)`, `run_pytest_session(...)`, `run_check_plan(...)`, `run_checks(...)`, `exc.status`, `2` |
| `run_helpers` | `counts_file` | `sys` | - | `5`, `...` |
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
| main | run_helpers | 327 | `run_helpers(...)` |
| run_helpers | unittest.defaultTestLoader.discover | 190 | `unittest.defaultTestLoader.discover('scripts/ci/tests')` |
| run_helpers | suite.countTestCases | 191 | `suite.countTestCases(data not statically known)` |
| run_helpers | print (scripts/ci/run_backend_checks.py:run_helpers) | 192 | `print('No CI helper tests discovered in scripts/ci/tests.', file=sys.stderr)` |
| run_helpers | unittest.TextTestRunner(…).run | 194 | `unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult).run(suite)` |
| run_helpers | unittest.TextTestRunner | 194 | `unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult)` |
| run_helpers | print (scripts/ci/run_backend_checks.py:run_helpers) | 195 | `print(..., flush=True)` |
| run_helpers | len (scripts/ci/run_backend_checks.py:run_helpers) | 195 | `len(result.failures)` |
| run_helpers | len (scripts/ci/run_backend_checks.py:run_helpers) | 196 | `len(result.skipped)` |
| run_helpers | len (scripts/ci/run_backend_checks.py:run_helpers) | 196 | `len(result.errors)` |
| run_helpers | len (scripts/ci/run_backend_checks.py:run_helpers) | 197 | `len(result.expectedFailures)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 336 |
| output | `print` | `main` | 339 |
| output | `print` | `run_helpers` | 192 |
| output | `print` | `run_helpers` | 195 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `run_helpers` | `unittest.defaultTestLoader.discover` | 190 |
| unresolved_call | `run_helpers` | `suite.countTestCases` | 191 |
| unresolved_call | `run_helpers` | `unittest.TextTestRunner(verbosity=2, resultclass=HelperTestResult).run` | 194 |
| external_call | `run_helpers` | `unittest.TextTestRunner` | 194 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
