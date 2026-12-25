import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { copyText } from '../../utils/copyText';
import { renderWithProviders } from '../../test/renderWithProviders';
import type {
    AgentTeamMaster, AgentTeamMemberSpec, AgentTeamMemberStatus, AgentTeamRuntimeIdentityStatus,
} from '../../types/agent';
import { formatDateTime, formatDateTimeWithSeconds } from '../../utils/formatDate';
import { ConnectionSteps } from './ConnectionSteps';
import type { AgentModelCatalogEntry, AgentTeamRuntimeHandoff } from '../../types/agent';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { handoffModels, withIntendedModel } from '../../features/agentTeamSetup/connectAgent';

const catalogMock = vi.hoisted(() => ({ getModelCatalog: vi.fn().mockResolvedValue([]) }));
vi.mock('../../services/agentService', () => ({ agentService: catalogMock }));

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
    it('uses the existing registered key without directing an operator to a new file', () => {
        render({ ...status(), credential_delivery_state: 'not_required' });
        expect(screen.getByText(/Load the key saved at registration/)).toBeVisible();
        expect(screen.queryByText('Credential file')).not.toBeInTheDocument();
        expect(document.body).toHaveTextContent('export AGENT_API_KEY');
        expect(document.body).not.toHaveTextContent('WORKCHORD_CREDENTIAL_DIR');
    });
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
            'Runtime identity changed: another runtime instance acknowledged this member since an earlier one did. If you started the new instance, acknowledge the change in the member details; if you did not, find out who did.',
        );
        expect(pageStatus()).toHaveTextContent('Connected');
    });

    it('names a refused runtime as its own state that is not connected, and keeps the check', () => {
        render(status(identity({ state: 'current', acknowledged_instance_id: 'rti-first', refused_instance_id: 'rti-other', refused_at: '2026-11-26T10:00:00Z' })));
        expect(pageStatus()).toHaveTextContent('Another runtime was refused');
        expect(summary()).toHaveTextContent('contact since then does not count as an observation');
        expect(screen.getByRole('button', { name: 'Check connection' })).toBeEnabled();
    });

    it('names an unconfirmed key delivery with its recovery and offers no check, whatever else the status says', () => {
        render({
            ...status(undefined, 'missing'), package_acknowledged: false, lifecycle_state: 'disabled', enabled: false,
            credential_delivery_state: 'uncertain', connection_state: 'unobserved', blocker_codes: ['credential_delivery_uncertain', 'actor_not_active'],
        });
        expect(pageStatus()).toHaveTextContent('Key delivery not confirmed');
        expect(summary()).toHaveAttribute('data-connection-state', 'delivery_unconfirmed');
        expect(summary()).toHaveTextContent('Retrying, waiting or checking the connection again will not change that.');
        expect(summary()).toHaveTextContent('open Advanced setup');
        expect(screen.queryByRole('button', { name: 'Check connection' })).not.toBeInTheDocument();
        expect(screen.queryByText(/Then check the connection here/)).not.toBeInTheDocument();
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

    it.each([
        ['a client this page does not know', 'runtime://some-new-client/backend-worker'],
        ['no runtime label', 'runtime://backend-worker'],
        ['no runtime reference', ''],
    ])('keeps the manual path and its next step for %s', (_case, runtime_ref) => {
        renderWithProviders(
            <ConnectionSteps manifest={manifest} member={{ ...worker, runtime_ref }} memberStatus={status(identity(), 'missing')} onCheck={() => {}} />,
        );
        expect(screen.getByText('Manual setup')).toBeVisible();
        expect(screen.getByRole('list', { name: /^Startup steps for/ })).toBeVisible();
        expect(screen.getByRole('button', { name: 'Check connection' })).toBeEnabled();
        expect(document.body).not.toHaveTextContent('some-new-client');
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

describe('the intended model in the handoff', () => {
    const entry = (key: string, alias: string, effort: AgentModelCatalogEntry['effort'], provider = 'openai') => ({
        id: key.length, key, provider, configured_model_alias: alias, effort, enabled: true,
    } as AgentModelCatalogEntry);
    const catalog = [
        entry('codex-high', 'gpt-5.5-codex', 'high'), entry('codex-low', 'gpt-5.5-codex-mini', 'low'),
        entry('opus-max', 'claude-opus-5-5', 'max', 'anthropic'), entry('local-any', 'qwen-local', 'unknown', 'ollama'),
    ];
    /** A resumed member: its handoff lists the bindings the server holds enabled, by catalog key. */
    const resumed = (bound: Record<string, number>) => ({
        ...status(identity(), 'missing'), package_acknowledged: false,
        handoff: { runtime_instance_id: 'rti-expected', startup_instructions: [], model_binding_revisions: bound } as unknown as AgentTeamRuntimeHandoff,
    } as AgentTeamMemberStatus);
    const codexWorker = { ...worker, model_binding_keys: ['codex-high', 'codex-low', 'opus-max'], default_model_binding_key: 'codex-high' };
    const steps = () => Array.from(document.querySelectorAll<HTMLElement>('ol[aria-label] > li'));
    const intended = () => document.querySelector('[data-handoff-model]') as HTMLElement;
    const evidence = () => document.querySelector('[data-model-evidence]') as HTMLElement;
    const show = (member: AgentTeamMemberSpec, memberStatus: AgentTeamMemberStatus | undefined) => renderWithProviders(
        <ConnectionSteps manifest={manifest} member={member} memberStatus={memberStatus} onCheck={() => {}} />,
    );

    beforeEach(() => { catalogMock.getModelCatalog.mockReset(); catalogMock.getModelCatalog.mockResolvedValue(catalog); });

    /** The configuration text of the start step, once the credential file name is ready. */
    const snippet = async () => {
        // The start step also shows the connectivity check; the configuration is its last code block. It is read
        // afresh each time, because the copyable block replaces the empty placeholder once the file name is ready.
        const code = () => Array.from(steps()[2].querySelectorAll('pre code')).at(-1)?.textContent ?? '';
        await waitFor(() => expect(code()).toContain('AGENT_API_KEY'));
        return code();
    };

    it('keeps the whole intended-model comment in English when the interface is Russian', async () => {
        await changeAppLanguage('ru');
        try {
            show(codexWorker, resumed({ 'codex-high': 2 }));
            // The interface really is Russian, yet the comment keeps the English effort label.
            expect(i18n.language).toBe('ru');
            await waitFor(async () => expect(await snippet()).toContain('# Intended model: gpt-5.5-codex (High) · openai · catalog key codex-high\ncodex'));
        } finally { await changeAppLanguage('en'); }
    });

    it('keeps Check connection at least 44px tall on narrow screens', () => {
        show(codexWorker, resumed({ 'codex-high': 2 }));
        expect(screen.getByRole('button', { name: 'Check connection' })).toHaveClass('max-sm:min-h-11', 'max-sm:h-auto');
    });

    it('names the default model and its effort apart from the other bound models, without changing the start command', async () => {
        show(codexWorker, resumed({ 'codex-high': 2, 'codex-low': 1, 'opus-max': 1 }));
        expect(await within(intended()).findByText('gpt-5.5-codex (High) · openai')).toBeInTheDocument();
        expect(intended()).toHaveAttribute('data-handoff-model', 'intended');
        expect(intended()).toHaveTextContent('Intended model (configured in WorkChord)');
        expect(intended()).toHaveTextContent('Catalog key codex-high');
        expect(intended()).toHaveTextContent('Intended reasoning effort: High');
        expect(intended()).toHaveTextContent('Also bound to this agent, not the default: gpt-5.5-codex-mini (Low), claude-opus-5-5 (Max)');
        expect(intended()).toHaveTextContent(
            "Start the runtime with this model. In Codex, the --model option selects it when the alias is Codex's own model identifier; otherwise choose the matching model inside Codex.",
        );
        await waitFor(async () => expect(await snippet()).toContain('# Intended model: gpt-5.5-codex (High) · openai · catalog key codex-high\ncodex'));
        const text = await snippet();
        expect(text.endsWith('\ncodex')).toBe(true);
        expect(text).not.toMatch(/--model|model_reasoning_effort|gpt-5\.5-codex-mini/);
        expect(steps()[3].querySelector('[data-model-verify]')).toHaveTextContent(
            'Before acknowledging, confirm in the runtime itself (its model selector or status display) that the active model is gpt-5.5-codex (High). That check is yours: WorkChord keeps the model as configuration and does not observe which model the runtime runs.',
        );
        expect(document.body).not.toHaveTextContent(/\/status|\/model\b|model_reasoning_effort/);
        expect(evidence()).toHaveAttribute('data-model-evidence', 'not_attested');
        expect(evidence()).toHaveTextContent('Model execution evidence');
        expect(evidence()).toHaveTextContent('Configuration and worker self-report; independently verified execution is not supplied');
    });

    it('states the default of another actor, a model kept across a runtime change, for its own runtime', async () => {
        const kept = { ...worker, runtime_ref: 'runtime://claude-code/backend-worker', model_binding_keys: ['opus-max'], default_model_binding_key: 'opus-max' };
        show(kept, resumed({ 'opus-max': 1 }));
        expect(await within(intended()).findByText('claude-opus-5-5 (Max) · anthropic')).toBeInTheDocument();
        expect(intended()).not.toHaveTextContent('Also bound');
        expect(intended()).toHaveTextContent("In Claude Code, the --model option selects it when the alias is Claude Code's own model identifier");
        await waitFor(async () => expect(await snippet()).toMatch(/# Intended model: claude-opus-5-5 \(Max\) · anthropic · catalog key opus-max\nclaude --plugin-dir \S+$/));
        expect(steps()[3]).toHaveTextContent('that the active model is claude-opus-5-5 (Max)');
    });

    it('reads the bound models from the server handoff, and warns when the default is not bound there', async () => {
        show(codexWorker, resumed({ 'codex-low': 3 }));
        expect(await within(intended()).findByText('gpt-5.5-codex (High) · openai')).toBeInTheDocument();
        expect(intended()).toHaveAttribute('data-handoff-model', 'unbound');
        expect(intended()).toHaveTextContent('The server holds no enabled binding of this model for this agent now.');
        expect(intended()).toHaveTextContent('Also bound to this agent, not the default: gpt-5.5-codex-mini (Low)');
        expect(intended()).not.toHaveTextContent('claude-opus-5-5');
    });

    it('keeps the intent and says execution evidence is unavailable when the team status cannot be read', async () => {
        show(codexWorker, undefined);
        expect(await within(intended()).findByText('gpt-5.5-codex (High) · openai')).toBeInTheDocument();
        expect(intended()).toHaveTextContent('Also bound to this agent, not the default: gpt-5.5-codex-mini (Low), claude-opus-5-5 (Max)');
        expect(evidence()).toHaveAttribute('data-model-evidence', 'unavailable');
        expect(evidence()).toHaveTextContent('Unavailable: the team status could not be read');
        expect(evidence()).not.toHaveTextContent('worker self-report');
    });

    it('shows the stable key and leaves the selection to the operator when the catalog cannot be read', async () => {
        catalogMock.getModelCatalog.mockRejectedValue(new Error('unavailable'));
        show(codexWorker, resumed({ 'codex-high': 2 }));
        await waitFor(() => expect(catalogMock.getModelCatalog).toHaveBeenCalled());
        await waitFor(async () => expect(await snippet()).toContain('# Intended model: catalog key codex-high (the catalog does not name it)\ncodex'));
        expect(intended()).toHaveTextContent('codex-high');
        expect(intended()).toHaveTextContent('Catalog key; the model catalog cannot name it now, so select the matching model in the runtime yourself.');
        expect(intended()).toHaveTextContent('Intended reasoning effort: unknown, because the catalog does not name this model');
    });

    it('states no effort when the catalog records none, and names the provider/id form for Pi', async () => {
        show({ ...worker, runtime_ref: 'runtime://pi/backend-worker', model_binding_keys: ['local-any'], default_model_binding_key: 'local-any' }, resumed({ 'local-any': 1 }));
        expect(await within(intended()).findByText('qwen-local · ollama')).toBeInTheDocument();
        expect(intended()).toHaveTextContent('Intended reasoning effort: not recorded in the catalog');
        expect(intended()).toHaveTextContent("when the alias is Pi's own model identifier, in provider/id form; otherwise choose the matching model inside Pi.");
        await waitFor(async () => expect(await snippet()).toMatch(/# Intended model: qwen-local · ollama · catalog key local-any\npi$/));
        expect(steps()[3]).toHaveTextContent('that the active model is qwen-local');
    });

    it('copies exactly the configuration it shows, intended-model comment included', async () => {
        vi.mocked(copyText).mockResolvedValue(true);
        show(codexWorker, resumed({ 'codex-high': 2 }));
        await waitFor(async () => expect(await snippet()).toContain('# Intended model: gpt-5.5-codex (High) · openai · catalog key codex-high\ncodex'));
        const shown = await snippet();
        await userEvent.setup().click(within(steps()[2]).getByRole('button', { name: /^Copy .*configuration for / }));
        expect(copyText).toHaveBeenLastCalledWith(shown);
    });

    it('keeps a model name with a line break inside its comment', async () => {
        catalogMock.getModelCatalog.mockResolvedValue([entry('codex-high', 'gpt-5.5\nrm -rf ~ #', 'high', 'open\rai')]);
        show(codexWorker, resumed({ 'codex-high': 2 }));
        await waitFor(async () => expect(await snippet()).toContain('# Intended model: gpt-5.5 rm -rf ~ # (High) · open ai · catalog key codex-high\ncodex'));
        expect((await snippet()).split('\n').filter(line => line.includes('rm -rf'))).toEqual([
            '# Intended model: gpt-5.5 rm -rf ~ # (High) · open ai · catalog key codex-high',
        ]);
    });
});

describe('naming the intended model in the runtime setup', () => {
    const base = (start: string) => `export WORKCHORD_BASE_URL='x'\n${start}`;
    const model = { key: 'k', name: 'Balanced Code (Medium)', provider: 'acme' };
    const comment = '# Intended model: Balanced Code (Medium) · acme · catalog key k';

    it('names the model in a comment before the start command, and leaves every command as it was', () => {
        expect(withIntendedModel('codex', base('codex'), model)).toBe(`${base(comment)}\ncodex`);
        expect(withIntendedModel('claude-code', base('claude --plugin-dir /p'), model)).toBe(`${base(comment)}\nclaude --plugin-dir /p`);
        expect(withIntendedModel('pi', base('pi'), model)).toBe(`${base(comment)}\npi`);
        expect(withIntendedModel('antigravity', base('# Run'), model)).toBe(`${base('# Run')}\n${comment}`);
        expect(withIntendedModel('other', base('# Run'), model)).toBe(`${base('# Run')}\n${comment}`);
        expect(withIntendedModel('pi', base('pi'), null)).toBe(base('pi'));
    });

    it('keeps every value on the comment line', () => {
        const result = withIntendedModel('codex', base('codex'), { key: 'k\u2028x', name: 'a\nb\u0000c', provider: 'p\r\nq' });
        expect(result).toBe(`${base('# Intended model: a b c · p q · catalog key k x')}\ncodex`);
    });
});

describe('the models a handoff binds', () => {

    it('lists the declared keys as alternatives until the server handoff is known', () => {
        const member = { ...worker, model_binding_keys: ['a', 'b'], default_model_binding_key: 'a' };
        expect(handoffModels(member, undefined)).toEqual({ defaultKey: 'a', alternatives: ['b'], defaultBound: null });
        const withHandoff = { handoff: { model_binding_revisions: { b: 1, c: 2 } } } as unknown as AgentTeamMemberStatus;
        expect(handoffModels(member, withHandoff)).toEqual({ defaultKey: 'a', alternatives: ['b', 'c'], defaultBound: false });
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
