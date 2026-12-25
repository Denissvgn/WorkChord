/**
 * One way to write work numbers everywhere: counts, decimals, percent and effort
 * in days, in the reader's locale. A missing value returns null so the caller says
 * "unknown" in words instead of showing 0.
 */
const known = (value: number | null | undefined): value is number => typeof value === 'number' && Number.isFinite(value);

export const formatCount = (value: number | null | undefined, locale: string) =>
    known(value) ? new Intl.NumberFormat(locale, { maximumFractionDigits: 0 }).format(value) : null;

export const formatDecimal = (value: number | null | undefined, locale: string, digits = 1) =>
    known(value) ? new Intl.NumberFormat(locale, { maximumFractionDigits: digits }).format(value) : null;

/** `value` is 0–100, as the server reports completion. */
export const formatPercent = (value: number | null | undefined, locale: string) =>
    known(value) ? new Intl.NumberFormat(locale, { style: 'percent', maximumFractionDigits: 0 }).format(value / 100) : null;

type EffortDigits = 1 | 2;

/** A positive value that would round to zero is written as less than the smallest step, because it is not zero. */
const roundedDays = (value: number, digits: EffortDigits, locale: string, options: Intl.NumberFormatOptions = {}) => {
    const step = 1 / 10 ** digits;
    const format = new Intl.NumberFormat(locale, { ...options, maximumFractionDigits: digits });
    return value > 0 && value < step / 2 ? `<${format.format(step)}` : format.format(value);
};

/**
 * Effort in days. Two decimals unless the caller says otherwise, so the estimate of one task or template keeps its
 * quarter days (2 h is 0.25 d). Only sums over many tasks pass 1, because they are read at a glance and not added
 * up again: the project list, the total in the project summary and the On track figures of Analytics.
 */
export const formatEffortDays = (value: number | null | undefined, locale: string, digits: EffortDigits = 2) =>
    known(value) ? roundedDays(value, digits, locale, { style: 'unit', unit: 'day', unitDisplay: 'narrow' }) : null;

/**
 * The same two decimals for a sentence that writes the unit itself, such as a hint beside an effort field.
 * `count` is the number the sentence's plural follows: the one written, not the unrounded one.
 */
export const effortDayCount = (value: number | null | undefined, locale: string) => {
    if (!known(value)) return null;
    const written = roundedDays(value, 2, 'en', { useGrouping: false });
    return { text: roundedDays(value, 2, locale), count: Number(written.replace('<', '')) };
};
