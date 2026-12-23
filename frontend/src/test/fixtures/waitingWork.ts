import type { AgentActorRosterItem, AgentAssignmentReadItem, AgentTeamMemberStatus, AgentTeamRole, AgentTeamStatus } from '../../types/agent';
import type { Task } from '../../types/task';

/** One agent team (project manager, worker, reviewer) and an agent task, as the server returns them. */
export const WORKER_PROFILE = 31;
export const REVIEWER_PROFILE = 32;
export const ACTOR = { pm: 60, worker: 61, verifier: 63 } as const;
export const NAMES: Record<AgentTeamRole, string> = { pm: 'Plan Lead', worker: 'Build Agent', verifier: 'Check Agent' };
const PROFILE: Record<AgentTeamRole, number> = { pm: 30, worker: WORKER_PROFILE, verifier: REVIEWER_PROFILE };
export const LAST_SEEN = '2026-12-12T08:15:00Z';

export const teamMember = (role: AgentTeamRole, overrides: Partial<AgentTeamMemberStatus> = {}): AgentTeamMemberStatus => ({
    actor_key: `${role}-1`, actor_id: ACTOR[role], actor_name: `${role}-1`, display_name: NAMES[role], role,
    desired: true, configured: true, lifecycle_state: 'runtime_ready', enabled: true, profile_key: `${role}-profile`,
    profile_revision: null, binding_revisions: {}, skill_package: { name: `workchord-${role}`, version: '1.0.0', sha256: 'a'.repeat(64) },
    package_acknowledged: true, acknowledgement_state: 'current', credential_delivery_state: 'delivered',
    connection_state: 'observed', last_seen_at: LAST_SEEN, queued_assignments: 0, accepted_assignments: 0, running_runs: 0,
    runtime_ready: true, availability: 'availability_unknown', blocker_codes: [], handoff: null,
    primary_pm: role === 'pm' ? true : undefined,
    ...overrides,
});

export const teamStatus = (members: AgentTeamMemberStatus[], topologyKey = 'delivery'): AgentTeamStatus => ({
    schema_version: 'agent-team-status-v1', topology_key: topologyKey, topology_revision: 1, manifest_digest: 'b'.repeat(64),
    topology_state: 'runtime_ready', runtime_ready: true, availability: 'availability_unknown', blocker_codes: [], steps: [],
    members, pending_action_ids: [], can_mutate: true, next_action: null,
});

export const defaultMembers = () => [teamMember('pm'), teamMember('worker'), teamMember('verifier')];

export const rosterActor = (role: AgentTeamRole, overrides: Partial<AgentActorRosterItem> = {}) => ({
    id: ACTOR[role], name: `${role}-1`, display_name: NAMES[role], role, profile_id: PROFILE[role], enabled: true,
    lifecycle_state: 'active', directory_archived: false, last_seen_at: LAST_SEEN, profile: null, profile_revision: null,
    eligible_model_bindings: [], queued_assignments: 0, accepted_assignments: 0, running_runs: 0, scopes: [], actor_revision: 1,
    ...overrides,
}) as unknown as AgentActorRosterItem;

export const assignment = (
    purpose: 'execution' | 'verification', state: 'queued' | 'accepted' = 'queued', overrides: Partial<AgentAssignmentReadItem> = {},
): AgentAssignmentReadItem => {
    const role = purpose === 'execution' ? 'worker' : 'verifier';
    return {
        id: 5, task_id: 101, actor_id: ACTOR[role], actor: { id: ACTOR[role], name: `${role}-1`, display_name: NAMES[role], role },
        team_member_id: null, purpose, queue_class: 'normal', state, queue_rank: 1, not_before: null, task_version: 3,
        model_binding_id: null, model_binding_revision: null, model_binding_status: 'unbound', model_binding_stale_reasons: [],
        model: null, created_at: LAST_SEEN, updated_at: LAST_SEEN, ...overrides,
    } as AgentAssignmentReadItem;
};

export const agentTask = (overrides: Partial<Task> = {}) => ({
    id: 101, title: 'Import holidays', version: 3, iteration_id: 2, project_id: null, status: 'planned',
    assignee: { id: 7, name: 'Build Agent' }, owner: null, start_date: null, end_date: null, priority: 3, effort_days: 2,
    dependencies: [], children: [], tags: [], external_links: [], request_count: 0,
    is_composite: false, is_optional: false, is_deferred: false, is_overdue: false, is_delayed: false,
    agent_working: false, claimed_by: null, agent_readiness: { is_ready: true, blockers: [], warnings: [], criteria: [] },
    brief: { schema_version: 1, goal: 'Load holidays', context: '', scope: '', exclusions: '', acceptance_criteria: [], verification: '', artifact_expectations: '',
        routing: { schema_version: 1, escalation: [], escalate_after_failed_runs: 2, reviewer: { catalog_key: 'reviewer', profile_id: REVIEWER_PROFILE } } },
    ...overrides,
}) as unknown as Task;
