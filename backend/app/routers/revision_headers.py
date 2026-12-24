"""Publish the X-Expected-Revisions header on the operations that read it.

HTTP authority reads and validates the header for every request, and the planning
commands decide what it means. These route dependencies only describe it in the
OpenAPI document: they accept any value, require nothing and change nothing.
"""

from typing import Annotated

from fastapi import Depends, Header

REVISION_HEADER = "X-Expected-Revisions"

_FORMAT = (
    'A JSON object from iteration ID to the revision you observed, for example {"4": 2, "9": 1}. '
    "At most 500 entries and 16384 characters are accepted. "
    "A JSON value that is not such an object is refused with 422 invalid_revision_context."
)
_EXACT_SCOPE = (
    "The context must name exactly the iterations the change affects (else 409 planning_scope_changed) "
    "at their current revisions (else 409 iteration_version_conflict). An empty object counts as a context."
)
_REQUIRED_WHEN_STRICT = "a server that requires observed revisions refuses the write with 422 mutation_revision_required."
_BODY_AND_HEADER = (
    "The body field expected_revisions carries the same context. When both are sent, an iteration "
    "named by both needs the same revision (else 409 conflicting_revision_context) and the two "
    "together form the context."
)


def _declare(description: str):
    def declare_expected_revisions(
        x_expected_revisions: Annotated[
            str | None, Header(alias=REVISION_HEADER, description=f"{description} {_FORMAT}")
        ] = None,
    ) -> None:
        """Describe the header; the value is read by HTTP authority, not here."""

    return Depends(declare_expected_revisions)


# A write whose context may arrive in this header or in the body.
HEADER_OR_BODY_CONTEXT = _declare(
    f"The observed planning context. {_EXACT_SCOPE} {_BODY_AND_HEADER} With neither, "
    f"{_REQUIRED_WHEN_STRICT}"
)
# A write without a body field for the context, including every bodyless call.
HEADER_CONTEXT = _declare(
    f"The observed planning context; this operation reads it from this header only. {_EXACT_SCOPE} "
    f"Without it, {_REQUIRED_WHEN_STRICT}"
)
# A calculation that changes nothing.
PREVIEW_CONTEXT = _declare(
    f"Optional: a preview changes nothing and never requires a context. One that is sent is checked. "
    f"{_EXACT_SCOPE} {_BODY_AND_HEADER}"
)
MERGE_CROSS_CHECK = _declare(
    "Optional cross-check. The body field expected_revisions carries the context: the iterations of the "
    "preview's map at their current revisions. It may be left out only when that map is empty, and this "
    "header does not replace it. An iteration named by both needs the same revision (else 409 "
    "conflicting_revision_context)."
)
TRANSITION_CONTEXT = _declare(
    "The observed planning context for the projects and allocations entries; this operation reads it "
    "from this header only. An entry of projects that sets a team compares it with all of that project's "
    "iterations, which it must name exactly (else 409 planning_scope_changed). An entry of allocations "
    "that links a capacity row compares the revision the header names for that row's iteration. A wrong "
    "revision of a compared iteration is refused with 409 iteration_version_conflict. The initiatives "
    "entries do not use it, even where a project inherits its team from one. A dry run compares a header "
    "the same way. Without it, a server that requires observed revisions refuses an apply whose projects "
    "entries set a team with 422 mutation_revision_required."
)
CLEANUP_CONTEXT = _declare(
    "Leave it out: the body field revision is the observed state of this cleanup. A header that is sent "
    "is an extra check and does not replace that field. It need not be complete: an empty object is "
    "accepted. When the cleanup removes profiles, a wrong revision, or an iteration that one of them has "
    "no row in, is refused with 409."
)
