import { describe, expect, it } from 'vitest';
import { formatEffortDays } from './workNumbers';

/** The words of a formatted number, whatever kind of space joins them. */
const plain = (value: string | null) => value?.replace(/\s/g, ' ') ?? null;

describe('effort in days', () => {
    it.each([
        [0, '0d', '0 д.'],
        [0.5, '0.5d', '0,5 д.'],
        [1, '1d', '1 д.'],
        [2, '2d', '2 д.'],
        [5, '5d', '5 д.'],
        [1.5, '1.5d', '1,5 д.'],
        [4 / 3, '1.3d', '1,3 д.'],
        [0.05, '0.1d', '0,1 д.'],
        // A small estimate is not zero and does not become it.
        [0.04, '<0.1d', '<0,1 д.'],
        [0.00125, '<0.1d', '<0,1 д.'],
    ])('writes %s as %s in English and %s in Russian', (days, english, russian) => {
        expect(plain(formatEffortDays(days, 'en'))).toBe(english);
        expect(plain(formatEffortDays(days, 'ru'))).toBe(russian);
    });

    it('leaves a missing estimate missing', () => {
        for (const missing of [null, undefined, Number.NaN]) expect(formatEffortDays(missing, 'ru')).toBeNull();
    });
});
