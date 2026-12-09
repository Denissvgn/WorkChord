import clsx from 'clsx';

/**
 * Says, next to a disabled button, what would enable it. Renders nothing when there is no reason.
 * Give it an `id` when a control names it as its description (`aria-describedby`).
 */
export const DisabledReason = ({ reason, className, id }: { reason?: string | null | false; className?: string; id?: string }) => (
    reason ? <p id={id} className={clsx('text-xs text-content-secondary', className)}>{reason}</p> : null
);
