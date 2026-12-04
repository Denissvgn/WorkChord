import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { copyText } from '../../utils/copyText';
import { renderWithProviders } from '../../test/renderWithProviders';
import type {
    AgentTeamMaster, AgentTeamMemberSpec, AgentTeamMemberStatus, AgentTeamRuntimeIdentityStatus,
} from '../../types/agent';
import { formatDateTime, formatDateTimeWithSeconds } from '../../utils/formatDate';
import { ConnectionSteps } from './ConnectionSteps';

vi.mock('../../utils/copyText', () => ({ copyText: vi.fn() }));

const worker: AgentTeamMemberSpec = {
    actor_key: 'backend-worker', actor_name: 'workchord-backend-worker', display_name: 'Backend worker', role: 'worker',
    scope_preset: 'worker-v1', profile_key: 'worker-profile',
    skill_package: { name: 'workchord-worker', version: '1.8.0', sha256: 'a'.repeat(64) },
    assignment_modes: ['execution'], model_binding_keys: ['catalog-model'], default_model_binding_key: 'catalog-model',
    runtime_ref: 'runtime://codex/backend-worker', credential_ref: 'private-sink/backend-worker',
};
const manifest = {
    schema_version: 'agent-team-master-v1', topology_key: 'team', server_url: 'https://workchord.example', credential_sink_ref: 'private-sink',
    required_server_features: ['agent-team-master-v1'], controller: worker, workers: [worker], verifiers: [],
    readiness_policy: { minimum_execution_workers: 1, require_independent_verifier_when_assessed: true, maximum_runtime_staleness_seconds: 300 },
} as unknown as AgentTeamMaster;
const identity = (overrides: Partial<AgentTeamRuntimeIdentityStatus> = {}): AgentTeamRuntimeIdentityStatus => ({
    state: 'unknown', expected_instance_id: 'rti-expected', acknowledged_instance_id: null, previous_instance_id: null,
    changed_at: null, refused_instance_id: null, refused_at: null, ...overrides,
});
const status = (
    runtimeIdentity?: AgentTeamRuntimeIdentityStatus,
    acknowledgement: 'missing' | 'current' | 'stale' = 'current',
): AgentTeamMemberStatus => ({
    actor_key: worker.actor_key, actor_id: 9, actor_name: worker.actor_name, display_name: worker.display_name, role: 'worker',
    desired: true, configured: true, lifecycle_state: 'connected', enabled: true, profile_key: worker.profile_key, profile_revision: null,
    binding_revisions: {}, skill_package: worker.skill_package, package_acknowledged: true, acknowledgement_state: acknowledgement,
    runtime_identity: runtimeIdentity,
    credential_delivery_state: 'delivered', connection_state: 'observed', last_seen_at: null, queued_assignments: 0,
    accepted_assignments: 0, running_runs: 0, runtime_ready: true, availability: 'availability_unknown', blocker_codes: [], handoff: null,
});
const render = (memberStatus: AgentTeamMemberStatus | undefined) => renderWithProviders(
    <ConnectionSteps manifest={manifest} member={worker} memberStatus={memberStatus} onCheck={() => {}} />,
);
const facts = () => screen.getByText('Runtime instance').closest('div') as HTMLElement;
/** The page's own status regions: the copy buttons keep their own, which this ignores. */
const pageStatuses = () => screen.getAllByRole('status').filter(element => !element.closest('[data-copyable-block]'));
const pageStatus = () => { const found = pageStatuses(); expect(found).toHaveLength(1); return found[0]; };
const summary = () => pageStatus().closest('[data-connection-state]') as HTMLElement;

describe('the connection state shown with the connection steps', () => {
    const evidence = (acknowledgement: 'missing' | 'current' | 'stale', observation: AgentTeamMemberStatus['connection_state']) => ({
        ...status(undefined, acknowledgement), package_acknowledged: acknowledgement !== 'missing', connection_state: observation,
    });

    it('says Connected for a current acknowledgement with observed runtime evidence, without a check button', () => {
        render(evidence('current', 'observed'));
        expect(pageStatus()).toHaveTextContent('Connected');
        expect(summary()).toHaveAttribute('data-connection-state', 'connected');
        expect(summary()).toHaveTextContent('does not show that it can take work now');
        expect(screen.queryByRole('button', { name: 'Check connection' })).not.toBeInTheDocument();
    });

    it('names stale runtime evidence behind a current acknowledgement, and keeps the check', () => {
        render(evidence('current', 'stale'));
        expect(pageStatus()).toHaveTextContent('Acknowledged, runtime not seen recently');
        expect(pageStatus()).not.toHaveTextContent('Waiting for the runtime acknowledgement');
        expect(summary()).toHaveTextContent("within the team's freshness limit. Restart the runtime");
        expect(screen.getByRole('button', { name: 'Check connection' })).toBeEnabled();
    });

    it('names missing runtime evidence behind a current acknowledgement', () => {
        render(evidence('current', 'unobserved'));
        expect(pageStatus()).toHaveTextContent('Acknowledged, runtime not seen yet');
        expect(summary()).toHaveTextContent('Start the runtime, then check the connection.');
    });

    it('names a missing or stale acknowledgement by its own required action', () => {
        render(evidence('missing', 'stale'));
        expect(pageStatus()).toHaveTextContent('Waiting for the runtime acknowledgement');
        expect(summary()).toHaveTextContent('acknowledge the package with its own key');
    });

    it('names an out-of-date acknowledgement whatever the runtime evidence', () => {
        render(evidence('stale', 'observed'));
        expect(pageStatus()).toHaveTextContent('Acknowledgement out of date');
        expect(summary()).toHaveTextContent('have the runtime acknowledge again');
    });

    it('says Unknown when the team status could not be read', () => {
        render(undefined);
        expect(pageStatus()).toHaveTextContent('Unknown');
        expect(summary()).toHaveAttribute('data-connection-state', 'unknown');
    });

    it('states a changed runtime identity beside the state, with its recovery', () => {
        render(status(identity({ state: 'changed', acknowledged_instance_id: 'rti-second', previous_instance_id: 'rti-first', changed_at: '2026-11-26T10:00:00Z' })));
        expect(summary().querySelector('[data-identity-condition="changed"]')).toHaveTextContent(
            'Runtime identity changed: another runtime instance acknowledged this member since an earlier one did. The server keeps this record; if you did not start the new instance, find out who did.',
        );
        expect(pageStatus()).toHaveTextContent('Connected');
    });

    it('names a refused runtime as its own state that is not connected, and keeps the check', () => {
        render(status(identity({ state: 'current', acknowledged_instance_id: 'rti-first', refused_instance_id: 'rti-other', refused_at: '2026-11-26T10:00:00Z' })));
        expect(pageStatus()).toHaveTextContent('Another runtime was refused');
        expect(summary()).toHaveTextContent('recent contact may have come from that runtime');
        expect(screen.getByRole('button', { name: 'Check connection' })).toBeEnabled();
    });

    it('says the status is being read, not Unknown, while a just-created member is not in it yet', () => {
        renderWithProviders(<ConnectionSteps manifest={manifest} member={worker} memberStatus={undefined} reading onCheck={() => {}} />);
        expect(pageStatus()).toHaveTextContent('Reading the team status…');
        expect(screen.queryByText('Unknown')).not.toBeInTheDocument();
    });
});

describe('the runtime instance shown with the connection steps', () => {
    it('names the acknowledging runtime instance', () => {
        render(status(identity({ state: 'current', acknowledged_instance_id: 'rti-first' })));
        expect(facts()).toHaveAttribute('data-runtime-identity', 'current');
        expect(facts()).toHaveTextContent('Acknowledged by this runtime instance');
        expect(facts()).toHaveTextContent('rti-first');
    });

    it('says that the identity is unknown for an acknowledgement made before it existed', () => {
        render(status(undefined));
        expect(facts()).toHaveAttribute('data-runtime-identity', 'unknown');
        expect(facts()).toHaveTextContent('Identity unknown (not sent by the runtime)');
    });

    it('shows a second runtime taking the same seat as a change of identity', () => {
        render(status(identity({
            state: 'changed', acknowledged_instance_id: 'rti-second', previous_instance_id: 'rti-first', changed_at: '2026-11-26T10:00:00Z',
        })));
        expect(facts()).toHaveAttribute('data-runtime-identity', 'changed');
        expect(facts()).toHaveTextContent('Identity changed');
        expect(facts()).toHaveTextContent('rti-second');
        expect(facts()).toHaveTextContent(/Changed from rti-first at /);
    });

    it('says that a member that never acknowledged has not acknowledged, rather than that the runtime sent no identity', () => {
        render(status(identity(), 'missing'));
        expect(facts()).toHaveAttribute('data-runtime-identity', 'unknown');
        expect(facts()).toHaveTextContent('Not acknowledged yet');
        expect(facts()).not.toHaveTextContent('not sent by the runtime');
    });

    it('shows an acknowledgement under an earlier identity beside the identity the handoff names now', () => {
        render(status(identity({ state: 'stale', acknowledged_instance_id: 'rti-first', expected_instance_id: 'rti-second' }), 'stale'));
        expect(facts()).toHaveAttribute('data-runtime-identity', 'stale');
        expect(facts()).toHaveTextContent('Acknowledged under an earlier identity');
        expect(facts()).toHaveTextContent('rti-first');
        expect(facts()).toHaveTextContent('The current handoff names rti-second');
    });

    it('shows a refused identity beside the state the acknowledgement gives', () => {
        render(status(identity({
            state: 'current', acknowledged_instance_id: 'rti-first', refused_instance_id: 'rti-other', refused_at: '2026-11-26T10:00:00Z',
        })));
        expect(facts()).toHaveAttribute('data-runtime-identity', 'current');
        expect(facts()).toHaveTextContent('Acknowledged by this runtime instance');
        expect(facts()).toHaveTextContent(/Refused a runtime that returned rti-other at /);
    });

    it('shows no refusal once the genuine runtime has acknowledged again', () => {
        render(status(identity({ state: 'current', acknowledged_instance_id: 'rti-first' })));
        expect(facts().querySelector('[data-runtime-refused]')).toBeNull();
    });

    it('shows nothing for an agent that does not exist yet', () => {
        render(undefined);
        expect(screen.queryByText('Runtime instance')).not.toBeInTheDocument();
    });
});

describe('the runtime setup shown for a member', () => {
    it('renders the Claude Code snippet for a member stored under the claude_code spelling', async () => {
        renderWithProviders(
            <ConnectionSteps manifest={manifest} member={{ ...worker, runtime_ref: 'runtime://claude_code/backend-worker' }}
                memberStatus={undefined} onCheck={() => {}} />,
        );
        expect(screen.getByText('Claude Code configuration')).toBeVisible();
        expect(await screen.findByText(/claude --plugin-dir/)).toBeInTheDocument();
    });

    it('shows the manual setup label visibly for a template member with no runtime segment', () => {
        renderWithProviders(
            <ConnectionSteps manifest={manifest} member={{ ...worker, runtime_ref: 'runtime://backend-worker' }}
                memberStatus={undefined} onCheck={() => {}} />,
        );
        expect(screen.getByText('Manual setup')).toBeVisible();
        expect(screen.queryByText(/configuration$/)).not.toBeInTheDocument();
    });
});

describe('the ordered startup steps', () => {
    const handoff = { runtime_instance_id: 'rti-expected', startup_instructions: ['Load the exact immutable role package.'], skill_package: worker.skill_package };
    const withHandoff = () => ({ ...status(identity()), handoff } as unknown as AgentTeamMemberStatus);

    it('lists the steps in order, names the runtime host and links the package folder and the guide', () => {
        render(withHandoff());
        const steps = within(screen.getByRole('list', { name: 'Startup steps for Backend worker' })).getAllByRole('listitem');
        expect(steps).toHaveLength(5);
        expect(steps[1]).toHaveTextContent('Install the role package (on the runtime host)');
        expect(steps[1]).toHaveTextContent('workchord-worker 1.8.0');
        expect(within(steps[1]).getByRole('link', { name: 'Role adapter for Codex' }))
            .toHaveAttribute('href', expect.stringContaining('adapters/codex/workchord-agent-roles'));
        expect(within(steps[1]).getByRole('link', { name: 'Startup and acknowledgement guide' }))
            .toHaveAttribute('href', expect.stringContaining('docs/agent-team-setup.md#start-and-acknowledge-runtimes'));
        expect(steps[3]).toHaveTextContent('return the runtime instance identifier from the handoff unchanged');
        expect(steps[3]).toHaveTextContent('rti-expected');
        expect(steps[4]).not.toHaveTextContent('on the runtime host');
    });

    it('keeps the technical handoff as an optional detail', () => {
        render(withHandoff());
        expect(screen.getByText('Runtime handoff')).toBeInTheDocument();
        expect(screen.getByText(/Load the exact immutable role package/)).not.toBeVisible();
    });

    it('names the adapter folder that the snippet shows', () => {
        render(withHandoff());
        expect(screen.getByRole('link', { name: 'Role adapter for Codex' })).toBeVisible();
    });
});

describe('the server address shown before starting the runtime', () => {
    const startStep = (server: string) => {
        renderWithProviders(<ConnectionSteps manifest={{ ...manifest, server_url: server }} member={worker} memberStatus={undefined} onCheck={() => {}} />);
        return within(screen.getByRole('list', { name: 'Startup steps for Backend worker' })).getAllByRole('listitem')[2];
    };

    it('says a loopback address works only beside the server and explains the remote-host case before the configuration', async () => {
        const step = startStep('http://127.0.0.1:8480');
        expect(step).toHaveTextContent('works only on the machine that runs this WorkChord server: http://127.0.0.1:8480');
        expect(step).toHaveTextContent('On another machine, a loopback address names that machine itself');
        expect(step).toHaveTextContent('replace this address in WORKCHORD_BASE_URL');
        const address = step.querySelector('[data-server-address]') as HTMLElement;
        expect(address).toHaveAttribute('data-server-address', 'loopback');
        const snippet = within(step).getByLabelText('Codex configuration');
        expect(address.compareDocumentPosition(snippet) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
        expect(within(step).getByLabelText('Connectivity check')).toHaveTextContent("curl -fsS 'http://127.0.0.1:8480/health'");
        expect(await within(step).findByText(/WORKCHORD_BASE_URL='http:\/\/127\.0\.0\.1:8480'/)).toBeInTheDocument();
    });

    it('names an approved host as the server for every allowed runtime host, with a keyless check', () => {
        const step = startStep('https://workchord.example');
        expect(step.querySelector('[data-server-address]')).toHaveAttribute('data-server-address', 'named');
        expect(step).toHaveTextContent('This configuration reaches WorkChord at: https://workchord.example');
        expect(step).toHaveTextContent('Use this address unchanged on any runtime host, on this machine or another');
        expect(step).not.toHaveTextContent('loopback address names that machine itself');
        const check = within(step).getByLabelText('Connectivity check');
        expect(check).toHaveTextContent("curl -fsS 'https://workchord.example/health'");
        expect(check).not.toHaveTextContent(/AGENT_API_KEY|CREDENTIAL/);
        expect(step).toHaveTextContent('It sends no key');
    });

    it('leaves the credential step and its secure-transfer requirement unchanged', () => {
        const steps = (startStep('http://localhost:8480').closest('ol') as HTMLElement).querySelectorAll('li');
        expect(steps[0]).toHaveTextContent('move the file over a secure channel');
        expect(steps[0].querySelector('[data-server-address]')).toBeNull();
    });
});

describe('the result of Check connection', () => {
    const T0 = Date.UTC(2026, 11, 4, 9, 30);
    const T1 = Date.UTC(2026, 11, 4, 9, 31);
    const T2 = Date.UTC(2026, 11, 4, 9, 32);
    const at = (time: number) => formatDateTimeWithSeconds(new Date(time), 'en');
    const waitingStatus = { ...status(undefined, 'missing'), package_acknowledged: false } as AgentTeamMemberStatus;
    const connectedStatus = status(undefined, 'current');
    const panel = (props: {
        memberStatus: AgentTeamMemberStatus | undefined; checking?: boolean; checkedAt?: number; checkFailed?: boolean;
    }, onCheck: () => void = () => {}) => (
        <ConnectionSteps manifest={manifest} member={worker} onCheck={onCheck} {...props} />
    );
    /** The announced result: the live status line outside the connection summary. */
    const live = () => screen.getAllByRole('status').find(element => !element.closest('[data-connection-state]') && !element.closest('[data-copyable-block]'));

    it('reports a manual check as checking, then as still waiting at its time, and a second check as a new result', async () => {
        const onCheck = vi.fn();
        const { rerender, user } = renderWithProviders(panel({ memberStatus: waitingStatus, checkedAt: T0 }, onCheck));
        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        expect(onCheck).toHaveBeenCalledTimes(1);

        rerender(panel({ memberStatus: waitingStatus, checking: true, checkedAt: T0 }, onCheck));
        expect(live()).toHaveTextContent('Checking the connection…');
        expect(screen.getByRole('button', { name: 'Check connection' })).toBeDisabled();

        rerender(panel({ memberStatus: waitingStatus, checkedAt: T1 }, onCheck));
        expect(live()).toHaveAttribute('data-check-seq', '1');
        expect(live()).toHaveTextContent(`Checked at ${at(T1)}: still waiting. Waiting for the runtime acknowledgement.`);

        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        rerender(panel({ memberStatus: waitingStatus, checking: true, checkedAt: T1 }, onCheck));
        expect(live()).toHaveTextContent('Checking the connection…');
        rerender(panel({ memberStatus: waitingStatus, checkedAt: T2 }, onCheck));
        expect(live()).toHaveAttribute('data-check-seq', '2');
        expect(live()).toHaveTextContent(`Checked at ${at(T2)}: still waiting`);
    });

    it('reports a check the person asked for even when its in-flight state was never seen', async () => {
        const { rerender, user } = renderWithProviders(panel({ memberStatus: waitingStatus, checkedAt: T0 }));
        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        rerender(panel({ memberStatus: waitingStatus, checkedAt: T1 }));
        expect(live()).toHaveAttribute('data-check-seq', '1');
        expect(live()).toHaveTextContent(`Checked at ${at(T1)}: still waiting`);
    });

    it('shows seconds, so two checks within the same minute read differently', async () => {
        const later = T1 + 5000;
        const { rerender, user } = renderWithProviders(panel({ memberStatus: waitingStatus, checkedAt: T0 }));
        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        rerender(panel({ memberStatus: waitingStatus, checking: true, checkedAt: T0 }));
        rerender(panel({ memberStatus: waitingStatus, checkedAt: T1 }));
        const first = live()!.textContent;

        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        rerender(panel({ memberStatus: waitingStatus, checking: true, checkedAt: T1 }));
        rerender(panel({ memberStatus: waitingStatus, checkedAt: later }));
        expect(live()!.textContent).not.toBe(first);
        expect(live()).toHaveTextContent(`Checked at ${at(later)}: still waiting`);
        expect(screen.getByText(`Last server check: ${at(later)}`)).toBeInTheDocument();
    });

    it('moves focus to the result when a requested check finds the member connected', async () => {
        const { rerender, user } = renderWithProviders(panel({ memberStatus: waitingStatus, checkedAt: T0 }));
        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        rerender(panel({ memberStatus: connectedStatus, checking: true, checkedAt: T0 }));
        rerender(panel({ memberStatus: connectedStatus, checkedAt: T1 }));
        expect(live()).toHaveTextContent(`Checked at ${at(T1)}: connected.`);
        expect(live()).toHaveFocus();
    });

    it('does not announce an unchanged result again when a background poll completes', async () => {
        const { rerender, user } = renderWithProviders(panel({ memberStatus: waitingStatus, checkedAt: T0 }));
        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        rerender(panel({ memberStatus: waitingStatus, checking: true, checkedAt: T0 }));
        rerender(panel({ memberStatus: waitingStatus, checkedAt: T1 }));
        const announced = live()!.textContent;

        rerender(panel({ memberStatus: waitingStatus, checking: true, checkedAt: T1 }));
        expect(screen.queryByText('Checking the connection…')).not.toBeInTheDocument();
        rerender(panel({ memberStatus: waitingStatus, checkedAt: T2 }));
        expect(live()).toHaveAttribute('data-check-seq', '1');
        expect(live()!.textContent).toBe(announced);
    });

    it('announces a background change of state once', async () => {
        const { rerender, user } = renderWithProviders(panel({ memberStatus: waitingStatus, checkedAt: T0 }));
        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        rerender(panel({ memberStatus: waitingStatus, checking: true, checkedAt: T0 }));
        rerender(panel({ memberStatus: waitingStatus, checkedAt: T1 }));

        rerender(panel({ memberStatus: connectedStatus, checking: true, checkedAt: T1 }));
        rerender(panel({ memberStatus: connectedStatus, checkedAt: T2 }));
        expect(live()).toHaveAttribute('data-check-seq', '2');
        expect(live()).toHaveTextContent(`Checked at ${at(T2)}: connected.`);
    });

    it('says a failed check at its time and that the connection is unknown', async () => {
        const { rerender, user } = renderWithProviders(panel({ memberStatus: waitingStatus, checkedAt: T0 }));
        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        rerender(panel({ memberStatus: undefined, checking: true, checkedAt: T0, checkFailed: true }));
        rerender(panel({ memberStatus: undefined, checkedAt: T1, checkFailed: true }));
        expect(live()).toHaveTextContent('The check failed at');
        expect(live()).toHaveTextContent('the connection is unknown');
    });

    it('distinguishes the last server check from the last runtime contact', () => {
        const seen = { ...waitingStatus, last_seen_at: '2026-12-04T09:20:00Z' };
        renderWithProviders(panel({ memberStatus: seen, checkedAt: T0 }));
        expect(screen.getByText(`Last server check: ${at(T0)}`)).toBeInTheDocument();
        expect(screen.getByText(`Last runtime contact: ${formatDateTime('2026-12-04T09:20:00Z', 'en')}`)).toBeInTheDocument();
    });

    it('says when the runtime has never been seen, apart from the server check', () => {
        renderWithProviders(panel({ memberStatus: waitingStatus, checkedAt: T0 }));
        expect(screen.getByText('Last runtime contact: none recorded')).toBeInTheDocument();
    });
});

describe('copying the displayed configuration and handoff', () => {
    const handoff = { runtime_instance_id: 'rti-expected', startup_instructions: ['Load the exact immutable role package.'], skill_package: worker.skill_package };
    const withHandoff = () => ({ ...status(identity()), handoff } as unknown as AgentTeamMemberStatus);
    const copyMock = vi.mocked(copyText);
    beforeEach(() => { copyMock.mockReset(); copyMock.mockResolvedValue(true); });

    it('offers a named copy button for the connectivity check, the configuration and the handoff', async () => {
        render(withHandoff());
        await screen.findByText(/WORKCHORD_BASE_URL/);
        for (const artifact of ['Connectivity check', 'Codex configuration', 'Runtime handoff']) {
            expect(screen.getByRole('button', { name: `Copy ${artifact} for Backend worker` })).toBeInTheDocument();
        }
    });

    it('copies exactly the text each block displays, for a keyboard user, and names the actor and artifact', async () => {
        const user = userEvent.setup();
        render(withHandoff());
        await screen.findByText(/WORKCHORD_BASE_URL/);
        const snippet = screen.getByLabelText('Codex configuration');
        const button = screen.getByRole('button', { name: 'Copy Codex configuration for Backend worker' });
        button.focus();
        await user.keyboard('{Enter}');
        expect(copyMock).toHaveBeenCalledTimes(1);
        expect(copyMock).toHaveBeenLastCalledWith(snippet.textContent);
        expect(copyMock.mock.calls[0][0]).toMatch(/WORKCHORD_BASE_URL='https:\/\/workchord\.example'/);
        const status = button.parentElement!.querySelector('[role="status"]') as HTMLElement;
        expect(status).toHaveTextContent('Copied Codex configuration for Backend worker.');

        await user.click(screen.getByRole('button', { name: 'Copy Connectivity check for Backend worker' }));
        expect(copyMock).toHaveBeenLastCalledWith("curl -fsS 'https://workchord.example/health'");
        await user.click(screen.getByRole('button', { name: 'Copy Runtime handoff for Backend worker' }));
        const copiedHandoff = copyMock.mock.calls[2][0];
        expect(JSON.parse(copiedHandoff)).toEqual(handoff);
        expect(copiedHandoff).toBe(screen.getByLabelText('Runtime handoff').textContent);
    });

    it('copies nothing the page does not already show, and no secret value', async () => {
        const user = userEvent.setup();
        render(withHandoff());
        await screen.findByText(/WORKCHORD_BASE_URL/);
        for (const name of ['Connectivity check', 'Codex configuration', 'Runtime handoff']) {
            await user.click(screen.getByRole('button', { name: `Copy ${name} for Backend worker` }));
        }
        for (const [value] of copyMock.mock.calls) {
            expect(value).not.toMatch(/AGENT_API_KEY=(?!"\$\()|BEGIN .*KEY|Bearer /);
            expect(document.body.textContent).toContain(value.split('\n')[0]);
        }
    });

    it('announces every copy again, even when the text is the same', async () => {
        const user = userEvent.setup();
        render(withHandoff());
        const button = screen.getByRole('button', { name: 'Copy Connectivity check for Backend worker' });
        const region = () => button.parentElement!.querySelector('[role="status"]') as HTMLElement;
        const seen: string[] = [];
        const observer = new MutationObserver(() => seen.push(region().textContent ?? ''));
        observer.observe(region(), { childList: true, characterData: true, subtree: true });
        await user.click(button);
        await user.click(button);
        await Promise.resolve();
        observer.disconnect();
        expect(region()).toHaveTextContent('Copied Connectivity check for Backend worker.');
        expect(seen.filter(text => text.startsWith('Copied')).length).toBe(2);
        expect(seen).toContain('');
    });

    it('names each configuration region once per block and actor', async () => {
        render(withHandoff());
        await screen.findByText(/WORKCHORD_BASE_URL/);
        const names = screen.getAllByRole('region').map(region => region.getAttribute('aria-label'));
        expect(names).toEqual(expect.arrayContaining(['Connectivity check', 'Codex configuration', 'Runtime handoff']));
        expect(new Set(names).size).toBe(names.length);
    });

    it('reports a failed copy by name instead of claiming success', async () => {
        copyMock.mockResolvedValue(false);
        const user = userEvent.setup();
        render(withHandoff());
        await user.click(screen.getByRole('button', { name: 'Copy Connectivity check for Backend worker' }));
        expect(screen.getByText(/Could not copy Connectivity check for Backend worker/)).toBeInTheDocument();
        expect(screen.queryByText(/^Copied /)).not.toBeInTheDocument();
    });

    it('keeps touch targets at least 44px and long lines inside a focusable scroll box', async () => {
        render(withHandoff());
        await screen.findByText(/WORKCHORD_BASE_URL/);
        const snippet = screen.getByLabelText('Codex configuration');
        for (const name of ['Connectivity check', 'Codex configuration', 'Runtime handoff']) {
            expect(screen.getByRole('button', { name: `Copy ${name} for Backend worker` })).toHaveClass('min-h-11', 'min-w-11');
            const block = screen.getByLabelText(name);
            expect(block).toHaveClass('overflow-x-auto', 'max-w-full');
            expect(block).toHaveAttribute('tabindex', '0');
            expect(block.closest('[data-copyable-block]')).toHaveClass('min-w-0', 'max-w-full');
        }
        expect(snippet.tagName).toBe('PRE');
        expect(snippet).not.toHaveClass('whitespace-nowrap');
    });
});
