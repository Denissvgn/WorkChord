# test_team_revision_headers Module

**Path:** `backend/tests/test_team_revision_headers.py`

## Description

Team writes publish the revision header they read, and behave as published.

``OPERATIONS`` classifies every write of the team routes. A write that the
application gains without an entry fails ``test_every_team_write_is_classified``,
and the probe then sends the new entry a wrong context, so an entry cannot claim
that a write ignores the header while it reads it.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.calendar` | `Calendar` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberCapacityAdjustment`, `TeamMemberProfile`, `TeamMemberProfileSkill`, `Vacation` |
| `app.utils.time` | `utc_now` |
| `contextlib` | `asynccontextmanager` |
| `dataclasses` | `dataclass` |
| `datetime` | `date`, `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `pytest_asyncio` | `pytest_asyncio` |
| `re` | `re` |
| `runpy` | `runpy` |
| `sqlalchemy` | `select`, `update` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/main.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/models/calendar.py"]
    n4["backend/app/models/iteration.py"]
    n5["backend/app/models/project.py"]
    n6["backend/app/models/task.py"]
    n7["backend/app/models/team_member.py"]
    n8["backend/app/utils/time.py"]
    n9["backend/tests/test_delivery_scenarios.py"]
    n10["backend/tests/test_managed_authority.py"]
    n11["backend/tests/test_team_revision_headers.py"]
    n1 --> n0
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n3 --> n4
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n5 --> n2
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n6 --> n2
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n7 --> n2
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n7 --> n8
    n9 --> n1
    n9 --> n6
    n9 --> n7
    n10 --> n0
    n10 --> n1
    n10 --> n2
    n10 --> n5
    n10 --> n6
    n10 --> n8
    n10 --> n9
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n3
    n11 --> n4
    n11 --> n5
    n11 --> n6
    n11 --> n7
    n11 --> n8
    n11 --> n9
    n11 --> n10
    click n0 "../modules/config.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/models_calendar.md"
    click n4 "../modules/models_iteration.md"
    click n5 "../modules/models_project.md"
    click n6 "../modules/models_task.md"
    click n7 "../modules/team_member.md"
    click n8 "../modules/time.md"
    click n9 "../modules/test_delivery_scenarios.md"
    click n10 "../modules/test_managed_authority.md"
    click n11 "../modules/test_team_revision_headers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_calendar](../modules/models_calendar.md) |
| Outbound | [models_iteration](../modules/models_iteration.md) |
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 2 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Write](../entities/test_team_revision_headers_Write.md) | 47 | — | How one team write treats the observed planning context. |
| [World](../entities/test_team_revision_headers_World.md) | 204 | — | One seeded workspace and the requests that each team write can succeed with. |
| [Request](../entities/Request.md) | 232 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `name` | `(key: tuple[str, str]) -> str` | — | — |
| `team_operations` | `() -> dict[tuple[str, str], dict[str, Any]]` | — | Every operation the application publishes for the team routes, reads included. |
| `revision_header` | `(operation: dict[str, Any]) -> dict[str, Any] \| None` | — | — |
| `body_fields` | `(operation: dict[str, Any], schema: dict[str, Any]) -> set[str]` | — | — |
| `announced` | `(description: str) -> dict[str, tuple[int, str \| None]]` | — | The refusals a description announces, as (status, code or None) by what provokes them. |
| `test_every_team_write_is_classified` | `()` | — | — |
| `test_exactly_the_writes_that_read_the_header_declare_it` | `()` | — | — |
| `test_declared_inputs_name_where_the_context_goes` | `(key)` | `@pytest.mark.parametrize('key', READERS, ids=name)` | — |
| `test_admin_contract_publishes_every_reader` | `()` | — | — |
| `world` | *(async)* `(managed_store)` | `@pytest_asyncio.fixture` | — |
| `strict_versions` | *(async)* `(monkeypatch)` | `@asynccontextmanager` | — |
| `ok` | *(async)* `(response) -> Any` | — | — |
| `build` | *(async)* `(world: World, key: tuple[str, str]) -> Request` | — | A request for ``key`` that succeeds when its context is right, with any setup it needs. |
| `refused` | `(response, status: int, code: str) -> None` | — | — |
| `test_a_wrong_header_is_refused_only_where_it_is_declared` | *(async)* `(world, key)` | `@pytest.mark.parametrize('key', sorted(OPERATIONS), ids=name)` | — |
| `test_malformed_and_stale_headers_change_nothing` | *(async)* `(world, key)` | `@pytest.mark.parametrize('key', READERS, ids=name)` | — |
| `test_a_missing_context_is_accepted_until_observed_revisions_are_required` | *(async)* `(world, monkeypatch, key)` | `@pytest.mark.parametrize('key', READERS, ids=name)` | — |
| `hold_work` | *(async)* `(world: World, *, profile_id: int \| None = None, titles = ('Planned', 'Harbor leaf')) -> None` | — | Give one agent a live claim and an accepted assignment on the named tasks. |
| `test_each_announced_refusal_is_the_one_the_server_gives` | *(async)* `(world, monkeypatch, key, held)` | `@pytest.mark.parametrize('held', [False, True], ids=['free', 'work-held'])`, `@pytest.mark.parametrize('key', READERS, ids=name)` | — |
| `test_the_header_limits` | *(async)* `(world)` | — | — |
| `test_a_preview_changes_nothing_and_needs_no_context` | *(async)* `(world, monkeypatch, key)` | `@pytest.mark.parametrize('key', PREVIEWS, ids=name)` | — |
| `cleanup_of` | *(async)* `(world: World, *, held: bool = False, second_profile: bool = False, remove_profiles: bool = True) -> Request` | — | A reviewed cleanup of one agent profile with rows in two iterations. |
| `test_a_cleanup_header_need_not_be_complete` | *(async)* `(world, monkeypatch, held, named)` | `@pytest.mark.parametrize('held', [False, True], ids=['free', 'work-held'])`, `@pytest.mark.parametrize('named', ['no header', '{}', 'second only', 'third only', 'both'])` | — |
| `test_a_cleanup_refuses_a_wrong_revision_or_an_iteration_outside_the_profile` | *(async)* `(world, held)` | `@pytest.mark.parametrize('held', [False, True], ids=['free', 'work-held'])` | — |
| `test_a_cleanup_compares_the_header_with_each_removed_profile` | *(async)* `(world, held, accepted)` | `@pytest.mark.parametrize('held', [False, True], ids=['free', 'work-held'])`, `@pytest.mark.parametrize('accepted', ['{}', 'third only'])` | — |
| `test_a_cleanup_that_removes_no_profile_compares_none` | *(async)* `(world)` | — | — |
| `operating_team` | *(async)* `(world: World, *people: str) -> int` | — | — |
| `reviewed_mapping` | *(async)* `(world: World, mapping: dict, scope) -> Request` | — | — |
| `test_a_mapped_project_needs_every_one_of_its_iterations` | *(async)* `(world)` | — | — |
| `test_a_dry_run_compares_a_header_the_same_way` | *(async)* `(world, monkeypatch)` | — | — |
| `test_a_linked_capacity_row_compares_the_revision_the_header_names` | *(async)* `(world, monkeypatch, named)` | `@pytest.mark.parametrize('named', [True, False], ids=['iteration named', 'iteration left out'])` | — |
| `test_an_initiative_entry_does_not_use_the_header` | *(async)* `(world, monkeypatch)` | — | — |
| `test_a_transition_takes_no_body_context` | *(async)* `(world)` | — | — |
| `test_a_merge_map_names_the_preview_iterations_at_their_current_revisions` | *(async)* `(world)` | — | — |
| `test_a_merge_needs_its_body_context_and_a_header_cannot_replace_it` | *(async)* `(world)` | — | — |
| `test_a_merge_that_changes_no_iteration_needs_no_context` | *(async)* `(world, monkeypatch)` | — | — |
| `test_body_context_is_compared_with_the_header` | *(async)* `(world, monkeypatch, key)` | `@pytest.mark.parametrize('key', WITH_BODY_CONTEXT, ids=name)` | — |
| `test_body_and_header_that_agree_are_accepted` | *(async)* `(world, monkeypatch, key)` | `@pytest.mark.parametrize('key', WITH_BODY_CONTEXT, ids=name)` | — |
| `test_body_and_header_together_form_the_context` | *(async)* `(world, monkeypatch, key)` | `@pytest.mark.parametrize('key', WITH_BODY_CONTEXT, ids=name)` | — |
| `test_a_body_context_is_not_read_where_the_header_is_the_only_input` | *(async)* `(world, monkeypatch, key)` | `@pytest.mark.parametrize('key', sorted((key for key, write in OPERATIONS.items() if write.context == 'header')), ids=name)` | — |
| `test_reads_take_no_write_precondition` | *(async)* `(world, monkeypatch)` | — | — |
