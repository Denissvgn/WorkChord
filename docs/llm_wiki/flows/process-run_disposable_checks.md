# run_disposable_checks

**Entry point:** `main` (`process`)
**Source:** [run_disposable_checks](../modules/run_disposable_checks.md)
**Modules touched:** [run_disposable_checks](../modules/run_disposable_checks.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as run_frontend
    participant p2 as parse_args
    participant p3 as bind_source
    participant p4 as validate_results
    participant p5 as runtime_environment
    participant p6 as validate_admin_url
    participant p7 as require_free_browser_ports
    participant p8 as partition_problems
    participant p9 as list_test_files
    participant p10 as check_part_ran
    participant p11 as pretest_files
    participant p12 as Path (scripts/ci/run_disposable_checks.py:main)
    participant p13 as '/'.join
    participant p14 as tempfile.mkdtemp
    participant p15 as RunReceipt
    participant p16 as SystemExit
    participant p17 as str (scripts/ci/run_disposable_checks.py:main)
    participant p18 as map
    participant p19 as run.finalizers.append
    participant p20 as report_frontend
    participant p21 as tempfile.TemporaryDirectory
    participant p22 as run.cleanups.append
    participant p23 as run.validators.append (scripts/ci/run_disposable_checks.py:main)
    participant p24 as env.get (scripts/ci/run_disposable_checks.py:main)
    participant p25 as run.run (scripts/ci/run_disposable_checks.py:main)
    p0->>p1: run_frontend
    p0->>p2: parse_args
    p0->>p3: bind_source
    p0->>p4: validate_results
    p0->>p5: runtime_environment
    p0->>p6: validate_admin_url
    p0->>p7: require_free_browser_ports
    p1->>p8: partition_problems
    p1->>p9: list_test_files
    p1->>p10: check_part_ran
    p8->>p11: pretest_files
    p0-->>p12: Path (scripts/ci/run_disposable_checks.py:main)(tempfile.mkdtemp(...))
    p0-->>p13: '/'.join(map(...))
    p0-->>p14: tempfile.mkdtemp(prefix='workchord-checks-')
    p0-->>p15: RunReceipt(output, checks=selected, timeout_seconds=args.timeout_seconds)
    p0-->>p16: SystemExit(str(...))
    p0-->>p17: str (scripts/ci/run_disposable_checks.py:main)(exc)
    p0-->>p18: map(str, args.test_part)
    p0-->>p19: run.finalizers.append(...)
    p0-->>p20: report_frontend(run, limits=FRONTEND_LIMITS, requested=args.timeout_seconds, listed=state[...], progress=..., junit=..., part=part)
    p0-->>p21: tempfile.TemporaryDirectory(prefix='workchord-runtime-')
    p0-->>p22: run.cleanups.append(workspace.cleanup)
    p0-->>p23: run.validators.append (scripts/ci/run_disposable_checks.py:main)(...)
    p0-->>p12: Path (scripts/ci/run_disposable_checks.py:main)(workspace.name)
    p0-->>p17: str (scripts/ci/run_disposable_checks.py:main)(...)
    p0-->>p17: str (scripts/ci/run_disposable_checks.py:main)(...)
    p0-->>p24: env.get (scripts/ci/run_disposable_checks.py:main)('POSTGRES_ADMIN_URL', '')
    p0-->>p17: str (scripts/ci/run_disposable_checks.py:main)(...)
    p0-->>p25: run.run (scripts/ci/run_disposable_checks.py:main)('python-version', [...], cwd=scratch, env=env, timeout=30)
    p0-->>p25: run.run (scripts/ci/run_disposable_checks.py:main)('contract', [...], cwd=scratch, env=env, timeout=120)
```

> Call sequence diagram shows 30 of 210 interactions; 180 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 12 of 95 (83 omitted); unresolved 7 of 102 (95 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/ci/run_disposable_checks.py:parse_args` | 2 | - | external | 10 |
| `scripts/ci/run_disposable_checks.py:parse_args` | 2 | - | unresolved | 25 |
| `scripts/ci/run_disposable_checks.py:bind_source` | 47 | - | unresolved | 5 |
| `scripts/ci/run_disposable_checks.py:bind_source` | 47 | - | external | 1 |
| `scripts/ci/run_disposable_checks.py:validate_results` | 57 | - | external | 6 |
| `scripts/ci/run_disposable_checks.py:validate_results` | 57 | - | unresolved | 11 |
| `scripts/ci/run_disposable_checks.py:runtime_environment` | 76 | - | external | 2 |
| `scripts/ci/run_disposable_checks.py:runtime_environment` | 76 | - | unresolved | 2 |
> Omission summary shows 8 of 24 groups; 16 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 14; effect analysis evaluated: 13, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 14 source steps with known totals: observed: 126, emitted: 106, omitted: 20. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `41` | `21` | `20` |
| `parse_args` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_mutually_exclusive_group` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `mode.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `mode.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `mode.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. parse_args"]
    s3["3. argparse.ArgumentParser"]
    s4["4. parser.add_argument"]
    s5["5. parser.add_mutually_exclusive_group"]
    s6["6. mode.add_argument"]
    s7["7. mode.add_argument"]
    s8["8. mode.add_argument"]
    s9["9. parser.add_argument"]
    s10["10. parser.add_argument"]
    s11["11. parser.add_argument"]
    s12["12. parser.add_argument"]
    s1 -->|"parse_args(data not statically known)"| s2
    s2 -. "argparse.ArgumentParser(description=__doc__)" .-> s3
    s2 -. "parser.add_argument('--output', type=Path)" .-> s4
    s2 -. "parser.add_mutually_exclusive_group(data not statically known)" .-> s5
    s2 -. "mode.add_argument('--scope', choices=[...])" .-> s6
    s2 -. "mode.add_argument('--browser-only', action='store_true')" .-> s7
    s2 -. "mode.add_argument('--backend-only', action='store_true')" .-> s8
    s2 -. "parser.add_argument('--shard', choices=(...), help='Partition a full database scope')" .-> s9
    s2 -. "parser.add_argument('--full-backend', action='store_true')" .-> s10
    s2 -. "parser.add_argument('--managed-browser', action='store_true')" .-> s11
    s2 -. "parser.add_argument('--planning-browser', action='store_true')" .-> s12
    b0["mutation run.finalizers.append"]
    s1 -. "mutation run.finalizers.append" .-> b0
    b1["mutation run.cleanups.append"]
    s1 -. "mutation run.cleanups.append" .-> b1
    b2["mutation run.validators.append"]
    s1 -. "mutation run.validators.append" .-> b2
    b3["mutation run.finalizers.append"]
    s1 -. "mutation run.finalizers.append" .-> b3
    b4["mutation run.validators.append"]
    s1 -. "mutation run.validators.append" .-> b4
    b5["filesystem_write shutil.copytree"]
    s1 -. "filesystem_write shutil.copytree" .-> b5
    b6["filesystem_write shutil.copyfile"]
    s1 -. "filesystem_write shutil.copyfile" .-> b6
    b7["filesystem_write shutil.copyfile"]
    s1 -. "filesystem_write shutil.copyfile" .-> b7
    click s1 "../modules/run_disposable_checks.md"
    click s2 "../modules/run_disposable_checks.md"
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
| `main` | - | `FRONTEND_LIMITS`, `source_digest`, `PLAYWRIGHT_VERSION`, `ROOT`, `sys`, `sys`, `ROOT`, `sys` | `run.data[...]`, `run.data[...]`, `env[...]`, `app_env[...]` | `run.exit_code` |
| `parse_args` | - | `Path`, `FRONTEND_STEPS`, `positive_seconds` | `args.test_part` | `(...)` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_mutually_exclusive_group` | - | - | - | - |
| `mode.add_argument` | - | - | - | - |
| `mode.add_argument` | - | - | - | - |
| `mode.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | parse_args | 271 | `parse_args(data not statically known)` |
| parse_args | argparse.ArgumentParser | 224 | `argparse.ArgumentParser(description=__doc__)` |
| parse_args | parser.add_argument | 225 | `parser.add_argument('--output', type=Path)` |
| parse_args | parser.add_mutually_exclusive_group | 226 | `parser.add_mutually_exclusive_group(data not statically known)` |
| parse_args | mode.add_argument | 227 | `mode.add_argument('--scope', choices=[...])` |
| parse_args | mode.add_argument | 228 | `mode.add_argument('--browser-only', action='store_true')` |
| parse_args | mode.add_argument | 229 | `mode.add_argument('--backend-only', action='store_true')` |
| parse_args | parser.add_argument | 230 | `parser.add_argument('--shard', choices=(...), help='Partition a full database scope')` |
| parse_args | parser.add_argument | 231 | `parser.add_argument('--full-backend', action='store_true')` |
| parse_args | parser.add_argument | 232 | `parser.add_argument('--managed-browser', action='store_true')` |
| parse_args | parser.add_argument | 233 | `parser.add_argument('--planning-browser', action='store_true')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `run.finalizers.append` | `main` | 282 |
| mutation | `run.cleanups.append` | `main` | 289 |
| mutation | `run.validators.append` | `main` | 290 |
| mutation | `run.finalizers.append` | `main` | 313 |
| mutation | `run.validators.append` | `main` | 325 |
| filesystem_write | `shutil.copytree` | `main` | 328 |
| filesystem_write | `shutil.copyfile` | `main` | 335 |
| filesystem_write | `shutil.copyfile` | `main` | 349 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `parse_args` | `argparse.ArgumentParser` | 224 |
| unresolved_call | `parse_args` | `parser.add_argument` | 225 |
| unresolved_call | `parse_args` | `parser.add_mutually_exclusive_group` | 226 |
| unresolved_call | `parse_args` | `mode.add_argument` | 227 |
| unresolved_call | `parse_args` | `mode.add_argument` | 228 |
| unresolved_call | `parse_args` | `mode.add_argument` | 229 |
| unresolved_call | `parse_args` | `parser.add_argument` | 230 |
| unresolved_call | `parse_args` | `parser.add_argument` | 231 |
| unresolved_call | `parse_args` | `parser.add_argument` | 232 |
| unresolved_call | `parse_args` | `parser.add_argument` | 233 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

The runner supplies its exact Python executable to the managed browser and copies the inbox dispatch helper beside the scenario. Node launches the worker through that absolute executable, retaining the backend dependency environment even when a different Python is on `PATH`. The helper requires the owned disposable database and invocation nonce before starting delivery.

The selected scope determines prerequisites, commands and required artifacts. SQLite runs without a PostgreSQL admin endpoint; PostgreSQL uses a validated loopback cluster; frontend owns its JUnit, lint and build outcomes; browser-only mode provisions the isolated application and Playwright scenario without repeating those suites. Existing combined command-line modes remain available.

The runner writes an initial receipt before commands, streams command logs with periodic heartbeats, records stage durations, and enforces command/run deadlines. Workflow setup time reduces the remaining budget so cleanup and uploads have reserved headroom. Missing evidence, nonzero commands, source changes and unsuccessful cleanup fail the run. Graceful cancellation is recorded; a hard-killed run remains incomplete. The browser invocation nonce and active-port ownership checks remain enforced.
