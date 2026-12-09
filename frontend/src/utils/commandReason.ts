/** The prefix that marks a percent-encoded UTF-8 command reason (an RFC 8187 extended value). */
export const COMMAND_REASON_ENCODED_PREFIX = "utf-8''";

/**
 * The X-Command-Reason header value for a reason in any script. Header values travel as Latin-1, so the
 * reason is sent as `utf-8''` followed by its UTF-8 bytes, each byte outside the RFC 8187 attr-char set
 * written as `%XX`; the server decodes it back to the same text. A value without the prefix is read as
 * plain text, so plain ASCII reasons sent before keep working.
 */
export const encodeCommandReason = (reason: string): string => COMMAND_REASON_ENCODED_PREFIX
    // encodeURIComponent leaves * ' ( ) unescaped; they are not attr-chars, so they are escaped too.
    + encodeURIComponent(reason).replace(/[*'()]/g, char => `%${char.charCodeAt(0).toString(16).toUpperCase()}`);
