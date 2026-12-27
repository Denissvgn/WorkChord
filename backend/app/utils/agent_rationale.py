"""The reason of an agent command, in any language.

A header value travels as Latin-1, so a reason in other letters is sent as ``X-Agent-Rationale-Base64``: the base64url
form, without padding, of its UTF-8 bytes (RFC 4648 section 5), with an empty ``X-Agent-Rationale`` beside it. A server
that does not know the second header then refuses the empty reason instead of storing the encoded text.

A request without the second header is not touched: ``X-Agent-Rationale`` is the reason, whatever it looks like.

Each route keeps its own declaration of ``X-Agent-Rationale`` and adds one of the two dependencies below, which declare
no parameter. So the published API description and the order of the missing-header errors stay as they were. A decoded
reason then goes through the same command rules as a plain one (length, control characters, outer whitespace).
"""

from __future__ import annotations

import base64
import re
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

PLAIN_HEADER = "X-Agent-Rationale"
ENCODED_HEADER = "X-Agent-Rationale-Base64"
_BASE64URL = re.compile(r"[A-Za-z0-9_-]*")
# What command_reason refuses, apart from the C0 controls and DEL, which the command rules refuse for both headers:
# C1 controls, line and paragraph separators, and bidirectional embedding, override and isolate controls.
_UNPRINTABLE = re.compile(r"[\u0080-\u009f\u2028\u2029\u202a-\u202e\u2066-\u2069]")


def _malformed(why: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={
        "code": "agent_rationale_malformed",
        "message": f"{ENCODED_HEADER} cannot be used: {why}.",
    })


def decode_agent_rationale(value: str) -> str:
    """The reason an ``X-Agent-Rationale-Base64`` value carries; an HTTP 400 for a value that cannot be used."""
    if not _BASE64URL.fullmatch(value) or len(value) % 4 == 1:
        raise _malformed("it must be base64url without padding, so only letters, digits, '-' and '_'")
    raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
    if base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii") != value:
        raise _malformed("its last character sets bits that no byte uses")
    try:
        reason = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise _malformed("the decoded bytes are not valid UTF-8") from None
    if _UNPRINTABLE.search(reason):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail={
            "code": "agent_rationale_unprintable",
            "message": f"{ENCODED_HEADER} cannot be used: the reason holds a C1 control, a line or paragraph separator,"
                       " or a bidirectional embedding, override or isolate control.",
        })
    return reason


def _decoded(request: Request, values: list[str]) -> str:
    if len(values) > 1:
        raise _malformed("it is sent more than once")
    if any(request.headers.getlist(PLAIN_HEADER)):
        raise _malformed(f"{PLAIN_HEADER} beside it must be empty")
    return decode_agent_rationale(values[0])


def encoded_agent_rationale(request: Request) -> str | None:
    """For a route that requires ``X-Agent-Rationale``: the decoded reason, or None to use the plain value."""
    values = request.headers.getlist(ENCODED_HEADER)
    # Without the plain header the route answers that it is missing, as it does for every request.
    if not values or PLAIN_HEADER not in request.headers:
        return None
    return _decoded(request, values)


def optional_encoded_agent_rationale(request: Request) -> str | None:
    """For a route where ``X-Agent-Rationale`` is optional: the decoded reason, or None to use the plain value."""
    values = request.headers.getlist(ENCODED_HEADER)
    if not values:
        return None
    if PLAIN_HEADER not in request.headers:
        raise _malformed(f"send {PLAIN_HEADER} beside it, with an empty value")
    return _decoded(request, values)


EncodedAgentRationale = Annotated[str | None, Depends(encoded_agent_rationale)]
OptionalEncodedAgentRationale = Annotated[str | None, Depends(optional_encoded_agent_rationale)]
