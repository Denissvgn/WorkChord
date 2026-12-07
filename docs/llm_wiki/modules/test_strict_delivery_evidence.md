# test_strict_delivery_evidence Module

**Path:** `backend/tests/test_strict_delivery_evidence.py`

## Description

Delivery identity follows the current authenticated submission.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `commands` |
| `app.config` | `get_settings` |
| `app.http_authority` | `require_workspace_admin`, `require_workspace_admin` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentIdempotencyRecord`, `AgentRun`, `AgentTaskAssignment`, `AgentActor`, `AgentModelCatalogEntry` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `ProjectMilestone`, `Project` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.routers.export` | `skipped_delivery_dependencies` |
| `app.schemas.task_brief` | `BriefCriterion`, `TaskBrief` |
| `app.schemas.task_domain` | `TaskActionRequest`, `TaskActionRequest` |
| `app.schemas.task_routing` | `RoutingRung`, `TaskRouting` |
| `app.services.agent_service` | `AgentService` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.import_review_service` | `run_import_with_changes` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_domain_service` | `TaskDomainService`, `TaskDomainService` |
| `app.services.task_service` | `task_service_module` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `datetime` | `date` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_agent_team_setup_qualification` | `provision_ready_topology`, `routing_base` |
| `tests.test_delivery_dependencies` | `pair` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_github_reconciliation` | `github` |
| `tests.test_review_provenance_transports` | `fence` |
| `tests.test_schedule_follows_actual_dates` | `_seed`, `fixed_clock` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |
| `tests.test_team_pm_recovery` | `recovery_api` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_strict_delivery_evidence.py"]
    n1 --> n0
    click n1 "../modules/test_strict_delivery_evidence.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (33) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 33 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_strict_evidence_uses_current_submission` | *(async)* `(delivery_store, github)` | — | — |
| `test_iteration_policy_projects_ordinary_links_without_mutation` | *(async)* `(delivery_store)` | — | — |
| `test_iteration_policy_rest_round_trip_preserves_task_versions` | *(async)* `(delivery_store)` | — | — |
| `test_preview_and_export_import_ordinary_prerequisites` | *(async)* `(delivery_store, monkeypatch)` | — | — |
| `_accepted_artifact` | *(async)* `(db, task, index)` | — | Seed an independently accepted submission for an ordinary prerequisite. |
| `test_begin_rechecks_two_prerequisites_after_readiness` | *(async)* `(delivery_store, fixed_clock, monkeypatch, transport, changed)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('changed', ['valid', 'rework'])` | — |
| `test_reopen_serializes_with_begin` | *(async)* `(delivery_store, fixed_clock, monkeypatch)` | — | — |
| `test_two_provider_merges_follow_independent_agent_acceptance` | *(async)* `(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, github)` | `@pytest.mark.parametrize('db_session_factory', [pytest.param('sqlite', marks=pytest.mark.sqlite), pytest.param('postgresql', marks=[pytest.mark.postgresql, pytest.mark.allow_network])], indirect=True)`, `@pytest.mark.usefixtures('deployed_agent_skill_release')` | — |
| `test_import_refuses_a_non_boolean_merge_policy` | *(async)* `(delivery_store, monkeypatch)` | — | — |
