import type {
    AgentActorRosterItem,
    AgentModelBinding,
    ModelCard,
    ModelCardPricing,
    SupplierCapacity,
} from '../../types/agent';
import type { Task } from '../../types/task';

export interface ModelCardFilters {
    provider: string;
    domain: string;
    modality: string;
    /** The most a card may charge per million input tokens; empty for no limit. */
    maxInputPrice: string;
}

export const EMPTY_CARD_FILTERS: ModelCardFilters = { provider: '', domain: '', modality: '', maxInputPrice: '' };

const DOMAIN_ALIASES: Record<string, string> = {
    'software engineering': 'coding',
    'classification and extraction': 'extraction',
};

export const normalizeCardDomain = (value: string): string => {
    const domain = value.trim().toLowerCase().replace(/[-_\s]+/g, ' ');
    return DOMAIN_ALIASES[domain] ?? domain;
};

/** A card with no price states none, so a price limit leaves it out rather than treating it as free. */
export const filterCards = (cards: ModelCard[], filters: ModelCardFilters): ModelCard[] => {
    const limit = filters.maxInputPrice.trim() === '' ? null : Number(filters.maxInputPrice);
    return cards.filter(card => {
        if (filters.provider && card.provider !== filters.provider) return false;
        if (filters.domain && !card.domain_strengths.some(strength => normalizeCardDomain(strength.domain) === normalizeCardDomain(filters.domain))) return false;
        if (filters.modality && !card.modalities.includes(filters.modality)) return false;
        if (limit !== null && Number.isFinite(limit)) {
            if (!card.pricing || Number(card.pricing.input_per_million) > limit) return false;
        }
        return true;
    });
};

export const distinctCardValues = (cards: ModelCard[], pick: (card: ModelCard) => string[]) => (
    [...new Set(cards.flatMap(pick))].sort((a, b) => a.localeCompare(b))
);

/** The readable name a card gives a domain key, else the key itself. */
export const domainTitle = (cards: ModelCard[], domain: string): string => {
    for (const card of cards) {
        const strength = card.domain_strengths.find(strength => normalizeCardDomain(strength.domain) === domain);
        if (strength) return strength.title || strength.domain;
    }
    return domain;
};

const CAPABILITY_DOMAINS: Record<string, string> = { code: 'coding', test: 'coding', review: 'review', docs: 'writing', research: 'research', data: 'extraction' };

/** The domain a task asks for: an explicit `domain:` label, else the one its capability label implies. */
export const taskCardDomain = (task: Pick<Task, 'tags'>): string => {
    const tags = task.tags?.map(tag => tag.trim().toLowerCase()) ?? [];
    const explicit = tags.find(tag => tag.startsWith('domain:'));
    if (explicit) return normalizeCardDomain(explicit.slice('domain:'.length));
    return tags.map(tag => tag.startsWith('cap:') ? CAPABILITY_DOMAINS[tag.slice('cap:'.length)] : undefined).find(Boolean) ?? '';
};

export interface CardAgent {
    binding: AgentModelBinding;
    actor: AgentActorRosterItem | null;
    capacity: SupplierCapacity | null;
    /** The binding can take the work now: it and its agent are enabled and the binding is selectable. */
    chooseable: boolean;
}

/** The agents bound to the routing entries a card describes, with what each can still take. */
export const cardAgents = (card: ModelCard, bindings: AgentModelBinding[], actors: AgentActorRosterItem[]): CardAgent[] => (
    bindings
        .filter(binding => binding.enabled && binding.model_catalog_key !== null && card.catalog_keys.includes(binding.model_catalog_key))
        .map(binding => {
            const actor = actors.find(item => item.id === binding.actor_id) ?? null;
            return {
                binding,
                actor,
                capacity: binding.capacity ?? null,
                chooseable: binding.enabled && binding.selectable && actor !== null && actor.enabled,
            };
        })
        .filter(({ actor }) => !actor?.directory_archived)
);

const toNumber = (value: string | number | null | undefined) => {
    if (value === null || value === undefined) return null;
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
};

/** Hours and percent are all a planning reader may see of capacity; money amounts are never read here. */
export const capacityFigures = (capacity: SupplierCapacity | null) => {
    if (!capacity) return { status: 'unknown' as const, hours: null, percent: null };
    const window = capacity.windows?.find(item => item.key === capacity.binding_window) ?? null;
    return { status: capacity.status, hours: toNumber(capacity.available_hours), percent: toNumber(window?.remaining_percent) };
};

export const formatPrice = (value: string, pricing: Pick<ModelCardPricing, 'currency'>, language?: string) => {
    const amount = Number(value);
    const text = Number.isFinite(amount)
        ? new Intl.NumberFormat(language, { maximumFractionDigits: 4 }).format(amount)
        : value;
    return `${pricing.currency} ${text}`;
};

/** Today's date in the viewer's own calendar, as YYYY-MM-DD. */
export const localIsoDate = (now: Date = new Date()) =>
    `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;

/** Whether the price's last day is before today: runs started now are not charged at it. */
export const isPriceExpired = (pricing: Pick<ModelCardPricing, 'effective_until'>, today: string = localIsoDate()) =>
    Boolean(pricing.effective_until && pricing.effective_until < today);
