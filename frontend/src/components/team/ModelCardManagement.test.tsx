import { screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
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
