# test_release_review_verdicts Module

**Path:** `backend/tests/test_release_review_verdicts.py`

## Description

A release counts the current independent decisions on its linked work.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server`, `database` |
| `app.authority` | `internal_authority` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentTaskAssignment`, `TaskEvent`, `AgentIdempotencyRecord`, `AgentIdempotencyRecord` |
| `app.models.identity` | `Principal`, `Principal` |
| `app.models.iteration` | `Iteration`, `Iteration` |
| `app.models.project` | `Project` |
| `app.models.release` | `Release` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskReviewRecord`, `TaskReviewRecord` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.routers.task_domain` | `current_task_review`, `task_reviews`, `current_task_review` |
| `app.services.agent_routing_policy` | `ROUTING_DECISION_AUTHORITY` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `app.services.identity_service` | `IdentityService` |
| `app.services.release_service` | `ReleaseService`, `ReleaseService`, `ReleaseService` |
| `app.services.review_provenance` | `digest` |
| `app.services.task_context_revision_service` | `reserve_task_context_revision` |
| `app.services.work_metrics` | `aggregate_metrics`, `task_signals` |
| `app.utils.time` | `utc_now`, `utc_now` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `secrets` | `secrets` |
| `sqlalchemy` | `select` |
| `tests.support.merge` | `record_verified_merge` |
| `tests.test_agent_team_setup_qualification` | `provision_ready_topology`, `routing_base` |
| `tests.test_delivery_prerequisite_tools` | `transport_api` |
| `tests.test_github_reconciliation` | `github`, `FakeGitHub`, `SHA_A`, `_as`, `_deliver_webhook`, `_delivery`, `_delivery_payload`, `_merge_rule`, `REPO`, `SHA_A`, `SHA_B` |
| `tests.test_managed_authority` | `client`, `client` |
| `tests.test_review_provenance_transports` | `databases`, `fence` |
| `tests.test_scoped_review_evidence` | `through` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |
| `tests.test_team_pm_recovery` | `recovery_api` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_release_review_verdicts.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_release_review_verdicts.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (34) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 35 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `check_task_and_release` | *(async)* `(factory, monkeypatch, reader, task_id, release_id, *, status, accepted, counts, task_accepted = None)` | — | Read the bounded task, release and matching task IDs through their public interfaces. |
| `test_merge_rule_implements_then_assigned_verdict_accepts` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport)` | `@databases`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_release_counts_independent_verdict` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport)` | `@databases`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_older_acceptance_needs_an_assigned_verdict_receipt` | *(async)* `(db_session, db_session_factory, task_factory, actor_factory, monkeypatch)` | `@databases` | — |
| `test_pre_upgrade_acceptances_in_each_scope` | *(async)* `(db_session, db_session_factory, task_factory)` | `@databases` | Rows written before the reviewed revision existed keep their meaning after an upgrade. |
| `test_review_of_commit_in_submission_artifacts` | *(async)* `(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, github, transport, initial_head)` | `@databases`, `@pytest.mark.usefixtures('deployed_agent_skill_release')`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('initial_head', ['unobserved', 'moves-on-first-refresh', 'diverged'])` | — |
