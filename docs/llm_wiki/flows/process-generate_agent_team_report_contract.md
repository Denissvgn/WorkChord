# generate_agent_team_report_contract

**Entry point:** `main` (`process`)
**Source:** [generate_agent_team_report_contract](../modules/generate_agent_team_report_contract.md)
**Modules touched:** [generate_agent_team_report_contract](../modules/generate_agent_team_report_contract.md)

**Related modules:** [agent_team_setup](../modules/agent_team_setup.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as parse_args
    participant p2 as args.output.resolve
    participant p3 as output.parent.mkdir
    participant p4 as output.write_bytes
    participant p5 as rendered_schema
    participant p6 as argparse.ArgumentParser
    participant p7 as sys.path.insert
    participant p8 as parser.add_argument
    participant p9 as str
    participant p10 as parser.parse_args
    participant p11 as AgentTeamSetupReport.model_json_schema
    participant p12 as (…).encode
    participant p13 as json.dumps
    p0->>p1: parse_args
    p0-->>p2: args.output.resolve
    p0-->>p3: output.parent.mkdir(parents=True, exist_ok=True)
    p0-->>p4: output.write_bytes(rendered_schema(...))
    p0->>p5: rendered_schema
    p1-->>p6: argparse.ArgumentParser(description='Generate the agent-team-setup-report-v1 JSON Schema on demand. The schema is not committed to the repository.')
    p5-->>p7: sys.path.insert(0, str(...))
    p1-->>p8: parser.add_argument('--output', type=Path, required=True, help='Where to write the schema.')
    p5-->>p9: str(BACKEND_ROOT)
    p1-->>p10: parser.parse_args(argv)
    p5-->>p11: AgentTeamSetupReport.model_json_schema(ref_template=' /$defs/{model}', mode='validation')
    p5-->>p12: (…).encode('utf-8')
    p5-->>p13: json.dumps(schema, ensure_ascii=False, indent=2, sort_keys=True)
```

> Call sequence diagram shows 13 of 13 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 7 of 7 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 3, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 11, emitted: 11, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. parse_args"]
    s3["3. argparse.ArgumentParser"]
    s4["4. parser.add_argument"]
    s5["5. parser.parse_args"]
    s6["6. args.output.resolve"]
    s7["7. output.parent.mkdir"]
    s8["8. output.write_bytes"]
    s9["9. rendered_schema"]
    s10["10. sys.path.insert"]
    s11["11. str"]
    s12["12. AgentTeamSetupReport.model_json_schema"]
    s1 -->|"parse_args(argv)"| s2
    s2 -. "argparse.ArgumentParser(description='Generate the agent-team-setup-report-v1 JSON Schema on demand. The schema is not committed to the repository.')" .-> s3
    s2 -. "parser.add_argument('--output', type=Path, required=True, help='Where to write the schema.')" .-> s4
    s2 -. "parser.parse_args(argv)" .-> s5
    s1 -. "args.output.resolve(data not statically known)" .-> s6
    s1 -. "output.parent.mkdir(parents=True, exist_ok=True)" .-> s7
    s1 -. "output.write_bytes(rendered_schema(...))" .-> s8
    s1 -->|"rendered_schema(data not statically known)"| s9
    s9 -. "sys.path.insert(0, str(...))" .-> s10
    s9 -. "str(BACKEND_ROOT)" .-> s11
    s9 -. "AgentTeamSetupReport.model_json_schema(ref_template='#35;/$defs/{model}', mode='validation')" .-> s12
    b0["filesystem_write output.write_bytes"]
    s1 -. "filesystem_write output.write_bytes" .-> b0
    b1["mutation sys.path.insert"]
    s9 -. "mutation sys.path.insert" .-> b1
    click s1 "../modules/generate_agent_team_report_contract.md"
    click s2 "../modules/generate_agent_team_report_contract.md"
    click s9 "../modules/generate_agent_team_report_contract.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv: list[str] \| None` | - | - | `0` |
| `parse_args` | `argv: list[str] \| None` | `Path` | - | `parser.parse_args(...)` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `args.output.resolve` | - | - | - | - |
| `output.parent.mkdir` | - | - | - | - |
| `output.write_bytes` | - | - | - | - |
| `rendered_schema` | - | `BACKEND_ROOT` | `schema[...]`, `schema[...]` | `...` |
| `sys.path.insert` | - | - | - | - |
| `str` | - | - | - | - |
| `AgentTeamSetupReport.model_json_schema` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | parse_args | 56 | `parse_args(argv)` |
| parse_args | argparse.ArgumentParser | 21 | `argparse.ArgumentParser(description='Generate the agent-team-setup-report-v1 JSON Schema on demand. The schema is not committed to the repository.')` |
| parse_args | parser.add_argument | 27 | `parser.add_argument('--output', type=Path, required=True, help='Where to write the schema.')` |
| parse_args | parser.parse_args | 33 | `parser.parse_args(argv)` |
| main | args.output.resolve | 57 | `args.output.resolve(data not statically known)` |
| main | output.parent.mkdir | 58 | `output.parent.mkdir(parents=True, exist_ok=True)` |
| main | output.write_bytes | 59 | `output.write_bytes(rendered_schema(...))` |
| main | rendered_schema | 59 | `rendered_schema(data not statically known)` |
| rendered_schema | sys.path.insert | 37 | `sys.path.insert(0, str(...))` |
| rendered_schema | str | 37 | `str(BACKEND_ROOT)` |
| rendered_schema | AgentTeamSetupReport.model_json_schema | 40 | `AgentTeamSetupReport.model_json_schema(ref_template='#/$defs/{model}', mode='validation')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| filesystem_write | `output.write_bytes` | `main` | 59 |
| mutation | `sys.path.insert` | `rendered_schema` | 37 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `parse_args` | `argparse.ArgumentParser` | 21 |
| unresolved_call | `parse_args` | `parser.add_argument` | 27 |
| unresolved_call | `parse_args` | `parser.parse_args` | 33 |
| unresolved_call | `main` | `args.output.resolve` | 57 |
| unresolved_call | `main` | `output.parent.mkdir` | 58 |
| unresolved_call | `rendered_schema` | `AgentTeamSetupReport.model_json_schema` | 40 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
