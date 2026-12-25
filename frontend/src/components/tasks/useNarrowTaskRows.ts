import { useSyncExternalStore } from 'react';

/** The width at which the Tasks page folds its toolbar; task rows stack at the same point. */
const NARROW_ROWS_QUERY = '(max-width: 639px)';

const subscribe = (onChange: () => void) => {
    const query = window.matchMedia?.(NARROW_ROWS_QUERY);
    if (!query) return () => undefined;
    query.addEventListener('change', onChange);
    return () => query.removeEventListener('change', onChange);
};

const isNarrow = () => window.matchMedia?.(NARROW_ROWS_QUERY).matches ?? false;

/** True where a task row has no room for one line, so its title takes the first and the rest goes under it. */
export const useNarrowTaskRows = () => useSyncExternalStore(subscribe, isNarrow, () => false);

/** Narrow rows indent less per level and stop indenting after six, so a deep title keeps room for words. */
const NARROW_LEVEL_STEP = 12;
const NARROW_MAX_INDENT_LEVEL = 6;
export const narrowRowIndent = (level: number) => Math.min(level, NARROW_MAX_INDENT_LEVEL) * NARROW_LEVEL_STEP;

/** A 44 px touch square, in pixels: it does not need to grow with the text, which needs the width. */
export const narrowTouchSquareClassName = 'h-[44px] w-[44px]';
