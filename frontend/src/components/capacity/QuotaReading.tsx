import clsx from 'clsx';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useQuotaReadingClock } from '../../features/quotaReading';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { useScopeLink } from '../../features/scope/useScopeLink';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useAgentAdminSession } from '../../hooks/useAdminView';
import type { QuotaObservation } from '../../types/supplierQuota';
import { ageParts, formatReadingTime } from '../team/quotaAdminModel';

/** The next actions a person with admin authority or a worker carries out, and those the command serves. */
const COMMAND_ACTIONS = new Set(['report_reading', 'wait_for_reset', 'wait_for_session']);
const COST_REASONS = new Set(['supplier_cost_limit_reached', 'agent_cost_allocation_reached']);

interface Props {
    /** The server's answer. A missing one means that nothing is known, never that the reading is current. */
    observation: QuotaObservation | null | undefined;
    /** When the answer holding it arrived, so that its age can grow. */
    receivedAt: number;
    /** Whom or what the reading is about. */
    subject: string;
    accountId?: number | null;
    /** One line, where the screen has no room for the waiting decision. */
    compact?: boolean;
    /** One line while nothing is held, for lists that would repeat the same words. A state that holds work, is
     *  not known or has run out stays in full. */
    brief?: boolean;
    /** The Quotas page needs no link to itself. */
    onQuotas?: boolean;
}

/**
 * How far the recorded supplier reading can be trusted: its state, age and confidence, the time it runs out
 * or resets, what waits for it and who acts next. It words the server's answer and changes nothing.
 */
export const QuotaReading = ({ observation, receivedAt, subject, accountId, compact = false, brief = false, onQuotas = false }: Props) => {
    const { t, i18n } = useTranslation();
    const scopeLink = useScopeLink();
    const { hasAdminAccess } = useAdminAccess();
    const agentSession = useAgentAdminSession();
    const { readOnly } = useReadOnly();
    // Only such a reader gets a link or a command: the others are told whom to ask.
    const mayRecord = hasAdminAccess && agentSession === null && !readOnly;
    const { ended, age } = useQuotaReadingClock(observation, receivedAt);
    const text = (key: string, values?: Record<string, unknown>) => t(`quotaAdmin.reading.${key}`, values ?? {});
    const at = (value: string) => formatReadingTime(value, i18n.language);

    const state = observation?.state ?? 'unknown';
    const booked = observation?.confidence === 'booked';
    const kind = !observation ? 'unknown' : ended ? 'ended' : state === 'current' && booked ? 'booked' : state;
    const holds = kind !== 'current' && kind !== 'booked' && kind !== 'not_applicable';
    const stateClass = holds ? 'text-feedback-warning-foreground' : 'text-content-primary';

    const parts = age === null ? null : ageParts(age);
    const read = parts && observation?.observed_at
        ? { age: t(`quotaAdmin.age.${parts.unit}`, { count: parts.count }), at: observation.observed_at } : null;
    const end = observation?.expires_at
        && (state === 'current' || state === 'expired' || state === 'paused' || state === 'exhausted')
        ? { label: text(`end.${state}`), at: observation.expires_at } : null;
    const reset = observation?.resets_at && !(state === 'exhausted' && observation.resets_at === observation.expires_at)
        ? { label: text(booked ? 'totalResets' : observation.confidence === 'assumed' ? 'assumedReset' : 'resets'), at: observation.resets_at }
        : null;
    const time = (item: { label: string; at: string }) => <>{item.label} <time dateTime={item.at}>{at(item.at)}</time></>;

    if (compact || (brief && !holds)) {
        const shown = state === 'paused' || state === 'exhausted' ? end ?? reset : reset;
        // A span, because one line also goes inside a sentence of a card.
        return <span role="group" aria-label={text('about', { subject })} aria-live="off" data-quota-reading={kind}
            className="block min-w-0 wrap-break-word text-xs text-content-secondary">
            <span className={clsx('font-semibold', stateClass)}>{text(`state.${kind}`)}</span>
            {read && <>{' · '}<time dateTime={read.at} title={at(read.at)}>{read.age}</time></>}
            {shown && <>{' · '}{time(shown)}</>}
        </span>;
    }

    const reason = observation?.reason ?? '';
    const reasonText = t([`quotaAdmin.reading.reason.${reason}`, 'quotaAdmin.reading.reason.other'], { reason });
    const until = observation?.expires_at ? at(observation.expires_at) : null;
    const waits = (() => {
        if (kind === 'expired' || kind === 'reset') return text('waits.newReading');
        if (kind === 'unavailable') return `${reasonText} ${text('waits.work')}`;
        if (kind === 'not_applicable') return reasonText;
        if (kind === 'paused') return until ? text('waits.paused', { at: until }) : text('waits.work');
        if (kind === 'exhausted') {
            if (reason === 'quota_reserved_by_open_work') return text('waits.reserved');
            if (COST_REASONS.has(reason)) return text('waits.costLimit');
            return until ? text('waits.untilReset', { at: until }) : text('waits.work');
        }
        return text(`waits.${kind}`);
    })();
    // A used-up window says its time in the sentence below, so the line above would only repeat it.
    const timeSaidBelow = kind === 'exhausted' && until !== null && waits === text('waits.untilReset', { at: until });
    // A current reading names the way to record a newer figure; a state that holds work names its next step.
    const action = kind === 'current' ? 'current'
        : observation && !ended && observation.next_action !== 'none' ? observation.next_action : null;
    const next = action && text(`${mayRecord ? 'next' : 'ask'}.${action}`);
    const command = mayRecord && action !== null && (action === 'current' || COMMAND_ACTIONS.has(action));

    return <div role="group" aria-label={text('about', { subject })} aria-live="off" data-quota-reading={kind}
        className="min-w-0 space-y-0.5 wrap-break-word text-xs text-content-secondary">
        <p>
            <span className={clsx('font-semibold', stateClass)}>{text(`state.${kind}`)}</span>
            {observation && observation.confidence !== 'none' && <>{' · '}{text(`confidence.${observation.confidence}`)}</>}
        </p>
        {read && <p>{text('read', { age: read.age })} <time dateTime={read.at}>{at(read.at)}</time></p>}
        {end && !timeSaidBelow && <p>{time(end)}</p>}
        {reset && <p>{time(reset)}</p>}
        <p className={clsx(holds && 'text-content-primary')}>{waits}</p>
        {next && <p>{next}</p>}
        {/* The flag stays whole when a narrow screen wraps the command. */}
        {command && <p><code>workchord-iteration quota-check <span className="whitespace-nowrap">--report</span></code></p>}
        {mayRecord && !onQuotas && action && action !== 'wait_for_session' && <Link className="inline-block text-action underline"
            to={scopeLink(accountId ? `/team?tab=quotas&accountId=${accountId}` : '/team?tab=quotas')}>
            {text('openQuotas')}
        </Link>}
    </div>;
};
