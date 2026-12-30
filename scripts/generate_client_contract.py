#!/usr/bin/env python3
"""Export deterministic client contracts from the registered backend schemas.

``--contract client`` (the default) writes the v1 client contract that the mobile fixtures embed.
``--contract admin`` writes the admin client contract: routes the web client calls for administration
and planning that the v1 contract does not carry.
"""

import argparse
import json
from pathlib import Path

from app.main import app


CLIENT_PATHS = (
    "/api/tasks/delivery-metrics", "/api/tasks/execution-usage",
    "/api/auth/me", "/api/auth/logout", "/api/auth/native-token", "/api/auth/native-connections/start",
    "/api/auth/native-connections/exchange", "/api/auth/native-connections/{request_id}",
    "/api/auth/native-connections/{request_id}/approve", "/api/tasks/capabilities", "/api/tasks/my-work",
    "/api/tasks/review-queue", "/api/tasks/{task_id}/reviews", "/api/tasks/{task_id}/reviews/current", "/api/projects", "/api/iterations",
    "/api/iterations/{iteration_id}/close",
    "/api/session/whoami", "/api/iterations/{iteration_id}/planning-readiness", "/api/iterations/{iteration_id}/tasks", "/api/tasks/{task_id}",
    "/api/tasks/{task_id}/status", "/api/tasks/{task_id}/move",
    "/api/triage/{triage_item_id}/convert-to-task",
    "/api/triage/{triage_item_id}/convert-to-backlog", "/api/projects/{project_id}/backlog",
    "/api/tasks/{task_id}/actions", "/api/tasks/{task_id}/commands", "/api/tasks/{task_id}/brief",
    "/api/tasks/{task_id}/brief/convert", "/api/tasks/{task_id}/progress", "/api/tasks/{task_id}/review",
    "/api/tasks/{task_id}/owner-acceptance", "/api/tasks/{task_id}/manual-provenance",
    "/api/tasks/{task_id}/detail", "/api/tasks/lookup", "/api/tasks/metric-matches",
    "/api/tasks/planning-inputs/{kind}/{resource_id}/context",
    "/api/tasks/planning-inputs/member/{resource_id}/context",
    "/api/iterations/import-context", "/api/iterations/{iteration_id}/import-context",
    "/api/iterations/import", "/api/iterations/{iteration_id}/import",
    "/api/projects/page", "/api/iterations/page", "/api/projects/portfolio-summaries/page",
    "/api/tasks/{task_id}/timeline/page",
    "/api/time-entries/capabilities", "/api/time-entries", "/api/time-entries/{entry_id}",
    "/api/time-entries/{entry_id}/void", "/api/time-entries/{entry_id}/history",
    "/api/time-entries/report", "/api/time-entries/export",
    "/api/agent/model-catalog", "/api/agent/model-catalog/{catalog_id}",
    "/api/agent/model-catalog/{catalog_id}/disable",
    "/api/agent/model-bindings", "/api/agent/model-bindings/{binding_id}",
    "/api/agent/model-bindings/{binding_id}/disable", "/api/agent/profile-presets",
    "/api/agent/routing-qualification-keys", "/api/agent/routing-qualification-keys/{key}",
    "/api/agent/routing-qualification-keys/{key}/retire",
    "/api/agent/routing-calibration-contracts", "/api/agent/routing-calibration-contracts/{key}",
    "/api/agent/routing-calibration-contracts/{key}/approve",
)
# Routes outside the v1 contract, grouped by area. A new area adds its own group of paths here.
ADMIN_PATHS = (
    "/api/agent/tasks/{task_id}/reviewer-feasibility",
    "/api/agent/recovery/{task_id}/estimate", "/api/iterations/{iteration_id}/quota-review",
    "/api/tasks/routing/unassigned", "/api/tasks/{task_id}/model-choice",
    "/api/actor-directory", "/api/operating-teams", "/api/operating-teams/{team_id}",
    "/api/operating-teams/transition",
    # Elapsed delivery time of a task and an iteration, and the reports that add to it.
    "/api/tasks/{task_id}/delivery-time", "/api/tasks/{task_id}/delivery-stages", "/api/iterations/{iteration_id}/delivery-time",
    # An iteration's saved and projected schedule, with each row's tasks and occupied days.
    "/api/iterations/{iteration_id}/gantt", "/api/iterations/{iteration_id}/schedule/preview",
    # Model cards: browse cards, import a batch, and retire a reviewed revision.
    "/api/agent/model-cards", "/api/agent/model-cards/import", "/api/agent/model-cards/{card_key}/retire",
    # Supplier quota: accounts, their windows, allocations and ledger, measurements and capacity.
    "/api/supplier-accounts", "/api/supplier-accounts/resolve", "/api/supplier-accounts/{account_id}",
    "/api/supplier-accounts/coverage", "/api/supplier-accounts/coverage/{actor_id}",
    "/api/supplier-accounts/{account_id}/windows/{window_key}",
    "/api/supplier-accounts/{account_id}/observations", "/api/supplier-accounts/{account_id}/corrections",
    "/api/supplier-accounts/{account_id}/actors/{actor_id}", "/api/supplier-accounts/{account_id}/allocations",
    "/api/supplier-accounts/{account_id}/allocations/{actor_id}", "/api/supplier-accounts/{account_id}/merge",
    "/api/supplier-accounts/{account_id}/ledger", "/api/supplier-accounts/{account_id}/runs",
    "/api/supplier-accounts/{account_id}/runs/{run_id}/attribution",
    "/api/supplier-accounts/{account_id}/models/{catalog_key}", "/api/supplier-capacity",
    "/api/agent/supplier-quota/measurements",
    # Iteration targets per supplier model.
    "/api/iterations/{iteration_id}/model-targets", "/api/iterations/{iteration_id}/model-targets/{catalog_key}",
    # Agent team setup: the reads and commands the Team page sends.
    "/api/agent/team-setup/status", "/api/agent/team-setup/starting-points", "/api/agent/team-setup/validate",
    "/api/agent/team-setup/topology",
    "/api/agent/team-setup/plan", "/api/agent/team-setup/apply",
    "/api/agent/team-setup/connection/plan", "/api/agent/team-setup/connection/apply",
    "/api/agent/team-setup/teams", "/api/agent/team-setup/teams/{topology_key}/removal",
    "/api/agent/team-setup/teams/{topology_key}/name",
    "/api/agent/team-setup/teams/{topology_key}/waiting/{actor_key}/removal",
    "/api/agent/team-setup/members/{actor_key}/runtime-identity/acknowledge-change",
    "/api/agent/actors",
    "/api/agent/pipeline/page",
    "/api/agent/actors/{actor_id}/pm-harnesses", "/api/agent/actors/{actor_id}/pm-harnesses/{installation_id}",
    "/api/agent/me/pm-harnesses", "/api/agent/me/pm-harnesses/{installation_id}/enroll",
    "/api/agent/me/pm-harnesses/{installation_id}/activate",
    "/api/agent/team-setup/teams/{topology_key}/project-owners",
    "/api/agent/team-setup/teams/{topology_key}/project-owners/{project_id}",
    "/api/agent/team-setup/teams/{topology_key}/primary-pm",
    "/api/team-directory/agents/{actor_id}/deletion", "/api/team-directory/agents/{actor_id}/archive",
    "/api/team-directory/cleanup", "/api/team-directory/model-cleanup", "/api/team-directory/binding-cleanup",
    # Team member profiles: the profile, its merge, skills, availability, absences and capacity.
    "/api/team-member-profiles", "/api/team-member-profiles/{profile_id}",
    "/api/team-member-profiles/{profile_id}/merge-preview", "/api/team-member-profiles/{profile_id}/merge",
    "/api/team-member-profiles/{profile_id}/skills", "/api/team-member-profiles/{profile_id}/skills/{skill_id}",
    "/api/team-member-profiles/{profile_id}/availability", "/api/team-member-profiles/{profile_id}/absences",
    "/api/team-member-profiles/{profile_id}/absences/{absence_id}", "/api/team-member-profiles/{profile_id}/capacity",
    # Capacity rows of an iteration: the row, its absences, dated adjustments, transfers and imports.
    "/api/iterations/{iteration_id}/team", "/api/iterations/{iteration_id}/team/import",
    "/api/iterations/{iteration_id}/team/vacations/import", "/api/team-members/{member_id}",
    "/api/team-members/{member_id}/vacations", "/api/vacations/{vacation_id}",
    "/api/team-members/{member_id}/capacity-adjustments",
    "/api/team-members/{member_id}/capacity-adjustments/preview",
    "/api/team-capacity-transfers", "/api/team-capacity-transfers/preview",
    "/api/team-capacity-transfers/{group_token}/withdraw",
    "/api/team-capacity-transfers/{group_token}/withdraw/preview",
)
FIXTURES = Path(__file__).resolve().parents[1] / "backend/tests/fixtures"
DEFAULT_OUTPUT = FIXTURES / "client-contract-v1.json"


def client_capabilities(paths, components):
    task_fields = components["TaskResponse"]["properties"]
    return {
        "task_allowed_actions": "/api/tasks/{task_id}/actions" in paths,
        "task_aggregate_revision": "iteration_revision" in task_fields,
        "canonical_work_metrics": "metric_contract_version" in task_fields,
        "task_structured_acceptance_criteria": "brief" in task_fields and "acceptance_criteria" in components["TaskBrief"]["properties"],
        "triage_explicit_destination": "/api/triage/{triage_item_id}/convert-to-backlog" in paths,
        "task_update_version_required": "expected_version" in components["TaskUpdate"].get("required", []),
        "planning_input_context": "/api/tasks/planning-inputs/{kind}/{resource_id}/context" in paths,
    }


# name: (paths, default output, schema capabilities or None, label used in messages)
CONTRACTS = {
    "client": (CLIENT_PATHS, DEFAULT_OUTPUT, client_capabilities, "Client contract"),
    "admin": (ADMIN_PATHS, FIXTURES / "admin-client-contract-v1.json", None, "Admin client contract"),
}


def build_contract(name="client"):
    route_paths, _output, capabilities, label = CONTRACTS[name]
    schema = app.openapi()
    missing = set(route_paths) - schema["paths"].keys()
    if missing:
        raise ValueError(f"Client routes no longer registered ({label}): {sorted(missing)}")
    paths = {path: schema["paths"][path] for path in route_paths}
    components = {}

    def collect(value):
        if isinstance(value, dict):
            ref = value.get("$ref", "")
            if ref.startswith("#/components/schemas/"):
                name = ref.removeprefix("#/components/schemas/")
                if name not in components:
                    components[name] = schema["components"]["schemas"][name]
                    collect(components[name])
            for child in value.values():
                collect(child)
        elif isinstance(value, list):
            for child in value:
                collect(child)

    collect(paths)
    contract = {
        "schema_version": 1,
        "api_version": app.version,
        "openapi": schema["openapi"],
        "paths": paths,
        "components": {"schemas": components},
    }
    if capabilities is None:
        contract["contract"] = name
    else:
        contract["schema_capabilities"] = capabilities(paths, components)
    return contract


def serialized_contract(name="client"):
    return json.dumps(build_contract(name), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", choices=sorted(CONTRACTS), default="client")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = args.output or CONTRACTS[args.contract][1]
    expected = serialized_contract(args.contract)
    if args.check:
        if not output.exists() or output.read_text() != expected:
            label = CONTRACTS[args.contract][3]
            parser.exit(1, f"{label} differs; regenerate and review consumer compatibility.\n")
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(expected)


if __name__ == "__main__":
    main()
