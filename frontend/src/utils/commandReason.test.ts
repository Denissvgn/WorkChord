import { describe, expect, it } from 'vitest';
import { encodeCommandReason } from './commandReason';

/** RFC 8187 attr-char and %XX escapes: what the server accepts after the prefix. */
const ATTR_VALUE = /^utf-8''(?:[A-Za-z0-9!#$&+\-.^_`|~]|%[0-9A-F]{2})*$/;

describe('encodeCommandReason', () => {
    it.each([
        'Приёмка владельцем: проверено вручную',
        'Plain ASCII reason',
        "Owner's call (urgent) * 100% done",
        'Ünïcødé — 🚀 mixed',
    ])('gives a Latin-1 safe header value that decodes to the original text: %s', reason => {
        const value = encodeCommandReason(reason);
        expect(value).toMatch(ATTR_VALUE);
        expect([...value].every(char => char.charCodeAt(0) < 128)).toBe(true);
        // A browser refuses a header value outside Latin-1; this one is accepted.
        expect(() => new Headers({ 'X-Command-Reason': value })).not.toThrow();
        expect(decodeURIComponent(value.slice("utf-8''".length))).toBe(reason);
    });

    it('writes Cyrillic as its UTF-8 bytes', () => {
        expect(encodeCommandReason('Причина')).toBe("utf-8''%D0%9F%D1%80%D0%B8%D1%87%D0%B8%D0%BD%D0%B0");
    });
});
