"""Where work is deployed, from orders of deployments and from a sample of all of them.

An order is written as ``A+ | M+ A-``: the revision and how the deployment ended (+ accepted, - blocked, ? not run),
``|`` where the merge happened. M is the merge commit; N and K contain it; A is older; H was built after the merge
without it; Y belongs to another repository. ``@s`` deploys to the second environment, ``~`` marks a release that
does not hold the work.
"""

import itertools
import random
from datetime import UTC, datetime, timedelta

import pytest

from app.services.delivery_deployment import (
    Deployment, Work, _commit, environment_states, listed_environments, next_to_compare, uncompared_own,
)
from app.services.delivery_time import Compared

SHA = {name: char * 40 for name, char in {"M": "e", "N": "1", "K": "2", "A": "a", "H": "b", "Y": "c"}.items()}
NAME = {sha: name for name, sha in SHA.items()}
HOLDS = {"M", "N", "K"}
DECISION = {"+": "accepted", "-": "blocked", "?": "not_run"}
START = datetime(2026, 12, 1, tzinfo=UTC)


def at(place):
    return START + timedelta(minutes=place)


def order(text):
    """The deployments of an order, and the place of the merge."""
    deployments, merge = [], 0
    for word in text.split():
        if word == "|":
            merge = len(deployments)
            continue
        own = not word.startswith("~")
        word = word.lstrip("~")
        environment = "staging" if word.endswith("@s") else "production"
        word = word.removesuffix("@s")
        deployments.append(Deployment(environment, SHA[word[0]], DECISION[word[1]], at(len(deployments) + 1),
                                      number=len(deployments), own=own))
    return deployments, merge


def work(merge_place, compared="", *, pull_request=True):
    """``compared`` names the answers: ``N=yes A=no Y=404``."""
    if not pull_request:
        return Work(False, submitted=SHA["M"])
    answers, not_found = {}, set()
    for word in compared.split():
        name, answer = word.split("=")
        if answer == "404":
            not_found.add(SHA[name])
        else:
            answers[SHA[name]] = answer == "yes"
    return Work(True, merge=SHA["M"], merged_at=at(merge_place) + timedelta(seconds=30), answers=answers, not_found=not_found)


def words(text, compared="", *, pull_request=True):
    deployments, merge = order(text)
    found = environment_states(work(merge, compared, pull_request=pull_request), deployments)
    return [(state.environment, state.status, state.reason or ("marked" if state.later_not_compared else None))
            for state in found]


def said(text, compared="", **options):
    found = words(text, compared, **options)
    assert len(found) <= 1, found
    return None if not found else (found[0][1], found[0][2])


DEPLOYED, FAILED, NOT_VERIFIED = ("deployed", None), ("failed", None), ("not_verified", None)
ROLLED_BACK, REPLACED = ("rolled_back", None), ("replaced", None)
EARLIER, ATTEMPT, MARKED = ("unknown", "earlier_revision"), ("unknown", "attempt_not_compared"), ("deployed", "marked")


@pytest.mark.parametrize(("text", "compared", "expected"), [
    ("| M+", "", DEPLOYED),
    ("| M-", "", FAILED),
    ("| M?", "", NOT_VERIFIED),
    ("| M+ M- M+", "", DEPLOYED),
    ("| M+ M-", "", FAILED),
    ("| N+", "N=yes", DEPLOYED),
    ("| N-", "N=yes", FAILED),
    ("| N-", "", None),
    ("| N+ N2-".replace("N2", "K"), "N=yes K=yes", FAILED),
    ("A+ | M+ A+", "A=no", ROLLED_BACK),
    ("A+ | M+ A+", "", EARLIER),
    ("A+ | M+ A+ M+", "A=no", DEPLOYED),
    ("| M+ H+", "H=no", REPLACED),
    ("| M+ H+", "", MARKED),
    ("| M+ N+", "N=yes", DEPLOYED),
    ("A+ | N+ A+ K+", "A=no N=yes K=yes", DEPLOYED),
    ("| ~N+ M+ N+", "N=yes", DEPLOYED),
    ("A+ | M+ A-", "A=no", NOT_VERIFIED),
    ("A+ | M+ A?", "A=no", NOT_VERIFIED),
    ("A+ | M- A+", "A=no", ROLLED_BACK),
    # A seen failure of the work stays one when an attempt without it fails or does not run.
    ("A+ | M- A-", "A=no", FAILED),
    ("A+ | M- A?", "A=no", FAILED),
    ("| M- H-", "H=no", FAILED),
    # An attempt nobody compared since the failure stays open, whatever fails after it.
    ("| M- K- H-", "H=no", ATTEMPT),
    ("| M- K? H-", "H=no", ATTEMPT),
    # After an accepted revision that nobody compared, the attempt still leaves it unknown.
    ("| M- N+ H-", "H=no", ("unknown", "attempt_after_not_compared")),
    # What was gone stays gone when a later attempt fails or does not run.
    ("A+ | M+ A+ A-", "A=no", ROLLED_BACK),
    ("A+ | M+ A+ A?", "A=no", ROLLED_BACK),
    ("A+ | M+ A+ H-", "A=no H=no", ROLLED_BACK),
    ("| M+ H+ H-", "H=no", REPLACED),
    ("| M+ H-", "", ATTEMPT),
    ("| M+ H?", "", ATTEMPT),
    # A later accepted new revision ends the doubt of a blocked one that was not compared, and only that doubt.
    ("| M+ K- N+", "", MARKED),
    ("A+ | M+ A+ N+", "", EARLIER),
    ("A+ | M+ K- A+", "", EARLIER),
    ("A+ | M+ A+ K-", "", ATTEMPT),
    # A blocked attempt after a revision nobody compared: nobody knows what is left.
    ("| M+ N+ H-", "H=no", ("unknown", "attempt_after_not_compared")),
    ("| M- N+", "", ("unknown", "not_compared")),
    ("A+ | M+ A+ H+", "A=no H=no", REPLACED),
    ("A+ | M+ A+", "A=yes", DEPLOYED),
    ("A+ | M+ A+", "A=404", DEPLOYED),
    ("Y+ | M+ Y+", "", EARLIER),
    ("Y+ | M+ Y+", "Y=404", DEPLOYED),
    ("Y+ | M+ Y-", "Y=404", DEPLOYED),
    ("A+ | M+ A+ Y+", "Y=404", EARLIER),
    ("A+ | M+ A+ Y+", "Y=404 A=no", ROLLED_BACK),
    ("| H+", "H=no", None),
    ("| A+", "A=no", None),
    ("A+ |", "", None),
    # A release that does not hold the work shows nothing on its own.
    ("| ~M+", "", None),
    ("| M- ~M+", "", DEPLOYED),
])
def test_one_environment(text, compared, expected):
    assert said(text, compared) == expected


@pytest.mark.parametrize(("text", "expected"), [
    ("M+", DEPLOYED),
    ("A+ M+ N+", MARKED),
    ("A+ M+ A+", EARLIER),
    ("A+ M+ N-", ATTEMPT),
    ("A+ M+ N- N+", MARKED),
    ("M- M+", DEPLOYED),
    ("M-", FAILED),
    ("A+", None),
])
def test_work_without_a_pull_request_is_its_submitted_commit(text, expected):
    assert said(text, pull_request=False) == expected


def test_environments_are_read_apart_and_the_worst_stands_first():
    assert words("| M- M+@s") == [("production", "failed", None), ("staging", "deployed", None)]
    assert [(name, status) for name, status, _ in words("A+ | M+ A+ M+@s", "A=no")] == [
        ("production", "rolled_back"), ("staging", "deployed")]


def test_a_release_that_names_an_environment_lists_only_that_one():
    deployments, merge = order("| M+ M+@s")
    named = [Deployment(item.environment, item.revision, item.decision, item.at, item.number,
                        release_environment="production", own=True) for item in deployments]
    assert listed_environments(work(merge), named) == {"production"}
    assert [state.environment for state in environment_states(work(merge), named)] == ["production"]


def test_work_that_is_not_merged_is_deployed_nowhere():
    deployments, _ = order("| M+")
    assert environment_states(Work(True), deployments) == []


def test_a_release_of_the_work_that_is_not_compared_is_said_where_nothing_is_shown():
    deployments, merge = order("| N- M+@s")
    states = environment_states(work(merge), deployments)
    assert [state.environment for state in states] == ["staging"]
    assert uncompared_own(work(merge), deployments, states)
    compared = work(merge, "N=yes")
    assert not uncompared_own(compared, deployments, environment_states(compared, deployments))


@pytest.mark.parametrize(("text", "compared", "asked"), [
    ("| N-", "", ["N"]),
    ("| N+ K-", "", ["K"]),
    ("| N+ K-", "K=yes", []),
    ("| M+", "", []),
    ("A+ |", "", []),
    ("| ~N+", "", []),
    ("A+ | M+ A+ Y+", "", ["Y"]),
    # A revision GitHub did not know is passed over, so that the one before it is asked.
    ("A+ | M+ A+ Y+", "Y=404", ["A"]),
    # It is asked again when no other waits: it may have been deployed before it was pushed.
    ("A+ | M+ A+ Y+", "Y=404 A=no", ["Y"]),
    ("| M+ H+", "H=404", ["H"]),
    ("| M+ N+@s K+", "", ["K", "N"]),
])
def test_one_revision_per_environment_is_compared(text, compared, asked):
    deployments, merge = order(text)
    assert sorted(NAME[sha] for sha in next_to_compare(work(merge, compared), deployments)) == sorted(asked)


LIVE, BLOCKED, UNVERIFIED, GONE, UNSURE, NOT_THERE = "live", "failed", "unverified", "gone", "unsure", "not there"
TRUE_WORDS = {"deployed": {LIVE}, "failed": {BLOCKED}, "not_verified": {UNVERIFIED, UNSURE}, "rolled_back": {GONE},
              "replaced": {GONE}}


def truth(sequence, environment):
    """What runs there, told by the deployments of the work's own repository."""
    had, state = False, NOT_THERE
    for name, revision, decision in sequence:
        if name != environment or revision == "Y":
            continue
        if revision in HOLDS:
            had, state = True, {"+": LIVE, "-": BLOCKED, "?": UNVERIFIED}[decision]
        elif had:
            # An attempt without the work takes back nothing that is gone, and softens no failure that was seen.
            state = GONE if decision == "+" else state if state in (GONE, BLOCKED) else UNSURE
    return state


def unseen_failure(sequence, environment, known):
    """Whether the newest deployment of the work there failed and nobody compared its revision, so nobody saw it."""
    holding = [(revision, decision) for name, revision, decision in sequence if name == environment and revision in HOLDS]
    return bool(holding) and holding[-1][1] == "-" and holding[-1][0] != "M" and known.get(holding[-1][0]) != "yes"


def compare(deployments, merge, known):
    """What one catch-up learns: the comparisons of the elapsed times, then the product's choice."""
    for place, item in enumerate(deployments):
        name = NAME[item.revision]
        if place < merge or not item.own or item.decision != "accepted":
            continue
        if name == "M" or known.get(name) == "yes":
            break
        if known.get(name) == "no":
            continue
        known[name] = "404" if name == "Y" else "yes" if name in HOLDS else "no"
        if known[name] == "yes":
            break
    answered = " ".join(f"{name}={answer}" for name, answer in known.items())
    for sha in next_to_compare(work(merge, answered), deployments):
        name = NAME[sha]
        known[name] = "404" if name == "Y" else "yes" if name in HOLDS else "no"


@pytest.mark.parametrize(("revisions", "pull_request"), [("MNKAH", True), ("MNAHY", True), ("MNAH", False)],
                         ids=["one-repository", "two-repositories", "no-pull-request"])
def test_a_sample_of_all_orders_says_nothing_false_unmarked(revisions, pull_request):
    """Orders of up to four deployments in two environments, the merge in every place, catch-ups at random places.

    The one false word there can be is a ``deployed`` that carries the mark of a later deployment nobody compared.
    """
    chance = random.Random(7)
    one = list(itertools.product(("production", "staging"), revisions, "+-?", (True, False)))
    for _ in range(4_000):
        chosen = [chance.choice(one) for _ in range(chance.randint(1, 4))]
        merge = chance.randint(0, len(chosen)) if pull_request else 0
        if any(revision not in "AY" for _, revision, _, _ in chosen[:merge]):
            merge = 0
        deployments = [Deployment(environment, SHA[revision], DECISION[decision], at(place + 1), number=place, own=own)
                       for place, (environment, revision, decision, own) in enumerate(chosen)]
        known = {}
        if pull_request:
            for point in range(max(merge, 1), len(chosen) + 1):
                if chance.random() < 0.5:
                    compare(deployments[:point], merge, known)
        compared = " ".join(f"{name}={answer}" for name, answer in known.items())
        for state in environment_states(work(merge, compared, pull_request=pull_request), deployments):
            if state.status == "unknown":
                continue
            sequence = [(e, r, d) for e, r, d, _ in chosen]
            real = truth(sequence, state.environment)
            # "Not verified" for a failure that nobody saw says less than there is, and nothing false.
            less = (state.status, real) == ("not_verified", BLOCKED) and unseen_failure(sequence, state.environment, known)
            assert real in TRUE_WORDS[state.status] or state.later_not_compared or less, (chosen, merge, known, state, real)


def verdict(state, read_at):
    return {"post_merge": [{"pull_request": "example/project#39", "merge_commit": SHA["M"], "state": state,
                            "counts": {}, "read_at": read_at}]}


def test_the_newer_read_wins_whatever_is_stored_first():
    compared = Compared()
    compared.add(verdict("failure", "2026-12-16T02:00:00Z"))
    compared.add(verdict("success", "2026-12-16T01:00:00Z"))
    assert compared.post_merge["example/project#39"]["state"] == "failure"


def test_a_projects_revisions_are_checked_once_also_when_they_are_many():
    """Every task of a page reads the whole project again, with many thousand deployments too."""
    deployments = [Deployment("production", f"{number:040x}", "accepted", at(number + 1), number=number, own=number == 0)
                   for number in range(5_000)]
    delivered = Work(True, merge=SHA["M"], merged_at=at(0))
    environment_states(delivered, deployments)
    checked = _commit.cache_info().misses
    environment_states(delivered, deployments)
    assert _commit.cache_info().misses == checked
