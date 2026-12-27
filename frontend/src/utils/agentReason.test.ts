import { describe, expect, it } from 'vitest';
import {
    AGENT_REASON_MAX_LENGTH,
    agentReasonHeaders,
    agentReasonProblem,
    agentReasonText,
    generatedAgentReason,
} from './agentReason';

/** Read the encoded header back as the server does: base64url without padding, then strict UTF-8. */
const decoded = (value: string) => {
    expect(value).toMatch(/^[A-Za-z0-9_-]*$/);
    const binary = atob(value.replace(/-/g, '+').replace(/_/g, '/'));
    return new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(Uint8Array.from(binary, c => c.charCodeAt(0)));
};

describe('the header text of a typed reason', () => {
    it.each([
        ['two spaces in a row', 'first  second'],
        ['a no-break space', 'first\u00a0second'],
        ['decomposed letters', 'e\u0301 \u0438\u0306'],
        ['an emoji built with a joiner and a variation selector', '👩\u200d👩\u200d👧 ❤\ufe0f'],
        ['a byte order mark inside', 'in\ufeffside'],
        ['a leading combining mark', '\u0301abc'],
        ['the direction marks', 'a\u200eb\u200fc\u061cd'],
        ['private use, unassigned and noncharacters', 'a\ue000\u0378\uffff\u{10fffe}'],
    ])('keeps %s as typed', (_name, text) => {
        expect(agentReasonText(text)).toBe(text);
        expect(agentReasonProblem(text)).toBeNull();
        const headers = agentReasonHeaders(agentReasonText(text));
        expect(headers['X-Agent-Rationale-Base64'] === undefined ? headers['X-Agent-Rationale'] : decoded(headers['X-Agent-Rationale-Base64'])).toBe(text);
    });

    it('trims the ends and makes each run of controls and line separators one space', () => {
        expect(agentReasonText('  both ends  ')).toBe('both ends');
        expect(agentReasonText('a\r\nb\tc\u0000d\u007fe\u0085f\u2028\u2029g')).toBe('a b c d e f g');
        // The spaces beside a run stay.
        expect(agentReasonText('a \n b')).toBe('a   b');
        expect(agentReasonText('\n\u0000 \u2028')).toBe('');
    });

    it('writes U+FFFD for a lone surrogate', () => {
        const headers = agentReasonHeaders(agentReasonText('lone \ud800 one'));
        expect(decoded(headers['X-Agent-Rationale-Base64'])).toBe('lone \ufffd one');
    });
});

describe('the headers of a reason', () => {
    it.each(['Checked by hand before the change', '100% done! (a ~ b)', "utf-8''%D0%BF", '0J_RgNC40LzQtdGA', ''])(
        'sends printable ASCII %j in the plain header alone', text => {
            expect(agentReasonHeaders(text)).toEqual({ 'X-Agent-Rationale': text });
        });

    it.each([
        'Проверили вручную, можно применять',
        'Checked вручную: модель v2, ок',
        'Use the «small» model, “as agreed”, "now", ‘today’',
        'Approved 👍 for the run 🚀',
        'D\u00e9cid\u00e9',
        '🚀'.repeat(2_000),
    ])('sends another text encoded beside an empty plain header: %.30s', text => {
        const headers = agentReasonHeaders(text);
        expect(headers['X-Agent-Rationale']).toBe('');
        expect(decoded(headers['X-Agent-Rationale-Base64'])).toBe(text);
        // A browser refuses a header value outside Latin-1; these are accepted.
        expect(() => new Headers(headers)).not.toThrow();
    });

    it('keeps a typed header line and a NUL inside the one reason', () => {
        const sent = agentReasonHeaders(agentReasonText('ok\r\nX-Admin-API-Key: z\u0000'));
        expect(sent).toEqual({ 'X-Agent-Rationale': 'ok X-Admin-API-Key: z' });
        const russian = agentReasonHeaders(agentReasonText('да\r\nX-Injected: 1'));
        expect(Object.keys(russian)).toEqual(['X-Agent-Rationale', 'X-Agent-Rationale-Base64']);
        expect(decoded(russian['X-Agent-Rationale-Base64'])).toBe('да X-Injected: 1');
    });
});

describe('why a typed reason cannot go in the header', () => {
    it('counts code points of the text the header would carry', () => {
        for (const character of ['я', '水', '🚀']) {
            expect(agentReasonProblem(character.repeat(AGENT_REASON_MAX_LENGTH))).toBeNull();
            expect(agentReasonProblem(character.repeat(AGENT_REASON_MAX_LENGTH + 1))).toBe('tooLong');
        }
        expect(agentReasonProblem(`  ${'a'.repeat(AGENT_REASON_MAX_LENGTH)}\n `)).toBeNull();
        expect(agentReasonProblem(`${'a'.repeat(1_000)}\r\n${'a'.repeat(999)}`)).toBeNull();
    });

    it.each(['\u202a', '\u202b', '\u202c', '\u202d', '\u202e', '\u2066', '\u2067', '\u2068', '\u2069'])(
        'names the bidirectional control %j', control => {
            expect(agentReasonProblem(`a${control}b`)).toBe('bidiControl');
        });

    it('leaves bidirectional controls out of a sentence the page writes', () => {
        expect(generatedAgentReason('Connect Anna \u202eexe\u202c helper \u2066x\u2069\u200f.')).toBe('Connect Anna exe helper x\u200f.');
    });
});
