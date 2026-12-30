# iteration_coordinator Module

**Path:** `backend/app/cli/iteration_coordinator.py`

## Description

One independently hosted PM writer using WorkChord's server-side generation fence.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_profiles` | `REVIEWER_ROLE_FEATURES`, `WORKER_ROLE_FEATURES`, `_read`, `_service_origin` |
| `app.cli.iteration_reads` | `PassAnswers`, `ReadTally`, `capacity_identity` |
| `app.cli.reviewer_preflight` | `REVISIONS`, `check_reviewer` |
| `app.project_access` | `NO_PROJECT_MEMBERSHIP` |
| `app.schemas.agent_team_setup` | `AGENT_TEAM_HANDOFF_SCHEMA_VERSION`, `FEATURE_PATTERN`, `ROLE_ASSIGNMENT_MODE`, `ensure_agent_team_secret_free` |
| `app.services.agent_routing_policy` | `ROUTING_POLICY_VERSION`, `RoutingBlockerCode` |
| `app.services.agent_routing_rollout` | `AgentRoutingRolloutMode` |
| `app.services.pm_harness_service` | `INSTALLATION_PREFIX`, `SESSION_PREFIX` |
| `app.services.supplier_quota_service` | `STALE_AFTER` |
| `asyncio` | `asyncio` |
| `collections` | `Counter` |
| `dataclasses` | `dataclass`, `field`, `replace` |
| `datetime` | `datetime`, `timedelta`, `timezone` |
| `decimal` | `Decimal` |
| `functools` | `partial` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `secrets` | `secrets` |
| `urllib.parse` | `urlencode` |
| `zoneinfo` | `ZoneInfo` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/cli/iteration_coordinator.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/iteration_coordinator.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_RoleContact](../entities/RoleContact.md) | 230 | — | The current diagnostic timestamp for a matched actor. |
| [_Validity](../entities/Validity.md) | 243 | — | — |
| [Pause](../entities/Pause.md) | 253 | `Exception` | Only locally defined, credential-free diagnostics may cross the host boundary. |
| [_AccessPause](../entities/AccessPause.md) | 325 | `Pause` | — |
| [_ReadPause](../entities/ReadPause.md) | 333 | `Pause` | — |
| [_WritePause](../entities/WritePause.md) | 339 | `Pause` | — |
| [_ServerDataPause](../entities/ServerDataPause.md) | 344 | `Pause` | — |
| [_CapabilityReadPause](../entities/CapabilityReadPause.md) | 349 | `Pause` | — |
| [_RoutingContractPause](../entities/RoutingContractPause.md) | 363 | `Pause` | — |
| [_PMCapabilityContractPause](../entities/PMCapabilityContractPause.md) | 369 | `_RoutingContractPause` | The authenticated PM contract is incompatible with the current session. |
| [_QueueCapabilityPause](../entities/QueueCapabilityPause.md) | 373 | `Pause` | — |
| [_QueueCause](../entities/QueueCause.md) | 385 | — | — |
| [_ProfileReadPause](../entities/ProfileReadPause.md) | 397 | `Pause` | — |
| [_CapacityPause](../entities/CapacityPause.md) | 408 | `Pause` | Stop selection for this poll when capacity is blocked or cannot be verified. |
| [_PlanQuotaReadPause](../entities/PlanQuotaReadPause.md) | 447 | `_CapacityPause` | — |
| [Scope](../entities/iteration_coordinator_Scope.md) | 495 | — | — |
| [Connection](../entities/Connection.md) | 521 | — | Owned by one role. Never pass a connection or response headers to a different role. |
| [Writer](../entities/Writer.md) | 568 | — | — |
| [_PollEvidence](../entities/PollEvidence.md) | 1630 | — | Diagnostic evidence shared across selection, confirmation and dispatch in one poll. |
| [_Selection](../entities/Selection.md) | 1919 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `require` | `(condition, reason, owner = 'pm', contact = None, codes = ())` | — | — |
| `positive` | `(value)` | — | — |
| `_identity_id` | `(value)` | — | — |
| `_token_list` | `(value)` | — | — |
| `instant` | `(value)` | — | — |
| `_refusal_code` | `(response)` | — | The code of a refusal, or None. No other part of the answer is kept. |
| `_read_pm_capabilities` | *(async)* `(connection, *, contact = None)` | — | — |
| `_validate_pm_capabilities` | `(caps, pm_id, *, evidence = None)` | — | — |
| `activate` | *(async)* `(scope, installation, expected, *, handover = False, require_open = True)` | — | Consume only an explicitly observed generation. Never chase a competing writer. |
| `_diagnostic_contact` | `(row, now)` | — | — |
| `_latest_diagnostic_contact` | `(*contacts)` | — | — |
| `_missing_actor_contact` | *(async)* `(call, team, actors, role, profile_id, evidence, now, *, pm_id)` | — | — |
| `_profile_team_row` | `(profile, members, role, profile_id)` | — | — |
| `_hold_priority` | `(hold, evidence = None)` | — | — |
| `_add_role_detail` | `(hold, role, contact, issues, *, require_contact = False)` | — | — |
| `_routing_hold` | *(async)* `(call, check, route, evidence, pm, clock, *, verified_pm_contact, verified_blockers)` | — | — |
| `_routing_team_hold` | `(team, routing_hold, pm_id, evidence, verified_pm_contact, now, *, observed, verified_blockers)` | — | — |
| `_retain_routing_with_team_hold` | `(team_hold, routing_hold)` | — | — |
| `_member_blocker` | `(members)` | — | — |
| `_team_actor_rows` | `(members, actor)` | — | — |
| `_matches_team_actor` | `(row, actor)` | — | — |
| `_registered_role_actors` | `(actors, role, profile_id)` | — | — |
| `_check_conflicting_reviewer_registration` | *(async)* `(call, actors, members, actor_rows, actor, profile_id)` | — | — |
| `_attributable_team_member` | `(row, members)` | — | — |
| `_unambiguous_team_member` | `(row, members, unavailable)` | — | — |
| `_team_member_identity` | `(row)` | — | — |
| `_team_blocker_evidence` | `(row, contact, members, unavailable, evidence, verified_pm_contact)` | — | — |
| `_team_members` | `(team)` | — | — |
| `_has_team_runtime_status` | `(team)` | — | — |
| `_team_pm_contact` | `(members, pm_id, now)` | — | — |
| `_runtime_hold` | `(row, contact)` | — | — |
| `_check_team` | `(team, pm_id, evidence, *, verified_pm_contact, now, observed = None, include_role_details = False, verified_blockers = None)` | — | — |
| `member` | *(async)* `(call, scope, team, actors, role, profile, catalog, clock, evidence, *, team_now, role_contact = None, verified_pm_contact = None, reviewer_profile = None)` | — | — |
| `_require_fresh_runtime` | `(scope, role, seen, now, contact, codes = ())` | — | — |
| `_check_role_access` | `(team, actor, role, contact)` | — | — |
| `_queue_features` | `(team, row, role, contact)` | — | — |
| `_compatible_queue_available` | `(team, actors, evidence, role, features)` | — | — |
| `_validate_member` | `(scope, team, actor, row, role, catalog, now, contact, *, team_contact)` | — | — |
| `_capacity_quantity` | `(value)` | — | — |
| `capacity` | `(data, actor, binding, role, contact, now)` | — | — |
| `_unavailable` | `(task)` | — | — |
| `_leaves` | `(tasks, scope, today)` | — | — |
| `_eligible` | `(task, scope, today)` | — | — |
| `_resumable` | `(task, scope, today)` | — | Whether saved work of an ended attempt may go to a new one, by its state and dates alone. |
| `_matches_ids` | `(data, **expected)` | — | — |
| `_readable_quota_issue` | `(issue)` | — | — |
| `_quota_issue_role` | `(issue, assignee_id, roles, capacity_accounts)` | — | — |
| `_plan_quota_hold` | `(issues, assignee_id, roles, capacity_accounts)` | — | — |
| `_read_planning_readiness` | *(async)* `(call, iteration_id, pm_contact)` | — | — |
| `_reviewer_blocker_reason` | `(blockers)` | — | — |
| `_feasibility_hold` | `(codes, roles)` | — | — |
| `_reviewer_fingerprint` | `(reply, tid, params, roles, topology_revision, project)` | — | — |
| `_check_routing_preview` | `(preview, tid, purpose, basis, team, verifier, role, member, now)` | — | — |
| `_expired_capacity_holds` | `(capacity_windows, now, task_id)` | — | — |
| `_check_capacity_windows` | `(capacity_windows, now, task_id, *, interruption = None, pm_contact = None)` | — | — |
| `_corroborate_team_blockers` | *(async)* `(call, pm_id, clock, evidence, prior_blockers, *, verified_pm_contact)` | — | — |
| `_label_reads` | `(writer, name)` | — | — |
| `select` | *(async)* `(writer, clock, evidence, *, selected = None, saved = None)` | — | Authorize a single operation from current WorkChord evidence, never from a heartbeat. |
| `_candidate` | *(async)* `(writer, clock, evidence, pm, today, picked, task, project, capacity_windows, team_blockers, *, features, answers, startable = _eligible)` | — | — |
| `utcnow` | `()` | — | — |
| `tick` | *(async)* `(writer, *, clock = utcnow)` | — | — |
| `add_arguments` | `(commands)` | — | — |
| `host` | *(async)* `(args)` | — | — |
| `coordinate` | `(args)` | — | — |
