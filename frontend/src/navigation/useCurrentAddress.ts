import { useCallback, useContext, useMemo } from 'react';
import {
    UNSAFE_DataRouterContext,
    UNSAFE_NavigationContext,
    useHref,
    useLocation,
    useNavigate,
    type Location,
    type NavigateOptions,
} from 'react-router-dom';

/** Reads the location the router holds now, which can be newer than the one that is rendered. */
const useReadLocation = (): (() => Location) => {
    const dataRouter = useContext(UNSAFE_DataRouterContext);
    const { navigator } = useContext(UNSAFE_NavigationContext);
    // Without a data router the navigator is the history itself, which knows its location.
    return useCallback(() => (dataRouter
        ? dataRouter.router.state.location
        : (navigator as unknown as { location: Location }).location), [dataRouter, navigator]);
};

/**
 * The address of the page this component is shown on. The router shows a new address in a transition, so
 * an effect, an animation frame or an answer that arrives first still sees the address before it, and a
 * change built from that older address undoes the newer one.
 *
 * `read` gives the address as it is now. `left` says that the router already holds another page: the
 * address it holds is then that page's, `read` gives the one still shown, and what this page does on its
 * own (not by a person's command) must change nothing.
 */
export const usePageAddress = () => {
    const readLocation = useReadLocation();
    const shown = useLocation();
    const shownPath = useHref(shown.pathname);
    return useMemo(() => {
        // useHref writes a doubled slash once, so the held path is compared in the same form.
        const left = () => readLocation().pathname.replace(/\/{2,}/g, '/') !== shownPath;
        return { left, read: () => (left() ? shown : readLocation()) };
    }, [readLocation, shown, shownPath]);
};

/**
 * Changes parameters of the current page's address. `change` gets the parameters the address has at
 * this moment, so changes made at the same moment all stay, in any order. A decision that depends on
 * the address belongs inside `change` for the same reason.
 */
export const useChangeSearchParams = () => {
    const navigate = useNavigate();
    const page = usePageAddress();
    return useCallback((change: (next: URLSearchParams) => void, options?: NavigateOptions) => {
        const next = new URLSearchParams(page.read().search);
        change(next);
        navigate(`?${next}`, options);
    }, [navigate, page]);
};
