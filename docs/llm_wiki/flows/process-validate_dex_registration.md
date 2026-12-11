# validate_dex_registration

**Entry point:** `main` (`process`)
**Source:** [validate_dex_registration](../modules/validate_dex_registration.md)
**Modules touched:** [validate_dex_registration](../modules/validate_dex_registration.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as argparse.ArgumentParser
    participant p2 as parser.add_argument
    participant p3 as parser.parse_args
    participant p4 as yaml.safe_load
    participant p5 as args.config.read_text
    participant p6 as parser.exit
    participant p7 as isinstance
    participant p8 as os.environ.get
    participant p9 as str(…).rstrip
    participant p10 as str
    participant p11 as config.get
    participant p12 as issuer.rstrip
    participant p13 as print
    participant p14 as client.get
    participant p15 as len
    participant p16 as matches[…].get
    p0-->>p1: argparse.ArgumentParser(description=__doc__)
    p0-->>p2: parser.add_argument('config', type=Path)
    p0-->>p3: parser.parse_args(argv)
    p0-->>p4: yaml.safe_load(args.config.read_text(...))
    p0-->>p5: args.config.read_text(encoding='utf-8')
    p0-->>p6: parser.exit(2, 'Could not read the Dex configuration.\n')
    p0-->>p7: isinstance(config, dict)
    p0-->>p6: parser.exit(2, 'The Dex configuration must be a mapping.\n')
    p0-->>p8: os.environ.get('OIDC_ISSUER_URL')
    p0-->>p8: os.environ.get('OIDC_CLIENT_ID')
    p0-->>p8: os.environ.get('OIDC_REDIRECT_URI')
    p0-->>p9: str(…).rstrip('/')
    p0-->>p10: str(config.get(...))
    p0-->>p11: config.get('issuer', '')
    p0-->>p12: issuer.rstrip('/')
    p0-->>p6: parser.exit(2, 'OIDC_ISSUER_URL does not match the Dex issuer.\n')
    p0-->>p6: parser.exit(2, 'Set OIDC_CLIENT_ID and OIDC_REDIRECT_URI for managed sign-in.\n')
    p0-->>p11: config.get('staticClients')
    p0-->>p13: print('Dex issuer verified. Client registration is managed by Dex storage.')
    p0-->>p7: isinstance(clients, list)
    p0-->>p6: parser.exit(2, 'Dex staticClients must be a list.\n')
    p0-->>p7: isinstance(client, dict)
    p0-->>p14: client.get('id')
    p0-->>p15: len(matches)
    p0-->>p6: parser.exit(2, 'OIDC_CLIENT_ID must match one Dex static client.\n')
    p0-->>p16: matches[…].get('redirectURIs')
    p0-->>p7: isinstance(redirects, list)
    p0-->>p6: parser.exit(2, 'OIDC_REDIRECT_URI is not registered for the Dex client.\n')
    p0-->>p13: print('Dex issuer, client ID and redirect URI verified.')
```

> Call sequence diagram shows 29 of 29 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 13 of 13 (0 omitted); unresolved 16 of 16 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 11, emitted: 11, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. argparse.ArgumentParser"]
    s3["3. parser.add_argument"]
    s4["4. parser.parse_args"]
    s5["5. yaml.safe_load"]
    s6["6. args.config.read_text"]
    s7["7. parser.exit"]
    s8["8. isinstance"]
    s9["9. parser.exit"]
    s10["10. os.environ.get"]
    s11["11. os.environ.get"]
    s12["12. os.environ.get"]
    s1 -. "argparse.ArgumentParser(description=__doc__)" .-> s2
    s1 -. "parser.add_argument('config', type=Path)" .-> s3
    s1 -. "parser.parse_args(argv)" .-> s4
    s1 -. "yaml.safe_load(args.config.read_text(...))" .-> s5
    s1 -. "args.config.read_text(encoding='utf-8')" .-> s6
    s1 -. "parser.exit(2, 'Could not read the Dex configuration.\n')" .-> s7
    s1 -. "isinstance(config, dict)" .-> s8
    s1 -. "parser.exit(2, 'The Dex configuration must be a mapping.\n')" .-> s9
    s1 -. "os.environ.get('OIDC_ISSUER_URL')" .-> s10
    s1 -. "os.environ.get('OIDC_CLIENT_ID')" .-> s11
    s1 -. "os.environ.get('OIDC_REDIRECT_URI')" .-> s12
    b0["filesystem_read args.config.read_text"]
    s1 -. "filesystem_read args.config.read_text" .-> b0
    b1["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b1
    b2["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b2
    b3["environment_read os.environ.get"]
    s1 -. "environment_read os.environ.get" .-> b3
    b4["output print"]
    s1 -. "output print" .-> b4
    b5["output print"]
    s1 -. "output print" .-> b5
    click s1 "../modules/validate_dex_registration.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `main` | `argv: list[str] \| None` | `Path`, `yaml` | - | `0`, `0` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.parse_args` | - | - | - | - |
| `yaml.safe_load` | - | - | - | - |
| `args.config.read_text` | - | - | - | - |
| `parser.exit` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `parser.exit` | - | - | - | - |
| `os.environ.get` | - | - | - | - |
| `os.environ.get` | - | - | - | - |
| `os.environ.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 11 | `argparse.ArgumentParser(description=__doc__)` |
| main | parser.add_argument | 12 | `parser.add_argument('config', type=Path)` |
| main | parser.parse_args | 13 | `parser.parse_args(argv)` |
| main | yaml.safe_load | 15 | `yaml.safe_load(args.config.read_text(...))` |
| main | args.config.read_text | 15 | `args.config.read_text(encoding='utf-8')` |
| main | parser.exit | 17 | `parser.exit(2, 'Could not read the Dex configuration.\n')` |
| main | isinstance | 18 | `isinstance(config, dict)` |
| main | parser.exit | 19 | `parser.exit(2, 'The Dex configuration must be a mapping.\n')` |
| main | os.environ.get | 20 | `os.environ.get('OIDC_ISSUER_URL')` |
| main | os.environ.get | 21 | `os.environ.get('OIDC_CLIENT_ID')` |
| main | os.environ.get | 22 | `os.environ.get('OIDC_REDIRECT_URI')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| filesystem_read | `args.config.read_text` | `main` | 15 |
| environment_read | `os.environ.get` | `main` | 20 |
| environment_read | `os.environ.get` | `main` | 21 |
| environment_read | `os.environ.get` | `main` | 22 |
| output | `print` | `main` | 29 |
| output | `print` | `main` | 39 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 11 |
| unresolved_call | `main` | `parser.add_argument` | 12 |
| unresolved_call | `main` | `parser.parse_args` | 13 |
| unresolved_call | `main` | `parser.exit` | 17 |
| external_call | `main` | `isinstance` | 18 |
| unresolved_call | `main` | `parser.exit` | 19 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
