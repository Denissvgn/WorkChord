import { useCallback, useLayoutEffect, useRef, type RefObject } from 'react';

interface Lookup {
    data: unknown;
    errorUpdateCount: number;
    fetchStatus: string;
    refetch: (options: { cancelRefetch: boolean }) => unknown;
}

/**
 * A lookup with no data and at least one read that ended in failure. It stays failed while it is read
 * again or waits for the network, when the query client has already cleared its error.
 */
export const lookupFailed = (lookup: Pick<Lookup, 'data' | 'errorUpdateCount'>) => (
    lookup.data === undefined && lookup.errorUpdateCount > 0
);

/** The Retry of a notice: it reads every failed lookup and leaves a read under way alone. */
export const retryOf = (lookups: Lookup[]) => {
    const failed = lookups.filter(lookupFailed);
    return {
        isRetrying: failed.some(lookup => lookup.fetchStatus !== 'idle'),
        onRetry: () => failed.forEach(lookup => void lookup.refetch({ cancelRefetch: false })),
    };
};

/**
 * Gives the focus to `target` after a notice has left while the focus was in it. The returned callback
 * is the notice's `onLeaveWithFocus`; the focus moves once the whole change is on the page.
 */
export const useFocusWhenRemoved = (target: RefObject<HTMLElement | null>) => {
    const pending = useRef(false);
    useLayoutEffect(() => {
        if (!pending.current) return;
        pending.current = false;
        target.current?.focus({ preventScroll: true });
    });
    return useCallback(() => { pending.current = true; }, []);
};
