# write_deployment_record

**Entry point:** `main` (`process`)
**Source:** [write_deployment_record](../modules/write_deployment_record.md)
**Modules touched:** [write_deployment_record](../modules/write_deployment_record.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as build_record
    participant p2 as parser
    participant p3 as write_record
    participant p4 as project_volumes
    participant p5 as compose_images
    participant p6 as source_identity
    participant p7 as replaced_deployment
    participant p8 as project_images
    participant p9 as container_service
    participant p10 as image_identity
    participant p11 as database_volumes
    participant p12 as acceptance_receipt_identity
    participant p13 as release_version
    participant p14 as parse_json_lines
    participant p15 as git
    participant p16 as docker
    participant p17 as Path (scripts/server/write_deployment_record.py:main)
    participant p18 as parser().parse_args
    participant p19 as args.folder.resolve
    participant p20 as print
    participant p21 as argparse.ArgumentParser
    participant p22 as Path(…).resolve
    participant p23 as Path (scripts/server/write_depl…nt_record.py:write_record)
    participant p24 as argument_parser.add_argument
    participant p25 as Path (scripts/server/write_depl…nt_record.py:build_record)
    participant p26 as destination.parent.mkdir
    participant p27 as str (scripts/server/write_depl…nt_record.py:build_record)
    participant p28 as destination.is_file (scripts/server/write_depl…nt_record.py:write_record)
    p0->>p1: build_record
    p0->>p2: parser
    p0->>p3: write_record
    p1->>p4: project_volumes
    p1->>p5: compose_images
    p1->>p6: source_identity
    p1->>p7: replaced_deployment
    p7->>p8: project_images
    p5->>p9: container_service
    p5->>p10: image_identity
    p1->>p11: database_volumes
    p1->>p12: acceptance_receipt_identity
    p1->>p13: release_version
    p5->>p14: parse_json_lines
    p6->>p15: git
    p4->>p16: docker
    p0-->>p17: Path (scripts/server/write_deployment_record.py:main)(destination)
    p0-->>p18: parser().parse_args(argv)
    p0-->>p19: args.folder.resolve
    p0-->>p20: print(...)
    p2-->>p21: argparse.ArgumentParser(description=__doc__)
    p1-->>p22: Path(…).resolve
    p3-->>p23: Path (scripts/server/write_depl…nt_record.py:write_record)(destination)
    p2-->>p24: argument_parser.add_argument('--folder', type=Path, default=ROOT, help='The instance folder (the release checkout)')
    p1-->>p25: Path (scripts/server/write_depl…nt_record.py:build_record)(args.folder)
    p3-->>p26: destination.parent.mkdir(parents=True, exist_ok=True)
    p2-->>p24: argument_parser.add_argument('--project', default='workchord-server')
    p1-->>p27: str (scripts/server/write_depl…nt_record.py:build_record)(...)
    p3-->>p28: destination.is_file (scripts/server/write_depl…nt_record.py:write_record)
    p2-->>p24: argument_parser.add_argument('--env-file', type=Path)
```

> Call sequence diagram shows 30 of 145 interactions; 115 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 48 (42 omitted); unresolved 8 of 72 (64 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/server/write_deployment_record.py:parser` | 3 | - | unresolved | 9 |
| `scripts/server/write_deployment_record.py:build_record` | 19 | - | external | 10 |
| `scripts/server/write_deployment_record.py:database_volumes` | 25 | - | unresolved | 1 |
| `scripts/server/write_deployment_record.py:project_volumes` | 27 | - | unresolved | 1 |
| `scripts/server/write_deployment_record.py:docker` | 29 | - | unresolved | 1 |
| `scripts/server/write_deployment_record.py:docker` | 29 | - | external | 1 |
| `scripts/server/write_deployment_record.py:project_volumes` | 27 | - | external | 1 |
| `scripts/server/write_deployment_record.py:parse_json_lines` | 34 | - | unresolved | 4 |
> Omission summary shows 8 of 35 groups; 27 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 26; effect analysis evaluated: 26, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 26 source steps with known totals: observed: 87, emitted: 87, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. parser().parse_args"]
    s3["3. parser"]
    s4["4. argparse.ArgumentParser"]
    s5["5. argument_parser.add_argument"]
    s6["6. argument_parser.add_argument"]
    s7["7. argument_parser.add_argument"]
    s8["8. argument_parser.add_argument"]
    s9["9. argument_parser.add_argument"]
    s10["10. argument_parser.add_argument"]
    s11["11. argument_parser.add_argument"]
    s12["12. argument_parser.add_argument"]
    s1 -. "parser().parse_args(argv)" .-> s2
    s1 -->|"parser(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser(description=__doc__)" .-> s4
    s3 -. "argument_parser.add_argument('--folder', type=Path, default=ROOT, help='The instance folder (the release checkout)')" .-> s5
    s3 -. "argument_parser.add_argument('--project', default='workchord-server')" .-> s6
    s3 -. "argument_parser.add_argument('--env-file', type=Path)" .-> s7
    s3 -. "argument_parser.add_argument('--compose-file', action='append', default=None, help='Relative to the folder; repeatable')" .-> s8
    s3 -. "argument_parser.add_argument('--credential-sink', type=Path)" .-> s9
    s3 -. "argument_parser.add_argument('--output', type=Path)" .-> s10
    s3 -. "argument_parser.add_argument('--receipt', type=Path, help='The accepted acceptance receipt this record belongs to; its digest is verified and named')" .-> s11
    s3 -. "argument_parser.add_argument('--operator')" .-> s12
    b0["output print"]
    s1 -. "output print" .-> b0
    click s1 "../modules/write_deployment_record.md"
    click s3 "../modules/write_deployment_record.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv` | `RECORD_NAME` | `args.env_file`, `args.compose_file`, `args.credential_sink` | - |
| `parser().parse_args` | - | - | - | - |
| `parser` | - | `Path`, `ROOT`, `Path`, `Path`, `Path`, `Path`, `Path` | - | `argument_parser` |
| `argparse.ArgumentParser` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |
| `argument_parser.add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | parser().parse_args | 214 | `parser().parse_args(argv)` |
| main | parser | 214 | `parser(data not statically known)` |
| parser | argparse.ArgumentParser | 197 | `argparse.ArgumentParser(description=__doc__)` |
| parser | argument_parser.add_argument | 198 | `argument_parser.add_argument('--folder', type=Path, default=ROOT, help='The instance folder (the release checkout)')` |
| parser | argument_parser.add_argument | 199 | `argument_parser.add_argument('--project', default='workchord-server')` |
| parser | argument_parser.add_argument | 200 | `argument_parser.add_argument('--env-file', type=Path)` |
| parser | argument_parser.add_argument | 201 | `argument_parser.add_argument('--compose-file', action='append', default=None, help='Relative to the folder; repeatable')` |
| parser | argument_parser.add_argument | 202 | `argument_parser.add_argument('--credential-sink', type=Path)` |
| parser | argument_parser.add_argument | 203 | `argument_parser.add_argument('--output', type=Path)` |
| parser | argument_parser.add_argument | 204 | `argument_parser.add_argument('--receipt', type=Path, help='The accepted acceptance receipt this record belongs to; its digest is verified and named')` |
| parser | argument_parser.add_argument | 205 | `argument_parser.add_argument('--operator')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 224 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `parser().parse_args` | 214 |
| external_call | `parser` | `argparse.ArgumentParser` | 197 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 198 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 199 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 200 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 201 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 202 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 203 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 204 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 205 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

Writes the deployment record of a self-hosted instance atomically: the exact image identities of every service, source revision, release version, Compose project, folder, database volumes, time, operator and the deployment it replaces. An existing record is archived first, and the record holds paths and identities but no secrets.
