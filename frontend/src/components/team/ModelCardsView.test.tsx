import { beforeEach, describe, expect, it, vi } from 'vitest';
import { adminAccess } from '../../test/adminAccessMock';
import { screen, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { changeAppLanguage } from '../../i18n/i18n';
import type { AgentActorRosterItem, AgentModelBinding, ModelCard } from '../../types/agent';
import { ModelCardsView } from './ModelCardsView';
import { isPriceExpired, localIsoDate } from './modelCardsModel';

const service = vi.hoisted(() => ({ getModelCards: vi.fn(), getModelBindings: vi.fn(), getActorRoster: vi.fn() }));
vi.mock('../../services/agentService', () => ({ agentService: service }));
vi.mock('../../hooks/useAgentAccess', () => ({ useAgentAccess: () => ({ hasAgentKey: true }) }));
vi.mock('../../hooks/useAdminAccess', () => ({ useAdminAccess: () => adminAccess({ hasAdminAccess: false }) }));
vi.mock('../../hooks/useAdminView', () => ({ useAgentAdminSession: () => null }));

const card = (key: string, overrides: Partial<ModelCard> = {}): ModelCard => ({
    id: 1, key, name: key, provider: 'Alpha', tier_label: null, weights: 'closed',
    pricing: { currency: 'USD', input_per_million: '3', output_per_million: '15', cached_input_per_million: '0.3', effective_date: '2026-11-01', cliffs: [] },
    context_window: 200000, max_output_tokens: 64000, modalities: ['text'], speed: null, benchmarks: [],
    domain_strengths: [{ domain: 'coding', role: 'ceiling' }], highlights: [], verdict: null, verified_on: null,
    catalog_keys: [], state: 'active', revision: 1, ...overrides,
});

const cards = [
    card('alpha-large', { name: 'Alpha Large', catalog_keys: ['alpha.large'], pricing: { currency: 'USD', input_per_million: '5', output_per_million: '25', effective_date: '2026-11-01', cliffs: [{ threshold_tokens: 200000, input_per_million: '10', output_per_million: '37.5' }] } }),
    card('alpha-small', { name: 'Alpha Small', catalog_keys: ['alpha.small'], pricing: { currency: 'USD', input_per_million: '1', output_per_million: '5', cliffs: [] } }),
    card('beta-vision', { name: 'Beta Vision', provider: 'Beta', modalities: ['text', 'image'], domain_strengths: [{ domain: 'review', role: 'default' }], catalog_keys: [], pricing: null }),
    card('alpha-old', { name: 'Alpha Old', state: 'retired', catalog_keys: ['alpha.old'] }),
];
const binding = (id: number, actor_id: number, key: string, extra: Partial<AgentModelBinding> = {}) => ({
    id, actor_id, model_catalog_id: id, is_default: false, enabled: true, tool_tags: [], data_policy_tags: [], revision: 1,
    model_catalog_key: key, selectable: true, model_catalog: { id, key, effort: 'high', configured_model_alias: key },
    live_assignment_count: 0, historical_assignment_count: 0, run_reference_count: 0, created_at: '', updated_at: '', ...extra,
}) as unknown as AgentModelBinding;
const actor = (id: number, name: string, extra: Partial<AgentActorRosterItem> = {}) => ({ id, name, display_name: name, enabled: true, profile_id: id * 10, ...extra }) as unknown as AgentActorRosterItem;

beforeEach(async () => {
    vi.clearAllMocks();
    await changeAppLanguage('en');
    service.getModelCards.mockResolvedValue(cards);
    service.getActorRoster.mockResolvedValue([actor(1, 'Claude Worker'), actor(2, 'Second Worker')]);
    service.getModelBindings.mockResolvedValue([
        binding(11, 1, 'alpha.large', { capacity: { status: 'available', reason: null, available_hours: '12.5', binding_window: 'weekly', windows: [{ key: 'weekly', remaining_percent: '40', resets_at: null, stale: false }] } }),
        binding(12, 2, 'alpha.large', { capacity: { status: 'learning', reason: null } }),
        binding(13, 1, 'alpha.old'),
    ]);
});

describe('the model cards view', () => {
    it('lists the cards with price, effective date and cliffs', async () => {
        renderWithProviders(<ModelCardsView />);
        const large = await screen.findByRole('listitem', { name: 'Alpha Large' });
        expect(within(large).getByText('USD 5 in / USD 25 out per million tokens')).toBeVisible();
        expect(within(large).getByText(/Effective/)).toBeVisible();
        expect(within(large).getByText(/Above 200,000 input tokens: USD 10 in \/ USD 37.5 out/)).toBeVisible();
        expect(screen.getByText('Showing 4 of 4 cards')).toBeVisible();
    });

    it('writes the hours of a model’s capacity with a decimal comma in Russian', async () => {
        await changeAppLanguage('ru');
        renderWithProviders(<ModelCardsView />);
        const large = await screen.findByRole('listitem', { name: 'Alpha Large' });
        expect(await within(large).findByText('Доступно 12,5 ч (осталось 40% квоты)')).toBeInTheDocument();
    });

    it('filters by provider, domain, modality and price', async () => {
        const { user } = renderWithProviders(<ModelCardsView />);
        await screen.findByRole('listitem', { name: 'Alpha Large' });
        await user.selectOptions(screen.getByLabelText('Provider'), 'Beta');
        expect(screen.getByText('Showing 1 of 4 cards')).toBeVisible();
        await user.selectOptions(screen.getByLabelText('Provider'), '');
        await user.selectOptions(screen.getByLabelText('Domain'), 'review');
        expect(screen.getByRole('listitem', { name: 'Beta Vision' })).toBeVisible();
        await user.selectOptions(screen.getByLabelText('Domain'), '');
        await user.selectOptions(screen.getByLabelText('Modality'), 'image');
        expect(screen.getByText('Showing 1 of 4 cards')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Clear filters' }));
        await user.type(screen.getByLabelText('Highest input price per million tokens'), '3');
        // Alpha Small (1) and Alpha Old (3) stay; the card priced 5 and the card with no price are left out.
        expect(screen.getByText('Showing 2 of 4 cards')).toBeVisible();
        expect(screen.queryByRole('listitem', { name: 'Beta Vision' })).not.toBeInTheDocument();
    });

    it('starts on the domain it is opened for', async () => {
        renderWithProviders(<ModelCardsView initialDomain="review" />);
        expect(await screen.findByRole('listitem', { name: 'Beta Vision' })).toBeVisible();
        expect(screen.getByText('Showing 1 of 4 cards')).toBeVisible();
    });

    it('compares three cards side by side and caps the selection', async () => {
        const { user } = renderWithProviders(<ModelCardsView />);
        await screen.findByRole('listitem', { name: 'Alpha Large' });
        for (const name of ['Alpha Large', 'Alpha Small', 'Beta Vision']) await user.click(screen.getByRole('checkbox', { name: `Compare ${name}` }));
        const table = screen.getByRole('region', { name: 'Model card comparison' });
        expect(within(table).getAllByRole('columnheader')).toHaveLength(4);
        for (const name of ['Alpha Large', 'Alpha Small', 'Beta Vision']) expect(within(table).getByRole('columnheader', { name })).toBeVisible();
        expect(within(table).getByText('No price stated')).toBeVisible();
        await user.click(screen.getByRole('checkbox', { name: 'Compare Alpha Old' }));
        expect(screen.getByRole('checkbox', { name: 'Compare Alpha Old' })).toBeChecked();
        expect(screen.getByText('You can compare up to 4 cards at once.')).toBeVisible();
    });

    it('shows each bound agent with hours and percent, or says none is connected', async () => {
        renderWithProviders(<ModelCardsView />);
        const large = await screen.findByRole('listitem', { name: 'Alpha Large' });
        expect(within(large).getByText(/12.5 h available \(40% of the quota left\)/)).toBeVisible();
        expect(within(large).getByText('Capacity is still being learned')).toBeVisible();
        const worker = within(large).getByRole('link', { name: 'Second Worker' });
        expect(worker).toHaveAttribute('href', '/team?actorId=2');
        expect(within(worker.closest('li')!).getByRole('link', { name: /alpha\.large/ })).toHaveAttribute('href', '/team?tab=models&bindingId=12');
        const small = screen.getByRole('listitem', { name: 'Alpha Small' });
        expect(within(small).getByText('No agent is connected to this model.')).toBeVisible();
    });

    it('says beside each agent how far its supplier reading can be trusted, in the cards and the comparison', async () => {
        const observation = { state: 'current', reason: 'newer_reading_unknown', confidence: 'measured', source: 'measured',
            observed_at: new Date(Date.now() - 600_000).toISOString(), age_seconds: 600, expires_at: new Date(Date.now() + 3_600_000).toISOString(),
            resets_at: null, window_key: 'weekly', revision: 3, next_action: 'none' as const };
        service.getModelBindings.mockResolvedValue([
            binding(11, 1, 'alpha.large', { capacity: { status: 'available', reason: null, available_hours: '12.5', observation } as AgentModelBinding['capacity'] }),
        ]);
        const { user } = renderWithProviders(<ModelCardsView />);
        const name = 'Supplier quota reading: Claude Worker · alpha.large';
        const card = await screen.findByRole('listitem', { name: 'Alpha Large' });
        expect(within(card).getByRole('group', { name }).textContent).toBe('Reading current · 10 minutes ago');
        for (const each of ['Alpha Large', 'Alpha Small']) await user.click(screen.getByRole('checkbox', { name: `Compare ${each}` }));
        const table = screen.getByRole('region', { name: 'Model card comparison' });
        expect(within(table).getByRole('group', { name }).textContent).toBe('Reading current · 10 minutes ago');
    });

    it('omits archived actors and their links while keeping the other bindings visible', async () => {
        service.getActorRoster.mockResolvedValue([actor(1, 'Archived', { directory_archived: true, enabled: false }), actor(2, 'Current')]);
        renderWithProviders(<ModelCardsView />);
        expect(await screen.findByRole('link', { name: 'Current' })).toBeVisible();
        expect(screen.queryByRole('link', { name: 'Archived' })).not.toBeInTheDocument();
        expect(screen.queryByRole('link', { name: '#1' })).not.toBeInTheDocument();
    });

    it('offers Choose only with a handler, never for a retired card, and returns the model and agent', async () => {
        const onChoose = vi.fn();
        const { user, rerender } = renderWithProviders(<ModelCardsView />);
        await screen.findByRole('listitem', { name: 'Alpha Large' });
        expect(screen.queryByRole('button', { name: /^Choose/ })).not.toBeInTheDocument();
        rerender(<ModelCardsView onChoose={onChoose} />);
        const old = screen.getByRole('listitem', { name: 'Alpha Old' });
        expect(within(old).getByText('Retired')).toBeVisible();
        expect(within(old).getByRole('button', { name: 'Choose Alpha Old with Claude Worker' })).toBeDisabled();
        expect(within(old).getByText('A retired model cannot be chosen.')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Choose Alpha Large with Second Worker' }));
        expect(onChoose).toHaveBeenCalledTimes(1);
        expect(onChoose.mock.calls[0][0]).toMatchObject({ catalogKey: 'alpha.large', card: { key: 'alpha-large' }, actor: { id: 2 }, binding: { id: 12 } });
    });

    it('does not offer an agent that is disabled', async () => {
        service.getActorRoster.mockResolvedValue([actor(1, 'Claude Worker', { enabled: false }), actor(2, 'Second Worker')]);
        renderWithProviders(<ModelCardsView onChoose={vi.fn()} />);
        expect(await screen.findByRole('button', { name: 'Choose Alpha Large with Claude Worker' })).toBeDisabled();
        expect(screen.getByRole('button', { name: 'Choose Alpha Large with Second Worker' })).toBeEnabled();
    });

    it('shows undated benchmarks, a price end date and domain titles while filtering by the domain key', async () => {
        service.getModelCards.mockResolvedValue([
            card('dated', {
                name: 'Dated',
                pricing: { currency: 'USD', input_per_million: '2', output_per_million: '8', effective_date: '2026-12-01', effective_until: '2026-12-31', cliffs: [] },
                benchmarks: [
                    { name: 'Coding suite', score: 81.5, unit: 'percent', source_kind: 'independent', as_of: '2026-11-20' },
                    { name: 'Leaderboard', score: 64, unit: 'percent', source_kind: 'vendor', as_of: null },
                ],
                domain_strengths: [{ domain: 'coding', title: 'Coding and refactoring', role: 'ceiling' }],
            }),
            card('promo', {
                name: 'Promo',
                pricing: { currency: 'USD', input_per_million: '1', output_per_million: '4', effective_until: '2026-12-31', cliffs: [] },
                domain_strengths: [{ domain: 'review', role: 'default' }],
            }),
        ]);
        const { user } = renderWithProviders(<ModelCardsView />);
        const dated = await screen.findByRole('listitem', { name: 'Dated' });
        expect(within(dated).getByText('Leaderboard: 64 percent')).toBeVisible();
        expect(within(dated).getByText('vendor, undated')).toBeVisible();
        expect(within(dated).getByText(/^independent, as of /)).toBeVisible();
        expect(within(dated).getByText(/^Effective .+ to .+$/)).toBeVisible();
        expect(within(dated).getByText('Coding and refactoring (ceiling)')).toBeVisible();
        const promo = screen.getByRole('listitem', { name: 'Promo' });
        expect(within(promo).getByText(/^Effective until /)).toBeVisible();
        expect(within(promo).queryByText('Benchmarks')).not.toBeInTheDocument();

        const domain = screen.getByLabelText('Domain');
        expect(within(domain).getByRole('option', { name: 'Coding and refactoring' })).toHaveValue('coding');
        await user.selectOptions(domain, 'coding');
        expect(screen.getByText('Showing 1 of 2 cards')).toBeVisible();
        expect(screen.queryByRole('listitem', { name: 'Promo' })).not.toBeInTheDocument();
    });

    it('marks a price whose last day has passed as expired, in English and Russian', async () => {
        service.getModelCards.mockResolvedValue([
            card('ended', { name: 'Ended', pricing: { currency: 'USD', input_per_million: '1', output_per_million: '4', effective_date: '2020-01-01', effective_until: '2020-01-31', cliffs: [] } }),
            card('running', { name: 'Running', pricing: { currency: 'USD', input_per_million: '1', output_per_million: '4', effective_until: '2099-12-31', cliffs: [] } }),
            card('open', { name: 'Open' }),
        ]);
        const { unmount } = renderWithProviders(<ModelCardsView />);
        const ended = await screen.findByRole('listitem', { name: 'Ended' });
        expect(within(ended).getByText('Price expired: new runs are not charged at this price')).toBeVisible();
        for (const name of ['Running', 'Open']) {
            expect(within(screen.getByRole('listitem', { name })).queryByText(/Price expired/)).not.toBeInTheDocument();
        }
        unmount();
        await changeAppLanguage('ru');
        renderWithProviders(<ModelCardsView />);
        const russian = await screen.findByRole('listitem', { name: 'Ended' });
        expect(within(russian).getByText('Цена истекла: новые запуски по этой цене не тарифицируются')).toBeVisible();
        await changeAppLanguage('en');
    });

    it('keeps a price on its last day and expires it the day after', () => {
        expect(isPriceExpired({ effective_until: '2026-12-06' }, '2026-12-06')).toBe(false);
        expect(isPriceExpired({ effective_until: '2026-12-06' }, '2026-12-07')).toBe(true);
        expect(isPriceExpired({ effective_until: null }, '2026-12-07')).toBe(false);
        expect(localIsoDate(new Date(2027, 0, 5, 23, 30))).toBe('2027-01-05');
    });

    it('reads in Russian', async () => {
        await changeAppLanguage('ru');
        renderWithProviders(<ModelCardsView />);
        expect(await screen.findByText('Показано карточек: 4 из 4')).toBeVisible();
        await changeAppLanguage('en');
    });
});
