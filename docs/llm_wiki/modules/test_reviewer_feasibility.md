# test_reviewer_feasibility Module

**Path:** `backend/tests/test_reviewer_feasibility.py`

## Description

An early reviewer check never issues a receipt for dispatch or acceptance.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `database`, `mcp_server` |
| `app.cli.reviewer_preflight` | `check_reviewer` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentRun`, `AgentTaskAssignment`, `TaskEvent`, `AgentModelBinding`, `AgentActor`, `AgentIdempotencyRecord`, `AgentActor` |
| `app.models.identity` | `ProjectMembership`, `Principal` |
| `app.models.iteration` | `Iteration` |
| `app.models.operating_teams` | `OperatingTeam`, `OperatingTeamMember` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task`, `Task`, `Task` |
| `app.models.task_merge_approval` | `TaskMergeApproval`, `TaskMergeApproval`, `TaskMergeApproval` |
| `app.models.team_member` | `TeamMemberProfileSkill`, `TeamMemberProfile` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.agent_routing` | `AgentRoutingPreviewCreate`, `AgentModelBindingDisable`, `AgentModelBindingUpdate` |
| `app.schemas.agent_team_setup` | `AgentTeamMaster` |
| `app.schemas.team` | `TeamMemberProfileSkillCreate` |
| `app.services` | `work_metrics` |
| `app.services.agent_model_catalog_service` | `AgentModelCatalogService` |
| `app.services.agent_routing_service` | `AgentRoutingService` |
| `app.services.agent_service` | `AgentConflictError` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.execution_planning_window` | `task_context` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.services.identity_service` | `IdentityService`, `initialize_control_plane` |
| `app.services.merge_approval_service` | `close_on_verified_merge`, `receipt` |
| `app.services.review_workload` | `workload_counts`, `_MAX_APPROVAL_EVENT_BYTES`, `_MAX_APPROVAL_RESPONSE_BYTES`, `_bounded_payload`, `closure_assignments`, `workload_counts`, `workload_counts` |
| `app.services.team_service` | `TeamService` |
| `app.utils.time` | `utc_now` |
| `contextlib` | `contextmanager`, `nullcontext` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `event`, `literal`, `select` |
| `tests.support.merge` | `record_verified_merge` |
| `tests.test_agent_routing_service` | `_command_context` |
| `tests.test_agent_routing_wave6_qualification` | `_assessment_command` |
| `tests.test_agent_runtime_recovery` | `peer` |
| `tests.test_agent_team_setup_qualification` | `acknowledge_all`, `default_candidate`, `provision_ready_topology`, `routing_base`, `CapturingCredentialSink`, `ReadyTopology`, `apply_manifest`, `seed_model_catalog`, `topology_actors`, `topology_payload` |
| `tests.test_delivery_merge_gate` | `agent_api`, `agent_api` |
| `tests.test_quota_planning` | `_account` |
| `tests.test_review_provenance_transports` | `fence` |
| `tests.test_team_pm_dispatch` | `DATABASES`, `db_session_factory` |
| `urllib.parse` | `urlencode` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_reviewer_feasibility.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_reviewer_feasibility.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (39) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 41 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `reset_config` | `()` | `@pytest.fixture(autouse=True)` | — |
| `no_writes` | `(db)` | `@contextmanager` | — |
| `read` | *(async)* `(transport, factory, monkeypatch, task, key, fields, *, error = None)` | — | — |
| `setup` | *(async)* `(db, team_member_factory, task_factory, monkeypatch, *, managed, extra_reviewer = False)` | — | — |
| `assess` | *(async)* `(db, base, skills)` | — | — |
| `test_preflight_skill_gaps_and_fresh_reads_never_authorize_review` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, managed)` | `@pytest.mark.parametrize('managed', [False, True])`, `@DATABASES` | — |
| `released_run` | *(async)* `(db, base, worker)` | — | — |
| `test_released_work_rechecks_known_contributors_and_policy` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch)` | `@DATABASES` | — |
| `test_project_visibility_weakness_binding_and_stale_assessment` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch)` | `@DATABASES` | — |
| `test_bound_team_quota_revision_is_stable_and_tracks_coverage` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, monkeypatch)` | `@DATABASES` | — |
| `review_before_recovery` | *(async)* `(db, call, team, base, worker, pm_key, pending, *, qualify)` | — | Use a real project PM read, including the runner's second-read fence. |
| `formal_preview` | *(async)* `(db, team, base, *, task = None, implicit_profile = False)` | — | Reassess the resolved artifact independently of the earlier recovery check. |
| `test_sequential_reviews_share_a_delivery_without_sharing_a_verdict` | *(async)* `(db_session, db_session_factory, actor_factory, profile_factory, team_member_factory, task_factory, monkeypatch, implicit, outcome)` | `@pytest.mark.parametrize('outcome', ['agent', 'person', 'replace', 'transfer', 'binding-disabled', 'binding-revised', 'ordinary-proof'])`, `@pytest.mark.parametrize('implicit', [False, True])`, `@DATABASES` | — |
| `check_held_workload` | *(async)* `(factory, reviewer_id, task_id, assignment_id, approval_id, *, expect_repeat = False)` | — | Mutate one fact per disposable transaction. No stale evidence can release capacity. |
| `check_changed_submission` | *(async)* `(factory, request, pm, verifier, reviewer_id, original, held_id, monkeypatch)` | — | — |
| `check_closure_collection` | *(async)* `(factory, request, pm, verifier, task, worker_id, reviewer_id, original, held_id)` | — | Independent queue selection continues across bounded capacity proof batches. |
| `check_mixed_queue` | *(async)* `(factory, reviewer_id, held_id, next_id, task_factory, db, base)` | — | Keep accepted ownership busy while paging only work still needing a verdict. |
