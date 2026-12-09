"""The X-Command-Reason header value: plain text, or UTF-8 percent-encoded after a ``utf-8''`` prefix.

Header values travel as Latin-1, so a reason in another script (Russian, for example) cannot be
sent as is. A client sends it as an RFC 8187 extended value instead: ``utf-8''`` (the charset name
is case-insensitive) followed by the reason's UTF-8 bytes, each byte outside the RFC 8187 attr-char
set written as ``%XX``. A value without the prefix is read as plain text, exactly as before.
"""

from __future__ import annotations

import re
from urllib.parse import quote, unquote_to_bytes

ENCODED_PREFIX = "utf-8''"
# RFC 8187 attr-char apart from letters and digits, which quote() always keeps, with "-", ".", "_" and "~".
_ATTR_PUNCTUATION = "!#$&+^`|"
# Refused in a decoded reason: C0 and C1 controls, line and paragraph separators, and bidirectional
# embedding, override and isolate controls. A reason is one line of printable text in the command audit.
_UNPRINTABLE = re.compile(r"[\u0000-\u001f\u007f-\u009f\u2028\u2029\u202a-\u202e\u2066-\u2069]")
_ENCODED_VALUE = re.compile(r"(?:[A-Za-z0-9!#$&+\-.^_`|~]|%[0-9A-Fa-f]{2})*")


class MalformedCommandReason(ValueError):
    """An encoded reason that is not valid percent-encoded UTF-8, or that does not decode to one line of printable text."""


def encode_command_reason(reason: str) -> str:
    """The header value for ``reason``: Latin-1 safe and decoded by the server to the same text."""
    return ENCODED_PREFIX + quote(reason.encode("utf-8"), safe=_ATTR_PUNCTUATION)


def decode_command_reason(value: str) -> str:
    """The reason a header value carries, plain or encoded.

    Raises MalformedCommandReason for a broken encoded value, and for any reason that is not one line of printable text.
    """
    if value[:len(ENCODED_PREFIX)].lower() != ENCODED_PREFIX:
        return _printable(value)
    encoded = value[len(ENCODED_PREFIX):]
    if not _ENCODED_VALUE.fullmatch(encoded):
        raise MalformedCommandReason("only letters, digits, !#$&+-.^_`|~ and %XX escapes may follow the utf-8'' prefix")
    try:
        reason = unquote_to_bytes(encoded).decode("utf-8")
    except UnicodeDecodeError as exc:
        raise MalformedCommandReason("the escaped bytes are not valid UTF-8") from exc
    return _printable(reason)


def _printable(reason: str) -> str:
    if _UNPRINTABLE.search(reason):
        raise MalformedCommandReason("the reason must be a single line of printable text, without control,"
                                     " line or paragraph separator, or bidirectional control characters")
    return reason
