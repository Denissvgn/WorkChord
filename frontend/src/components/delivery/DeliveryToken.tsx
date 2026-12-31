import clsx from 'clsx';
import { useTranslation } from 'react-i18next';
import { deliveryLineOf, speaksForRunsOnly } from '../../features/deliveryProgress';
import type { DeliveryLine } from '../../features/deliveryProgress';
import { DELIVERY_STATE_LABEL_KEY, deliveryStateOf } from '../../features/deliveryState';
import type { Task } from '../../types/task';
import { isStoppedState, stateOf } from '../../utils/taskState';
import { deliveryLineParts, deliveryLineText, localTime, shortEnvironment } from './deliveryWords';

const isProblem = ({ position, note }: DeliveryLine) => note?.word === 'notPassed'
    || position === 'deploymentFailed' || position === 'rolledBack' || position === 'replaced';

/**
 * Where a task's delivery stands, in one line beside its state chip. `reviewHidden` says that the chip names
 * something else, such as a blocker, so the line starts with the review state: neither hides the other.
 */
export const DeliveryToken = ({ task, reviewHidden = false, wraps = false, className }: {
    task: Task; reviewHidden?: boolean; wraps?: boolean; className?: string;
}) => {
    const { t, i18n } = useTranslation();
    const line = isStoppedState(stateOf(task)) ? null : deliveryLineOf(task.status, task.delivery_evidence);
    if (!line) return null;
    const review = reviewHidden ? deliveryStateOf(task) : null;
    const prefix = review ? `${t(DELIVERY_STATE_LABEL_KEY[review])} · ` : '';
    const evidence = task.delivery_evidence!;
    const activity = localTime(evidence.last_activity_at, i18n.language);
    const [position, note] = deliveryLineParts(t, line, line.environment && shortEnvironment(line.environment));
    const noteKept = line.note?.word === 'notPassed';
    const name = [
        t('deliveryProgress.tokenName', { line: `${prefix}${deliveryLineText(t, line)}`, owner: t(`deliveryProgress.owner.${evidence.next_owner}`) }),
        activity && t('deliveryProgress.tokenActivity', { time: activity }),
        line.note?.checks === 'afterMerge' && speaksForRunsOnly(line.note.word) && t('deliveryProgress.runsOnly'),
    ].filter(Boolean).join(' ');
    return (
        <span data-delivery-line={line.position} data-delivery-note={line.note?.word} title={name}
            // In a task row it is one small line; in the task's header it wraps.
            className={clsx(wraps ? 'min-w-0 wrap-anywhere box-decoration-clone rounded px-1.5 py-0.5 text-xs leading-5'
                : 'inline-block max-w-full whitespace-nowrap rounded px-1 align-top text-wc-micro leading-3.5', isProblem(line) ? 'bg-feedback-danger-muted text-feedback-danger-foreground'
                    : 'bg-surface-subtle text-content-secondary', className)}>
            {/* Where one line is too narrow, the segment that names a failure stays whole and the other one is cut:
                a note about failed checks, else the position. A grid can be as narrow as the kept one. */}
            <span aria-hidden="true" className={wraps ? undefined : clsx('grid', noteKept
                ? 'grid-cols-[minmax(0,max-content)_auto]' : 'grid-cols-[auto_minmax(0,max-content)]')}>
                <span className={wraps ? undefined : noteKept ? 'truncate' : 'whitespace-nowrap'}>{`${prefix}${position}`}</span>
                {note && <span className={wraps ? undefined : noteKept ? 'whitespace-pre' : 'truncate whitespace-pre'}>{` · ${note}`}</span>}
            </span>
            <span className="sr-only">{name}</span>
        </span>
    );
};
