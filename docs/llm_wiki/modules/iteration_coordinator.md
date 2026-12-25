# iteration_coordinator Module

**Path:** `backend/app/cli/iteration_coordinator.py`

## Description

One independently hosted PM writer using WorkChord's server-side generation fence.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_profiles` | `REVIEWER_ROLE_FEATURES`, `WORKER_ROLE_FEATURES`, `_read`, `_service_origin` |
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
    n0["backend/app/cli/iteration_coordinator.py"]
    n1["backend/app/cli/iteration_profiles.py"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["backend/app/cli/iteration_queue.py"]
    n4["backend/app/cli/reviewer_preflight.py"]
    n5["backend/app/project_access.py"]
    n6["backend/app/schemas/agent_team_setup.py"]
    n7["backend/app/services/agent_routing_policy.py"]
    n8["backend/app/services/agent_routing_rollout.py"]
    n9["backend/app/services/pm_harness_service.py"]
    n10["backend/app/services/supplier_quota_service.py"]
    n11["backend/tests/test_iteration_coordinator.py"]
    n0 --> n1
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n0 --> n9
    n0 --> n10
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n2
    n3 --> n5
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n3
    n11 --> n4
    n11 --> n6
    n11 --> n7
    n11 --> n9
    n11 --> n10
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_profiles.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_queue.md"
    click n4 "../modules/reviewer_preflight.md"
    click n5 "../modules/app_project_access.md"
    click n6 "../modules/agent_team_setup.md"
    click n7 "../modules/agent_routing_policy.md"
    click n8 "../modules/agent_routing_rollout.md"
    click n9 "../modules/pm_harness_service.md"
    click n10 "../modules/supplier_quota_service.md"
    click n11 "../modules/test_iteration_coordinator.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [iteration_queue](../modules/iteration_queue.md) |
| Inbound | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [reviewer_preflight](../modules/reviewer_preflight.md) |
| Outbound | [app_project_access](../modules/app_project_access.md) |
| Outbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Outbound | [agent_routing_policy](../modules/agent_routing_policy.md) |
| Outbound | [agent_routing_rollout](../modules/agent_routing_rollout.md) |
| Outbound | [pm_harness_service](../modules/pm_harness_service.md) |
| Outbound | [supplier_quota_service](../modules/supplier_quota_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [_RoleContact](../entities/RoleContact.md) | 228 | — | The current diagnostic timestamp for a matched actor. |
| [_Validity](../entities/Validity.md) | 241 | — | — |
| [Pause](../entities/Pause.md) | 251 | `Exception` | Only locally defined, credential-free diagnostics may cross the host boundary. |
| [_AccessPause](../entities/AccessPause.md) | 321 | `Pause` | — |
| [_ReadPause](../entities/ReadPause.md) | 329 | `Pause` | — |
| [_WritePause](../entities/WritePause.md) | 335 | `Pause` | — |
| [_ServerDataPause](../entities/ServerDataPause.md) | 340 | `Pause` | — |
| [_CapabilityReadPause](../entities/CapabilityReadPause.md) | 345 | `Pause` | — |
| [_RoutingContractPause](../entities/RoutingContractPause.md) | 359 | `Pause` | — |
| [_PMCapabilityContractPause](../entities/PMCapabilityContractPause.md) | 365 | `_RoutingContractPause` | The authenticated PM contract is incompatible with the current session. |
| [_QueueCapabilityPause](../entities/QueueCapabilityPause.md) | 369 | `Pause` | — |
| [_QueueCause](../entities/QueueCause.md) | 381 | — | — |
| [_ProfileReadPause](../entities/ProfileReadPause.md) | 393 | `Pause` | — |
| [_CapacityPause](../entities/CapacityPause.md) | 404 | `Pause` | Stop selection for this poll when capacity is blocked or cannot be verified. |
| [_PlanQuotaReadPause](../entities/PlanQuotaReadPause.md) | 443 | `_CapacityPause` | — |
| [Scope](../entities/iteration_coordinator_Scope.md) | 491 | — | — |
| [Connection](../entities/Connection.md) | 508 | — | Owned by one role. Never pass a connection or response headers to a different role. |
| [Writer](../entities/Writer.md) | 544 | — | — |
| [_PollEvidence](../entities/PollEvidence.md) | 1595 | — | Diagnostic evidence shared across selection, confirmation and dispatch in one poll. |
| [_Selection](../entities/Selection.md) | 1884 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `require` | `(condition, reason, owner = 'pm', contact = None, codes = ())` | — | — |
| `positive` | `(value)` | — | — |
| `_identity_id` | `(value)` | — | — |
| `_token_list` | `(value)` | — | — |
| `instant` | `(value)` | — | — |
| `_read_pm_capabilities` | *(async)* `(connection, *, contact = None)` | — | — |
| `_validate_pm_capabilities` | `(caps, pm_id, *, evidence = None)` | — | — |
| `activate` | *(async)* `(scope, installation, expected, *, handover = False)` | — | Consume only an explicitly observed generation. Never chase a competing writer. |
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
| `select` | *(async)* `(writer, clock, evidence, *, selected = None)` | — | Authorize a single operation from current WorkChord evidence, never from a heartbeat. |
| `_candidate` | *(async)* `(writer, clock, evidence, pm, today, picked, task, project, capacity_windows, team_blockers, *, features)` | — | — |
| `utcnow` | `()` | — | — |
| `tick` | *(async)* `(writer, *, clock = utcnow)` | — | — |
| `add_arguments` | `(commands)` | — | — |
| `host` | *(async)* `(args)` | — | — |
| `coordinate` | `(args)` | — | — |
