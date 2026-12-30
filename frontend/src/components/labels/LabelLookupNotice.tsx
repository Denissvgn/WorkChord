import { useLayoutEffect, useRef, type ComponentProps } from 'react';
import { QueryErrorState } from '../feedback/QueryState';

type LabelLookupNoticeProps = ComponentProps<typeof QueryErrorState> & {
    /** Called while the notice leaves with the focus in it, so that its owner can place the focus. */
    onLeaveWithFocus: () => void;
};

/** A failed label lookup: the shared error state, whose Retry stays in place and focused while it reads. */
export const LabelLookupNotice = ({ onLeaveWithFocus, ...state }: LabelLookupNoticeProps) => {
    const box = useRef<HTMLDivElement>(null);
    useLayoutEffect(() => {
        const node = box.current;
        // Runs while the notice is still on the page.
        return () => { if (node?.contains(document.activeElement)) onLeaveWithFocus(); };
    }, [onLeaveWithFocus]);
    return <div ref={box}><QueryErrorState keepRetryFocus {...state} /></div>;
};
