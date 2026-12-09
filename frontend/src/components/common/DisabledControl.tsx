import { useId } from 'react';
import type { ReactNode } from 'react';
import clsx from 'clsx';
import { DisabledReason } from './DisabledReason';

/** What `DisabledControl` hands its control to spread onto the element that takes input. */
export interface DisabledControlProps {
    disabled: boolean;
    /** The reason as a tooltip; set only while a reason disables the control. */
    title?: string;
    /** Points at the reason; merge it with the control's own description when it has one. */
    'aria-describedby'?: string;
}

/**
 * Wraps one control that a stated reason can make unavailable, such as a read-only session
 * (`useReadOnly().reason`). Without a reason the control renders exactly as it would alone, disabled
 * only when `disabled` says so. With a reason it is disabled, the reason is its tooltip and its
 * accessible description, and the wrapper carries the tooltip too, because a disabled control gets
 * no pointer events. `showReason` also writes the reason under the control with `DisabledReason`.
 *
 * ```tsx
 * <DisabledControl reason={readOnly.reason}>
 *     {props => <Button {...props} onClick={save}>Save</Button>}
 * </DisabledControl>
 * ```
 */
export const DisabledControl = ({ reason, disabled = false, showReason = false, className, children }: {
    reason?: string | null;
    /** Disabled for a cause that needs no stated reason here, such as a save in flight. */
    disabled?: boolean;
    showReason?: boolean;
    /** Classes for the wrapper, which is drawn only while a reason applies. */
    className?: string;
    children: (props: DisabledControlProps) => ReactNode;
}) => {
    const reasonId = useId();
    if (!reason) return <>{children({ disabled })}</>;
    const control = children({ disabled: true, title: reason, 'aria-describedby': reasonId });
    return showReason ? (
        <div data-disabled-reason="" className={clsx('inline-flex flex-col items-start gap-1', className)} title={reason}>
            {control}
            <DisabledReason id={reasonId} reason={reason} />
        </div>
    ) : (
        <span data-disabled-reason="" className={clsx('inline-flex', className)} title={reason}>
            {control}
            <span id={reasonId} className="sr-only">{reason}</span>
        </span>
    );
};
