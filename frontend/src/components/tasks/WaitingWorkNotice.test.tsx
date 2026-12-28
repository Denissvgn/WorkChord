import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, screen, waitFor, within } from '@testing-library/react';
import { onlineManager } from '@tanstack/react-query';
import { changeAppLanguage } from '../../i18n/i18n';
import { renderWithProviders, createTestQueryClient } from '../../test/renderWithProviders';
import { confirmedLocalIdentity, localIdentity, memberIdentity, ownerIdentity } from '../../test/identityFixtures';
import type { AgentTeamMemberStatus, AgentTeamRole } from '../../types/agent';
import {
    ACTOR, NAMES, REVIEWER_PROFILE, WORKER_PROFILE, agentTask, assignment, defaultMembers, rosterActor, teamMember, teamStatus,
} from '../../test/fixtures/waitingWork';
import { approvalWait, waitsForGate } from '../../test/fixtures/ownerApproval';
import { TaskReadView } from './TaskReadView';
import { WaitingWorkNotice } from './WaitingWorkNotice';
import { TeamDirectory } from '../team/TeamDirectory';

const api = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn(), put: vi.fn(), patch: vi.fn(), delete: vi.fn() }));
vi.mock('../../services/api', () => ({ default: api }));

interface Server {
    assignments: unknown;
    members: AgentTeamMemberStatus[];
    roster: unknown[];
    runtimeRefs: Record<string, string>;
    profiles: unknown[];
    failing: Record<string, number>;
}
let server: Server;

const respond = async (url: string) => {
    if (server.failing[url]) throw Object.assign(new Error('refused'), { response: { status: server.failing[url], data: {} } });
    if (url === '/agent/assignments') return { data: server.assignments };
    if (url === '/agent/team-setup/teams') return { data: [{ topology_key: 'delivery', display_name: 'Delivery', topology_revision: 1 }] };
    if (url === '/agent/team-setup/status') return { data: teamStatus(server.members) };
    if (url === '/agent/team-setup/topology') {
        return { data: { schema_version: 'agent-team-topology-v1', topology_key: 'delivery', members: server.members.map(member => (
            { actor_key: member.actor_key, actor_id: member.actor_id, runtime_ref: server.runtimeRefs[member.actor_key] ?? `runtime://${member.actor_key}` })) } };
    }
    if (url === '/agent/actors') return { data: server.roster };
    if (url === '/team-member-profiles') return { data: server.profiles };
    throw new Error(`Unexpected read ${url}`);
};

const reads = (url: string) => api.get.mock.calls.filter(([called]) => called === url).length;

beforeEach(async () => {
    vi.clearAllMocks();
    await changeAppLanguage('en');
    onlineManager.setOnline(true);
    server = {
        assignments: [], members: defaultMembers(), roster: [rosterActor('pm'), rosterActor('worker'), rosterActor('verifier')],
        runtimeRefs: {}, profiles: [], failing: {},
    };
    api.get.mockImplementation(respond);
});

/** An owner's paired observer: it reads, holds no admin view and sends nothing. */
const observer = () => ownerIdentity({ admin: false, access: 'observe' });
/** An agent's read-only admin session, which the server refuses the assignment list. */
const agentReader = () => localIdentity({
    authenticated: true, principal: { id: 12, kind: 'agent', display_name: 'Reading Agent' }, access: 'observe',
    agent_admin_session: { actor_id: 90, expires_at: '2999-01-01T00:00:00Z', renewable: false },
});

const notice = (task = agentTask(), profileId: number | null | undefined = WORKER_PROFILE) => (
    <WaitingWorkNotice task={task} agentAssignee assigneeProfileId={profileId} />
);
const show = (task = agentTask(), identity = confirmedLocalIdentity()) => renderWithProviders(notice(task), { identity });

const heading = () => screen.findByRole('heading', { name: 'Why this is waiting' });
const roleRow = (role: AgentTeamRole) => waitFor(() => {
    const row = document.querySelector<HTMLElement>(`[data-waiting-role="${role}"]`);
    if (!row) throw new Error(`no ${role} row yet`);
    return row;
});
const rowRoles = () => [...document.querySelectorAll('[data-waiting-role]')].map(row => row.getAttribute('data-waiting-role'));

/** The team response for one role in one condition, and what the roster then lists. */
const inState = (role: 'worker' | 'verifier', state: 'stale' | 'missing' | 'busy' | 'connected') => {
    const overrides: Partial<AgentTeamMemberStatus> = state === 'stale' ? { connection_state: 'stale', runtime_ready: false, blocker_codes: ['runtime_stale'] }
        : state === 'busy' ? { running_runs: 1 } : {};
    server.members = defaultMembers().flatMap(member => (member.role !== role ? [member] : state === 'missing' ? [] : [teamMember(role, overrides)]));
    if (state === 'missing') server.roster = server.roster.filter(actor => (actor as { role: string }).role !== role);
    server.profiles = [{ id: REVIEWER_PROFILE, profile_kind: 'agent' }];
};

const EXPECTED = {
    stale: { text: 'Acknowledged, runtime not seen recently', next: /restarts or reconnects its runtime/ },
    missing: { text: 'No agent for this role', next: /connects an agent for this role/ },
    busy: { text: 'Connected, has other work', next: /finishes its other work/ },
    connected: { text: 'Connected', next: null },
} as const;

describe('why agent work is waiting', () => {
    it.each((['worker', 'verifier'] as const).flatMap(role => (['stale', 'missing', 'busy', 'connected'] as const).map(state => [role, state] as const)))(
        'keeps a %s that is %s distinct', async (role, state) => {
            inState(role, state);
            show();
            await heading();
            const row = await roleRow(role);
            await waitFor(() => expect(row).toHaveAttribute('data-role-state', state));
            expect(within(row).getByText(EXPECTED[state].text, { exact: true })).toBeInTheDocument();
            if (state !== 'connected') expect(within(row).queryByText('Connected', { exact: true })).not.toBeInTheDocument();
            const next = EXPECTED[state].next;
            if (next) expect(within(row).getByText(next)).toBeInTheDocument();
            if (state === 'missing') {
                expect(within(row).getByRole('link', { name: 'Open Team' })).toHaveAttribute(
                    'href', `/team?fromTask=101&profileId=${role === 'worker' ? WORKER_PROFILE : REVIEWER_PROFILE}`);
            }
            const label = role === 'worker' ? 'Worker' : 'Reviewer';
            if (state === 'connected') {
                expect(screen.queryByTestId('waiting-roles')).not.toBeInTheDocument();
                expect(screen.getByTestId('waiting-next')).toHaveTextContent('Next: Plan Lead sends it when it is ready to start.');
                expect(screen.getByText('Recent contact does not show that an agent can take work now.')).toBeInTheDocument();
            } else {
                expect(screen.getByTestId('waiting-roles')).toHaveTextContent(`Waiting on: ${label}.`);
            }
        });

    it('names the role, the last confirmed contact and who acts next, and links to the team view', async () => {
        inState('worker', 'stale');
        show();
        const row = await roleRow('worker');
        expect(within(row).getByText('Worker')).toBeInTheDocument();
        expect(within(row).getByText(/^Last confirmed contact: .*2026/)).toBeInTheDocument();
        expect(within(row).getByText('Next: whoever runs Build Agent restarts or reconnects its runtime.')).toBeInTheDocument();
        expect(within(row).getByRole('link', { name: NAMES.worker })).toHaveAttribute('href', `/team?fromTask=101&actorId=${ACTOR.worker}`);
    });

    it.each(['connected', 'stale'] as const)('uses the same words as the team view for a %s worker', async state => {
        inState('worker', state);
        server.profiles = [{ id: WORKER_PROFILE, display_name: 'Build profile', profile_kind: 'agent', assignment_modes: ['execution'], skills: [] }];
        renderWithProviders(<>{notice()}<TeamDirectory drawer={null} onDrawerChange={vi.fn()} /></>, { identity: confirmedLocalIdentity() });
        const row = await roleRow('worker');
        const words = EXPECTED[state].text;
        expect(within(row).getByText(words, { exact: true })).toBeInTheDocument();
        const directory = await screen.findByRole('table');
        const teamRow = within(directory).getByText(NAMES.worker).closest('tr')!;
        await waitFor(() => expect(within(teamRow).getByText(words, { exact: true })).toBeInTheDocument());
    });

    it.each([
        ['a member that never contacted the server', { connection_state: 'unobserved', last_seen_at: null }, 'unseen', 'Acknowledged, runtime not seen yet'],
        ['an acknowledgement out of date', { acknowledgement_state: 'stale' }, 'unacknowledged', 'Acknowledgement out of date'],
        ['a contract that no longer meets the role rules', { blocker_codes: ['stored_contract_outdated'] }, 'unsupported', 'Its current setup does not support this step'],
        ['a connected member whose setup is incomplete', { runtime_ready: false, blocker_codes: ['default_model_binding_mismatch'] }, 'notReady', 'Connected, but its setup is not ready for work'],
    ] as const)('shows %s as its own state', async (_name, overrides, state, words) => {
        server.members = [teamMember('pm'), teamMember('worker', overrides as Partial<AgentTeamMemberStatus>), teamMember('verifier')];
        show();
        const row = await roleRow('worker');
        await waitFor(() => expect(row).toHaveAttribute('data-role-state', state));
        expect(within(row).getByText(words)).toBeInTheDocument();
    });

    it('shows a worker the team does not cover as unknown, with only the roster contact', async () => {
        server.members = [teamMember('pm'), teamMember('verifier')];
        show();
        const row = await roleRow('worker');
        await waitFor(() => expect(row).toHaveAttribute('data-role-state', 'unknown'));
        expect(within(row).getByText('Availability unknown')).toBeInTheDocument();
        expect(within(row).queryByText('Connected')).not.toBeInTheDocument();
        expect(screen.getByTestId('waiting-roles')).toHaveTextContent('Worker');
    });

    it('does not read a role as reachable when the assignee profile is not known', async () => {
        // The capacity read that names the assignee's profile has not answered.
        renderWithProviders(<WaitingWorkNotice task={agentTask()} agentAssignee assigneeProfileId={undefined} />, { identity: confirmedLocalIdentity() });
        const row = await roleRow('worker');
        expect(row).toHaveAttribute('data-role-state', 'unknown');
    });

    it('holds only the worker for queued work, without counting the task itself as other work', async () => {
        server.assignments = [assignment('execution')];
        server.members = [teamMember('pm', { connection_state: 'stale' }), teamMember('worker', { queued_assignments: 1 }), teamMember('verifier')];
        show(agentTask({ agent_working: true }));
        expect(await screen.findByText('Queued: the worker has not begun.')).toBeInTheDocument();
        await roleRow('worker');
        expect(rowRoles()).toEqual(['worker']);
        expect(screen.getByTestId('waiting-next')).toHaveTextContent('Next: Build Agent begins it.');
    });

    it('holds only the reviewer for submitted work', async () => {
        server.assignments = [assignment('verification')];
        server.members = [teamMember('pm'), teamMember('worker', { connection_state: 'stale' }),
            teamMember('verifier', { connection_state: 'stale', queued_assignments: 1 })];
        show(agentTask({ status: 'resolved' }));
        expect(await screen.findByText('Waiting for the reviewer.')).toBeInTheDocument();
        const row = await roleRow('verifier');
        await waitFor(() => expect(row).toHaveAttribute('data-role-state', 'stale'));
        expect(rowRoles()).toEqual(['verifier']);
    });

    it('names the project manager as next when submitted work has no reviewer yet', async () => {
        show(agentTask({ status: 'resolved' }));
        expect(await screen.findByText('Waiting to be given to a reviewer.')).toBeInTheDocument();
        await roleRow('verifier');
        expect(rowRoles()).toEqual(['verifier', 'pm']);
        expect(screen.getByTestId('waiting-next')).toHaveTextContent('Next: Plan Lead gives it to a reviewer.');
    });

    it('says nothing about runtimes when only a person can review', async () => {
        server.roster = [rosterActor('pm'), rosterActor('worker')];
        server.members = [teamMember('pm'), teamMember('worker')];
        server.profiles = [{ id: REVIEWER_PROFILE, profile_kind: 'human' }];
        const view = show(agentTask({ status: 'resolved' }));
        await waitFor(() => expect(reads('/team-member-profiles')).toBe(1));
        await waitFor(() => expect(view.container.querySelector('aside')).toBeNull());
    });

    it.each([
        ['pm', agentTask()],
        ['verifier', agentTask({ brief: { ...agentTask().brief!, routing: null } })],
    ] as const)('shows a team with no %s as missing that role', async (role, task) => {
        server.members = defaultMembers().filter(member => member.role !== role);
        server.roster = server.roster.filter(actor => (actor as { role: string }).role !== role);
        show(task);
        const row = await roleRow(role);
        expect(row).toHaveAttribute('data-role-state', 'missing');
        expect(within(row).getByText('No agent for this role')).toBeInTheDocument();
        expect(within(row).getByRole('link', { name: 'Open Team' })).toHaveAttribute('href', '/team?fromTask=101&tab=teams');
    });

    it('tells apart mixed runtimes, two agents on one client, a queue consumer and a missing label', async () => {
        server.members = [...defaultMembers(),
            teamMember('worker', { actor_key: 'worker-2', actor_id: 62, display_name: 'Second Build Agent', connection_state: 'stale' }),
            teamMember('worker', { actor_key: 'worker-3', actor_id: 64, display_name: 'Queue Consumer', connection_state: 'stale' })];
        server.roster = [...server.roster,
            rosterActor('worker', { id: 62, name: 'worker-2', display_name: 'Second Build Agent' }),
            rosterActor('worker', { id: 64, name: 'worker-3', display_name: 'Queue Consumer' })];
        server.runtimeRefs = {
            'worker-1': 'runtime://claude-code/one', 'worker-2': 'runtime://claude-code/two',
            'worker-3': 'runtime://remote-queue/builders', 'verifier-1': 'runtime://codex/one',
            // The server template writes no runtime segment.
            'pm-1': 'runtime://pm-1',
        };
        show();
        const worker = await roleRow('worker');
        await waitFor(() => expect(within(worker).getByText('Second Build Agent').closest('div')).toHaveTextContent('Claude Code'));
        expect(within(worker).getByText('Build Agent').closest('div')).toHaveTextContent('Claude Code');
        expect(within(worker).getByText('Queue Consumer').closest('div')).toHaveTextContent('Runtime not identified');
        expect(worker).not.toHaveTextContent('remote-queue');
        expect(within(await roleRow('verifier')).getByText('Check Agent').closest('div')).toHaveTextContent('Codex');
        expect(within(await roleRow('pm')).getByText('Plan Lead').closest('div')).toHaveTextContent('Runtime not identified');
        // One agent with current contact is enough for the role; each still shows its own state.
        expect(worker).toHaveAttribute('data-role-state', 'connected');
        expect([...worker.querySelectorAll('[data-runtime-state]')].map(item => item.getAttribute('data-runtime-state')))
            .toEqual(['connected', 'stale', 'stale']);
    });

    it('says nothing about runtimes to a member either when only a person can review', async () => {
        server.profiles = [{ id: REVIEWER_PROFILE, profile_kind: 'human' }];
        const view = show(agentTask({ status: 'resolved' }), memberIdentity());
        await waitFor(() => expect(reads('/team-member-profiles')).toBe(1));
        await waitFor(() => expect(view.container.querySelector('aside')).toBeNull());
    });

    it('says nothing about runtimes for work queued for a later date', async () => {
        server.assignments = [assignment('execution', 'queued', { not_before: '2999-01-01T00:00:00Z' })];
        const view = show(agentTask({ agent_working: true }));
        await waitFor(() => expect(reads('/agent/assignments')).toBe(1));
        await new Promise(resolve => setTimeout(resolve, 0));
        expect(view.container.querySelector('aside')).toBeNull();
    });

    it.each([
        ['closed work', agentTask({ status: 'closed' })],
        ['work an agent has begun', agentTask({ status: 'active', claimed_by: { id: ACTOR.worker, display_name: 'Build Agent' } as never, agent_working: true })],
        ['blocked work', agentTask({ blocked_reason: 'Waiting for the supplier' })],
        ['deferred work', agentTask({ effective_is_deferred: true })],
        ['an approval held for a merge', agentTask({ status: 'resolved', accepted_awaiting_merge: true })],
    ])('reads nothing for %s', async (_name, task) => {
        const view = show(task);
        await new Promise(resolve => setTimeout(resolve, 0));
        expect(view.container.querySelector('aside')).toBeNull();
        expect(api.get).not.toHaveBeenCalled();
    });
});

describe('access to runtime contact', () => {
    it('only reads, and shares the team reads between tasks', async () => {
        server.members = [...defaultMembers().slice(0, 2),
            teamMember('verifier', { handoff: { credential_ref: 'sink://private/reviewer', supported_assignment_modes: ['verification'] } as never })];
        const queryClient = createTestQueryClient();
        renderWithProviders(<>{notice()}{notice(agentTask({ id: 102 }))}</>, { identity: confirmedLocalIdentity(), queryClient });
        await waitFor(() => expect(document.querySelectorAll('[data-waiting-role="verifier"]')).toHaveLength(2));
        await waitFor(() => expect(reads('/agent/team-setup/topology')).toBe(1));
        expect(reads('/agent/assignments')).toBe(2);
        expect(reads('/agent/team-setup/teams')).toBe(1);
        expect(reads('/agent/team-setup/status')).toBe(1);
        expect(reads('/agent/actors')).toBe(1);
        for (const write of [api.post, api.put, api.patch, api.delete]) expect(write).not.toHaveBeenCalled();
        expect(document.body).not.toHaveTextContent('sink://');
    });

    it('gives a member without workspace admin access the assignment and no team facts', async () => {
        server.assignments = [assignment('execution')];
        show(agentTask({ agent_working: true }), memberIdentity());
        expect(await screen.findByText('Assigned to Build Agent (Worker).')).toBeInTheDocument();
        expect(screen.getByText(/Runtime contact needs workspace owner or operator access/)).toBeInTheDocument();
        expect(api.get.mock.calls.map(([url]) => url)).toEqual(['/agent/assignments']);
        expect(document.body).not.toHaveTextContent(NAMES.pm);
        expect(document.body).not.toHaveTextContent(NAMES.verifier);
        expect(screen.queryByRole('link')).not.toBeInTheDocument();
    });

    it('drops the contact facts once the session loses access', async () => {
        let identity = confirmedLocalIdentity();
        const view = renderWithProviders(notice(), { identity: () => identity });
        await roleRow('worker');
        identity = memberIdentity();
        view.rerender(notice());
        expect(await screen.findByText(/Runtime contact needs workspace owner or operator access/)).toBeInTheDocument();
        expect(rowRoles()).toEqual([]);
        expect(document.body).not.toHaveTextContent(NAMES.verifier);
    });

    it('shows no contact facts when the server refuses the team reads', async () => {
        server.failing = { '/agent/team-setup/teams': 403, '/agent/actors': 403 };
        show();
        expect(await screen.findByText(/Runtime contact needs workspace owner or operator access/)).toBeInTheDocument();
        expect(rowRoles()).toEqual([]);
    });

    it('reads no team facts for an observer of a person without workspace admin access', async () => {
        show(agentTask(), memberIdentity({ access: 'observe' }));
        expect(await screen.findByText(/Runtime contact needs workspace owner or operator access/)).toBeInTheDocument();
        expect(api.get.mock.calls.map(([url]) => url)).toEqual(['/agent/assignments']);
    });

    it('lets a read-only owner session reconstruct the wait from the default team', async () => {
        inState('worker', 'stale');
        show(agentTask(), observer());
        const row = await roleRow('worker');
        await waitFor(() => expect(row).toHaveAttribute('data-role-state', 'stale'));
        // The team list is an operator's read; an observer reads the default team only.
        expect(reads('/agent/team-setup/teams')).toBe(0);
        for (const write of [api.post, api.put, api.patch, api.delete]) expect(write).not.toHaveBeenCalled();
    });

    it('shows availability as unknown after a failed read and recovers on retry', async () => {
        server.failing = { '/agent/team-setup/teams': 500, '/agent/actors': 500 };
        const view = show();
        expect(await screen.findByText('Runtime contact could not be read, so availability is unknown.')).toBeInTheDocument();
        expect(rowRoles()).toEqual([]);
        server.failing = {};
        await view.user.click(screen.getByRole('button', { name: 'Retry' }));
        const row = await roleRow('worker');
        await waitFor(() => expect(row).toHaveAttribute('data-role-state', 'connected'));
    });

    it('keeps no connected state after a later status read fails, and follows the runtime back', async () => {
        const queryClient = createTestQueryClient();
        renderWithProviders(notice(), { identity: confirmedLocalIdentity(), queryClient });
        await waitFor(async () => expect(await roleRow('worker')).toHaveAttribute('data-role-state', 'connected'));
        server.failing = { '/agent/team-setup/status': 500 };
        await queryClient.refetchQueries({ queryKey: ['agent-team-setup', 'status'] });
        expect(await screen.findByText('Runtime contact could not be read, so availability is unknown.')).toBeInTheDocument();
        expect(rowRoles()).toEqual([]);
        expect(screen.queryByText('Connected')).not.toBeInTheDocument();
        server.failing = {};
        inState('worker', 'stale');
        await queryClient.refetchQueries({ queryKey: ['agent-team-setup', 'status'] });
        await waitFor(async () => expect(await roleRow('worker')).toHaveAttribute('data-role-state', 'stale'));
        server.members = defaultMembers();
        await queryClient.refetchQueries({ queryKey: ['agent-team-setup', 'status'] });
        await waitFor(async () => expect(await roleRow('worker')).toHaveAttribute('data-role-state', 'connected'));
    });

    it('reads an agent as unknown when the status of its team fails and another team answers', async () => {
        api.get.mockImplementation(async (url: string, config?: { params?: { topology_key?: string } }) => {
            if (url === '/agent/team-setup/teams') {
                return { data: ['delivery', 'support'].map(topology_key => ({ topology_key, display_name: topology_key, topology_revision: 1 })) };
            }
            if (url === '/agent/team-setup/status') {
                if (config?.params?.topology_key === 'delivery') throw Object.assign(new Error('down'), { response: { status: 500, data: {} } });
                return { data: teamStatus([teamMember('pm', { actor_id: 90, display_name: 'Support Lead' })], 'support') };
            }
            return respond(url);
        });
        show();
        const row = await roleRow('worker');
        await waitFor(() => expect(row).toHaveAttribute('data-role-state', 'unknown'));
        expect(within(row).getByText('Availability unknown')).toBeInTheDocument();
        expect(document.body).not.toHaveTextContent('Support Lead');
    });

    it('does not present the last contact state as current while the browser is offline', async () => {
        const queryClient = createTestQueryClient();
        renderWithProviders(notice(), { identity: confirmedLocalIdentity(), queryClient });
        await roleRow('worker');
        onlineManager.setOnline(false);
        void queryClient.refetchQueries({ queryKey: ['agent-team-setup'] });
        expect(await screen.findByText('Runtime contact could not be read, so availability is unknown.')).toBeInTheDocument();
        expect(rowRoles()).toEqual([]);
        onlineManager.setOnline(true);
        await roleRow('worker');
    });

    it('reports an assignment read that failed, with a retry', async () => {
        server.failing = { '/agent/assignments': 503 };
        show();
        expect(await screen.findByRole('alert')).toHaveTextContent('Who holds this task could not be read.');
        expect(screen.getByRole('button', { name: 'Retry' })).toBeInTheDocument();
    });

    it('says plainly that the session may not read who holds the task, with nothing to retry', async () => {
        server.failing = { '/agent/assignments': 403 };
        show(agentTask(), memberIdentity());
        expect(await screen.findByText('This session may not read who holds this task, so why it waits is not shown.')).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Retry' })).not.toBeInTheDocument();
        expect(api.get.mock.calls.map(([url]) => url)).toEqual(['/agent/assignments']);
    });

    it('shows a session that is refused the assignments the contact it may read, without claiming what was sent', async () => {
        server.failing = { '/agent/assignments': 403 };
        // The one queued entry may be this task.
        server.members = [teamMember('pm'), teamMember('worker', { queued_assignments: 1 }), teamMember('verifier', { connection_state: 'stale' })];
        show(agentTask({ agent_working: true }), agentReader());
        expect(await screen.findByText('Not begun. This session may not read whether it was sent.')).toBeInTheDocument();
        const worker = await roleRow('worker');
        await waitFor(() => expect(worker).toHaveAttribute('data-role-state', 'busy'));
        expect(within(worker).getByText('Connected, has assigned work')).toBeInTheDocument();
        expect(within(worker).getByText('Next: Build Agent finishes its assigned work.')).toBeInTheDocument();
        expect(document.body).not.toHaveTextContent('other work');
        expect(await roleRow('verifier')).toHaveAttribute('data-role-state', 'stale');
        expect(screen.queryByRole('button', { name: 'Retry' })).not.toBeInTheDocument();
        for (const write of [api.post, api.put, api.patch, api.delete]) expect(write).not.toHaveBeenCalled();
    });

    it('shows such a session the reviewer contact for submitted work', async () => {
        server.failing = { '/agent/assignments': 403 };
        show(agentTask({ status: 'resolved' }), agentReader());
        expect(await screen.findByText('Waiting for review. This session may not read who reviews it.')).toBeInTheDocument();
        await roleRow('verifier');
        expect(rowRoles()).toEqual(['verifier', 'pm']);
        expect(screen.getByTestId('waiting-next')).toHaveTextContent('Next: someone who can read assignments checks who reviews it.');
    });

    it('reads in Russian', async () => {
        await changeAppLanguage('ru');
        inState('worker', 'stale');
        show();
        expect(await screen.findByRole('heading', { name: 'Почему задача ждёт' })).toBeInTheDocument();
        const row = await roleRow('worker');
        expect(within(row).getByText('Дальше: тот, кто запускает Build Agent, перезапускает или переподключает рантайм.')).toBeInTheDocument();
        expect(within(row).getByText(/^Последняя подтверждённая связь:/)).toBeInTheDocument();
        expect(screen.getByTestId('waiting-roles')).toHaveTextContent('Дело за ролями: Исполнитель.');
        expect(document.body.textContent).not.toMatch(/waitingWork\.|agentTeamSetup\./);
    });
});

describe('an assignment read kept from an earlier view', () => {
    const submitted = agentTask({ status: 'resolved' });
    const keeping = () => {
        const client = createTestQueryClient();
        client.setQueryDefaults(['agent-assignments'], { staleTime: 15_000 });
        client.setQueryData(['agent-assignments', 'person', submitted.id], [assignment('verification')], { updatedAt: Date.now() - 1_000 });
        return client;
    };
    const assigned = () => screen.queryByText(/^Assigned to /);

    it('names no wait until the new read, then follows it', async () => {
        let answer!: (value: unknown) => void;
        api.get.mockImplementation((url: string) => url === '/agent/assignments' ? new Promise(resolve => { answer = resolve; }) : respond(url));
        renderWithProviders(notice(submitted), { queryClient: keeping(), identity: confirmedLocalIdentity() });
        await waitFor(() => expect(reads('/agent/assignments')).toBe(1));
        expect(screen.queryByRole('heading', { name: 'Why this is waiting' })).not.toBeInTheDocument();
        expect(assigned()).not.toBeInTheDocument();
        answer({ data: [] });
        expect(await heading()).toBeInTheDocument();
        expect(assigned()).not.toBeInTheDocument();
    });

    it('names no wait after the new read fails', async () => {
        // A failure that is not retried and refuses nothing.
        server.failing['/agent/assignments'] = 503;
        const client = keeping();
        renderWithProviders(notice(submitted), { queryClient: client, identity: confirmedLocalIdentity() });
        await waitFor(() => expect(client.getQueryState(['agent-assignments', 'person', submitted.id])?.status).toBe('error'));
        expect(screen.queryByRole('heading', { name: 'Why this is waiting' })).not.toBeInTheDocument();
        expect(assigned()).not.toBeInTheDocument();
    });
});

describe('queued work that waits for an owner\'s approval', () => {
    const queued = (overrides: Parameters<typeof agentTask>[0] = {}) => agentTask({ agent_working: true, ...overrides });
    const view = (task: ReturnType<typeof agentTask>) => renderWithProviders(
        <TaskReadView task={task} draftKey={null} onTaskUpdated={vi.fn()} onEditAll={vi.fn()} onDirty={vi.fn()} onPending={vi.fn()} onReload={vi.fn()} />,
        { identity: confirmedLocalIdentity() });
    const next = () => screen.findByTestId('waiting-next');

    beforeEach(() => {
        server.assignments = [assignment('execution')];
        server.members = [teamMember('pm'), teamMember('worker', { queued_assignments: 1 }), teamMember('verifier')];
    });

    it('asks for the approval instead of naming the worker, until none is awaited', async () => {
        let approvals = waitsForGate();
        api.get.mockImplementation((url: string) => url === '/tasks/101/approvals' ? Promise.resolve({ data: approvals }) : respond(url));
        const { queryClient } = view(queued({ owner_approval_wait: approvalWait() }));
        const line = await next();
        expect(line).toHaveTextContent('Next: the owner\'s approval has to be recorded.');
        expect(document.body.textContent).not.toContain('begins it');
        approvals = waitsForGate([]);
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['taskActions', 101, 'approvals'] }); });
        expect(await next()).toHaveTextContent('Next: Build Agent begins it.');
        expect(document.body.textContent).not.toContain('has to be recorded');
    });

    it('names the worker for queued work that waits for none', async () => {
        view(queued());
        expect(await next()).toHaveTextContent('Next: Build Agent begins it.');
        expect(document.body.textContent).not.toContain('has to be recorded');
    });
});
