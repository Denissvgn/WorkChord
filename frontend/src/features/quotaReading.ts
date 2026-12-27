import { useEffect, useState } from 'react';
import { useQueryClient, type QueryClient, type InvalidateOptions } from '@tanstack/react-query';
import type { QuotaObservation } from '../types/supplierQuota';

/** Every query whose answer carries a recorded supplier reading. */
const READING_QUERY_KEYS = [
    ['supplier-accounts'], ['supplier-capacity'], ['profile-capacity'], ['agent-model-bindings'],
    ['tasks', 'model-choice'], ['planning-navigation-summary'],
];

export const refreshQuotaReadings = (client: QueryClient, options?: InvalidateOptions) => Promise.all(
    READING_QUERY_KEYS.map(queryKey => client.invalidateQueries({ queryKey }, options)),
);

/**
 * What holds the work of an observation and what its times mean, by the server's state and reason. The
 * server's `expires_at` ends the state, which is not always the end of the hold: only `usedUp`,
 * `earlierHold` and `session` may show it as that. A pair that is not listed here names no time.
 */
export type ReadingRule = 'validity' | 'usedUp' | 'earlierHold' | 'reserved' | 'costLimit' | 'session' | 'noEnd';

const RULES: Readonly<Partial<Record<string, ReadingRule>>> = {
    'current/newer_reading_unknown': 'validity',
    'current/': 'validity',
    'expired/quota_reading_expired': 'validity',
    'reset/quota_window_reset': 'noEnd',
    'reset/session_limited': 'noEnd',
    'unavailable/quota_not_measured': 'noEnd',
    'unavailable/supplier_account_disabled': 'noEnd',
    'unavailable/supplier_account_not_set': 'noEnd',
    'unavailable/supplier_account_unlinked': 'noEnd',
    'unavailable/supplier_account_ambiguous': 'noEnd',
    'unavailable/window_not_applicable': 'noEnd',
    'unavailable/model_binding_missing': 'noEnd',
    'unavailable/quota_local_approval_required': 'noEnd',
    'unavailable/agent_cost_allocation_missing': 'noEnd',
    'exhausted/supplier_quota_exhausted': 'usedUp',
    'exhausted/quota_reserved_by_open_work': 'reserved',
    'exhausted/supplier_cost_limit_reached': 'costLimit',
    'exhausted/agent_cost_allocation_reached': 'costLimit',
    'paused/session_limited': 'session',
    'not_applicable/free_local': 'noEnd',
    'not_applicable/local_model': 'noEnd',
    'restricted/': 'noEnd',
};

export const readingRule = (observation: QuotaObservation): ReadingRule | null => {
    const rule = RULES[`${observation.state}/${observation.reason ?? ''}`] ?? null;
    // A used-up window is held until its own reset. A hold that ends before that reset is left over from a window
    // that an early reset closed, and no reading lifts it.
    if (rule === 'usedUp' && observation.expires_at
        && Date.parse(observation.expires_at) !== Date.parse(observation.resets_at ?? '')) return 'earlierHold';
    return rule;
};

/** A state that ends at a known time, as the server describes it. */
const endOf = (observation: QuotaObservation) => {
    if (observation.state !== 'current' && observation.state !== 'paused' && observation.state !== 'exhausted') return null;
    // Booked cost has no reading that expires; its total starts again with the next period.
    return observation.expires_at ?? (observation.confidence === 'booked' ? observation.resets_at : null);
};

/**
 * When, on this device's clock, the server's answer stops holding. The time left is counted from the
 * server's own clock at the answer (`observed_at` plus `age_seconds`), so a wrong device clock does not
 * move it. Without a reading time the device clock is the only one there is.
 */
export const readingDeadline = (observation: QuotaObservation, receivedAt: number): number | null => {
    const end = Date.parse(endOf(observation) ?? '');
    if (Number.isNaN(end)) return null;
    const observed = Date.parse(observation.observed_at ?? '');
    const serverAtAnswer = Number.isNaN(observed) || observation.age_seconds === null
        ? receivedAt : observed + observation.age_seconds * 1000;
    return receivedAt + (end - serverAtAnswer);
};

/** The readings this page already asked about again, so that each is asked about once. */
const asked = new WeakMap<QueryClient, Set<string>>();

const askAgainOnce = (client: QueryClient, observation: QuotaObservation) => {
    const reading = [observation.window_key, observation.revision, observation.observed_at,
        observation.state, endOf(observation)].join('|');
    const seen = asked.get(client) ?? new Set<string>();
    asked.set(client, seen);
    if (seen.has(reading)) return;
    seen.add(reading);
    // A request already under way is left to finish: several rows and readings share it.
    const ask = () => { void refreshQuotaReadings(client, { cancelRefetch: false }); };
    if (document.visibilityState !== 'hidden') {
        ask();
        return;
    }
    const onVisible = () => {
        if (document.visibilityState === 'hidden') return;
        document.removeEventListener('visibilitychange', onVisible);
        ask();
    };
    document.addEventListener('visibilitychange', onVisible);
};

/** How often a shown age is worked out again. It reads nothing from the server. */
const TICK_MS = 30_000;

/**
 * The age of a reading as it grows on the open page, and whether the answer has run out since it arrived.
 * An answer that ran out is asked about once; until the server says otherwise it is not current.
 */
export const useQuotaReadingClock = (observation: QuotaObservation | null | undefined, receivedAt: number) => {
    const client = useQueryClient();
    const [tick, setTick] = useState(() => Date.now());
    const deadline = observation ? readingDeadline(observation, receivedAt) : null;
    useEffect(() => {
        const read = () => setTick(Date.now());
        const ages = setInterval(read, TICK_MS);
        // The moment the answer runs out is shown on time, not at the next tick.
        const left = deadline === null ? 0 : deadline - Date.now();
        const end = left > 0 && left < 2 ** 31 ? setTimeout(read, left) : undefined;
        return () => {
            clearInterval(ages);
            clearTimeout(end);
        };
    }, [deadline]);
    const now = Math.max(tick, receivedAt);
    const ended = deadline !== null && now >= deadline;
    useEffect(() => {
        if (ended && observation) askAgainOnce(client, observation);
    }, [client, ended, observation]);
    const age = observation?.age_seconds == null ? null : observation.age_seconds + (now - receivedAt) / 1000;
    return { ended, age };
};
