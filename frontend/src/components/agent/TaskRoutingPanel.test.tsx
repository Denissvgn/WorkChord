import { screen, waitFor, within } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import i18n from '../../i18n/i18n';
import type {
    AgentActorRosterItem,
    AgentCapabilities,
    AgentModelBinding,
    AgentModelCatalogEntry,
    AgentRoutingPreviewResponse,
    AgentTaskAssignment,
    TaskRoutingAssessment,
    TaskRoutingAssessmentState,
} from '../../types/agent';
import type { Task } from '../../types/task';
import {
    modelAwareRoutingPreview,
    modelAwareRoutingRoster,
} from '../../test/fixtures/modelAwareRouting';
import fixture from '../../test/fixtures/agentReasonRefusals.json';
import { renderWithProviders } from '../../test/renderWithProviders';
import { TaskRoutingPanel } from './TaskRoutingPanel';

const agentServiceMock = vi.hoisted(() => ({
    getCapabilities: vi.fn(),
    getTaskRoutingAssessment: vi.fn(),
    getReviewerFeasibility: vi.fn(),
    getProfileSkillCatalog: vi.fn(),
    getActorRoster: vi.fn(),
    createTaskRoutingAssessment: vi.fn(),
    previewTaskRouting: vi.fn(),
    createAssignment: vi.fn(),
    updateAssignment: vi.fn(),
    listAssignments: vi.fn(),
    listTaskAssignmentsAsPerson: vi.fn(),
    getModelBindings: vi.fn(),
}));

const useAgentAccessMock = vi.hoisted(() => vi.fn());

vi.mock('../../services/agentService', () => ({
    agentService: agentServiceMock,
}));

vi.mock('../../hooks/useAgentAccess', () => ({
    useAgentAccess: useAgentAccessMock,
}));

const taskFixture: Task = {
    id: 42,
    iteration_id: 9,
    project_id: 3,
    title: 'Route model-aware work',
    description: 'Exercise governed routing.',
    priority: 2,
    effort_days: 2,
    effort_hours: 16,
    status: 'planned',
    is_overdue: false,
    is_delayed: false,
    is_composite: false,
    is_optional: false,
    is_deferred: false,
    tags: [],
    sort_order: 1,
    external_links: [],
    request_count: 0,
    agent_readiness: {
        is_ready: true,
        blockers: [],
        warnings: [],
        criteria: [],
    },
    version: 7,
    children: [],
    dependencies: [],
};

const currentAssessment: TaskRoutingAssessment = {
    id: 91,
    task_id: taskFixture.id,
    task_version: taskFixture.version,
    policy_version: 'model-aware-routing-v1',
    band: 'standard',
    axes: {
        reasoning: 2,
        ambiguity: 2,
        context_breadth: 2,
        risk: 2,
        verification_burden: 2,
    },
    required_skill_levels: {
        'frontend-react': 4,
    },
    required_model: {
        minimum_reasoning_tier: 2,
        minimum_context_tier: 'medium',
        modality_tags: ['text'],
        tool_tags: ['repository'],
        data_policy_tags: ['private-source'],
    },
    review_mode: 'standard',
    confidence: 0.85,
    reason_codes: [],
    rationale: 'The current assessment is ready for candidate preview.',
    assessor: 'planner',
    assessor_actor_id: 1,
    created_at: '2026-07-28T00:00:00Z',
    policy_conformant: true,
    is_current: true,
};

const currentAssessmentState: TaskRoutingAssessmentState = {
    task_id: taskFixture.id,
    current_task_version: taskFixture.version,
    state: 'current',
    assessment: currentAssessment,
};

const modelCatalog: AgentModelCatalogEntry = {
    id: 21,
    key: 'provider-reasoner',
    provider: 'configured-provider',
    configured_model_alias: 'reasoner',
    reasoning_tier: 3,
    context_tier: 'large',
    modality_tags: ['text'],
    cost_tier: 'medium',
    local_first: false,
    effort: 'unknown',
    latency_tier: 'balanced',
    enabled: true,
    revision: 5,
    last_verified_at: '2026-07-28T00:00:00Z',
    created_at: '2026-07-01T00:00:00Z',
    updated_at: '2026-07-28T00:00:00Z',
};

const modelBinding: AgentModelBinding = {
    id: 31,
    actor_id: 11,
    model_catalog_id: modelCatalog.id,
    is_default: true,
    enabled: true,
    tool_tags: ['repository'],
    data_policy_tags: ['private-source'],
    revision: 4,
    model_catalog_key: modelCatalog.key,
    selectable: true,
    model_catalog: modelCatalog,
    live_assignment_count: 0,
    historical_assignment_count: 0,
    run_reference_count: 0,
    created_at: '2026-07-01T00:00:00Z',
    updated_at: '2026-07-28T00:00:00Z',
};

const dispatchableRoster: AgentActorRosterItem[] = modelAwareRoutingRoster.map(actor => ({
    ...actor,
    eligible_model_bindings: [modelBinding],
}));

const pendingRecoveryAssignment: AgentTaskAssignment = {
    id: 71,
    task_id: taskFixture.id,
    actor_id: 11,
    team_member_id: null,
    purpose: 'execution',
    queue_class: 'rework',
    state: 'queued',
    queue_rank: 1000,
    not_before: null,
    assigned_by_actor_id: 1,
    reviewer_profile_id: null,
    task_version: taskFixture.version,
    model_binding_id: null,
    model_binding_revision: null,
    model_binding_status: 'not_selected',
    model_binding_stale_reasons: [],
    routing_snapshot: {
        schema_version: 'routing-lineage-snapshot-v1',
        selection_pending: true,
    },
    reason: 'Select a governed rework candidate.',
    created_at: '2026-07-28T00:00:00Z',
    updated_at: '2026-07-28T00:00:00Z',
};

const capabilities: AgentCapabilities = {
    server_version: '1.6.2',
    api_contract: 'workchord-agent/v1',
    actor: {
        id: 1,
        name: 'routing-planner',
        display_name: 'Routing Planner',
        scopes: ['planning:write', 'assignments:write'],
        enabled: true,
        role: 'pm',
        profile_id: null,
        work_policy: 'assigned_only',
        max_parallel_work: 1,
        queue_revision: 1,
        created_at: '2026-07-01T00:00:00Z',
        last_seen_at: null,
    },
    scopes: ['planning:write', 'assignments:write'],
    lease_limits: {},
    features: ['model-aware-routing-v1'],
    model_aware_routing: {
        configured_mode: 'enforced',
        effective_mode: 'enforced',
        feature_advertised: true,
        blocker_codes: [],
        topology_readiness: {
            schema_version: 'model-aware-routing-topology-readiness-v1',
            status: 'ready',
            source: 'agent-team-master-v1',
            topology_id: 'routing-topology-1',
            topology_revision: 1,
            blocker_codes: [],
        },
    },
    recommended_skills: {},
    lifecycle_actions: [],
    skill_catalog_version: null,
    skill_catalog_url: null,
    skill_discovery_url: null,
};

const previewFixture = (
    overrides: Partial<AgentRoutingPreviewResponse> = {},
): AgentRoutingPreviewResponse => {
    const expiresAt = overrides.expires_at
        ?? new Date(Date.now() + 60_000).toISOString();
    const generatedAt = overrides.generated_at
        ?? new Date(Date.parse(expiresAt) - 300_000).toISOString();
    return {
        ...modelAwareRoutingPreview,
        generated_at: generatedAt,
        expires_at: expiresAt,
        ...overrides,
    };
};

const renderPanel = () => renderWithProviders(
    <TaskRoutingPanel task={taskFixture} />,
);

const generatePreview = async (
    user: ReturnType<typeof renderPanel>['user'],
    expectedCallCount = 1,
) => {
    const button = await screen.findByRole('button', {
        name: i18n.t('taskRouting.generatePreview'),
    });
    expect(button).toBeEnabled();
    await user.click(button);
    await waitFor(() => {
        expect(agentServiceMock.previewTaskRouting).toHaveBeenCalledTimes(expectedCallCount);
    });
};

describe('TaskRoutingPanel without an agent key', () => {
    it('shows who holds the task from the person\'s own access and asks for a key to dispatch', async () => {
        useAgentAccessMock.mockReturnValue({ hasAgentKey: false });
        agentServiceMock.getCapabilities.mockReset();
        agentServiceMock.listTaskAssignmentsAsPerson.mockResolvedValue([{
            id: 7, task_id: 42, actor_id: 3, actor: { id: 3, name: 'worker-1', display_name: 'Worker One', role: 'worker' },
            team_member_id: null, purpose: 'execution', queue_class: 'normal', state: 'accepted', queue_rank: 1000,
            not_before: null, task_version: 1, model_binding_id: 5, model_binding_revision: 1, model_binding_status: 'current',
            model_binding_stale_reasons: [], model: { model_catalog_key: 'balanced', provider: 'configured', configured_model_alias: 'balanced-code' },
            created_at: '2026-11-15T10:00:00Z', updated_at: '2026-11-15T10:00:00Z',
        }]);
        renderWithProviders(<TaskRoutingPanel task={taskFixture} />);
        expect(await screen.findByText('Worker One')).toBeInTheDocument();
        expect(screen.getByText(/Doing the work · Accepted/)).toBeInTheDocument();
        expect(screen.getByText('Model: balanced-code')).toBeInTheDocument();
        expect(screen.getByText('A stored agent credential is required for routing assessment and dispatch.')).toBeInTheDocument();
        expect(agentServiceMock.listTaskAssignmentsAsPerson).toHaveBeenCalledWith(42, expect.anything());
        expect(agentServiceMock.getCapabilities).not.toHaveBeenCalled();
    });
});

describe('TaskRoutingPanel routing gates', () => {
    beforeEach(() => {
        useAgentAccessMock.mockReset();
        useAgentAccessMock.mockReturnValue({ hasAgentKey: true });

        agentServiceMock.getCapabilities.mockReset();
        agentServiceMock.getTaskRoutingAssessment.mockReset();
        agentServiceMock.getProfileSkillCatalog.mockReset();
        agentServiceMock.getActorRoster.mockReset();
        agentServiceMock.createTaskRoutingAssessment.mockReset();
        agentServiceMock.previewTaskRouting.mockReset();
        agentServiceMock.createAssignment.mockReset();
        agentServiceMock.updateAssignment.mockReset();
        agentServiceMock.listAssignments.mockReset();

        agentServiceMock.getCapabilities.mockResolvedValue(capabilities);
        agentServiceMock.getTaskRoutingAssessment.mockResolvedValue(currentAssessmentState);
        agentServiceMock.getProfileSkillCatalog.mockResolvedValue([]);
        agentServiceMock.getActorRoster.mockResolvedValue(dispatchableRoster);
        agentServiceMock.createAssignment.mockResolvedValue({});
        agentServiceMock.updateAssignment.mockResolvedValue({});
        agentServiceMock.listAssignments.mockResolvedValue([]);
        agentServiceMock.getModelBindings.mockReset();
        agentServiceMock.getModelBindings.mockResolvedValue([]);
    });

    describe('reviewer feasibility', () => {
        const eligible = {
            status: 'eligible', task_id: 42, task_version: 7, assessment_id: 91,
            executor_actor_id: 11, executor_binding_id: 31, reviewer_profile_id: 202,
            reviewer_actor_id: 22, reviewer_binding_id: 32, blocker_codes: [],
            required_skill_levels: { 'backend-python': 3 }, observed_skill_levels: { 'backend-python': 3 },
            responsible_role: 'reviewer', next_step_code: 'verify', next_step: 'Verify the submitted artifact.',
            different_publisher_required: false, revisions: { task: '7', reviewer_profile: 'a' },
        };
        const proposal = {
            expected_task_version: 7, assessment_id: 91, executor_actor_id: 11,
            executor_binding_id: 31, reviewer_profile_id: 202, reviewer_binding_id: 32,
        };
        const choose = async (user: ReturnType<typeof renderPanel>['user']) => {
            await user.selectOptions(await screen.findByRole('combobox', { name: 'Proposed worker and model' }), '31');
            await user.selectOptions(screen.getByRole('combobox', { name: 'Proposed reviewer and model' }), '32');
        };

        beforeEach(() => {
            agentServiceMock.getCapabilities.mockResolvedValue({
                ...capabilities, features: [...capabilities.features, 'reviewer-feasibility-v1'],
                scopes: [...capabilities.scopes, 'planning:read'],
            });
            agentServiceMock.getTaskRoutingAssessment.mockResolvedValue({
                ...currentAssessmentState, assessment: { ...currentAssessment, review_mode: 'independent' },
            });
            agentServiceMock.getActorRoster.mockResolvedValue([...dispatchableRoster, {
                ...dispatchableRoster[0], role: 'verifier', id: 22, profile_id: 202, display_name: 'Verifier',
                profile: { ...dispatchableRoster[0].profile, id: 202, assignment_modes: ['verification'] },
                eligible_model_bindings: [{ ...modelBinding, id: 32, actor_id: 22 }],
            }]);
            agentServiceMock.getProfileSkillCatalog.mockResolvedValue([
                { skill_key: 'backend-python', skill_name: 'Python Backend' },
                { skill_key: 'mcp-agent-api', skill_name: 'MCP Agent API' },
            ]);
            agentServiceMock.getReviewerFeasibility.mockReset().mockResolvedValue(eligible);
            agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture({ reviewer_profile_id: 202 }));
        });

        it('shows missing skills before recovery without creating a preview or assignment', async () => {
            agentServiceMock.getReviewerFeasibility.mockResolvedValue({
                ...eligible, status: 'blocked', responsible_role: 'operator', next_step_code: 'skills',
                required_skill_levels: { 'backend-python': 3, 'mcp-agent-api': 3 },
                observed_skill_levels: { 'backend-python': 2, 'mcp-agent-api': 0 },
                blocker_codes: ['required_skill_missing'],
            });
            const { user } = renderWithProviders(<TaskRoutingPanel task={{
                ...taskFixture, status: 'active', agent_working: false, retained_work: { run_id: 14, kind: 'draft' },
            }} />);
            await choose(user);
            expect(await screen.findByText('Review blocked')).toBeVisible();
            expect(agentServiceMock.getReviewerFeasibility).toHaveBeenCalledWith(42, proposal, expect.anything());
            expect(screen.getByText('Python Backend · required level 3 · recorded 2')).toBeVisible();
            expect(screen.getByText('MCP Agent API · required level 3 · recorded missing')).toBeVisible();
            expect(screen.getByText(/Workspace operator · Check qualifications/)).toBeVisible();
            expect(screen.getByText(/recheck the selected pair immediately before recovery/)).toBeVisible();
            expect(agentServiceMock.previewTaskRouting).not.toHaveBeenCalled();
            expect(agentServiceMock.createAssignment).not.toHaveBeenCalled();
            expect(agentServiceMock.updateAssignment).not.toHaveBeenCalled();
        });

        it('holds independent work when the server does not advertise the check', async () => {
            agentServiceMock.getCapabilities.mockResolvedValue(capabilities);
            renderPanel();
            expect(await screen.findByText(/Reviewer checks are unavailable/)).toBeVisible();
            expect(screen.getByRole('button', { name: i18n.t('taskRouting.generatePreview') })).toBeDisabled();
            expect(agentServiceMock.getReviewerFeasibility).not.toHaveBeenCalled();
        });

        it('keeps the check read-only while the assessment is missing', async () => {
            agentServiceMock.getTaskRoutingAssessment.mockResolvedValue({
                ...currentAssessmentState, assessment: null, state: 'none',
            });
            agentServiceMock.getReviewerFeasibility.mockResolvedValue({
                ...eligible, status: 'insufficient', responsible_role: 'pm', next_step_code: 'assessment',
                assessment_id: null, blocker_codes: ['assessment_missing'],
            });
            const { user } = renderPanel();
            await choose(user);
            expect(await screen.findByText('More information needed')).toBeVisible();
            expect(screen.getByRole('button', { name: i18n.t('taskRouting.generatePreview') })).toBeDisabled();
            expect(agentServiceMock.createTaskRoutingAssessment).not.toHaveBeenCalled();
        });

        it('discards a cached positive result when the PM loses access', async () => {
            const { user } = renderPanel();
            await choose(user);
            expect(await screen.findByText('Eligible for the proposed work')).toBeVisible();
            agentServiceMock.getReviewerFeasibility.mockRejectedValue({
                response: { status: 403, data: { detail: 'Reviewer check denied.' } },
            });
            await user.click(screen.getByRole('button', { name: 'Check again' }));
            await waitFor(() => expect(screen.queryByText('Eligible for the proposed work')).not.toBeInTheDocument());
            expect(screen.getByRole('button', { name: i18n.t('taskRouting.generatePreview') })).toBeDisabled();
            expect(agentServiceMock.previewTaskRouting).not.toHaveBeenCalled();
        });

        it('refuses to preview a worker when the reviewer acknowledgement has gone stale', async () => {
            const { user } = renderPanel();
            await choose(user);
            expect(await screen.findByText('Eligible for the proposed work')).toBeVisible();
            agentServiceMock.getReviewerFeasibility.mockResolvedValue({
                ...eligible, status: 'blocked', responsible_role: 'operator', next_step_code: 'runtime',
                blocker_codes: ['runtime_acknowledgement_stale'],
            });
            await user.click(screen.getByRole('button', { name: i18n.t('taskRouting.generatePreview') }));
            expect(await screen.findByText('Review blocked')).toBeVisible();
            expect(screen.getByText(/Check agent registration/)).toBeVisible();
            expect(agentServiceMock.previewTaskRouting).not.toHaveBeenCalled();
            expect(agentServiceMock.createAssignment).not.toHaveBeenCalled();
        });

        it.each([false, true])('rechecks revisions immediately before assignment, changed=%s', async changed => {
            const { user } = renderPanel();
            await choose(user);
            expect(await screen.findByText('Eligible for the proposed work')).toBeVisible();
            await generatePreview(user);
            expect(agentServiceMock.previewTaskRouting).toHaveBeenCalledWith(42, expect.objectContaining({
                purpose: 'execution', focus_actor_id: 11, focus_model_binding_id: 31, reviewer_profile_id: 202,
            }));
            await user.click(await screen.findByRole('radio'));
            await user.type(screen.getByRole('textbox', { name: i18n.t('taskRouting.dispatchReason') }), 'Checked.');
            await user.click(screen.getByRole('checkbox', { name: i18n.t('taskRouting.confirmSelection') }));
            if (changed) agentServiceMock.getReviewerFeasibility.mockResolvedValue({
                ...eligible, revisions: { ...eligible.revisions, reviewer_profile: 'b' },
            });
            await user.click(screen.getByRole('button', { name: i18n.t('taskRouting.dispatch') }));
            await waitFor(() => expect(agentServiceMock.getReviewerFeasibility.mock.calls.length).toBeGreaterThanOrEqual(3));
            if (changed) {
                await waitFor(() => expect(screen.queryByRole('radio')).not.toBeInTheDocument());
                expect(agentServiceMock.createAssignment).not.toHaveBeenCalled();
            } else {
                await waitFor(() => expect(agentServiceMock.createAssignment).toHaveBeenCalledWith(
                    expect.objectContaining({ actor_id: 11, reviewer_profile_id: 202, model_binding_id: 31 }), expect.anything()));
            }
        });
    });

    it('names each minimum reasoning tier with its band', async () => {
        renderPanel();

        const tierSelect = await screen.findByRole('combobox', {
            name: i18n.t('taskRouting.minimumReasoningTier'),
        });
        expect(within(tierSelect).getAllByRole('option').map(option => option.textContent)).toEqual([
            'Routine (1)',
            'Standard (2)',
            'Advanced (3)',
        ]);
    });

    it('reads each candidate’s supplier reading from its binding, again for every new preview', async () => {
        const candidate = modelAwareRoutingPreview.eligible_candidates[0];
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture());
        agentServiceMock.getModelBindings.mockResolvedValue([{
            id: candidate.model_binding_id, actor_id: candidate.actor_id, model_catalog_id: candidate.model_catalog_id,
            capacity: { status: 'available', reason: null, observation: {
                state: 'paused', reason: 'session_limited', confidence: 'measured', source: 'measured', observed_at: null,
                age_seconds: null, expires_at: new Date(Date.now() + 3_600_000).toISOString(), resets_at: null,
                window_key: 'weekly', revision: 1, next_action: 'wait_for_session',
            } },
        }]);
        const { user } = renderPanel();
        expect(agentServiceMock.getModelBindings).not.toHaveBeenCalled();

        await generatePreview(user);
        expect(await screen.findByRole('group', { name: /^Supplier quota reading: Ada Lovelace/ }))
            .toHaveTextContent('Session limit running');
        const reads = agentServiceMock.getModelBindings.mock.calls.length;

        await generatePreview(user, 2);
        await waitFor(() => expect(agentServiceMock.getModelBindings.mock.calls.length).toBeGreaterThan(reads));
    });

    it('keeps a recommended candidate unselected until reason and confirmation are explicit', async () => {
        const onAssigned = vi.fn();
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture());
        const { user } = renderWithProviders(
            <TaskRoutingPanel task={taskFixture} onAssigned={onAssigned} />,
        );

        await generatePreview(user);
        expect(await screen.findByText(i18n.t('taskRouting.noDefaultSelection'))).toBeVisible();

        const radio = screen.getByRole('radio');
        const reason = screen.getByRole('textbox', {
            name: i18n.t('taskRouting.dispatchReason'),
        });
        const confirmation = screen.getByRole('checkbox', {
            name: i18n.t('taskRouting.confirmSelection'),
        });
        const dispatch = screen.getByRole('button', {
            name: i18n.t('taskRouting.dispatch'),
        });

        expect(radio).not.toBeChecked();
        expect(reason).toBeDisabled();
        expect(confirmation).toBeDisabled();
        expect(dispatch).toBeDisabled();
        expect(agentServiceMock.createAssignment).not.toHaveBeenCalled();

        await user.click(radio);
        expect(reason).toBeEnabled();
        expect(confirmation).toBeEnabled();
        expect(dispatch).toBeDisabled();

        await user.type(
            reason,
            'Current skills,{Enter}capacity, and binding are appropriate.',
        );
        expect(reason).toHaveValue(
            'Current skills,\ncapacity, and binding are appropriate.',
        );
        expect(dispatch).toBeDisabled();

        await user.click(confirmation);
        expect(dispatch).toBeEnabled();
        await user.click(dispatch);

        await waitFor(() => {
            expect(agentServiceMock.createAssignment).toHaveBeenCalledOnce();
        });
        expect(agentServiceMock.createAssignment).toHaveBeenCalledWith(
            expect.objectContaining({
                task_id: taskFixture.id,
                actor_id: 11,
                routing_preview_id: 'preview-42',
                reason: 'Current skills,\ncapacity, and binding are appropriate.',
            }),
            expect.objectContaining({
                rationale: 'Current skills, capacity, and binding are appropriate.',
            }),
        );
        expect(onAssigned).toHaveBeenCalledOnce();
    });

    it('accepts only a positive integer reviewer profile filter', async () => {
        const { user } = renderPanel();

        await user.selectOptions(
            await screen.findByRole('combobox', {
                name: i18n.t('taskRouting.purpose'),
            }),
            'verification',
        );
        const reviewerFilter = screen.getByRole('spinbutton', {
            name: i18n.t('taskRouting.reviewerProfileId'),
        });
        const previewButton = screen.getByRole('button', {
            name: i18n.t('taskRouting.generatePreview'),
        });

        await user.type(reviewerFilter, '1.5');
        expect(previewButton).toBeDisabled();

        await user.clear(reviewerFilter);
        await user.type(reviewerFilter, '23');
        expect(previewButton).toBeEnabled();
    });

    it('creates a normal verification assignment for resolved work', async () => {
        const resolvedTask: Task = {
            ...taskFixture,
            status: 'resolved',
        };
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture({
            purpose: 'verification',
        }));
        const { user } = renderWithProviders(
            <TaskRoutingPanel task={resolvedTask} />,
        );

        await user.selectOptions(
            await screen.findByRole('combobox', {
                name: i18n.t('taskRouting.purpose'),
            }),
            'verification',
        );
        await generatePreview(user);
        await user.click(screen.getByRole('radio'));
        await user.type(
            screen.getByRole('textbox', {
                name: i18n.t('taskRouting.dispatchReason'),
            }),
            'Use an independent verifier for the resolved task.',
        );
        await user.click(screen.getByRole('checkbox', {
            name: i18n.t('taskRouting.confirmSelection'),
        }));
        await user.click(screen.getByRole('button', {
            name: i18n.t('taskRouting.dispatch'),
        }));

        await waitFor(() => {
            expect(agentServiceMock.createAssignment).toHaveBeenCalledOnce();
        });
        expect(agentServiceMock.createAssignment).toHaveBeenCalledWith(
            expect.objectContaining({
                task_id: resolvedTask.id,
                purpose: 'verification',
                queue_class: 'normal',
            }),
            expect.objectContaining({
                rationale: 'Use an independent verifier for the resolved task.',
            }),
        );
        expect(agentServiceMock.updateAssignment).not.toHaveBeenCalled();
        expect(agentServiceMock.listAssignments).not.toHaveBeenCalled();
    });

    it('offers explicit recovery actions when no candidate is eligible', async () => {
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture({
            recommended_candidate: null,
            eligible_candidates: [],
            hard_blocker_codes: [
                'task_status_incompatible',
                'no_eligible_candidate',
            ],
        }));
        const { user } = renderPanel();

        await generatePreview(user);
        expect(screen.getByText(i18n.t('taskRouting.previewHardBlockers'))).toBeVisible();
        expect(screen.getByText('Task Status Incompatible')).toBeVisible();
        expect(await screen.findByText(i18n.t('taskRouting.recoveryHeading'))).toBeVisible();
        expect(screen.getByText(i18n.t('taskRouting.recoveryDescription'))).toBeVisible();
        expect(screen.getByRole('link', {
            name: i18n.t('taskRouting.openProfiles'),
        })).toHaveAttribute('href', '/team');

        await user.click(screen.getByRole('button', {
            name: i18n.t('taskRouting.editAssessment'),
        }));
        await waitFor(() => {
            expect(screen.queryByText(i18n.t('taskRouting.recoveryHeading'))).not.toBeInTheDocument();
        });

        await generatePreview(user, 2);
        await user.click(screen.getByRole('button', {
            name: i18n.t('taskRouting.refreshEvidence'),
        }));
        await waitFor(() => {
            expect(agentServiceMock.getActorRoster).toHaveBeenCalledTimes(2);
            expect(screen.queryByText(i18n.t('taskRouting.recoveryHeading'))).not.toBeInTheDocument();
        });
    });

    it('degrades only the skill picker when the actor lacks catalog read scope', async () => {
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture());
        const { user } = renderPanel();

        expect(await screen.findByText(
            i18n.t('taskRouting.skillCatalogScopeUnavailable'),
        )).toBeVisible();
        expect(agentServiceMock.getProfileSkillCatalog).not.toHaveBeenCalled();

        await generatePreview(user);
        expect(agentServiceMock.previewTaskRouting).toHaveBeenCalledOnce();
    });

    it('keeps routing available when the optional skill catalog request fails', async () => {
        agentServiceMock.getCapabilities.mockResolvedValue({
            ...capabilities,
            actor: {
                ...capabilities.actor,
                scopes: [...capabilities.actor.scopes, 'planning:read'],
            },
            scopes: [...capabilities.scopes, 'planning:read'],
        });
        agentServiceMock.getProfileSkillCatalog.mockRejectedValue({
            response: { status: 403 },
        });
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture());
        const { user } = renderPanel();

        expect(await screen.findByText(
            i18n.t('taskRouting.skillCatalogLoadFailed'),
        )).toBeVisible();
        await generatePreview(user);
        expect(agentServiceMock.previewTaskRouting).toHaveBeenCalledOnce();
    });

    it('updates the single queued selection-pending recovery assignment', async () => {
        const activeTask: Task = {
            ...taskFixture,
            status: 'active',
        };
        agentServiceMock.getCapabilities.mockResolvedValue({
            ...capabilities,
            actor: {
                ...capabilities.actor,
                scopes: [...capabilities.actor.scopes, 'planning:read'],
            },
            scopes: [...capabilities.scopes, 'planning:read'],
        });
        agentServiceMock.listAssignments.mockResolvedValue([
            pendingRecoveryAssignment,
        ]);
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture());
        const { user } = renderWithProviders(
            <TaskRoutingPanel task={activeTask} />,
        );

        expect(await screen.findByText(i18n.t(
            'taskRouting.recoveryAssignmentReady',
            {
                id: pendingRecoveryAssignment.id,
                queueClass: pendingRecoveryAssignment.queue_class,
            },
        ))).toBeVisible();
        await generatePreview(user);
        await user.click(screen.getByRole('radio'));
        await user.type(
            screen.getByRole('textbox', {
                name: i18n.t('taskRouting.dispatchReason'),
            }),
            'Use the current governed rework candidate.',
        );
        await user.click(screen.getByRole('checkbox', {
            name: i18n.t('taskRouting.confirmSelection'),
        }));
        await user.click(screen.getByRole('button', {
            name: i18n.t('taskRouting.dispatch'),
        }));

        await waitFor(() => {
            expect(agentServiceMock.updateAssignment).toHaveBeenCalledOnce();
        });
        expect(agentServiceMock.updateAssignment).toHaveBeenCalledWith(
            pendingRecoveryAssignment.id,
            expect.objectContaining({
                expected_queue_revision: 7,
                assessment_id: currentAssessment.id,
                actor_id: 11,
                model_binding_id: modelBinding.id,
                model_binding_revision: modelBinding.revision,
                routing_preview_id: 'preview-42',
                reviewer_profile_id: null,
                reason: 'Use the current governed rework candidate.',
            }),
            expect.objectContaining({
                rationale: 'Use the current governed rework candidate.',
            }),
        );
        expect(agentServiceMock.createAssignment).not.toHaveBeenCalled();
    });

    it('requires planning read authority to discover team recovery assignments', async () => {
        const activeTask: Task = {
            ...taskFixture,
            status: 'active',
        };
        agentServiceMock.getCapabilities.mockResolvedValue({
            ...capabilities,
            actor: {
                ...capabilities.actor,
                scopes: [
                    ...capabilities.actor.scopes,
                    'assignments:read',
                ],
            },
            scopes: [
                ...capabilities.scopes,
                'assignments:read',
            ],
        });

        renderWithProviders(<TaskRoutingPanel task={activeTask} />);

        expect(await screen.findByText(
            i18n.t('taskRouting.recoveryAssignmentReadRequired'),
        )).toBeVisible();
        expect(agentServiceMock.listAssignments).not.toHaveBeenCalled();
        expect(screen.getByRole('button', {
            name: i18n.t('taskRouting.generatePreview'),
        })).toBeDisabled();
    });

    it('reloads pending recovery evidence when the task version changes', async () => {
        const activeTask: Task = {
            ...taskFixture,
            status: 'active',
        };
        agentServiceMock.getCapabilities.mockResolvedValue({
            ...capabilities,
            actor: {
                ...capabilities.actor,
                scopes: [...capabilities.actor.scopes, 'planning:read'],
            },
            scopes: [...capabilities.scopes, 'planning:read'],
        });
        agentServiceMock.listAssignments.mockResolvedValue([
            pendingRecoveryAssignment,
        ]);
        const { rerender } = renderWithProviders(
            <TaskRoutingPanel task={activeTask} />,
        );

        await waitFor(() => {
            expect(agentServiceMock.listAssignments).toHaveBeenCalledOnce();
        });

        rerender(
            <TaskRoutingPanel
                task={{ ...activeTask, version: activeTask.version + 1 }}
            />,
        );

        await waitFor(() => {
            expect(agentServiceMock.listAssignments).toHaveBeenCalledTimes(2);
        });
    });

    it('preserves the strictest pending lineage review floor', async () => {
        const activeTask: Task = {
            ...taskFixture,
            status: 'active',
        };
        agentServiceMock.getCapabilities.mockResolvedValue({
            ...capabilities,
            actor: {
                ...capabilities.actor,
                scopes: [...capabilities.actor.scopes, 'planning:read'],
            },
            scopes: [...capabilities.scopes, 'planning:read'],
        });
        agentServiceMock.getTaskRoutingAssessment.mockResolvedValue({
            ...currentAssessmentState,
            state: 'stale',
            assessment: {
                ...currentAssessment,
                task_version: taskFixture.version - 1,
                is_current: false,
            },
        });
        agentServiceMock.listAssignments.mockResolvedValue([
            {
                ...pendingRecoveryAssignment,
                routing_snapshot: {
                    ...pendingRecoveryAssignment.routing_snapshot,
                    review_floor: {
                        review_mode: 'specialist-independent',
                        reviewer_profile_ids: [23],
                        independence_must_be_revalidated: true,
                    },
                },
            },
        ]);
        const { user } = renderWithProviders(
            <TaskRoutingPanel task={activeTask} />,
        );

        const reviewMode = await screen.findByRole('combobox', {
            name: i18n.t('taskRouting.reviewMode'),
        });
        const save = screen.getByRole('button', {
            name: i18n.t('taskRouting.saveAssessment'),
        });

        expect(screen.getByText(i18n.t('taskRouting.minimumReview', {
            mode: i18n.t('taskRouting.reviewModes.specialistIndependent'),
        }))).toBeVisible();
        expect(screen.getByText(i18n.t('taskRouting.reviewBelowMinimum'))).toBeVisible();
        expect(save).toBeDisabled();

        await user.selectOptions(reviewMode, 'specialist-independent');

        expect(screen.queryByText(
            i18n.t('taskRouting.reviewBelowMinimum'),
        )).not.toBeInTheDocument();
        expect(save).toBeEnabled();
    });

    it('cannot preview from an immutable assessment below the lineage review floor', async () => {
        const activeTask: Task = {
            ...taskFixture,
            status: 'active',
        };
        agentServiceMock.getCapabilities.mockResolvedValue({
            ...capabilities,
            actor: {
                ...capabilities.actor,
                scopes: [...capabilities.actor.scopes, 'planning:read'],
            },
            scopes: [...capabilities.scopes, 'planning:read'],
        });
        agentServiceMock.listAssignments.mockResolvedValue([
            {
                ...pendingRecoveryAssignment,
                routing_snapshot: {
                    ...pendingRecoveryAssignment.routing_snapshot,
                    review_floor: {
                        review_mode: 'specialist-independent',
                        reviewer_profile_ids: [23],
                        independence_must_be_revalidated: true,
                    },
                },
            },
        ]);

        renderWithProviders(<TaskRoutingPanel task={activeTask} />);

        expect(await screen.findByText(
            i18n.t('taskRouting.currentAssessmentImmutable'),
        )).toBeVisible();
        expect(screen.getByText(
            i18n.t('taskRouting.reviewBelowMinimum'),
        )).toBeVisible();
        expect(screen.getByRole('button', {
            name: i18n.t('taskRouting.generatePreview'),
        })).toBeDisabled();
        expect(agentServiceMock.previewTaskRouting).not.toHaveBeenCalled();
    });

    it('blocks active recovery unless exactly one queued selection is pending', async () => {
        const activeTask: Task = {
            ...taskFixture,
            status: 'active',
        };
        agentServiceMock.getCapabilities.mockResolvedValue({
            ...capabilities,
            actor: {
                ...capabilities.actor,
                scopes: [...capabilities.actor.scopes, 'planning:read'],
            },
            scopes: [...capabilities.scopes, 'planning:read'],
        });
        agentServiceMock.listAssignments.mockResolvedValue([]);
        renderWithProviders(<TaskRoutingPanel task={activeTask} />);

        expect(await screen.findByText(i18n.t(
            'taskRouting.recoveryAssignmentMismatch',
            { count: 0 },
        ))).toBeVisible();
        expect(screen.getByRole('button', {
            name: i18n.t('taskRouting.generatePreview'),
        })).toBeDisabled();
        expect(agentServiceMock.previewTaskRouting).not.toHaveBeenCalled();
    });

    it('enforces independent review when the risk axis is high', async () => {
        agentServiceMock.getTaskRoutingAssessment.mockResolvedValue({
            ...currentAssessmentState,
            state: 'stale',
            assessment: {
                ...currentAssessment,
                task_version: taskFixture.version - 1,
                is_current: false,
            },
        });
        const { user } = renderPanel();

        const risk = await screen.findByRole('combobox', {
            name: i18n.t('taskRouting.axes.risk'),
        });
        const reviewMode = screen.getByRole('combobox', {
            name: i18n.t('taskRouting.reviewMode'),
        });
        const save = screen.getByRole('button', {
            name: i18n.t('taskRouting.saveAssessment'),
        });

        expect(reviewMode).toHaveValue('standard');
        await user.selectOptions(risk, '3');

        expect(screen.getByText(i18n.t('taskRouting.highRiskReviewRequired'))).toBeVisible();
        expect(screen.getByText(i18n.t('taskRouting.reviewBelowMinimum'))).toBeVisible();
        expect(save).toBeDisabled();

        await user.selectOptions(reviewMode, 'independent');
        expect(screen.queryByText(i18n.t('taskRouting.reviewBelowMinimum'))).not.toBeInTheDocument();
        expect(save).toBeEnabled();
    });

    it('carries a required effort into a revised assessment and omits it when cleared', async () => {
        agentServiceMock.getTaskRoutingAssessment.mockResolvedValue({
            ...currentAssessmentState,
            state: 'stale',
            assessment: {
                ...currentAssessment,
                task_version: taskFixture.version - 1,
                is_current: false,
                required_model: { ...currentAssessment.required_model, minimum_effort: 'high' },
            },
        });
        agentServiceMock.createTaskRoutingAssessment.mockResolvedValue(currentAssessmentState);
        const { user } = renderPanel();

        const effort = await screen.findByRole('combobox', { name: i18n.t('taskRouting.minimumEffort') });
        expect(effort).toHaveValue('high');
        await user.click(screen.getByRole('button', { name: i18n.t('taskRouting.saveAssessment') }));
        await waitFor(() => expect(agentServiceMock.createTaskRoutingAssessment).toHaveBeenCalledTimes(1));
        expect(agentServiceMock.createTaskRoutingAssessment.mock.calls[0][1].required_model).toMatchObject({ minimum_effort: 'high' });

        await user.selectOptions(effort, '');
        await user.click(screen.getByRole('button', { name: i18n.t('taskRouting.saveAssessment') }));
        await waitFor(() => expect(agentServiceMock.createTaskRoutingAssessment).toHaveBeenCalledTimes(2));
        expect(agentServiceMock.createTaskRoutingAssessment.mock.calls[1][1].required_model).not.toHaveProperty('minimum_effort');
    });

    it('keeps a current task-version assessment immutable in the UI', async () => {
        renderPanel();

        expect(await screen.findByText(
            i18n.t('taskRouting.currentAssessmentImmutable'),
        )).toBeVisible();
        expect(screen.getByRole('combobox', {
            name: i18n.t('taskRouting.axes.risk'),
        })).toBeDisabled();
        expect(screen.getByRole('button', {
            name: i18n.t('taskRouting.saveAssessment'),
        })).toBeDisabled();
    });

    it('stops at the capability handshake when routing is not advertised', async () => {
        agentServiceMock.getCapabilities.mockResolvedValue({
            ...capabilities,
            features: [],
            model_aware_routing: {
                configured_mode: 'off',
                effective_mode: 'off',
                feature_advertised: false,
                blocker_codes: ['model_aware_routing_disabled'],
                topology_readiness: {
                    schema_version: 'model-aware-routing-topology-readiness-v1',
                    status: 'unavailable',
                    source: 'unavailable',
                    topology_id: null,
                    topology_revision: null,
                    blocker_codes: ['topology_readiness_unavailable'],
                },
            },
        });
        renderPanel();

        expect(await screen.findByText(i18n.t('taskRouting.featureUnavailable'))).toBeVisible();
        expect(agentServiceMock.getTaskRoutingAssessment).not.toHaveBeenCalled();
        expect(agentServiceMock.getProfileSkillCatalog).not.toHaveBeenCalled();
        expect(agentServiceMock.getActorRoster).not.toHaveBeenCalled();
    });

    it('allows advisory previews in shadow mode but cannot dispatch them', async () => {
        agentServiceMock.getCapabilities.mockResolvedValue({
            ...capabilities,
            model_aware_routing: {
                ...capabilities.model_aware_routing,
                configured_mode: 'shadow',
                effective_mode: 'shadow',
            },
        });
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture());
        const { user } = renderPanel();

        expect(await screen.findByText(i18n.t('taskRouting.shadowNotice'))).toBeVisible();
        expect(screen.getAllByText(i18n.t('taskRouting.rolloutModes.shadow'))).toHaveLength(2);

        await generatePreview(user);
        await user.click(screen.getByRole('radio'));
        await user.type(
            screen.getByRole('textbox', {
                name: i18n.t('taskRouting.dispatchReason'),
            }),
            'Compare this advisory route.',
        );
        await user.click(screen.getByRole('checkbox', {
            name: i18n.t('taskRouting.confirmSelection'),
        }));

        expect(screen.getByRole('button', {
            name: i18n.t('taskRouting.dispatch'),
        })).toBeDisabled();
        expect(agentServiceMock.createAssignment).not.toHaveBeenCalled();
    });

    it('disables a dispatch that becomes expired after selection', async () => {
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture({
            expires_at: new Date(Date.now() + 900).toISOString(),
        }));
        const { user } = renderPanel();

        await generatePreview(user);
        await user.click(screen.getByRole('radio'));

        const reason = screen.getByRole('textbox', {
            name: i18n.t('taskRouting.dispatchReason'),
        });
        const confirmation = screen.getByRole('checkbox', {
            name: i18n.t('taskRouting.confirmSelection'),
        });
        const dispatch = screen.getByRole('button', {
            name: i18n.t('taskRouting.dispatch'),
        });

        await user.type(reason, 'Use the current candidate.');
        await user.click(confirmation);
        expect(dispatch).toBeEnabled();

        expect(await screen.findByText(
            i18n.t('taskRouting.previewExpired'),
            {},
            { timeout: 1_800 },
        )).toBeVisible();
        expect(screen.getByRole('radio')).toBeDisabled();
        expect(reason).toBeDisabled();
        expect(confirmation).toBeDisabled();
        expect(dispatch).toBeDisabled();
        expect(agentServiceMock.createAssignment).not.toHaveBeenCalled();
    });

    it('clears dispatch controls and reloads evidence after an assignment conflict', async () => {
        const conflictMessage = 'Authoritative routing evidence changed.';
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture());
        agentServiceMock.createAssignment.mockRejectedValue({
            response: {
                status: 409,
                data: {
                    detail: {
                        code: 'routing_preview_stale',
                        message: conflictMessage,
                    },
                },
            },
        });
        const { user } = renderPanel();

        await generatePreview(user);
        await user.click(screen.getByRole('radio'));
        await user.type(
            screen.getByRole('textbox', {
                name: i18n.t('taskRouting.dispatchReason'),
            }),
            'Dispatch from current evidence.',
        );
        await user.click(screen.getByRole('checkbox', {
            name: i18n.t('taskRouting.confirmSelection'),
        }));
        await user.click(screen.getByRole('button', {
            name: i18n.t('taskRouting.dispatch'),
        }));

        expect(await screen.findByText(i18n.t('taskRouting.conflictTitle'))).toBeVisible();
        expect(screen.getByText(conflictMessage)).toBeVisible();
        await waitFor(() => {
            expect(screen.queryByRole('button', {
                name: i18n.t('taskRouting.dispatch'),
            })).not.toBeInTheDocument();
        });
        expect(screen.queryByRole('radio')).not.toBeInTheDocument();
        expect(agentServiceMock.getTaskRoutingAssessment.mock.calls.length).toBeGreaterThan(1);
        expect(agentServiceMock.getActorRoster.mock.calls.length).toBeGreaterThan(1);
    });
    const longTexts = [
        ['2001 code points', 'б'.repeat(2_001)],
        ['8000 code points', 'r'.repeat(8_000)],
        ['a bidirectional control', 'Order \u202ereversed\u202c here'],
    ] as const;

    it.each(longTexts)('sends a dispatch reason of %s whole in the body and points to it in the header', async (_name, text) => {
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture());
        const { user } = renderWithProviders(<TaskRoutingPanel task={taskFixture} />);
        await generatePreview(user);
        await user.click(await screen.findByRole('radio'));
        const reason = screen.getByRole('textbox', { name: i18n.t('taskRouting.dispatchReason') });
        await user.click(reason);
        await user.paste(text);
        await user.click(screen.getByRole('checkbox', { name: i18n.t('taskRouting.confirmSelection') }));
        await user.click(screen.getByRole('button', { name: i18n.t('taskRouting.dispatch') }));

        await waitFor(() => expect(agentServiceMock.createAssignment).toHaveBeenCalledOnce());
        expect(agentServiceMock.createAssignment.mock.calls[0][0].reason).toBe(text);
        expect(agentServiceMock.createAssignment.mock.calls[0][1].rationale).toBe('See command payload rationale.');
    });

    const staleAssessment = () => agentServiceMock.getTaskRoutingAssessment.mockResolvedValue({
        ...currentAssessmentState, state: 'stale',
        assessment: { ...currentAssessment, task_version: taskFixture.version - 1, is_current: false },
    });
    const saveAssessment = async (text: string) => {
        staleAssessment();
        const { user } = renderPanel();
        const rationale = await screen.findByRole('textbox', { name: i18n.t('taskRouting.rationale') });
        await user.clear(rationale);
        await user.paste(text);
        await user.click(screen.getByRole('button', { name: i18n.t('taskRouting.saveAssessment') }));
        await waitFor(() => expect(agentServiceMock.createTaskRoutingAssessment).toHaveBeenCalledOnce());
        return agentServiceMock.createTaskRoutingAssessment.mock.calls[0];
    };

    it.each(longTexts)('sends an assessment rationale of %s whole in the body and points to it in the header', async (_name, text) => {
        agentServiceMock.createTaskRoutingAssessment.mockResolvedValue(currentAssessmentState);
        const [, body, metadata] = await saveAssessment(text);
        expect(body.rationale).toBe(text);
        expect(metadata.rationale).toBe('See command payload rationale.');
    });

    it('puts typed line breaks in one space each in the header and leaves them in the body', async () => {
        agentServiceMock.createTaskRoutingAssessment.mockResolvedValue(currentAssessmentState);
        const [, body, metadata] = await saveAssessment('Первая строка\nвторая\tстрока');
        expect(body.rationale).toBe('Первая строка\nвторая\tстрока');
        expect(metadata.rationale).toBe('Первая строка вторая строка');
    });

    const reasonAnswers = [
        ['an empty reason', 400, { detail: fixture.emptyReason }, 'agentTeamSetup.requestFailure.reasonNotReceived'],
        ['a missing reason header', 422, { detail: [{ type: 'missing', loc: ['header', 'X-Agent-Rationale'], msg: 'Field required' }] }, 'agentTeamSetup.requestFailure.reasonNotReceived'],
        ['a reason it cannot read', 400, { detail: { code: 'agent_rationale_malformed', message: 'Words of the server' } }, 'agentTeamSetup.refusals.agent_rationale_malformed.label'],
        ['an unusable character', 400, { detail: { code: 'agent_rationale_unprintable', message: 'Words of the server' } }, 'agentTeamSetup.refusals.agent_rationale_unprintable.label'],
    ] as const;

    it.each(reasonAnswers)('says for a refused assessment what %s means', async (_name, status, data, key) => {
        agentServiceMock.createTaskRoutingAssessment.mockRejectedValue({ response: { status, data } });
        await saveAssessment('Fixture reason');
        await waitFor(() => expect(document.body).toHaveTextContent(i18n.t(key)));
        expect(document.body).not.toHaveTextContent(/Words of the server|AgentPlanningCommandContext|Field required/);
    });

    it.each(reasonAnswers)('says for a refused dispatch what %s means', async (_name, status, data, key) => {
        agentServiceMock.previewTaskRouting.mockResolvedValue(previewFixture());
        // A service command answers its refusal beside a code.
        const detail = 'detail' in data && typeof data.detail === 'string'
            ? { code: 'agent_validation_error', message: data.detail } : data.detail;
        agentServiceMock.createAssignment.mockRejectedValue({ response: { status, data: { detail } } });
        const { user } = renderWithProviders(<TaskRoutingPanel task={taskFixture} />);
        await generatePreview(user);
        await user.click(await screen.findByRole('radio'));
        await user.type(screen.getByRole('textbox', { name: i18n.t('taskRouting.dispatchReason') }), 'Fixture reason');
        await user.click(screen.getByRole('checkbox', { name: i18n.t('taskRouting.confirmSelection') }));
        await user.click(screen.getByRole('button', { name: i18n.t('taskRouting.dispatch') }));

        await waitFor(() => expect(document.body).toHaveTextContent(i18n.t(key)));
        expect(document.body).not.toHaveTextContent(/Words of the server|AgentPlanningCommandContext|Field required/);
    });

});
