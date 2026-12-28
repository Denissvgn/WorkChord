import { useEffect, useRef } from 'react';

/**
 * The view the page last asked the address for, which the address follows a moment later.
 *
 * Back or Forward can return to the view the page has just given up before the page was ever drawn without it. The
 * router then shows no change, so `returned` is called to name that view again. It is not called for an address
 * without a view, for another view (its arrival names it), or for a view the page has not given up.
 */
export const useViewAddress = (raw: string | null, returned: (view: string) => void) => {
    const askedRef = useRef(raw);
    const drawnRef = useRef(raw);
    useEffect(() => {
        askedRef.current = raw;
        drawnRef.current = raw;
    }, [raw]);
    useEffect(() => {
        const popped = () => {
            const view = new URLSearchParams(window.location.search).get('view');
            if (view === null || view !== drawnRef.current || view === askedRef.current) return;
            askedRef.current = view;
            returned(view);
        };
        window.addEventListener('popstate', popped);
        return () => window.removeEventListener('popstate', popped);
    }, [returned]);
    return askedRef;
};
