# qualify_iteration_job

**Entry point:** `main` (`process`)
**Source:** [qualify_iteration_job](../modules/qualify_iteration_job.md)
**Modules touched:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md), [qualify_iteration_job](../modules/qualify_iteration_job.md)

**Related modules:** [iteration_ci](../modules/iteration_ci.md), [iteration_ci_jobs](../modules/iteration_ci_jobs.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as issue_job
    participant p2 as project_ci_jobs
    participant p3 as aggregate_components
    participant p4 as execution_plan
    participant p5 as committed_source_digest
    participant p6 as _workflow_checks
    participant p7 as Hold
    participant p8 as _git_bytes
    participant p9 as digest
    participant p10 as JobPlan
    participant p11 as Command
    participant p12 as WorkflowJob
    participant p13 as argparse.ArgumentParser
    participant p14 as parser.add_argument
    participant p15 as parser.parse_args
    participant p16 as root.resolve
    participant p17 as bundle.resolve
    participant p18 as bundle.is_relative_to
    participant p19 as RunReceipt
    participant p20 as tempfile.TemporaryDirectory
    participant p21 as Path
    participant p22 as run.data.update
    participant p23 as check_source
    participant p24 as env_file.touch
    participant p25 as runtime_environment
    participant p26 as str (scripts/ci/qualify_iteration_job.py:issue_job)
    p0->>p1: issue_job
    p1->>p2: project_ci_jobs
    p1->>p3: aggregate_components
    p1->>p4: execution_plan
    p1->>p5: committed_source_digest
    p2->>p6: _workflow_checks
    p1->>p7: Hold
    p1->>p8: _git_bytes
    p1->>p9: digest
    p4->>p10: JobPlan
    p4->>p11: Command
    p6->>p12: WorkflowJob
    p0-->>p13: argparse.ArgumentParser(description=__doc__)
    p0-->>p14: parser.add_argument('--repository-root', type=Path, required=True)
    p0-->>p14: parser.add_argument('--bundle', type=Path, required=True)
    p0-->>p14: parser.add_argument('--base-head', required=True)
    p0-->>p14: parser.add_argument('--head', required=True)
    p0-->>p14: parser.add_argument('--job', required=True)
    p0-->>p15: parser.parse_args
    p1-->>p16: root.resolve
    p1-->>p17: bundle.resolve
    p1-->>p18: bundle.is_relative_to(root)
    p1-->>p19: RunReceipt(output, checks=[...], timeout_seconds=plan.timeout)
    p1-->>p20: tempfile.TemporaryDirectory(prefix='workchord-job-')
    p1-->>p21: Path(temp)
    p1-->>p22: run.data.update(revision=head, base_revision=base, workflow_job=plan.identity, source_sha256=check_source(...))
    p1-->>p23: check_source
    p1-->>p24: env_file.touch
    p1-->>p25: runtime_environment
    p1-->>p26: str (scripts/ci/qualify_iteration_job.py:issue_job)(env_file)
```

> Call sequence diagram shows 30 of 176 interactions; 146 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 45 (39 omitted); unresolved 12 of 78 (66 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/cli/iteration_ci.py:project_ci_jobs` | 14 | - | unresolved | 6 |
| `backend/app/cli/iteration_ci.py:project_ci_jobs` | 14 | [backend/app/cli/iteration_ci.py](../modules/iteration_ci.md) | internal | 3 |
| `backend/app/cli/iteration_ci.py:_git_bytes` | 17 | - | external | 1 |
| `backend/app/cli/iteration_ci.py:project_ci_jobs` | 14 | - | external | 3 |
| `backend/app/cli/iteration_ci.py:project_ci_jobs` | 14 | [backend/app/cli/iteration_ci_jobs.py](../modules/iteration_ci_jobs.md) | internal | 3 |
| `backend/app/cli/iteration_ci.py:_workflow_checks` | 24 | [backend/app/cli/iteration_ci_jobs.py](../modules/iteration_ci_jobs.md) | internal | 9 |
| `backend/app/cli/iteration_ci.py:_workflow_checks` | 24 | - | external | 11 |
| `backend/app/cli/iteration_ci.py:_workflow_checks` | 24 | - | unresolved | 12 |
> Omission summary shows 8 of 25 groups; 17 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 54; effect analysis evaluated: 18, partial: 0, unavailable: 36. Counts include steps omitted from the displayed trace.

Collector observations for 18 source steps with known totals: observed: 94, emitted: 94, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `issue_job` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `root.resolve` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `bundle.resolve` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `bundle.is_relative_to` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. argparse.ArgumentParser"]
    s3["3. parser.add_argument"]
    s4["4. parser.add_argument"]
    s5["5. parser.add_argument"]
    s6["6. parser.add_argument"]
    s7["7. parser.add_argument"]
    s8["8. parser.parse_args"]
    s9["9. issue_job"]
    s10["10. root.resolve"]
    s11["11. bundle.resolve"]
    s12["12. bundle.is_relative_to"]
    s1 -. "argparse.ArgumentParser(description=__doc__)" .-> s2
    s1 -. "parser.add_argument('--repository-root', type=Path, required=True)" .-> s3
    s1 -. "parser.add_argument('--bundle', type=Path, required=True)" .-> s4
    s1 -. "parser.add_argument('--base-head', required=True)" .-> s5
    s1 -. "parser.add_argument('--head', required=True)" .-> s6
    s1 -. "parser.add_argument('--job', required=True)" .-> s7
    s1 -. "parser.parse_args(data not statically known)" .-> s8
    s1 -->|"issue_job(args.repository_root, args.bundle, args.base_head, args.head, args.job)"| s9
    s9 -. "root.resolve(data not statically known)" .-> s10
    s9 -. "bundle.resolve(data not statically known)" .-> s11
    s9 -. "bundle.is_relative_to(root)" .-> s12
    b0["mutation run.data.update"]
    s9 -. "mutation run.data.update" .-> b0
    b1["filesystem_write shutil.copyfile"]
    s9 -. "filesystem_write shutil.copyfile" .-> b1
    b2["filesystem_write env_file.write_text"]
    s9 -. "filesystem_write env_file.write_text" .-> b2
    b3["filesystem_write shutil.copytree"]
    s9 -. "filesystem_write shutil.copytree" .-> b3
    click s1 "../modules/qualify_iteration_job.md"
    click s9 "../modules/qualify_iteration_job.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | - | `Path`, `Path` | - | `issue_job(...)` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `issue_job` | `root`, `bundle`, `base`, `head`, `job_name` | - | `env[...]`, `env[...]`, `run.data[...]` | `run.exit_code` |
| `root.resolve` | - | - | - | - |
| `bundle.resolve` | - | - | - | - |
| `bundle.is_relative_to` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 72 | `argparse.ArgumentParser(description=__doc__)` |
| main | parser.add_argument | 73 | `parser.add_argument('--repository-root', type=Path, required=True)` |
| main | parser.add_argument | 74 | `parser.add_argument('--bundle', type=Path, required=True)` |
| main | parser.add_argument | 75 | `parser.add_argument('--base-head', required=True)` |
| main | parser.add_argument | 76 | `parser.add_argument('--head', required=True)` |
| main | parser.add_argument | 77 | `parser.add_argument('--job', required=True)` |
| main | parser.parse_args | 78 | `parser.parse_args(data not statically known)` |
| main | issue_job | 79 | `issue_job(args.repository_root, args.bundle, args.base_head, args.head, args.job)` |
| issue_job | root.resolve | 16 | `root.resolve(data not statically known)` |
| issue_job | bundle.resolve | 17 | `bundle.resolve(data not statically known)` |
| issue_job | bundle.is_relative_to | 18 | `bundle.is_relative_to(root)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `run.data.update` | `issue_job` | 39 |
| filesystem_write | `shutil.copyfile` | `issue_job` | 52 |
| filesystem_write | `env_file.write_text` | `issue_job` | 60 |
| filesystem_write | `shutil.copytree` | `issue_job` | 64 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 72 |
| unresolved_call | `main` | `parser.add_argument` | 73 |
| unresolved_call | `main` | `parser.add_argument` | 74 |
| unresolved_call | `main` | `parser.add_argument` | 75 |
| unresolved_call | `main` | `parser.add_argument` | 76 |
| unresolved_call | `main` | `parser.add_argument` | 77 |
| unresolved_call | `main` | `parser.parse_args` | 78 |
| unresolved_call | `issue_job` | `root.resolve` | 16 |
| unresolved_call | `issue_job` | `bundle.resolve` | 17 |
| unresolved_call | `issue_job` | `bundle.is_relative_to` | 18 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
