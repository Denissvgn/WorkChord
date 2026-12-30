"""Where one piece of work is deployed, per environment, from recorded deployments and stored comparisons.

Pure functions: no database, no clock, no provider. A deployed revision *holds* the work (it is the
merge commit, or a comparison said that it contains it), *lacks* it (a comparison said that it does
not) or is *not compared*. In each environment the deployments of the whole project are read oldest
first, and the newest one that says something decides. Only a comparison proves that work is gone.
A revision that GitHub does not know in the pull request's repository says nothing.

``deployed`` needs its own proof. Where a later deployment leaves it open, the answer is ``unknown``,
with one exception: an accepted deployment of a new revision that is not compared yet keeps
``deployed``, which is marked.
"""

from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from functools import lru_cache
from typing import Optional

from app.utils.github_links import full_commit_sha

# A project's deployments are read again for every task of a page, so each revision is checked once. The cache has
# to hold all of them: one that is smaller is emptied by every task before the next one asks.
_commit = lru_cache(maxsize=65536)(full_commit_sha)

# Worst first: what the one line about several environments names.
STATUSES = ("failed", "rolled_back", "replaced", "not_verified", "unknown", "deployed")
_RANK = {"failed": 0, "rolled_back": 1, "replaced": 1, "not_verified": 2, "unknown": 3, "deployed": 4}
_HELD = {"accepted": "deployed", "blocked": "failed"}
_GONE = ("rolled_back", "replaced")
# Why a state is unknown. LATER_NOT_COMPARED alone keeps ``deployed``.
EARLIER_REVISION, ATTEMPT_NOT_COMPARED, LATER_NOT_COMPARED = "earlier_revision", "attempt_not_compared", "not_compared"
NOT_COMPARED_ATTEMPT = "attempt_after_not_compared"


@dataclass(frozen=True)
class Deployment:
    """One recorded deployment of the project. ``own`` says that its release holds the work."""

    environment: str
    revision: str
    decision: str
    at: datetime
    number: int = 0
    release_id: Optional[int] = None
    release_environment: Optional[str] = None
    own: bool = False


@dataclass(frozen=True)
class Work:
    """What has to be deployed, and what is known about other revisions.

    Work with a pull request is delivered by its verified merge commit alone; work without one by its
    submitted commit, which no comparison is made for.
    """

    has_pull_request: bool
    merge: Optional[str] = None
    merged_at: Optional[datetime] = None
    submitted: Optional[str] = None
    # Per full revision, whether a comparison found the merge commit in it.
    answers: Mapping[str, bool] = field(default_factory=dict)
    # Revisions that GitHub did not know in the pull request's repository.
    not_found: Collection[str] = ()

    @property
    def revision(self) -> Optional[str]:
        return self.merge if self.has_pull_request else self.submitted


@dataclass(frozen=True)
class EnvironmentState:
    environment: str
    status: str
    # The deployment that decided the status; for ``unknown`` the one that left it open.
    deployment: Deployment
    reason: Optional[str] = None
    # ``deployed``, although a later deployment of a new revision is not compared yet.
    later_not_compared: bool = False


def _ordered(deployments: Iterable[Deployment]) -> list[Deployment]:
    return sorted(deployments, key=lambda item: (item.at, item.number))


def _relation(work: Work, deployment: Deployment) -> str:
    """holds, lacks, silent (says nothing about this work) or not_compared."""
    revision = _commit(deployment.revision)
    if revision is not None and revision == work.revision:
        return "holds"
    if work.has_pull_request and revision is not None:
        if revision in work.answers:
            return "holds" if work.answers[revision] else "lacks"
        if revision in work.not_found:
            return "silent"
    return "not_compared"


def _since(work: Work, deployments: Sequence[Deployment]) -> tuple[set[str], list[Deployment]]:
    """The revisions that were deployed before the work existed, and the deployments from then on.

    The work exists from its merge on. Without a pull request, or a known merge time, from the first
    deployment that holds it.
    """
    begins = work.merged_at if work.has_pull_request else None
    if begins is None:
        begins = next((item.at for item in deployments if _relation(work, item) == "holds"), None)
    if begins is None:
        return set(), []
    earlier = {item.revision for item in deployments if item.at < begins}
    # Without a pull request the earlier deployments are only history; with one, nothing before the merge can hold it.
    return earlier, [item for item in deployments if item.at >= begins]


def listed_environments(work: Work, deployments: Iterable[Deployment]) -> set[str]:
    """Where a release that holds the work deployed after it existed, to the environment it names when it names one."""
    merged_at = work.merged_at if work.has_pull_request else None
    return {item.environment for item in deployments
            if item.own and (merged_at is None or item.at >= merged_at)
            and item.release_environment in (None, "", item.environment)}


def _state(work: Work, environment: str, deployments: Sequence[Deployment]) -> Optional[EnvironmentState]:
    """The fold over one environment's deployments; None while nothing there ever held the work."""
    earlier, after = _since(work, deployments)
    # What compared deployments gave so far, and the one that gave it.
    status: Optional[str] = None
    decided: Optional[Deployment] = None
    # What deployments that were not compared leave open since then:
    doubt: Optional[tuple[str, Deployment]] = None  # lasts until a comparison decides again
    attempt: Optional[Deployment] = None  # a blocked or not-run one; a later accepted new revision ends it
    later: Optional[Deployment] = None  # an accepted new revision
    for item in after:
        relation = _relation(work, item)
        if relation == "holds":
            status, decided, doubt, attempt, later = _HELD.get(item.decision, "not_verified"), item, None, None, None
        elif relation == "lacks" and status is not None:
            if item.decision == "accepted":
                status, decided = "rolled_back" if item.revision in earlier else "replaced", item
                doubt, attempt, later = None, None, None
            # An attempt that failed or was not run takes back nothing that is already gone.
            elif status not in _GONE:
                if doubt is not None or later is not None:
                    # What ran before this attempt was never compared, so nobody knows what is left.
                    doubt = NOT_COMPARED_ATTEMPT, item
                # A failure that was seen is not softened to "not verified".
                elif status != "failed":
                    status, decided, attempt = "not_verified", item, None
        elif relation == "not_compared" and status is not None:
            if item.decision != "accepted":
                attempt = item
            elif item.revision in earlier:
                doubt, attempt = (EARLIER_REVISION, item), None
            else:
                later, attempt = item, None
    if status is None:
        return None
    if attempt is not None:
        return EnvironmentState(environment, "unknown", attempt, reason=ATTEMPT_NOT_COMPARED)
    if doubt is not None:
        return EnvironmentState(environment, "unknown", doubt[1], reason=doubt[0])
    if later is None:
        return EnvironmentState(environment, status, decided)
    if status == "deployed":
        return EnvironmentState(environment, status, decided, later_not_compared=True)
    return EnvironmentState(environment, "unknown", later, reason=LATER_NOT_COMPARED)


def environment_states(work: Work, deployments: Iterable[Deployment]) -> list[EnvironmentState]:
    """The state of every listed environment in which some deployment held the work, the worst first."""
    if work.revision is None:
        return []
    by_environment: dict[str, list[Deployment]] = {}
    ordered = _ordered(deployments)
    for item in ordered:
        by_environment.setdefault(item.environment, []).append(item)
    found = [state for name in listed_environments(work, ordered)
             if (state := _state(work, name, by_environment[name])) is not None]
    return sorted(found, key=lambda state: (_RANK[state.status], -state.deployment.at.timestamp(), state.environment))


def uncompared_own(work: Work, deployments: Iterable[Deployment], states: Sequence[EnvironmentState]) -> bool:
    """Whether a release that holds the work deployed, after the merge, a revision nobody compared, where nothing is shown."""
    if not work.has_pull_request or work.merge is None or work.merged_at is None:
        return False
    shown = {state.environment for state in states}
    deployments = list(deployments)
    listed = listed_environments(work, deployments)
    return any(item.own and item.environment in listed - shown and item.at >= work.merged_at
               and _relation(work, item) == "not_compared" for item in deployments)


def next_to_compare(work: Work, deployments: Iterable[Deployment]) -> list[str]:
    """For each listed environment the one revision to compare now, if any.

    The newest deployment after the merge whose revision is not answered. A revision GitHub did not
    know is passed over, so that the one before it is asked, and is asked again when no other waits:
    it may have been deployed before it was pushed.
    """
    if not work.has_pull_request or work.merge is None or work.merged_at is None:
        return []
    ordered = _ordered(deployments)
    found = []
    for environment in sorted(listed_environments(work, ordered)):
        unknown: Optional[str] = None
        for item in reversed(ordered):
            if item.environment != environment or item.at < work.merged_at:
                continue
            revision = _commit(item.revision)
            if revision is None:
                continue
            if revision == work.merge or revision in work.answers:
                break
            if revision not in work.not_found:
                found.append(revision)
                unknown = None
                break
            unknown = unknown or revision
        if unknown is not None:
            found.append(unknown)
    return list(dict.fromkeys(found))
