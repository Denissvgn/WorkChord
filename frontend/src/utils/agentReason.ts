/**
 * The reason of an agent command: what its header carries, how it travels, and which typed texts the page refuses.
 *
 * A header value travels as Latin-1. A reason of printable ASCII goes in `X-Agent-Rationale` as it is. Any other reason
 * goes in `X-Agent-Rationale-Base64`, as base64url of its UTF-8 bytes without padding, with an empty
 * `X-Agent-Rationale` beside it, so that a server without the second header refuses instead of storing the encoded text.
 */

/** The most code points the server takes in a reason header. */
export const AGENT_REASON_MAX_LENGTH = 2_000;

/** A header is one line: each run of control characters (C0, DEL, C1) and line or paragraph separators is one space. */
// eslint-disable-next-line no-control-regex -- these are the characters a reason header cannot carry.
const LINE_BREAKS_AND_CONTROLS = /[\u0000-\u001f\u007f-\u009f\u2028\u2029]+/g;
/** Bidirectional embedding, override and isolate controls. The marks U+200E, U+200F and U+061C are not among them. */
const BIDI_CONTROLS = /[\u202a-\u202e\u2066-\u2069]/g;
const PRINTABLE_ASCII = /^[\x20-\x7e]*$/;

/** A typed text as the reason header carries it. Spaces, letters and their composition are kept as typed. */
export const agentReasonText = (text: string): string => text.replace(LINE_BREAKS_AND_CONTROLS, ' ').trim();

export type AgentReasonProblem = 'tooLong' | 'bidiControl';

/** Why the header cannot carry a typed text, or null when it can. */
export const agentReasonProblem = (text: string): AgentReasonProblem | null => {
    const carried = agentReasonText(text);
    if (carried.search(BIDI_CONTROLS) >= 0) return 'bidiControl';
    return Array.from(carried).length > AGENT_REASON_MAX_LENGTH ? 'tooLong' : null;
};

/** A sentence the page writes itself: a name in it may hold a bidirectional control that nobody can edit there. */
export const generatedAgentReason = (sentence: string): string => sentence.replace(BIDI_CONTROLS, '');

const base64Url = (text: string): string => {
    // TextEncoder writes U+FFFD for a lone surrogate.
    let binary = '';
    for (const byte of new TextEncoder().encode(text)) binary += String.fromCharCode(byte);
    return btoa(binary).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
};

/** The headers that carry a reason. */
export const agentReasonHeaders = (reason: string): Record<string, string> => (
    PRINTABLE_ASCII.test(reason)
        ? { 'X-Agent-Rationale': reason }
        : { 'X-Agent-Rationale': '', 'X-Agent-Rationale-Base64': base64Url(reason) }
);
