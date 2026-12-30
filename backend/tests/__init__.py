"""First-party WorkChord backend tests."""

# Python reads this file before conftest.py, a plugin under tests/ and every test module. The support package
# starts the test clock as its first step, so no application or test module is read on the machine's date.
from tests import support  # noqa: F401
