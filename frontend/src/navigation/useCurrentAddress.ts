import { useCallback, useContext } from 'react';
import {
    UNSAFE_DataRouterContext,
    UNSAFE_NavigationContext,
    useNavigate,
    type Location,
    type NavigateOptions,
} from 'react-router-dom';

/**
 * Reads the location the router holds now. The one a component renders with can be older: the router
 * shows a new address in a transition, so an effect, an animation frame or an answer that arrives first
 * still sees the address before it. A change built from that older address undoes the newer one.
 */
export const useReadLocation = (): (() => Location) => {
    const dataRouter = useContext(UNSAFE_DataRouterContext);
    const { navigator } = useContext(UNSAFE_NavigationContext);
    // Without a data router the navigator is the history itself, which knows its location.
    return useCallback(() => (dataRouter
        ? dataRouter.router.state.location
        : (navigator as unknown as { location: Location }).location), [dataRouter, navigator]);
};

/**
 * Changes parameters of the current page's address. `change` gets the parameters the address has at
 * this moment, so changes made at the same moment all stay, in any order. A decision that depends on
 * the address belongs inside `change` for the same reason.
 */
export const useChangeSearchParams = () => {
    const navigate = useNavigate();
    const readLocation = useReadLocation();
    return useCallback((change: (next: URLSearchParams) => void, options?: NavigateOptions) => {
        const next = new URLSearchParams(readLocation().search);
        change(next);
        navigate(`?${next}`, options);
    }, [navigate, readLocation]);
};
