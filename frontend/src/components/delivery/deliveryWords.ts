import type { TFunction } from 'i18next';
import { deliveryLineOf } from '../../features/deliveryProgress';
import type { DeliveryLine } from '../../features/deliveryProgress';
import type { Task } from '../../types/task';
import { isStoppedState, stateOf } from '../../utils/taskState';

/** Whether a task's row has a delivery line: submitted work, not stopped, with something to say. */
export const hasDeliveryLine = (task: Task) => !isStoppedState(stateOf(task)) && deliveryLineOf(task.status, task.delivery_evidence) !== null;

/** Longer environment names are cut on screen; the full name stays in the accessible name and the tooltip. */
const ENVIRONMENT_SHOWN = 16;

export const shortEnvironment = (name: string) => (name.length > ENVIRONMENT_SHOWN ? `${name.slice(0, ENVIRONMENT_SHOWN - 1)}…` : name);

/** The line's two segments, the position and the note if there is one; `environment` is how the environment is written. */
export const deliveryLineParts = (t: TFunction, line: DeliveryLine, environment = line.environment): [string, string | null] => [
    `${t(`deliveryProgress.position.${line.position}`, { environment })}${line.more > 0 ? ` +${line.more}` : ''}`,
    line.note ? t(`deliveryProgress.note.${line.note.checks}.${line.note.word}`) : null,
];

export const deliveryLineText = (t: TFunction, line: DeliveryLine) => deliveryLineParts(t, line).filter(Boolean).join(' · ');

/** Days, hours and minutes of a measured time; an unknown one stays unknown. */
export const durationText = (t: TFunction, seconds: number | null | undefined) => {
    if (seconds === null || seconds === undefined) return '—';
    if (seconds < 60) return t('deliveryProgress.duration.seconds', { seconds });
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return t('deliveryProgress.duration.minutes', { minutes });
    const hours = Math.floor(minutes / 60);
    return hours < 24 ? t('deliveryProgress.duration.hours', { hours, minutes: minutes % 60 })
        : t('deliveryProgress.duration.days', { days: Math.floor(hours / 24), hours: hours % 24 });
};

/** A time in the reader's own zone, which it names, so it reads unambiguously next to UTC times elsewhere. */
export const localTime = (value: string | null | undefined, language: string) => {
    const date = value ? new Date(value) : null;
    if (!date || Number.isNaN(date.valueOf())) return null;
    return new Intl.DateTimeFormat(language, {
        day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZoneName: 'short',
    }).format(date);
};
