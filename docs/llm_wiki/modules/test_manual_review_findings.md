# test_manual_review_findings Module

**Path:** `backend/tests/test_manual_review_findings.py`

## Description

Manual work without an agent submission is reviewed criterion by criterion against its current brief.

## Imports

| Source | Symbols |
|--------|---------|
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry`, `AgentRun` |
| `app.models.identity` | `ProjectMembership`, `WorkspaceMembership` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.schemas.task_brief` | `BriefCriterion`, `TaskBrief` |
| `app.services.identity_service` | `IdentityService` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `contextlib` | `asynccontextmanager` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_agent_team_setup_qualification` | `provision_ready_topology`, `routing_base` |
| `tests.test_manual_provenance_record` | `FIRST`, `HEAD`, `PR_URL`, `mock_github`, `plain_commits`, `provenance_body` |
| `tests.test_review_provenance_transports` | `databases`, `fence` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |
| `tests.test_team_pm_recovery` | `recovery_api` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_manual_review_findings.py"]
    n1 --> n0
    click n1 "../modules/test_manual_review_findings.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ManualReview](../entities/ManualReview.md) | 30 | — | One task that a person, a worker, the PM and the assigned verifier act on through public commands. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `manual_review` | *(async)* `(transport, db, factory, task_factory, team_member_factory, monkeypatch, *, strict = False)` | `@asynccontextmanager` | — |
| `revisions` | `(body)` | — | — |
| `with_findings` | `(body, *findings)` | — | — |
| `assert_manual_record` | `(event, body, verdict, *, brief_revision)` | — | The stored verdict names the brief and its findings, and no delivery that never existed. |
| `test_manual_work_takes_one_finding_per_current_criterion` | *(async)* `(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, transport, verdict)` | `@databases`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('verdict', ['pass', 'reject'])`, `@pytest.mark.usefixtures('deployed_agent_skill_release')` | — |
| `test_manual_findings_follow_the_same_evidence_rules_as_submitted_work` | *(async)* `(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, verdict)` | `@databases`, `@pytest.mark.parametrize('verdict', ['pass', 'reject'])`, `@pytest.mark.usefixtures('deployed_agent_skill_release')` | A verdict may leave a criterion without a finding, or carry no structured finding at all. |
| `test_a_brief_that_changed_after_the_review_was_read` | *(async)* `(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, transport, verdict, executor)` | `@databases`, `@pytest.mark.parametrize('transport', ['rest', 'mcp'])`, `@pytest.mark.parametrize('verdict', ['pass', 'reject'])`, `@pytest.mark.parametrize('executor', ['person', 'agent'])`, `@pytest.mark.usefixtures('deployed_agent_skill_release')` | — |
| `agent_stopped` | *(async)* `(work)` | — | An agent began the task and stopped without a submission. |
| `agent_rejected` | *(async)* `(work)` | — | An agent's submission was rejected and the PM took the rework back for a person. |
| `agent_accepted_and_reopened` | *(async)* `(work)` | — | An agent's submission was accepted, and a person reopened the task to continue it. |
| `person_rejected` | *(async)* `(work)` | — | A person's work was rejected once. |
| `test_work_a_person_finished_after_an_earlier_attempt_uses_the_current_brief` | *(async)* `(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, verdict, history)` | `@databases`, `@pytest.mark.parametrize('verdict', ['pass', 'reject'])`, `@pytest.mark.parametrize('history', [agent_stopped, agent_rejected, agent_accepted_and_reopened, person_rejected])`, `@pytest.mark.usefixtures('deployed_agent_skill_release')` | — |
| `test_recorded_manual_provenance_names_only_the_candidate_it_recorded` | *(async)* `(db_session, db_session_factory, task_factory, team_member_factory, monkeypatch, verdict, strict)` | `@databases`, `@pytest.mark.parametrize('verdict', ['pass', 'reject'])`, `@pytest.mark.parametrize('strict', [False, True], ids=['compatible', 'different-publisher'])`, `@pytest.mark.usefixtures('deployed_agent_skill_release')` | Only a project that requires another publisher binds the record as a candidate; findings use the brief in both. |
