import { useCallback, useEffect, useRef, useState } from 'react';

/** Focuses an element once the next render has drawn it, for one that is disabled or about to change right now. */
export const useFocusAfterRender = () => {
    const pendingRef = useRef<HTMLElement | null>(null);
    const [request, setRequest] = useState(0);
    useEffect(() => {
        pendingRef.current?.focus();
        pendingRef.current = null;
    }, [request]);
    return useCallback((element: HTMLElement | null) => {
        pendingRef.current = element;
        setRequest(count => count + 1);
    }, []);
};
