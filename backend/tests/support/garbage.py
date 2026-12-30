"""Collect garbage between two tests, so that no full collection stops the process inside one.

A test against the mapped application leaves some hundred thousand dead objects that only a full collection frees.
Python starts one by itself when it finds enough of them, in the middle of whatever runs, and the longer the process
has lived the more there is to free: several seconds in a long run. Nothing else in the process moves meanwhile, but
the limits of a database do. A request that waits for SQLite's writer then gives up with "database is locked",
although the request that holds the writer needs only a moment.
"""

import gc

# How many collections of the middle generation, each some 500,000 new objects, may pass before a test boundary
# starts a full one. A large test makes one or two of them, most small ones none.
PILED_UP = 3


def install() -> None:
    """Collect seldom, and leave the full collections to ``collect_between_tests``."""
    # The default thresholds rescan the objects of the application so often that it takes about a third of the test time.
    gc.set_threshold(50_000, 10, 1_000_000)


def set_application_aside() -> None:
    """Leave everything that is loaded before the first test out of every later collection."""
    gc.collect()
    gc.freeze()


def collect_between_tests() -> None:
    if gc.get_count()[2] >= PILED_UP:
        gc.collect()
