# test_refusal_next_steps Module

**Path:** `backend/tests/test_refusal_next_steps.py`

## Description

Every verification and review refusal names the legal next step, over REST, MCP and the task page.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `refusal_next_steps` |
| `app.authority` | `Authority`, `AuthorityError` |
| `app.commands` | `PlanningConflict` |
| `app.main` | `app` |
| `app.mcp_server` | `_structured_tool_error`, `mcp` |
| `app.project_access` | `project_access_notice` |
| `app.refusal_next_steps` | `NEXT_STEPS`, `NOT_REFUSAL_CODES`, `next_step_for` |
| `app.routers.agent` | `get_assignment_reader`, `get_topology_reader` |
| `app.services.agent_routing_rollout` | `AgentRoutingRolloutService` |
| `app.services.agent_routing_service` | `AgentRoutingConflictError`, `AgentRoutingService` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupConflictError` |
| `app.services.delivery_merge_gate` | `MERGE_READS`, `MERGE_REMEDIES` |
| `app.services.github_reconciliation_service` | `NEXT_ACTION_CODES` |
| `app.services.github_status_service` | `GITHUB_CHECK_STATES`, `GITHUB_ERROR_CODES` |
| `ast` | `ast` |
| `collections` | `defaultdict` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_refusal_next_steps.py"]
    n1 --> n0
    click n1 "../modules/test_refusal_next_steps.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_name` | `(node)` | — | — |
| `_calls_catalogue` | `(node)` | — | — |
| `app_modules` | `()` | — | Every application module except migrations and the catalogue itself, parsed once. |
| `refusal_codes_in` | `(modules)` | — | The codes the review and verification code refuses with, by walking the syntax trees. |
| `source_strings` | `(modules)` | — | Every string constant in the application, wherever a code is raised, returned or compared. |
| `test_every_review_refusal_code_in_the_source_has_a_next_step_or_a_reason` | `()` | — | — |
| `test_every_exemption_names_a_code_that_is_still_refused` | `()` | — | — |
| `test_the_catalogue_names_no_code_the_source_no_longer_raises` | `()` | — | — |
| `test_the_walk_reads_every_form_a_refusal_is_written_in` | `()` | — | — |
| `_check_catalogue_keys` | `(source: str)` | — | Catch repeated keys before dict construction discards an earlier definition. |
| `test_catalogue_definitions_cannot_be_shadowed` | `()` | — | — |
| `route_templates` | `()` | — | — |
| `mcp_tool_names` | *(async)* `()` | — | — |
| `test_every_next_step_is_a_sentence_with_commands_that_exist` | *(async)* `()` | — | — |
| `test_a_conflicting_kind_reports_both_definition_locations` | `(field, incompatible)` | `@pytest.mark.parametrize(('field', 'incompatible'), [('authority', 'workspace_owner'), ('message', 'Ask for a workspace role.'), ('commands', {'rest': 'PUT /api/auth/workspace-members/{principal_id}'}), ('ui_action', 'accept_as_owner')])` | — |
| `test_agent_without_project_membership_gets_the_project_role_remedy` | `()` | — | — |
| `test_person_without_read_access_gets_the_remedy_for_that_read` | *(async)* `(reader, kind, commands, instruction)` | `@pytest.mark.parametrize(('reader', 'kind', 'commands', 'instruction'), [(get_topology_reader, 'ask_for_workspace_role', {'rest': WORKSPACE_ROLE_ROUTE}, 'Ask a workspace owner to give you a workspace role'), (get_assignment_reader, 'ask_for_project_or_workspace_role', {'rest': PROJECT_ROLE_ROUTE, 'workspace_rest': WORKSPACE_ROLE_ROUTE}, 'for a role in that project. You can also ask a workspace owner for a workspace role.')])` | — |
| `test_the_provenance_record_is_offered_only_where_the_refusal_names_that_remedy` | `()` | — | — |
| `test_a_disabled_deployment_switch_is_the_deployment_operators_step_not_team_readiness` | *(async)* `()` | — | — |
| `test_the_task_id_fills_the_command_templates_without_changing_the_catalogue` | `()` | — | — |
| `test_rework_guidance_names_the_responsible_role_and_readback` | `(code, authority, commands)` | `@pytest.mark.parametrize(('code', 'authority', 'commands'), [('rework_worker_outside_topology', 'project_manager_or_pm_agent', {'rest': 'GET /api/agent/team-setup/status', 'mcp': 'agent_get_team_setup_status'}), ('verification_criterion_stale', 'assigned_agent_verifier', {'rest': 'GET /api/agent/me/reviews', 'mcp': 'agent_get_my_reviews'})])` | — |
| `test_each_envelope_carries_the_same_next_step_over_rest_and_mcp` | `(code)` | `@pytest.mark.parametrize('code', sorted(NEXT_STEPS))` | — |
| `test_a_code_without_an_entry_and_an_explicit_next_step_are_left_alone` | `()` | — | — |
| `test_the_rollout_refusal_keeps_its_readiness_detail_and_gains_the_next_step` | `()` | — | — |
| `test_identity_migration_refusal_names_the_repairs_only_step` | `()` | — | — |
| `test_the_lists_the_page_translates_are_the_servers` | `()` | — | — |
| `test_every_refusal_of_a_review_or_a_merge_is_listed_for_the_page` | `()` | — | — |
| `test_the_shared_kind_contract_matches_the_catalogue` | `()` | — | — |
