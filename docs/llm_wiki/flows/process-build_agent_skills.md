# build_agent_skills

**Entry point:** `main` (`process`)
**Source:** [build_agent_skills](../modules/build_agent_skills.md)
**Modules touched:** [build_agent_skills](../modules/build_agent_skills.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as main
    participant p1 as sync_generated_skill_sources
    participant p2 as adopt_runner_lifecycle
    participant p3 as write_catalog
    participant p4 as freeze_release
    participant p5 as build_release
    participant p6 as validate_archive
    participant p7 as build_codex_plugin
    participant p8 as build_claude_code_plugin
    participant p9 as build_antigravity_skills
    participant p10 as install_skill
    participant p11 as install_handoff_skill
    participant p12 as validate_installed_skill
    participant p13 as rollback_skill
    participant p14 as uninstall_skill
    participant p15 as _parser
    participant p16 as SkillPackError
    participant p17 as _canonical_json
    participant p18 as branch_requires_strict_validation
    participant p19 as validate_catalog
    participant p20 as build_adapters
    participant p21 as generate_catalog
    participant p22 as _verified_role_files
    participant p23 as _release_skill
    participant p24 as _replace_generated_contract_block
    participant p25 as _validated_archive_members
    participant p26 as render_workflow_vocabulary_markdown
    participant p27 as _destination_mutation_lock
    participant p28 as load_workflow_vocabulary
    participant p29 as print
    participant p30 as _parser().parse_args
    p0->>p1: sync_generated_skill_sources
    p0->>p2: adopt_runner_lifecycle
    p0->>p3: write_catalog
    p0->>p4: freeze_release
    p0->>p5: build_release
    p0->>p6: validate_archive
    p0->>p7: build_codex_plugin
    p0->>p8: build_claude_code_plugin
    p0->>p9: build_antigravity_skills
    p0->>p10: install_skill
    p0->>p11: install_handoff_skill
    p0->>p12: validate_installed_skill
    p0->>p13: rollback_skill
    p0->>p14: uninstall_skill
    p0->>p15: _parser
    p0->>p16: SkillPackError
    p0->>p17: _canonical_json
    p0->>p18: branch_requires_strict_validation
    p0->>p19: validate_catalog
    p0->>p20: build_adapters
    p3->>p21: generate_catalog
    p7->>p22: _verified_role_files
    p10->>p23: _release_skill
    p1->>p24: _replace_generated_contract_block
    p6->>p25: _validated_archive_members
    p1->>p26: render_workflow_vocabulary_markdown
    p10->>p27: _destination_mutation_lock
    p1->>p28: load_workflow_vocabulary
    p0-->>p29: print(...)
    p0-->>p30: _parser().parse_args(argv)
```

> Call sequence diagram shows 30 of 1559 interactions; 1529 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 388 (387 omitted); unresolved 1 of 545 (544 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `scripts/build_agent_skills.py:_parser` | 3 | - | external | 6 |
| `scripts/build_agent_skills.py:_parser` | 3 | - | unresolved | 44 |
| `scripts/build_agent_skills.py:main` | 1 | - | unresolved | 21 |
| `scripts/build_agent_skills.py:sync_generated_skill_sources` | 57 | - | unresolved | 19 |
| `scripts/build_agent_skills.py:sync_generated_skill_sources` | 57 | [scripts/build_agent_skills.py](../modules/build_agent_skills.md) | internal | 11 |
| `scripts/build_agent_skills.py:_replace_generated_contract_block` | 60 | [scripts/build_agent_skills.py](../modules/build_agent_skills.md) | internal | 2 |
| `scripts/build_agent_skills.py:_generated_contract_block` | 61 | [scripts/build_agent_skills.py](../modules/build_agent_skills.md) | internal | 1 |
| `scripts/build_agent_skills.py:_generated_block` | 62 | - | unresolved | 4 |
> Omission summary shows 8 of 236 groups; 228 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 627; effect analysis evaluated: 353, partial: 11, unavailable: 263. Counts include steps omitted from the displayed trace.

Collector observations for 364 source steps with known totals: observed: 1757, emitted: 1713, omitted: 44. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `main` | `available` | `partial` | `available` | `29` | `16` | `13` |
| `_parser().parse_args` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_parser` | `available` | `partial` | `available` | `22` | `9` | `13` |
| `argparse.ArgumentParser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_argument` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `parser.add_subparsers` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `subparsers.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `subparsers.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `subparsers.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `subparsers.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `subparsers.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `subparsers.add_parser` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. main"]
    s2["2. _parser().parse_args"]
    s3["3. _parser"]
    s4["4. argparse.ArgumentParser"]
    s5["5. parser.add_argument"]
    s6["6. parser.add_subparsers"]
    s7["7. subparsers.add_parser"]
    s8["8. subparsers.add_parser"]
    s9["9. subparsers.add_parser"]
    s10["10. subparsers.add_parser"]
    s11["11. subparsers.add_parser"]
    s12["12. subparsers.add_parser"]
    s1 -. "_parser().parse_args(argv)" .-> s2
    s1 -->|"_parser(data not statically known)"| s3
    s3 -. "argparse.ArgumentParser(description=__doc__)" .-> s4
    s3 -. "parser.add_argument('--skills-dir', type=Path, default=DEFAULT_SKILLS_DIR, help='Canonical agent-skills directory (default: repository agent-skills)')" .-> s5
    s3 -. "parser.add_subparsers(dest='command', required=True)" .-> s6
    s3 -. "subparsers.add_parser('sync-generated', help='Synchronize shared contract blocks and role openai.yaml adapters')" .-> s7
    s3 -. "subparsers.add_parser(…)" .-> s8
    s3 -. "subparsers.add_parser('contract-json', help='Print the canonical machine-readable assigned-work v1 contract')" .-> s9
    s3 -. "subparsers.add_parser('generate', help='Regenerate catalog.json from role folders')" .-> s10
    s3 -. "subparsers.add_parser('freeze-release', help='Append current exact role versions to the immutable release baseline')" .-> s11
    s3 -. "subparsers.add_parser('validate', help='Validate role folders and catalog.json')" .-> s12
    b0["output print"]
    s1 -. "output print" .-> b0
    b1["output print"]
    s1 -. "output print" .-> b1
    b2["output print"]
    s1 -. "output print" .-> b2
    b3["output print"]
    s1 -. "output print" .-> b3
    b4["output print"]
    s1 -. "output print" .-> b4
    b5["output print"]
    s1 -. "output print" .-> b5
    b6["output print"]
    s1 -. "output print" .-> b6
    b7["output print"]
    s1 -. "output print" .-> b7
    click s1 "../modules/build_agent_skills.md"
    click s3 "../modules/build_agent_skills.md"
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
| `main` | `argv: list[str] \| None` | `REPOSITORY_ROOT`, `REPOSITORY_ROOT`, `ASSIGNED_WORK_V1_CONTRACT`, `SkillPackError`, `sys` | - | `2`, `0` |
| `_parser().parse_args` | - | - | - | - |
| `_parser` | - | `Path`, `DEFAULT_SKILLS_DIR`, `Path`, `Path`, `ROLE_METADATA`, `Path`, `Path`, `Path` | - | `parser` |
| `argparse.ArgumentParser` | - | - | - | - |
| `parser.add_argument` | - | - | - | - |
| `parser.add_subparsers` | - | - | - | - |
| `subparsers.add_parser` | - | - | - | - |
| `subparsers.add_parser` | - | - | - | - |
| `subparsers.add_parser` | - | - | - | - |
| `subparsers.add_parser` | - | - | - | - |
| `subparsers.add_parser` | - | - | - | - |
| `subparsers.add_parser` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| main | _parser().parse_args | 4224 | `_parser().parse_args(argv)` |
| main | _parser | 4224 | `_parser(data not statically known)` |
| _parser | argparse.ArgumentParser | 4124 | `argparse.ArgumentParser(description=__doc__)` |
| _parser | parser.add_argument | 4125 | `parser.add_argument('--skills-dir', type=Path, default=DEFAULT_SKILLS_DIR, help='Canonical agent-skills directory (default: repository agent-skills)')` |
| _parser | parser.add_subparsers | 4131 | `parser.add_subparsers(dest='command', required=True)` |
| _parser | subparsers.add_parser | 4132 | `subparsers.add_parser('sync-generated', help='Synchronize shared contract blocks and role openai.yaml adapters')` |
| _parser | subparsers.add_parser | 4136 | `subparsers.add_parser('adopt-runner-lifecycle', help='Link and write the shared runner lifecycle reference in every role (changes role bytes; a role version bump, catalog write and freeze must follow)')` |
| _parser | subparsers.add_parser | 4141 | `subparsers.add_parser('contract-json', help='Print the canonical machine-readable assigned-work v1 contract')` |
| _parser | subparsers.add_parser | 4145 | `subparsers.add_parser('generate', help='Regenerate catalog.json from role folders')` |
| _parser | subparsers.add_parser | 4146 | `subparsers.add_parser('freeze-release', help='Append current exact role versions to the immutable release baseline')` |
| _parser | subparsers.add_parser | 4150 | `subparsers.add_parser('validate', help='Validate role folders and catalog.json')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| output | `print` | `main` | 4233 |
| output | `print` | `main` | 4240 |
| output | `print` | `main` | 4245 |
| output | `print` | `main` | 4248 |
| output | `print` | `main` | 4254 |
| output | `print` | `main` | 4255 |
| output | `print` | `main` | 4261 |
| output | `print` | `main` | 4264 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `main` | `_parser().parse_args` | 4224 |
| external_call | `_parser` | `argparse.ArgumentParser` | 4124 |
| unresolved_call | `_parser` | `parser.add_argument` | 4125 |
| unresolved_call | `_parser` | `parser.add_subparsers` | 4131 |
| unresolved_call | `_parser` | `subparsers.add_parser` | 4132 |
| unresolved_call | `_parser` | `subparsers.add_parser` | 4136 |
| unresolved_call | `_parser` | `subparsers.add_parser` | 4141 |
| unresolved_call | `_parser` | `subparsers.add_parser` | 4145 |
| unresolved_call | `_parser` | `subparsers.add_parser` | 4146 |
| unresolved_call | `_parser` | `subparsers.add_parser` | 4150 |
| step_limit | `main` | `first 12 steps` | 0 |
| truncated_flow | `main` | `depth limit` | 0 |

## Behavior

Before replacing an existing release, `build_release` retains it when `WORKCHORD_AGENT_SKILL_ARCHIVE_STORE_DIR` is configured. Retention validates the release, copies its complete catalog, checksum index, and listed archives into a staged directory, verifies the copy, then atomically publishes it under the checksum-index digest. Matching retained generations are idempotent; partial or conflicting entries raise `SkillPackError`.
