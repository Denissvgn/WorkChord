"""What one coordinator selection pass carries from task to task, and what one poll read.

WorkChord sends a coordinator nothing, so it learns of a change only from the answer to a later
request. A carried answer can therefore propose a task but never support an assignment: before one is
posted, the confirmation pass sends every read itself. A carried answer can still hold a poll, when a quota
window in it ends after a task has taken it over.
"""

from contextlib import contextmanager
import json
import re
import time

# The two reads that say who may do what, and with which model, by their names in READ_NAMES.
_TEAM_READS = ("roster", "team_status")
# Times that move with every contact and say nothing about what a reader may use.
_CONTACT_TIMES = frozenset({"last_seen_at", "last_contact", "updated_at", "age_seconds"})


def _apart_from_contact(reply):
    """What a reply says apart from contact times, in a form that can be compared."""

    def stable(value):
        if isinstance(value, dict):
            return {key: stable(item) for key, item in value.items() if key not in _CONTACT_TIMES}
        return [stable(item) for item in value] if isinstance(value, list) else value

    return json.dumps(stable(reply), sort_keys=True)


def capacity_identity(binding):
    """The request path names the actor. This says which of its models an answer is for."""
    return binding.get("id"), binding.get("revision"), binding.get("model_catalog_id")


class PassAnswers:
    """The successful replies that one selection pass hands from task to task.

    A confirmation pass gets one that carries nothing, so each of its reads is sent.
    """

    def __init__(self, carry, tally=None):
        self._carry, self._tally, self._held, self._team = carry, tally, {}, {}

    def watching(self, call):
        """`call`, with each roster and team status compared as it arrives, before anything judges it.

        One that differs from the one read before drops every reply held, so none of them is used again when the
        old state returns.
        """

        async def watched(path, *args, **kwargs):
            reply = await call(path, *args, **kwargs)
            name = read_name(path, None)
            if name in _TEAM_READS:
                state = _apart_from_contact(reply)
                if self._team.get(name, state) != state:
                    self._held.clear()
                self._team[name] = state
            return reply

        return watched

    async def answer(self, path, identity, read, judge, *, current=lambda reply: True):
        """Judge the held reply for this identity, or send the read.

        A held reply that does not fit or pass at this moment is dropped, and the read is sent. One that passes is
        not read again for this task. If a quota window in it ends later, the caller's expiry checks can hold on it.
        """
        key = path, identity
        if key in self._held:
            held = self._held.pop(key)
            if current(held):
                try:
                    judged = judge(held)
                except Exception:
                    pass  # It held when it was read. The reply read now decides, as it would without carrying.
                else:
                    self._held[key] = held
                    if self._tally is not None:
                        self._tally.reused(path)
                    return judged
        reply = await read()
        judged = judge(reply)
        if self._carry:
            self._held[key] = reply
        return judged


# One name for each read of a poll. The name is the reason for the read.
READ_NAMES = (
    ("writer_fence", r"/agent/me/pm-harnesses"),
    ("capabilities", r"/agent/capabilities"),
    ("iteration", r"/iterations/\d+"),
    ("iteration_tasks", r"/iterations/\d+/tasks"),
    ("project", r"/projects/\d+"),
    ("task", r"/tasks/\d+"),
    ("team_status", r"/agent/team-setup/status"),
    ("roster", r"/agent/actors"),
    ("profile", r"/team-member-profiles/\d+"),
    ("supplier_capacity", r"/supplier-capacity"),
    ("planning_readiness", r"/agent/planning/iterations/\d+/readiness"),
    ("approvals", r"/tasks/\d+/approvals"),
    ("routing_assessment", r"/agent/planning/tasks/\d+/routing-assessment"),
    ("reviewer_feasibility", r"/agent/tasks/\d+/reviewer-feasibility"),
    ("routing_preview", r"/agent/tasks/\d+/routing-preview"),
)


def read_name(path, body):
    """The fixed name of a read, or None for a write. The routing preview is a query that is sent with POST."""
    route = path.split("?", 1)[0]
    name = next((name for name, pattern in READ_NAMES if re.fullmatch(pattern, route)), "other")
    return name if body is None or name == "routing_preview" else None


class ReadTally:
    """Counts and durations of one poll's reads. It keeps no path, identifier, header, body or error text."""

    def __init__(self):
        self.new_poll()

    def new_poll(self):
        self.phase, self._rows = "dispatch", {}

    def _row(self, name):
        return self._rows.setdefault((name, self.phase), {
            "read": name, "pass": self.phase, "sent": 0, "reused": 0, "failed": 0, "throttled": 0, "ms": 0.0,
        })

    def reused(self, path):
        self._row(read_name(path, None))["reused"] += 1

    @contextmanager
    def request(self, path, body):
        """Count one request around its exchange, in which the caller notes the HTTP status it got."""
        seen, name = {}, read_name(path, body)
        if name is None:
            yield seen
            return
        row, started = self._row(name), time.monotonic()
        row["sent"] += 1
        try:
            yield seen
        except Exception:
            row["throttled" if seen.get("status") == 429 else "failed"] += 1
            raise
        finally:
            row["ms"] += (time.monotonic() - started) * 1000

    def rows(self):
        return [dict(row, ms=round(row["ms"])) for row in self._rows.values()]
