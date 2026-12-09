"""A typed "this record is missing or not visible" error shared by services and transports."""


class NotFoundError(LookupError, ValueError):
    """A record that was asked for is missing or the caller cannot see it.

    It is a ``ValueError`` as well as a ``LookupError``, so every handler that caught the
    plain ``ValueError`` it replaces still catches it and answers with the same status.
    Transports that tell a missing record from an invalid value (the MCP layer) look at
    the type, never at the message.
    """

    code = "not_found"


def is_plain_lookup_error(exc: BaseException) -> bool:
    """A lookup failure that is not a typed not-found error.

    REST handlers that map ``LookupError`` to 404 before ``ValueError`` use this so the
    sites converted from ``ValueError`` keep the status they always had.
    """
    return isinstance(exc, LookupError) and not isinstance(exc, NotFoundError)
