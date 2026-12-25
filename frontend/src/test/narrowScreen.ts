import { act } from '@testing-library/react';
import { vi } from 'vitest';

/**
 * jsdom has no media queries. This answers the narrow task row query and returns a way to cross the
 * breakpoint. Undo it with `vi.unstubAllGlobals()`.
 */
export const stubNarrowScreen = () => {
    let narrow = true;
    const listeners = new Set<() => void>();
    vi.stubGlobal('matchMedia', (query: string) => ({
        get matches() { return query === '(max-width: 639px)' && narrow; },
        media: query,
        addEventListener: (_type: string, listener: () => void) => { listeners.add(listener); },
        removeEventListener: (_type: string, listener: () => void) => { listeners.delete(listener); },
    }));
    return (next: boolean) => act(() => {
        narrow = next;
        listeners.forEach(listener => listener());
    });
};
