"""Server features a client can detect before it holds a credential.

A client such as a read-only dashboard reads this list from ``GET /api/auth/me``
to choose what to use, instead of comparing versions or commits. A name is
stable once published; a server without a feature does not list it.
"""

SERVER_FEATURES = (
    "operating-teams-v1",
    "task-model-choice-v1",
    "agent-quota-coverage-v1",
    # Pairing a read-only observer session, on managed and trusted-local servers,
    # and renewal that keeps the access level and stops at an absolute cap.
    "observer-sessions-v1",
    # GET /api/agent/assignments without an agent key.
    "person-assignment-reads-v1",
    # GET /api/agent/team-setup/topology with runtime references.
    "team-topology-read-v1",
    # External links with provider "agdash", which may use a loopback URL.
    "agdash-external-links-v1",
    # metadata.harness declared at begin, searchable on runs.
    "harness-session-metadata-v1",
    # POST and GET /api/agent/observations, advisory only.
    "runtime-observations-v1",
    # GET /api/agent/runs without an agent key.
    "person-run-reads-v1",
    # PATCH /api/tasks/{task_id}/delivery-dependencies/{edge_id} changes or clears
    # a prerequisite's target branch.
    "delivery-prerequisite-retarget-v1",
    # MCP tools agent_get_task_postponement, agent_postpone_task and agent_reactivate_task;
    # workspace_list_project_tasks takes a status filter that includes postponed.
    "postponement-agent-tools-v1",
    # GET and POST /api/projects/{project_id}/releases/{release_id}/deployments,
    # the release's deployments field, and the MCP tools
    # workspace_record_release_deployment and workspace_list_release_deployments.
    "release-deployments-v1",
    # A PM takes work away from a stale or disabled team actor without postponing it:
    # POST /api/agent/recovery/{task_id}/release and POST /api/agent/actors/{actor_id}/drain
    # (MCP agent_release_recovery, agent_drain_actor); cancelling a queued assignment needs only
    # team membership; disabling an actor that holds work is refused unless drain_held_work is set.
    "agent-work-release-v1",
    "retained-work-estimates-v1",
    # PM read before execution or recovery, distinct from a resolved verification preview.
    "reviewer-feasibility-v1",
    # POST /api/agent/me/reviews/{assignment_id}/harness-sessions and MCP
    # agent_declare_review_harness_session; assignment reads return harness and
    # harness_sessions.
    "verification-harness-sessions-v1",
    # POST /api/agent/me/runs/{run_id}/harness-sessions and MCP
    # agent_declare_run_harness_session; run list and detail return harness and
    # harness_sessions, and the run harness filters match any declared session.
    "run-harness-sessions-v1",
    # A reviewer's pass on work whose delivery pull request is not verified as merged is kept
    # as a non-closing approval: GET /api/agent/me/reviews/{assignment_id}/merge-approval
    # reads it and POST /api/agent/me/reviews/merge-close closes the task after the merge.
    "merge-approval-receipt-v1",
    # GET and POST /api/tasks/{task_id}/approvals and the MCP tools agent_get_task_approvals and
    # agent_record_owner_approval: an operator or the project's PM agent records the owner's approval;
    # a brief's owner_approval_gate holds dependants until one is recorded.
    "recorded-owner-approvals-v1",
    # GET /api/tasks/{task_id}/delivery-time and /api/iterations/{iteration_id}/delivery-time,
    # POST /api/tasks/{task_id}/delivery-stages, and the MCP tools agent_get_delivery_time and
    # agent_record_delivery_stages.
    "delivery-time-v1",
)
