import { QuotaReading } from '../capacity/QuotaReading';
import { useMemo, useState, type ReactNode } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Archive } from 'lucide-react';
import type { TFunction } from 'i18next';
import { useAgentAccess } from '../../hooks/useAgentAccess';
import { useIdentity } from '../../features/identity/identityContext';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useAgentAdminSession } from '../../hooks/useAdminView';
import { agentService } from '../../services/agentService';
import type { AgentActorRosterItem, AgentModelBinding, ModelCard, ModelCardPricing } from '../../types/agent';
import { formatDate } from '../../utils/formatDate';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { Button } from '../common/Button';
import { Checkbox } from '../common/Checkbox';
import { Input } from '../common/Input';
import { Select } from '../common/Select';
import { QueryEmptyState, QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import {
    EMPTY_CARD_FILTERS,
    capacityFigures,
    cardAgents,
    distinctCardValues,
    domainTitle,
    filterCards,
    formatPrice,
    isPriceExpired,
    normalizeCardDomain,
    type CardAgent,
    type ModelCardFilters,
} from './modelCardsModel';
import { TeamRecordLink } from './TeamRecordLink';
import { actorName, modelName } from './directoryModel';
import { REPO_BLOB_URL } from '../../features/agentTeamSetup/connectAgent';
import { formatDecimal } from '../../utils/workNumbers';

/** The model and agent a person picked in the view. */
export interface ModelCardChoice {
    card: ModelCard;
    catalogKey: string;
    binding: AgentModelBinding;
    actor: AgentActorRosterItem;
}

export const MAX_COMPARED_CARDS = 4;

const Capacity = ({ agent, receivedAt }: { agent: CardAgent; receivedAt: number }) => {
    const { t, i18n } = useTranslation();
    const { status, hours, percent } = capacityFigures(agent.capacity);
    const reading = <QuotaReading observation={agent.capacity?.observation} receivedAt={receivedAt}
        subject={[agent.actor?.display_name, agent.binding.model_catalog_key].filter(Boolean).join(' · ')} compact />;
    if (status === 'available' && hours !== null) {
        return <><span>{percent !== null
            ? t('modelCards.capacityHoursPercent', { hours: formatDecimal(hours, i18n.language), percent: Math.round(percent) })
            : t('modelCards.capacityHours', { hours: formatDecimal(hours, i18n.language) })}</span>{reading}</>;
    }
    return <><span className="text-content-secondary">{t(status === 'learning' ? 'modelCards.capacityLearning' : 'modelCards.capacityUnknown')}</span>{reading}</>;
};

const priceWindow = (pricing: ModelCardPricing, t: TFunction, language: string) => {
    const start = pricing.effective_date ? formatDate(pricing.effective_date, language) : null;
    const end = pricing.effective_until ? formatDate(pricing.effective_until, language) : null;
    if (start && end) return t('modelCards.effectiveBetween', { start, end });
    if (end) return t('modelCards.effectiveUntil', { date: end });
    return start ? t('modelCards.effectiveOn', { date: start }) : t('modelCards.noEffectiveDate');
};

const PriceBlock = ({ card }: { card: ModelCard }) => {
    const { t, i18n } = useTranslation();
    const { pricing } = card;
    if (!pricing) return <span className="text-content-secondary">{t('modelCards.noPrice')}</span>;
    return (
        <div className="space-y-1">
            <div>{t('modelCards.priceLine', { input: formatPrice(pricing.input_per_million, pricing, i18n.language), output: formatPrice(pricing.output_per_million, pricing, i18n.language) })}</div>
            {pricing.cached_input_per_million && <div className="text-xs text-content-secondary">{t('modelCards.cachedLine', { price: formatPrice(pricing.cached_input_per_million, pricing, i18n.language) })}</div>}
            <div className="text-xs text-content-secondary">
                {priceWindow(pricing, t, i18n.language)}
                {isPriceExpired(pricing) && <span className="ml-2 font-medium text-feedback-warning-foreground">{t('modelCards.priceExpired')}</span>}
            </div>
            {pricing.cliffs.map(cliff => (
                <div key={cliff.threshold_tokens} className="text-xs text-content-secondary">
                    {t('modelCards.cliffLine', {
                        tokens: new Intl.NumberFormat(i18n.language).format(cliff.threshold_tokens),
                        input: formatPrice(cliff.input_per_million, pricing, i18n.language),
                        output: formatPrice(cliff.output_per_million, pricing, i18n.language),
                    })}
                </div>
            ))}
        </div>
    );
};

const StrengthList = ({ card }: { card: ModelCard }) => {
    const { t } = useTranslation();
    if (card.domain_strengths.length === 0) return <span className="text-content-secondary">{t('common.none')}</span>;
    return <>{card.domain_strengths.map(strength => `${strength.title ?? strength.domain} (${t(`modelCards.roles.${strength.role}`)})`).join(', ')}</>;
};

const BenchmarkList = ({ card }: { card: ModelCard }) => {
    const { t, i18n } = useTranslation();
    if (card.benchmarks.length === 0) return <span className="text-content-secondary">{t('common.none')}</span>;
    return (
        <ul className="space-y-1">
            {card.benchmarks.map(benchmark => (
                <li key={`${benchmark.name}-${benchmark.source_kind}-${benchmark.as_of ?? ''}`}>
                    {t('modelCards.benchmarkLine', { name: benchmark.name, score: new Intl.NumberFormat(i18n.language).format(benchmark.score), unit: benchmark.unit })}
                    <span className="block text-xs text-content-secondary">{t('modelCards.benchmarkMeta', {
                        source: t(`modelCards.benchmarkSources.${benchmark.source_kind}`),
                        when: benchmark.as_of ? t('modelCards.benchmarkAsOf', { date: formatDate(benchmark.as_of, i18n.language) }) : t('modelCards.benchmarkUndated'),
                    })}</span>
                </li>
            ))}
        </ul>
    );
};

const ComparisonTable = ({ cards, agentsOf, showBindings, receivedAt }: {
    cards: ModelCard[]; agentsOf: (card: ModelCard) => CardAgent[]; showBindings: boolean; receivedAt: number;
}) => {
    const { t, i18n } = useTranslation();
    const number = (value: number | null) => (value === null ? t('common.none') : new Intl.NumberFormat(i18n.language).format(value));
    const rows: { key: string; render: (card: ModelCard) => React.ReactNode }[] = [
        { key: 'provider', render: card => card.provider },
        { key: 'tier', render: card => card.tier_label ?? t('common.none') },
        { key: 'price', render: card => <PriceBlock card={card} /> },
        { key: 'context', render: card => number(card.context_window) },
        { key: 'maxOutput', render: card => number(card.max_output_tokens) },
        { key: 'modalities', render: card => (card.modalities.length > 0 ? card.modalities.join(', ') : t('common.none')) },
        { key: 'strengths', render: card => <StrengthList card={card} /> },
        { key: 'benchmarks', render: card => <BenchmarkList card={card} /> },
        {
            key: 'agents',
            render: card => {
                const agents = agentsOf(card);
                if (agents.length === 0) return <span className="text-content-secondary">{t('modelCards.noAgents')}</span>;
                return <ul className="space-y-1">{agents.map(agent => <li key={agent.binding.id}>{agent.actor ? actorName(agent.actor) : `#${agent.binding.actor_id}`}: <Capacity agent={agent} receivedAt={receivedAt} /></li>)}</ul>;
            },
        },
    ];
    // eslint-disable-next-line jsx-a11y/no-noninteractive-tabindex -- a scrollable region must be reachable by keyboard to scroll it.
    return <div className="relative overflow-x-auto" tabIndex={0} role="region" aria-label={t('modelCards.comparisonRegion')}>
        <table className="w-full min-w-[32rem] text-left text-sm">
            <thead><tr>
                <th scope="col" className="p-2"><span className="sr-only">{t('modelCards.comparedAttribute')}</span></th>
                {cards.map(card => <th scope="col" key={card.key} className="p-2 align-top">{card.name}{card.state === 'retired' && <span className="ml-2 text-xs font-normal text-feedback-warning-foreground">{t('modelCards.retired')}</span>}</th>)}
            </tr></thead>
            <tbody>{rows.filter(row => showBindings || row.key !== 'agents').map(row => <tr key={row.key} className="border-t border-border">
                <th scope="row" className="p-2 align-top text-xs font-semibold text-content-secondary">{t(`modelCards.attributes.${row.key}`)}</th>
                {cards.map(card => <td key={card.key} className="p-2 align-top">{row.render(card)}</td>)}
            </tr>)}</tbody>
        </table>
    </div>;
};

/**
 * Model cards for people choosing a model: filters, a side-by-side comparison and, for each card, the
 * agents that can run it with what they can still take. With `onChoose` each usable agent offers a Choose
 * action; the view saves nothing itself. Capacity is shown as hours and percent only.
 */
export const ModelCardsView = ({ initialDomain = '', onChoose, cardKey, showBindings = true, defaultState = '', cardActions, onRetire, eligibleActorIds }: {
    cardKey?: string | null;
    initialDomain?: string;
    onChoose?: (choice: ModelCardChoice) => void;
    showBindings?: boolean;
    defaultState?: '' | ModelCard['state'];
    cardActions?: (card: ModelCard) => ReactNode;
    onRetire?: (card: ModelCard) => void;
    eligibleActorIds?: ReadonlySet<number>;
}) => {
    const { t, i18n } = useTranslation();
    const { hasAgentKey } = useAgentAccess();
    const { hasAdminAccess } = useAdminAccess();
    const agentReadOnly = useAgentAdminSession() !== null;
    const identity = useIdentity()?.identity;
    const enabled = hasAdminAccess || agentReadOnly || (hasAgentKey && identity?.principal?.kind !== 'human');
    const [filters, setFilters] = useState<ModelCardFilters>({ ...EMPTY_CARD_FILTERS, domain: normalizeCardDomain(initialDomain) });
    const [state, setState] = useState<'' | ModelCard['state']>(defaultState);
    const [selected, setSelected] = useState<string[]>([]);

    // feedback-policy: query loading,error,retry,empty
    const cardsQuery = useQuery({ queryKey: ['agent-model-cards'], queryFn: agentService.getModelCards, enabled, retry: protectedQueryRetry });
    // feedback-policy: query loading,error,retry,empty
    const bindingsQuery = useQuery({ queryKey: ['agent-model-bindings', true], queryFn: () => agentService.getModelBindings({ includeDisabled: true }), enabled: enabled && showBindings, retry: protectedQueryRetry });
    // feedback-policy: query loading,error,retry,empty
    const rosterQuery = useQuery({ queryKey: ['agent-actor-roster', true], queryFn: () => agentService.getActorRoster(true), enabled: enabled && showBindings, retry: protectedQueryRetry });

    const cards = useMemo(() => cardsQuery.data ?? [], [cardsQuery.data]);
    const bindings = useMemo(() => {
        const all = bindingsQuery.data ?? [];
        return eligibleActorIds ? all.filter(binding => eligibleActorIds.has(binding.actor_id)) : all;
    }, [bindingsQuery.data, eligibleActorIds]);
    const actors = useMemo(() => rosterQuery.data ?? [], [rosterQuery.data]);
    const visible = useMemo(() => filterCards(cards.filter(card => cardKey == null ? !state || card.state === state : card.key === cardKey), filters), [cards, filters, cardKey, state]);
    const agentsOf = (card: ModelCard) => cardAgents(card, bindings, actors);
    const comparedCards = selected.map(key => cards.find(card => card.key === key))
        .filter((card): card is ModelCard => card !== undefined && (!state || card.state === state || card.key === cardKey));
    const compared = comparedCards.map(card => card.key);

    if (!enabled) return <p className="text-sm text-content-secondary">{t('modelCards.accessNote')}</p>;
    const bindingError = showBindings ? bindingsQuery.error ?? rosterQuery.error : null;
    const showAgents = showBindings && bindingsQuery.isSuccess && rosterQuery.isSuccess;
    const failed = cardsQuery.error ?? (onChoose ? bindingError : null);
    if (failed) {
        return <QueryErrorState error={failed} fallback={t('modelCards.loadFailed')} onRetry={() => {
            void cardsQuery.refetch();
            if (showBindings) { void bindingsQuery.refetch(); void rosterQuery.refetch(); }
        }} />;
    }
    if (cardsQuery.isPending || (onChoose && showBindings && (bindingsQuery.isPending || rosterQuery.isPending))) return <QueryLoadingState message={t('modelCards.loading')} />;
    if (cardKey != null && !cards.some(card => card.key === cardKey)) return <p role="status">{t('teamPage.recordUnavailable')}</p>;
    if (cards.length === 0) return <QueryEmptyState title={t('modelCards.emptyTitle')} description={t('modelCards.emptyBody')} />;

    const providers = distinctCardValues(cards, card => [card.provider]);
    const domains = distinctCardValues(cards, card => card.domain_strengths.map(strength => normalizeCardDomain(strength.domain)));
    const modalities = distinctCardValues(cards, card => card.modalities);
    const setFilter = (key: keyof ModelCardFilters, value: string) => setFilters(current => ({ ...current, [key]: value }));
    const toggleCompared = (key: string, checked: boolean) => {
        if (!checked) setSelected(compared.filter(item => item !== key));
        else if (!compared.includes(key) && compared.length < MAX_COMPARED_CARDS) setSelected([...compared, key]);
    };
    const filtersActive = JSON.stringify(filters) !== JSON.stringify(EMPTY_CARD_FILTERS);

    return (
        <div className="space-y-4">
            {showBindings && !onChoose && bindingError != null && <QueryErrorState error={bindingError} fallback={t('modelCards.loadFailed')}
                onRetry={() => { void bindingsQuery.refetch(); void rosterQuery.refetch(); }} />}
            {showBindings && !onChoose && !bindingError && !showAgents && <QueryLoadingState message={t('modelCards.loading')} />}
            <form className="grid grid-cols-1 items-end gap-3 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-5" aria-label={t('modelCards.filters')} onSubmit={event => event.preventDefault()}>
                <Select label={t('modelCards.provider')} value={filters.provider} onChange={event => setFilter('provider', event.target.value)}>
                    <option value="">{t('modelCards.any')}</option>
                    {providers.map(value => <option key={value} value={value}>{value}</option>)}
                </Select>
                <Select label={t('modelCards.domain')} value={filters.domain} onChange={event => setFilter('domain', event.target.value)}>
                    <option value="">{t('modelCards.any')}</option>
                    {filters.domain && !domains.includes(filters.domain) && <option value={filters.domain}>{filters.domain}</option>}
                    {domains.map(value => <option key={value} value={value}>{domainTitle(cards, value)}</option>)}
                </Select>
                <Select label={t('modelCards.modality')} value={filters.modality} onChange={event => setFilter('modality', event.target.value)}>
                    <option value="">{t('modelCards.any')}</option>
                    {modalities.map(value => <option key={value} value={value}>{value}</option>)}
                </Select>
                <Input label={t('modelCards.maxInputPrice')} type="number" min="0" step="any" inputMode="decimal" value={filters.maxInputPrice} onChange={event => setFilter('maxInputPrice', event.target.value)} />
                {cardKey == null && <Select label={t('modelCardManagement.state')} value={state} onChange={event => setState(event.target.value as typeof state)}>
                    <option value="">{t('modelCards.any')}</option>
                    <option value="active">{t('modelCardManagement.active')}</option>
                    <option value="retired">{t('modelCards.retired')}</option>
                </Select>}
            </form>
            <div className="flex flex-wrap items-center gap-3">
                {filters.maxInputPrice && <p className="text-xs text-content-secondary">{t('modelCards.maxInputPriceHelp')}</p>}
                <p role="status" className="text-sm text-content-secondary">{t('modelCards.shown', { shown: visible.length, total: cards.length })}</p>
                {filtersActive && <Button type="button" size="sm" variant="ghost" onClick={() => setFilters(EMPTY_CARD_FILTERS)}>{t('modelCards.clearFilters')}</Button>}
                {compared.length > 0 && <Button type="button" size="sm" variant="ghost" onClick={() => setSelected([])}>{t('modelCards.clearComparison')}</Button>}
            </div>

            {comparedCards.length >= 2 && (
                <section className="card space-y-3" aria-label={t('modelCards.comparison')}>
                    <h3 className="font-semibold text-content-primary">{t('modelCards.comparison')}</h3>
                    <ComparisonTable cards={comparedCards} agentsOf={agentsOf} showBindings={showAgents} receivedAt={bindingsQuery.dataUpdatedAt} />
                </section>
            )}
            {comparedCards.length === 1 && <p className="text-sm text-content-secondary">{t('modelCards.pickMore')}</p>}

            {visible.length === 0 ? (
                <QueryEmptyState title={t('modelCards.noMatchTitle')} description={t('modelCards.noMatchBody')} />
            ) : (
                <ul className="grid grid-cols-1 gap-3 lg:grid-cols-2" aria-label={t('modelCards.cards')}>
                    {visible.map(card => {
                        const agents = agentsOf(card);
                        const retired = card.state === 'retired';
                        const isCompared = compared.includes(card.key);
                        return (
                            <li key={card.key} className="card min-w-0 space-y-3" aria-label={card.name}>
                                <div className="flex flex-wrap items-start justify-between gap-2">
                                    <div className="min-w-0 grow basis-36">
                                        <h3 className="wrap-break-word font-semibold text-content-primary">
                                            {onChoose || cardKey === card.key ? card.name : <TeamRecordLink target={{ tab: 'cards', cardKey: card.key }}>{card.name}</TeamRecordLink>}
                                        </h3>
                                        <p className="text-xs text-content-secondary">{card.provider}{card.tier_label ? ` · ${card.tier_label}` : ''}</p>
                                    </div>
                                    {retired && <span className="rounded-full bg-feedback-warning-muted px-2 py-0.5 text-xs font-semibold text-feedback-warning-foreground">{t('modelCards.retired')}</span>}
                                    {!retired && onRetire && <Button type="button" variant="secondary" size="sm" aria-haspopup="dialog"
                                        aria-label={t('modelCardManagement.retireCard', { name: card.name })} onClick={() => onRetire(card)}>
                                        <Archive className="h-4 w-4" aria-hidden="true" />
                                        {t('modelCardManagement.retire')}
                                    </Button>}
                                </div>
                                {!onChoose && card.catalog_keys.length > 0 && <ul className="flex flex-wrap gap-2">
                                    {card.catalog_keys.map(key => <li key={key}><TeamRecordLink target={{ tab: 'models', catalogKey: key }}>{key}</TeamRecordLink></li>)}
                                </ul>}
                                {card.verdict && <p className="text-sm">{card.verdict}</p>}
                                <dl className="grid grid-cols-1 gap-2 text-sm sm:grid-cols-2">
                                    <div><dt className="text-xs text-content-secondary">{t('modelCards.attributes.price')}</dt><dd><PriceBlock card={card} /></dd></div>
                                    <div><dt className="text-xs text-content-secondary">{t('modelCards.attributes.strengths')}</dt><dd><StrengthList card={card} /></dd></div>
                                    <div><dt className="text-xs text-content-secondary">{t('modelCards.attributes.context')}</dt><dd>{card.context_window === null ? t('common.none') : new Intl.NumberFormat(i18n.language).format(card.context_window)}</dd></div>
                                    <div><dt className="text-xs text-content-secondary">{t('modelCards.attributes.modalities')}</dt><dd>{card.modalities.length > 0 ? card.modalities.join(', ') : t('common.none')}</dd></div>
                                    {card.benchmarks.length > 0 && <div className="sm:col-span-2"><dt className="text-xs text-content-secondary">{t('modelCards.attributes.benchmarks')}</dt><dd><BenchmarkList card={card} /></dd></div>}
                                </dl>
                                {showAgents && <div className="space-y-1 border-t border-border-subtle pt-2">
                                    <h4 className="text-xs font-semibold uppercase tracking-wide text-content-secondary">{t('modelCards.agentsHeading')}</h4>
                                    {agents.length === 0 ? (
                                        <p className="text-sm text-content-secondary">{t('modelCards.noAgents')}</p>
                                    ) : (
                                        <ul className="space-y-2">
                                            {agents.map(agent => {
                                                const name = agent.actor ? actorName(agent.actor) : `#${agent.binding.actor_id}`;
                                                return (
                                                    <li key={agent.binding.id} className="flex flex-wrap items-center justify-between gap-2 text-sm">
                                                        <span className="min-w-0 wrap-break-word"><span className="font-medium">{onChoose ? name : <TeamRecordLink target={{ tab: 'members', actorId: agent.binding.actor_id }}>{name}</TeamRecordLink>}</span>{' · '}<Capacity agent={agent} receivedAt={bindingsQuery.dataUpdatedAt} /></span>
                                                        {!onChoose && <TeamRecordLink target={{ tab: 'models', bindingId: agent.binding.id }}>
                                                            {t('teamProfiles.modelBinding')} · {agent.binding.model_catalog
                                                                ? modelName(agent.binding, effort => t(`modelAdministration.effort_${effort}`))
                                                                : agent.binding.model_catalog_key ?? agent.binding.id}
                                                        </TeamRecordLink>}
                                                        {onChoose && (
                                                            <Button type="button" size="sm" variant="secondary" className="max-sm:min-h-11"
                                                                disabled={retired || !agent.chooseable || !agent.actor}
                                                                aria-label={t('modelCards.chooseAction', { model: card.name, agent: name })}
                                                                onClick={() => {
                                                                    const catalogKey = agent.binding.model_catalog_key;
                                                                    if (agent.actor && catalogKey) onChoose({ card, catalogKey, binding: agent.binding, actor: agent.actor });
                                                                }}>
                                                                {t('modelCards.choose')}
                                                            </Button>
                                                        )}
                                                    </li>
                                                );
                                            })}
                                        </ul>
                                    )}
                                    {onChoose && retired && <p className="text-xs text-content-secondary">{t('modelCards.retiredNotChoosable')}</p>}
                                </div>}
                                {cardActions?.(card)}
                                <Checkbox label={t('modelCards.compare')} checked={isCompared}
                                    disabled={!isCompared && compared.length >= MAX_COMPARED_CARDS}
                                    aria-label={t('modelCards.compareAction', { model: card.name })}
                                    onChange={checked => toggleCompared(card.key, checked)} />
                            </li>
                        );
                    })}
                </ul>
            )}
            {compared.length >= MAX_COMPARED_CARDS && <p className="text-xs text-content-secondary">{t('modelCards.compareLimit', { count: MAX_COMPARED_CARDS })}</p>}
            <p className="text-xs text-content-secondary">
                {t('modelCards.adminNote')}{' '}
                <a className="text-action underline" href={`${REPO_BLOB_URL}/docs/model-cards.md`} target="_blank" rel="noreferrer">{t('modelCards.apiReference')}</a>
            </p>
        </div>
    );
};
