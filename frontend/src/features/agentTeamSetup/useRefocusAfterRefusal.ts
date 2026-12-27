import { useEffect, useRef, useState } from 'react';
import { captureFocusOrigin } from '../../utils/focusLifecycle';

/** The element that scrolls the control: the app's content area, or the page. */
const scrollAreaOf = (control: HTMLElement): Element | null => {
    for (let parent = control.parentElement; parent; parent = parent.parentElement) {
        if (parent.scrollHeight > parent.clientHeight && /auto|scroll/.test(getComputedStyle(parent).overflowY)) return parent;
    }
    return document.scrollingElement;
};

/**
 * Leaves a person where they were when a request is refused. A browser drops focus from a control that is disabled
 * while its request is out, and a message that appears above the control pushes it away: the control gets focus back,
 * unless the person has put it somewhere else, and stays at the same height, unless the person has scrolled.
 */
export const useRefocusAfterRefusal = (busy: boolean) => {
    const sent = useRef<{ control: HTMLElement; top: number; area: Element | null; scrolled: number } | null>(null);
    const refused = useRef(false);
    // Counted, so that a refusal that arrives before the pending state was ever rendered is seen too.
    const [refusals, setRefusals] = useState(0);
    useEffect(() => {
        if (busy || !refused.current) return;
        refused.current = false;
        const at = sent.current;
        if (!at?.control.isConnected) return;
        if (document.activeElement === document.body) at.control.focus({ preventScroll: true });
        if (at.area && at.area.scrollTop === at.scrolled) at.area.scrollTop += at.control.getBoundingClientRect().top - at.top;
    }, [busy, refusals]);
    return {
        /** Call as the request is sent, while the control still has focus. */
        remember: (control: HTMLElement | null = captureFocusOrigin()) => {
            const area = control ? scrollAreaOf(control) : null;
            sent.current = control ? { control, top: control.getBoundingClientRect().top, area, scrolled: area?.scrollTop ?? 0 } : null;
            refused.current = false;
        },
        refuse: () => { refused.current = true; setRefusals(count => count + 1); },
    };
};
