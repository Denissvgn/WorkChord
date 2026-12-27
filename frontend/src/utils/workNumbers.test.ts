import { describe, expect, it } from 'vitest';
import { effortDayCount, formatEffortDays } from './workNumbers';

/** The words of a formatted number, whatever kind of space joins them. */
const plain = (value: string | null) => value?.replace(/\s/g, ' ') ?? null;

describe('effort in days', () => {
    it.each([
        [0, '0d', '0 д.'],
        // Quarter days, the usual estimates, are kept.
        [0.25, '0.25d', '0,25 д.'],
        [0.375, '0.38d', '0,38 д.'],
        [1 / 3, '0.33d', '0,33 д.'],
        [0.5, '0.5d', '0,5 д.'],
        [1, '1d', '1 д.'],
        [1.25, '1.25d', '1,25 д.'],
        [2, '2d', '2 д.'],
        [5, '5d', '5 д.'],
        [4 / 3, '1.33d', '1,33 д.'],
        [0.005, '0.01d', '0,01 д.'],
        // A small estimate is not zero and does not become it.
        [0.004, '<0.01d', '<0,01 д.'],
        [0.00125, '<0.01d', '<0,01 д.'],
    ])('writes %s as %s in English and %s in Russian', (days, english, russian) => {
        expect(plain(formatEffortDays(days, 'en'))).toBe(english);
        expect(plain(formatEffortDays(days, 'ru'))).toBe(russian);
    });

    it.each([
        [0, '0d', '0 д.'],
        [0.25, '0.3d', '0,3 д.'],
        [4 / 3, '1.3d', '1,3 д.'],
        [0.05, '0.1d', '0,1 д.'],
        [0.04, '<0.1d', '<0,1 д.'],
    ])('writes a sum of %s with one decimal as %s and %s', (days, english, russian) => {
        expect(plain(formatEffortDays(days, 'en', 1))).toBe(english);
        expect(plain(formatEffortDays(days, 'ru', 1))).toBe(russian);
    });

    it.each([
        [0, '0', 0],
        [0.25, '0,25', 0.25],
        [1.004, '1', 1],
        [1.005, '1,01', 1.01],
        [21, '21', 21],
        [1000.5, '1 000,5', 1000.5],
        [0.004, '<0,01', 0.01],
    ])('gives a sentence %s as "%s" with a plural that follows the written number', (days, text, count) => {
        const written = effortDayCount(days, 'ru');
        expect(plain(written?.text ?? null)).toBe(text);
        expect(written?.count).toBe(count);
    });

    it('leaves a missing estimate missing', () => {
        for (const missing of [null, undefined, Number.NaN]) {
            expect(formatEffortDays(missing, 'ru')).toBeNull();
            expect(effortDayCount(missing, 'ru')).toBeNull();
        }
    });
});
