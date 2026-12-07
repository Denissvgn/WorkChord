# explorer_cards

**Entry point:** `main` (`process`)
**Source:** [explorer_cards](../modules/explorer_cards.md)
**Modules touched:** [explorer_cards](../modules/explorer_cards.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as convert_document
    participant p2 as load_batch
    participant p3 as run_import
    participant p4 as write_batch
    participant p5 as _summarize
    participant p6 as _read_document_data
    participant p7 as _card
    participant p8 as _decimal_text
    participant p9 as _provider
    participant p10 as _tokens_from
    participant p11 as _max_output
    participant p12 as _benchmarks
    participant p13 as import_request
    participant p14 as ConvertError
    participant p15 as _knowledge_cutoff
    participant p16 as _modalities
    participant p17 as _split_items
    participant p18 as argparse.ArgumentParser
    participant p19 as parser.add_subparsers
    participant p20 as commands.add_parser
    participant p21 as convert.add_argument
    participant p22 as imports.add_argument
    participant p23 as parser.parse_args
    participant p24 as args.explorer.read_text
    p0->>p1: convert_document
    p0->>p2: load_batch
    p0->>p3: run_import
    p0->>p4: write_batch
    p0->>p5: _summarize
    p1->>p6: _read_document_data
    p1->>p7: _card
    p7->>p8: _decimal_text
    p7->>p9: _provider
    p7->>p10: _tokens_from
    p7->>p11: _max_output
    p7->>p12: _benchmarks
    p3->>p13: import_request
    p1->>p14: ConvertError
    p7->>p15: _knowledge_cutoff
    p7->>p16: _modalities
    p12->>p17: _split_items
    p0-->>p18: argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p0-->>p19: parser.add_subparsers(dest='command', required=True)
    p0-->>p20: commands.add_parser('convert', help='write the card batch from the explorer document')
    p0-->>p21: convert.add_argument('--explorer', type=Path, required=True, help='path to the explorer HTML document')
    p0-->>p21: convert.add_argument('--out', type=Path, default=DEFAULT_CARDS, help='batch file to write')
    p0-->>p20: commands.add_parser('import', help='dry run, then optionally apply, a card batch')
    p0-->>p22: imports.add_argument('--cards', type=Path, default=DEFAULT_CARDS, help='batch file to load')
    p0-->>p22: imports.add_argument('--base-url', required=True, help='API origin, for example http://127.0.0.1:8000')
    p0-->>p22: imports.add_argument('--apply', action='store_true', help='run the real import after a clean dry run')
    p0-->>p22: imports.add_argument('--rationale', default='Load the model cards from the routing explorer.')
    p0-->>p22: imports.add_argument('--correlation-id', default='model-cards-explorer-import')
    p0-->>p23: parser.parse_args(argv)
    p0-->>p24: args.explorer.read_text(encoding='utf-8')
```

> Call sequence diagram shows 30 of 157 interactions; 127 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 52 (51 omitted); unresolved 12 of 74 (62 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/model_cards/explorer_cards.py:_read_document_data` | 15 | - | external | 5 |
| `scripts/model_cards/explorer_cards.py:_read_document_data` | 15 | [scripts/model_cards/explorer_cards.py](../modules/explorer_cards.md) | internal | 1 |
| `scripts/model_cards/explorer_cards.py:_read_document_data` | 15 | - | unresolved | 2 |
| `scripts/model_cards/explorer_cards.py:_decimal_text` | 25 | - | external | 1 |
| `scripts/model_cards/explorer_cards.py:_decimal_text` | 25 | [scripts/model_cards/explorer_cards.py](../modules/explorer_cards.md) | internal | 1 |
| `scripts/model_cards/explorer_cards.py:_card` | 24 | [scripts/model_cards/explorer_cards.py](../modules/explorer_cards.md) | internal | 4 |
| `scripts/model_cards/explorer_cards.py:_card` | 24 | - | unresolved | 7 |
| `scripts/model_cards/explorer_cards.py:_card` | 24 | - | external | 4 |
> Omission summary shows 8 of 41 groups; 33 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 32; effect analysis evaluated: 23, partial: 1, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 24 source steps with known totals: observed: 139, emitted: 135, omitted: 4. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `25` | `21` | `4` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `convert.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `convert.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `commands.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `imports.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `imports.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `imports.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `imports.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `imports.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. argparse.ArgumentParser"]
    s3["3. parser.add_subparsers"]
    s4["4. commands.add_parser"]
    s5["5. convert.add_argument"]
    s6["6. convert.add_argument"]
    s7["7. commands.add_parser"]
    s8["8. imports.add_argument"]
    s9["9. imports.add_argument"]
    s10["10. imports.add_argument"]
    s11["11. imports.add_argument"]
    s12["12. imports.add_argument"]
    s1 -. "argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)" .-> s2
    s1 -. "parser.add_subparsers(dest='command', required=True)" .-> s3
    s1 -. "commands.add_parser('convert', help='write the card batch from the explorer document')" .-> s4
    s1 -. "convert.add_argument('--explorer', type=Path, required=True, help='path to the explorer HTML document')" .-> s5
    s1 -. "convert.add_argument('--out', type=Path, default=DEFAULT_CARDS, help='batch file to write')" .-> s6
    s1 -. "commands.add_parser('import', help='dry run, then optionally apply, a card batch')" .-> s7
    s1 -. "imports.add_argument('--cards', type=Path, default=DEFAULT_CARDS, help='batch file to load')" .-> s8
    s1 -. "imports.add_argument('--base-url', required=True, help='API origin, for example http://127.0.0.1:8000')" .-> s9
    s1 -. "imports.add_argument('--apply', action='store_true', help='run the real import after a clean dry run')" .-> s10
    s1 -. "imports.add_argument('--rationale', default='Load the model cards from the routing explorer.')" .-> s11
    s1 -. "imports.add_argument('--correlation-id', default='model-cards-explorer-import')" .-> s12
    b0["filesystem_read args.explorer.read_text"]
    s1 -. "filesystem_read args.explorer.read_text" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["output print"]
    s1 -. "output print" .-> b2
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
    click s1 "../modules/explorer_cards.md"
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
| `main` | `argv: list[str] \| None` | `argparse`, `Path`, `Path`, `DEFAULT_CARDS`, `Path`, `DEFAULT_CARDS`, `API_KEY_ENV`, `API_KEY_ENV` | - | `0`, `2`, `1`, `0` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_subparsers` | - | - | - | - |
| `commands.add_parser` | - | - | - | - |
| `convert.add_argument` | - | - | - | - |
| `convert.add_argument` | - | - | - | - |
| `commands.add_parser` | - | - | - | - |
| `imports.add_argument` | - | - | - | - |
| `imports.add_argument` | - | - | - | - |
| `imports.add_argument` | - | - | - | - |
| `imports.add_argument` | - | - | - | - |
| `imports.add_argument` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | argparse.ArgumentParser | 541 | `argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)` |
| main | parser.add_subparsers | 542 | `parser.add_subparsers(dest='command', required=True)` |
| main | commands.add_parser | 544 | `commands.add_parser('convert', help='write the card batch from the explorer document')` |
| main | convert.add_argument | 545 | `convert.add_argument('--explorer', type=Path, required=True, help='path to the explorer HTML document')` |
| main | convert.add_argument | 546 | `convert.add_argument('--out', type=Path, default=DEFAULT_CARDS, help='batch file to write')` |
| main | commands.add_parser | 548 | `commands.add_parser('import', help='dry run, then optionally apply, a card batch')` |
| main | imports.add_argument | 549 | `imports.add_argument('--cards', type=Path, default=DEFAULT_CARDS, help='batch file to load')` |
| main | imports.add_argument | 550 | `imports.add_argument('--base-url', required=True, help='API origin, for example http://127.0.0.1:8000')` |
| main | imports.add_argument | 551 | `imports.add_argument('--apply', action='store_true', help='run the real import after a clean dry run')` |
| main | imports.add_argument | 552 | `imports.add_argument('--rationale', default='Load the model cards from the routing explorer.')` |
| main | imports.add_argument | 553 | `imports.add_argument('--correlation-id', default='model-cards-explorer-import')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| filesystem_read | `args.explorer.read_text` | `main` | 557 |
| output | `print` | `main` | 559 |
| output | `print` | `main` | 561 |
| environment_read | `os.environ.get` | `main` | 564 |
| output | `print` | `main` | 566 |
| output | `print` | `main` | 571 |
| output | `print` | `main` | 573 |
| output | `print` | `main` | 574 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `main` | `argparse.ArgumentParser` | 541 |
| unresolved_call | `main` | `parser.add_subparsers` | 542 |
| unresolved_call | `main` | `commands.add_parser` | 544 |
| unresolved_call | `main` | `convert.add_argument` | 545 |
| unresolved_call | `main` | `convert.add_argument` | 546 |
| unresolved_call | `main` | `commands.add_parser` | 548 |
| unresolved_call | `main` | `imports.add_argument` | 549 |
| unresolved_call | `main` | `imports.add_argument` | 550 |
| unresolved_call | `main` | `imports.add_argument` | 551 |
| unresolved_call | `main` | `imports.add_argument` | 552 |
| unresolved_call | `main` | `imports.add_argument` | 553 |
| step_limit | `main` | `first 12 steps` | 0 |

## Behavior

This flow starts at `main` and is classified as `process`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
