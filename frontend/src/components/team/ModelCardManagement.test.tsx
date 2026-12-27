import { screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import i18n from '../../i18n/i18n';
import fixture from '../../test/fixtures/agentReasonRefusals.json';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, memberIdentity } from '../../test/identityFixtures';
import { clearAgentApiKey, setAgentApiKey } from '../../utils/agentAccess';
import { ModelCardManagement } from './ModelCardManagement';

const service = vi.hoisted(() => ({
    getModelCards: vi.fn(), getModelBindings: vi.fn(), getActorRoster: vi.fn(), getCapabilities: vi.fn(),
    importModelCards: vi.fn(), retireModelCard: vi.fn(),
}));
vi.mock('../../services/agentService', () => ({ agentService: service }));

const existing = {
    key: 'existing', name: 'Existing', state: 'active', revision: 6, catalog_keys: ['existing.medium'], provider: 'Test',
    domain_strengths: [], modalities: [], benchmarks: [], pricing: null, context_window: null,
};
const additions = [
    { key: 'new', name: 'New', provider: 'Test' },
    { key: 'existing', name: 'Changed', provider: 'Test' },
    { key: 'new', name: 'Duplicate', provider: 'Test' },
    { provider: 'Missing name and key' },
];
const review = {
    dry_run: true, created: ['new'], updated: ['existing'], unchanged: [],
    refused: [
        { index: 2, key: 'new', message: 'Duplicate key', errors: [] },
        { index: 3, key: null, message: 'The card is invalid', errors: [{ field: 'name', message: 'Field required' }] },
    ],
    audit_event_ids: [],
};

beforeEach(() => {
    vi.resetAllMocks();
    setAgentApiKey('catalog-author');
    service.getCapabilities.mockResolvedValue({ scopes: ['catalog:write'] });
    service.getModelCards.mockResolvedValue([existing]);
    service.getModelBindings.mockResolvedValue([]);
    service.getActorRoster.mockResolvedValue([]);
});
afterEach(() => clearAgentApiKey());

describe('model card management', () => {
    it('reviews a mixed batch before applying only its accepted changes with their reviewed guards', async () => {
        service.importModelCards.mockResolvedValueOnce(review).mockResolvedValueOnce({
            ...review, dry_run: false, created: [], updated: ['existing'], refused: [
                { index: 0, key: 'new', message: 'A model card with this key already exists', errors: [] },
            ], audit_event_ids: [42],
        });
        const { user } = renderWithProviders(<ModelCardManagement />);
        await user.click(await screen.findByRole('button', { name: 'Import model cards' }));
        const source = await screen.findByLabelText('Model cards JSON');
        await user.click(source);
        await user.paste(JSON.stringify({ cards: additions }));
        await user.click(screen.getByRole('button', { name: 'Preview import' }));

        expect(await screen.findByText('new will be added')).toBeVisible();
        expect(screen.getByText('existing will be replaced')).toBeVisible();
        expect(screen.getByText(/Item 3 .*Duplicate key/)).toBeVisible();
        expect(screen.getByText('name · Field required')).toBeVisible();
        expect(service.importModelCards).toHaveBeenCalledTimes(1);
        expect(service.importModelCards).toHaveBeenNthCalledWith(1, {
            dry_run: true, cards: [
                { ...additions[0], create_only: true }, { ...additions[1], expected_revision: 6 },
                { ...additions[2], create_only: true }, { ...additions[3], create_only: true },
            ],
        }, expect.objectContaining({ idempotencyKey: expect.any(String) }));
        expect(service.getModelBindings).not.toHaveBeenCalled();
        expect(service.getActorRoster).not.toHaveBeenCalled();

        await user.type(screen.getByLabelText('Audit reason'), 'Update published descriptions');
        await user.click(screen.getByRole('button', { name: 'Apply 2 reviewed changes' }));
        expect(await screen.findByText('existing was replaced')).toBeVisible();
        expect(screen.getByText(/Item 1 .*already exists/)).toBeVisible();
        expect(screen.getByText(/Preview the batch again/)).toBeVisible();
        expect(service.importModelCards).toHaveBeenNthCalledWith(2, {
            dry_run: false, cards: [{ ...additions[0], create_only: true }, { ...additions[1], expected_revision: 6 }],
        }, expect.objectContaining({ rationale: 'Update published descriptions' }));
        expect(screen.queryByRole('button', { name: /Apply .* reviewed changes/ })).not.toBeInTheDocument();
    });

    it('pins retirement, warns about pricing, and keeps the retired card reachable', async () => {
        service.retireModelCard.mockImplementation(async () => {
            service.getModelCards.mockResolvedValue([{ ...existing, state: 'retired', revision: 7 }]);
            return {};
        });
        const { user } = renderWithProviders(<ModelCardManagement />);
        await user.click(await screen.findByRole('button', { name: 'Retire Existing' }));
        const dialog = screen.getByRole('dialog', { name: 'Retire Existing' });
        expect(within(dialog).getByText(/future cost estimates without a price/)).toBeVisible();
        await user.type(within(dialog).getByLabelText('Audit reason'), 'Pricing withdrawn');
        await user.click(within(dialog).getByRole('button', { name: 'Retire card' }));
        expect(await screen.findByText('Existing was retired.')).toBeVisible();
        expect(service.retireModelCard).toHaveBeenCalledWith(
            'existing', { expected_revision: 6 }, expect.objectContaining({ rationale: 'Pricing withdrawn' }),
        );
        await waitFor(() => expect(screen.queryByRole('listitem', { name: 'Existing' })).not.toBeInTheDocument());
        await user.selectOptions(screen.getByLabelText('Card status'), 'retired');
        const retired = await screen.findByRole('listitem', { name: 'Existing' });
        expect(within(retired).getByRole('link', { name: 'Existing' })).toHaveAttribute('href', '/team?tab=cards&cardKey=existing');
        expect(within(retired).queryByRole('button', { name: 'Retire Existing' })).not.toBeInTheDocument();
    });

    it('offers no writes to a planning reader', async () => {
        service.getCapabilities.mockResolvedValue({ scopes: ['planning:read'] });
        renderWithProviders(<ModelCardManagement />);
        expect(await screen.findByRole('listitem', { name: 'Existing' })).toBeVisible();
        expect(screen.queryByLabelText('Model cards JSON')).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Import model cards' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Retire Existing' })).not.toBeInTheDocument();
    });

    it('can import into an empty catalog as a signed-in admin even with a stored key', async () => {
        service.getModelCards.mockResolvedValue([]);
        const { user } = renderWithProviders(<ModelCardManagement />, { identity: adminIdentity() });
        await screen.findByText('No model cards yet');
        await user.click(screen.getByRole('button', { name: 'Import model cards' }));
        const dialog = within(screen.getByRole('dialog', { name: 'Import model cards' }));
        const json = JSON.stringify(additions[0]);
        const file = new File([json], 'cards.json', { type: 'application/json' });
        Object.defineProperty(file, 'text', { value: async () => json });
        await user.upload(dialog.getByLabelText('JSON file'), file);
        await waitFor(() => expect(dialog.getByLabelText('Model cards JSON')).toHaveValue(json));
        expect(service.getCapabilities).not.toHaveBeenCalled();
        expect(service.importModelCards).not.toHaveBeenCalled();
        service.importModelCards.mockResolvedValue({ ...review, updated: [], refused: [] });
        await user.click(dialog.getByRole('button', { name: 'Preview import' }));
        expect(await dialog.findByText('new will be added')).toBeVisible();
        expect(service.importModelCards).toHaveBeenCalledWith(
            { dry_run: true, cards: [{ ...additions[0], create_only: true }] }, expect.anything(),
        );
    });

    it.each([memberIdentity(), adminIdentity({ access: 'observe' })])('does not elevate a restricted session with the stored key', async identity => {
        renderWithProviders(<ModelCardManagement />, { identity });
        expect(await screen.findByText(identity.admin ? 'Existing' : /Unlock the admin view/)).toBeVisible();
        expect(service.getCapabilities).not.toHaveBeenCalled();
        expect(screen.queryByRole('button', { name: 'Import model cards' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Retire Existing' })).not.toBeInTheDocument();
    });
});

describe('the reason of a card change', () => {
    const answers = [
        ['an empty reason', 400, { detail: fixture.emptyReason }, 'agentTeamSetup.requestFailure.reasonNotReceived'],
        ['a missing reason header', 422, { detail: [{ type: 'missing', loc: ['header', 'X-Agent-Rationale'], msg: 'Field required' }] }, 'agentTeamSetup.requestFailure.reasonNotReceived'],
        ['a reason it cannot read', 400, { detail: { code: 'agent_rationale_malformed', message: 'Words of the server' } }, 'agentTeamSetup.refusals.agent_rationale_malformed.label'],
        ['an unusable character', 400, { detail: { code: 'agent_rationale_unprintable', message: 'Words of the server' } }, 'agentTeamSetup.refusals.agent_rationale_unprintable.label'],
    ] as const;
    const preview = { ...review, updated: [], refused: [] };
    const toApply = async () => {
        service.importModelCards.mockResolvedValueOnce(preview);
        const view = renderWithProviders(<ModelCardManagement />);
        await view.user.click(await screen.findByRole('button', { name: 'Import model cards' }));
        await view.user.click(await screen.findByLabelText('Model cards JSON'));
        await view.user.paste(JSON.stringify(additions[0]));
        await view.user.click(screen.getByRole('button', { name: 'Preview import' }));
        await screen.findByText('new will be added');
        return view;
    };
    const toRetire = async () => {
        const view = renderWithProviders(<ModelCardManagement />);
        await view.user.click(await screen.findByRole('button', { name: 'Retire Existing' }));
        return view;
    };
    const forms = [
        ['the import', toApply, /Apply .* reviewed change/],
        ['the retirement', toRetire, /Retire card/],
    ] as const;

    it.each(forms.flatMap(form => [
        [...form, 'a reason of 2001 characters', 'я'.repeat(2_001), /over the limit of 2000 characters/] as const,
        [...form, 'a bidirectional control', 'Order \u202ereversed', /changes the direction of text/] as const,
    ]))('of %s refuses before anything is sent: %s', async (_form, open, commit, _name, text, sentence) => {
        const { user } = await open();
        const sent = service.importModelCards.mock.calls.length;
        const field = screen.getByLabelText('Audit reason');
        await user.click(field);
        await user.paste(text);

        expect(screen.getByRole('alert')).toHaveTextContent(sentence);
        expect(screen.getByRole('button', { name: commit })).toBeDisabled();
        await user.type(field, '{Enter}');
        expect(service.importModelCards).toHaveBeenCalledTimes(sent);
        expect(service.retireModelCard).not.toHaveBeenCalled();
    });

    it.each(forms.flatMap(form => answers.map(answer => [...form, ...answer] as const)))(
        'of %s says what %s means', async (_form, open, commit, _name, status, data, key) => {
            const refusal = { response: { status, data } };
            const { user } = await open();
            service.importModelCards.mockRejectedValue(refusal);
            service.retireModelCard.mockRejectedValue(refusal);
            await user.type(screen.getByLabelText('Audit reason'), 'Fixture reason');
            await user.click(screen.getByRole('button', { name: commit }));

            await waitFor(() => expect(document.body).toHaveTextContent(i18n.t(key)));
            expect(document.body).not.toHaveTextContent(/Words of the server|AgentPlanningCommandContext|Field required/);
        });
});
