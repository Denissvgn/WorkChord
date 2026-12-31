"""Full garbage collections run between tests: one inside a test can stop it for longer than a database waits."""

import gc

import pytest

from tests.support import garbage


def _pile_up():
    for _ in range(garbage.PILED_UP):
        gc.collect(1)


def test_no_full_collection_starts_by_itself():
    # The number of middle collections after which Python would start a full one, far beyond what a test makes.
    assert gc.isenabled() and gc.get_threshold()[2] >= 1_000_000


@pytest.mark.parametrize("turn", ["first", "second"])
def test_what_a_test_leaves_is_collected_before_the_next_one(turn):
    assert gc.get_count()[2] < garbage.PILED_UP
    _pile_up()


def test_a_collection_waits_until_enough_has_piled_up():
    gc.collect()
    gc.collect(1)
    garbage.collect_between_tests()
    assert gc.get_count()[2] == 1
    _pile_up()
    garbage.collect_between_tests()
    assert gc.get_count()[2] == 0


def test_what_is_alive_between_tests_is_not_looked_at_again():
    alive = ["kept by a test"]
    assert any(item is alive for item in gc.get_objects())
    _pile_up()
    garbage.collect_between_tests()
    # Python lists the objects that its collections look at.
    assert not any(item is alive for item in gc.get_objects())
