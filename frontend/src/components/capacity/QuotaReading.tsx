import clsx from 'clsx';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { readingRule, useQuotaReadingClock } from '../../features/quotaReading';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { useScopeLink } from '../../features/scope/useScopeLink';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import type { QuotaObservation } from '../../types/supplierQuota';
import { ageParts, formatReadingTime } from '../team/quotaAdminModel';

/** The next actions a person with admin authority or a worker carries out, and those the command serves. */
const COMMAND_ACTIONS = new Set(['report_reading', 'wait_for_reset', 'wait_for_session']);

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
    const { readOnly } = useReadOnly();
    // Only such a reader gets a link or a command: the others are told whom to ask. A read-only session,
    // an agent's browser session included, may not record.
    const mayRecord = hasAdminAccess && !readOnly;
    const { ended, age } = useQuotaReadingClock(observation, receivedAt);
    const text = (key: string, values?: Record<string, unknown>) => t(`quotaAdmin.reading.${key}`, values ?? {});
    const at = (value: string) => formatReadingTime(value, i18n.language);

    const state = observation?.state ?? 'unknown';
    const booked = observation?.confidence === 'booked';
    // The window has not reset here. The agent's own session limit is over, and no new reading of it or entry of an admin has followed.
    const sessionEnded = state === 'reset' && observation?.reason === 'session_limited';
    const kind = !observation ? 'unknown' : ended ? 'ended' : sessionEnded ? 'sessionEnded'
        : state === 'current' && booked ? 'booked' : state;
    const holds = kind !== 'current' && kind !== 'booked' && kind !== 'not_applicable';
    const stateClass = holds ? 'text-feedback-warning-foreground' : 'text-content-primary';

    const parts = age === null ? null : ageParts(age);
    const read = parts && observation?.observed_at
        ? { age: t(`quotaAdmin.age.${parts.unit}`, { count: parts.count }), at: observation.observed_at } : null;
    // Only the rule of the state and reason says what a time means; without one no time is shown.
    const rule = observation ? readingRule(observation) : null;
    const expires = rule ? observation?.expires_at ?? null : null;
    // The end of a hold is not promised any more once it has passed on the open page.
    const holdEnd = !ended && (rule === 'usedUp' || rule === 'earlierHold' || rule === 'session') ? expires : null;
    // Work does not go on by itself when these holds end, except booked cost after a session limit.
    const after = rule === 'usedUp' ? 'thenNewReading'
        : rule === 'earlierHold' ? 'thenValidReading'
            : rule === 'session' && !booked ? 'thenReportOrEntry' : null;
    const end = expires && rule === 'validity' ? { label: text(`end.${state}`), at: expires }
        : holdEnd && rule === 'session' ? { label: text('end.paused'), at: holdEnd } : null;
    // A used-up window is held until its reset, which the hold's own words name.
    const reset = rule && observation?.resets_at && !(rule === 'usedUp' && expires)
        ? { label: text(booked ? 'totalResets' : observation.confidence === 'assumed' ? 'assumedReset' : 'resets'), at: observation.resets_at }
        : null;
    const time = (item: { label: string; at: string }) => <>{item.label} <time dateTime={item.at}>{at(item.at)}</time></>;

    if (compact || (brief && !holds)) {
        const third = holdEnd
            ? <>{time({ label: text(rule === 'session' ? 'end.paused' : 'end.exhausted'), at: holdEnd })}{after && text(`line.${after}`)}</>
            : !ended && rule === 'reserved' ? text('line.newReading')
                // A hold that cannot be read is said without a time.
                : !ended && !rule && (state === 'paused' || state === 'exhausted') ? text('line.onHold')
                    : reset && time(reset);
        // A span, because one line also goes inside a sentence of a card.
        return <span role="group" aria-label={text('about', { subject })} aria-live="off" data-quota-reading={kind}
            className="block min-w-0 wrap-break-word text-xs text-content-secondary">
            <span className={clsx('font-semibold', stateClass)}>{text(`state.${kind}`)}</span>
            {read && <>{' · '}<time dateTime={read.at} title={at(read.at)}>{read.age}</time></>}
            {third && <>{' · '}{third}</>}
        </span>;
    }

    const reason = observation?.reason ?? '';
    const reasonText = t([`quotaAdmin.reading.reason.${reason}`, 'quotaAdmin.reading.reason.other'], { reason });
    const waits = (() => {
        if (kind === 'expired' || kind === 'reset') return text('waits.newReading');
        if (kind === 'unavailable') return `${reasonText} ${text('waits.work')}`;
        if (kind === 'not_applicable') return reasonText;
        if (kind === 'paused' || kind === 'exhausted') {
            if (rule === 'reserved') return text('waits.reserved');
            if (rule === 'costLimit') return text('waits.costLimit');
            if (!holdEnd) return text('waits.work');
            const values = { at: at(holdEnd) };
            if (rule === 'session') return text(booked ? 'waits.pausedBooked' : 'waits.paused', values);
            return text(rule === 'earlierHold' ? 'waits.untilOldReset' : 'waits.untilReset', values);
        }
        return text(`waits.${kind}`);
    })();
    // A current reading names the way to record a newer figure; a state that holds work names its next step.
    const action = kind === 'current' ? 'current'
        : observation && !ended && observation.next_action !== 'none' ? observation.next_action : null;
    // A hold that no reading lifts asks for no reading.
    const early = rule === 'earlierHold';
    const next = action && text(`${mayRecord ? 'next' : 'ask'}.${early && action === 'wait_for_reset' ? 'wait_for_hold' : action}`);
    const command = mayRecord && !early && action !== null && (action === 'current' || COMMAND_ACTIONS.has(action));

    return <div role="group" aria-label={text('about', { subject })} aria-live="off" data-quota-reading={kind}
        className="min-w-0 space-y-0.5 wrap-break-word text-xs text-content-secondary">
        <p>
            <span className={clsx('font-semibold', stateClass)}>{text(`state.${kind}`)}</span>
            {observation && observation.confidence !== 'none' && <>{' · '}{text(`confidence.${observation.confidence}`)}</>}
        </p>
        {read && <p>{text('read', { age: read.age })} <time dateTime={read.at}>{at(read.at)}</time></p>}
        {end && <p>{time(end)}</p>}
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
