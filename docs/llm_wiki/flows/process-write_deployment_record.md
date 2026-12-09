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
    participant p1 as take_snapshot
    participant p2 as build_record
    participant p3 as write_record
    participant p4 as parser
    participant p5 as write_json
    participant p6 as project_images
    participant p7 as project_volumes
    participant p8 as compose_images
    participant p9 as source_identity
    participant p10 as replaced_deployment
    participant p11 as container_service
    participant p12 as image_identity
    participant p13 as replaced_by_record
    participant p14 as read_record
    participant p15 as service_images
    participant p16 as database_volumes
    participant p17 as acceptance_receipt_identity
    participant p18 as warn
    participant p19 as release_version
    participant p20 as parse_json_lines
    participant p21 as git
    participant p22 as docker
    participant p23 as with_overrides
    participant p24 as Path (scripts/server/write_deployment_record.py:main)
    participant p25 as parser().parse_args
    participant p26 as args.folder.resolve
    participant p27 as print (scripts/server/write_deployment_record.py:main)
    participant p28 as argparse.ArgumentParser
    participant p29 as Path (scripts/server/write_depl…ment_record.py:write_json)
    p0->>p1: take_snapshot
    p0->>p2: build_record
    p0->>p3: write_record
    p0->>p4: parser
    p0->>p5: write_json
    p1->>p6: project_images
    p1->>p7: project_volumes
    p2->>p8: compose_images
    p2->>p9: source_identity
    p2->>p10: replaced_deployment
    p8->>p11: container_service
    p6->>p12: image_identity
    p10->>p13: replaced_by_record
    p1->>p14: read_record
    p1->>p15: service_images
    p2->>p16: database_volumes
    p2->>p17: acceptance_receipt_identity
    p1->>p18: warn
    p2->>p19: release_version
    p8->>p20: parse_json_lines
    p9->>p21: git
    p6->>p22: docker
    p10->>p23: with_overrides
    p0-->>p24: Path (scripts/server/write_deployment_record.py:main)(destination)
    p0-->>p25: parser().parse_args(argv)
    p0-->>p26: args.folder.resolve
    p0-->>p27: print (scripts/server/write_deployment_record.py:main)(...)
    p0-->>p27: print (scripts/server/write_deployment_record.py:main)(...)
    p4-->>p28: argparse.ArgumentParser(description=__doc__)
    p5-->>p29: Path (scripts/server/write_depl…ment_record.py:write_json)(destination)
```

> Call sequence diagram shows 30 of 194 interactions; 164 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 54 (49 omitted); unresolved 2 of 93 (91 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/server/write_deployment_record.py:parser` | 3 | - | unresolved | 14 |
| `scripts/server/write_deployment_record.py:write_json` | 21 | - | unresolved | 2 |
| `scripts/server/write_deployment_record.py:write_json` | 21 | - | external | 5 |
| `scripts/server/write_deployment_record.py:project_images` | 31 | - | unresolved | 11 |
| `scripts/server/write_deployment_record.py:docker` | 33 | - | unresolved | 1 |
| `scripts/server/write_deployment_record.py:docker` | 33 | - | external | 1 |
| `scripts/server/write_deployment_record.py:project_images` | 31 | - | external | 2 |
| `scripts/server/write_deployment_record.py:project_images` | 31 | [scripts/server/write_deployment_record.py](../modules/write_deployment_record.md) | internal | 1 |
> Omission summary shows 8 of 49 groups; 41 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 48; effect analysis evaluated: 47, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 48 source steps with known totals: observed: 161, emitted: 160, omitted: 1. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `parser().parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser` | `available` | `partial` | `available` | `10` | `9` | `1` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `argument_parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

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
    b1["output print"]
    s1 -. "output print" .-> b1
    click s1 "../modules/write_deployment_record.md"
    click s3 "../modules/write_deployment_record.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv` | `RECORD_NAME` | `args.env_file`, `args.compose_file`, `args.credential_sink` | `none` |
| `parser().parse_args` | - | - | - | - |
| `parser` | - | `Path`, `ROOT`, `Path`, `Path`, `Path`, `Path`, `Path`, `Path` | - | `argument_parser` |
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
| main | parser().parse_args | 299 | `parser().parse_args(argv)` |
| main | parser | 299 | `parser(data not statically known)` |
| parser | argparse.ArgumentParser | 279 | `argparse.ArgumentParser(description=__doc__)` |
| parser | argument_parser.add_argument | 280 | `argument_parser.add_argument('--folder', type=Path, default=ROOT, help='The instance folder (the release checkout)')` |
| parser | argument_parser.add_argument | 281 | `argument_parser.add_argument('--project', default='workchord-server')` |
| parser | argument_parser.add_argument | 282 | `argument_parser.add_argument('--env-file', type=Path)` |
| parser | argument_parser.add_argument | 283 | `argument_parser.add_argument('--compose-file', action='append', default=None, help='Relative to the folder; repeatable')` |
| parser | argument_parser.add_argument | 284 | `argument_parser.add_argument('--credential-sink', type=Path)` |
| parser | argument_parser.add_argument | 285 | `argument_parser.add_argument('--output', type=Path)` |
| parser | argument_parser.add_argument | 286 | `argument_parser.add_argument('--receipt', type=Path, help='The accepted acceptance receipt this record belongs to; its digest is verified and named')` |
| parser | argument_parser.add_argument | 287 | `argument_parser.add_argument('--operator')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 309 |
| output | `print` | `main` | 313 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `parser().parse_args` | 299 |
| external_call | `parser` | `argparse.ArgumentParser` | 279 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 280 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 281 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 282 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 283 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 284 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 285 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 286 |
| unresolved_call | `parser` | `argument_parser.add_argument` | 287 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

Writes the deployment record of a self-hosted instance atomically: the exact image identities of every service, source revision, release version, Compose project, folder, database volumes, time, operator and the deployment it replaces. An existing record is archived first, and the record holds paths and identities but no secrets.
