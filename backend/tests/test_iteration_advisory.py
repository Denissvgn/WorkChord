"""An independent reviewer's advisory between a frozen candidate and its expensive qualification."""

from datetime import datetime, timedelta
import json
import os
import subprocess
import sys

import pytest

from app.cli import iteration_advisory
from app.cli.iteration_publish import main
from tests.support.advisory import (
    ADMIN, CRITERION, REVIEWER, SECOND, WORKER, Delivery, commit, finding, git, longest_observed, model, person, words,
)


@pytest.fixture
def delivery(tmp_path, monkeypatch):
    return Delivery(tmp_path, monkeypatch)


def told(capsys):
    return capsys.readouterr().err


def shown(capsys):
    return json.loads(capsys.readouterr().out.splitlines()[-1])


def view(delivery, capsys):
    capsys.readouterr()
    assert delivery.cli(["advisory", "status", "--journal", delivery.journal], key=None) == 0
    return shown(capsys)


def refused(delivery, capsys, owner):
    """The gate names no job and says who acts next."""
    capsys.readouterr()
    delivery.gate(2)
    out = capsys.readouterr()
    assert not out.out and f"Next owner: {owner}" in out.err, out.err
    return out.err


def answered(delivery, name, key=REVIEWER, **answer):
    delivery.reply(name, key, **answer)
    delivery.accept(name)
    delivery.note()


def carried(delivery):
    return [(row["id"], row["head"], row["base_head"]) for row in json.loads(delivery.packet.read_text())["earlier_findings"]]


def fixed(*names, state="fixed", shown_by="The new check passes"):
    return [{"id": name, "state": state, "shown_by": shown_by} for name in names]


# -- before a full run ----------------------------------------------------------------------------


def test_blocking_findings_are_known_before_the_gate_names_a_job(delivery, capsys):
    delivery.ask()
    delivery.gate(2)
    delivery.reply(findings=[finding("F1"), finding("F2", statement="A replayed measurement is never sent")])
    delivery.accept()
    capsys.readouterr()
    delivery.gate(2)
    out = capsys.readouterr()
    assert not out.out and "Next owner: worker" in out.err and "1.8.F1, 1.8.F2" in out.err
    seen = view(delivery, capsys)
    entry, = seen["rounds"]
    assert [row["event"] for row in seen["order"]] == ["asked", "refused by ci-contract", "accepted", "refused by ci-contract"]
    assert {(row["id"], row["head"], row["base_head"]) for row in entry["open_findings"]} == {
        (name, delivery.head, delivery.base) for name in ("1.8.F1", "1.8.F2")}
    asked, accepted = (datetime.fromisoformat(seen["order"][index]["at"]) for index in (0, 2))
    assert entry["seconds_to_first_blocking_finding"] == (accepted - asked).total_seconds() >= 0
    assert [(row["gate"], row["head"], row["base_head"]) for row in seen["refusals"]] == [
        ("ci-contract", delivery.head, delivery.base)] * 2
    assert entry["answers"][0]["reviewer_states_answered_at"] != entry["answers"][0]["accepted_at"]


def test_a_clock_that_went_back_gives_no_time_to_the_first_finding(delivery, capsys):
    delivery.ask()
    delivery.reply(findings=[finding()])
    clock = iteration_advisory._clock
    delivery.monkeypatch.setattr(iteration_advisory, "_clock",
                                 lambda: (datetime.fromisoformat(clock()) - timedelta(hours=1)).isoformat())
    delivery.accept()
    assert view(delivery, capsys)["rounds"][0]["seconds_to_first_blocking_finding"] == "unknown"


@pytest.mark.parametrize("state, owner", [("asked", "reviewer"), ("blocked", "worker"), ("clear but not noted", "worker"),
                                          ("clear", None)])
def test_ci_contract_names_jobs_only_after_a_clear_and_noted_advisory(delivery, capsys, state, owner):
    delivery.ask()
    if state != "asked":
        delivery.reply(findings=[finding()] if state == "blocked" else [])
        delivery.accept()
    if state == "clear":
        delivery.note()
    capsys.readouterr()
    delivery.gate(2 if owner else 0)
    out = capsys.readouterr()
    if owner:
        assert not out.out and f"Next owner: {owner}" in out.err
        assert len(delivery.record()["refusals"]) == 1
    else:
        result = json.loads(out.out)
        assert result["component_jobs"] and result["advisory"]["state"] == "clear"
        assert not delivery.record()["refusals"]


@pytest.mark.parametrize("damage", ["missing", "unreadable", "no round", "another version", "another candidate", "another shape",
                                    "another repository", "another part"])
def test_a_journal_that_proves_nothing_refuses(delivery, capsys, damage):
    delivery.ask()
    delivery.reply()
    delivery.accept()
    delivery.note()
    record = delivery.record()
    if damage == "missing":
        delivery.journal.unlink()
    else:
        record.update({"no round": {"rounds": []}, "another version": {"kind": "workchord-advisory-v2"},
                       "another shape": {"rounds": [{}]}, "another repository": {"repository": "acme/other"},
                       "another part": {"part": "packet"}}.get(damage, {}))
        if damage == "another candidate":
            record["rounds"][0]["candidate"]["head"] = "e" * 40
        delivery.journal.write_text("{" if damage == "unreadable" else json.dumps(record))
    before = delivery.journal.read_bytes() if delivery.journal.exists() else None
    capsys.readouterr()
    delivery.gate(2)
    out = capsys.readouterr()
    assert not out.out and "Next owner: coordinator" in out.err
    if damage in {"no round", "another candidate", "another repository"}:
        refusal, = delivery.record()["refusals"]
        assert (refusal["head"], refusal["gate"]) == (delivery.head, "ci-contract")
    else:
        assert (delivery.journal.read_bytes() if delivery.journal.exists() else None) == before


@pytest.mark.parametrize("fault, reason", [
    ("failed", "Targeted checks failed: watch"), ("none", "Name the targeted checks"), ("path", "outside the allowed paths: src/watch"),
    ("sibling", "outside the allowed paths"), ("contract changed", "Contract contract was stated as changed"),
    ("contract unchanged", "Contract src/watch was stated as unchanged"), ("contract unknown", "Contract absent"),
    ("other head", "again for this head and base: watch"), ("other base", "again for this head and base: watch")])
def test_an_unfit_candidate_goes_back_to_the_worker_and_nothing_is_asked(delivery, capsys, fault, reason):
    check = json.loads(delivery.plan().read_text())["checks"][0]
    change = {"failed": {"checks": [{**check, "result": "failed", "observed": "2 failed"}]}, "none": {"checks": []},
              "path": {"allowed_paths": ["docs"]}, "sibling": {"allowed_paths": ["sr", "src/wat"]},
              "contract changed": {"contracts": {"contract": "changed"}},
              "contract unchanged": {"contracts": {"src/watch": "unchanged"}},
              "contract unknown": {"contracts": {"absent": "unchanged"}},
              "other head": {"checks": [{**check, "head": delivery.base}]},
              "other base": {"checks": [{**check, "base_head": "d" * 40}]}}[fault]
    delivery.ask(2, **change)
    error = told(capsys)
    assert reason in error and "Next owner: worker" in error
    assert not delivery.packet.exists()
    if fault == "failed":
        record = delivery.record()
        assert not record["rounds"]
        assert [(row["head"], row["base_head"], row["observed"]) for row in record["failed_checks"]] == [
            (delivery.head, delivery.base, "2 failed")]
        delivery.ask(2, **change)
        delivery.correct()
        delivery.ask()
        assert delivery.record()["failed_checks"] == record["failed_checks"]
    else:
        assert not delivery.journal.exists()


@pytest.mark.parametrize("moved, reason", [
    ("untracked", "Freeze the clean exact candidate before qualification"),
    ("uncommitted", "Freeze the clean exact candidate before qualification"),
    ("head", "Freeze the clean exact candidate before qualification"),
    ("target", "Authorized target moved; refresh the base before qualification")])
def test_a_candidate_that_nobody_froze_is_not_asked_about(delivery, capsys, moved, reason):
    if moved == "untracked":
        (delivery.root / "note").write_text("x")
    elif moved == "uncommitted":
        (delivery.root / "src/watch").write_text("x")
    elif moved == "head":
        commit(delivery.root, "later", {"src/watch": "later"})
    else:
        delivery.target = "f" * 40
    delivery.ask(2)
    assert reason in told(capsys)
    assert not delivery.journal.exists() and not delivery.packet.exists()
    assert main(["ci-contract", *map(str, delivery.target_arguments())]) == 2 and reason in told(capsys)


def test_a_restarted_request_never_asks_twice(delivery, monkeypatch):
    write = iteration_advisory.write_json_atomic

    def interrupted(path, value, **kwargs):
        if path == delivery.packet:
            raise KeyboardInterrupt
        write(path, value, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(iteration_advisory, "write_json_atomic", interrupted)
        with pytest.raises(KeyboardInterrupt):
            delivery.ask()
    asked = delivery.record()
    assert len(asked["rounds"]) == 1 and not delivery.packet.exists()
    delivery.ask()
    first = delivery.packet.read_bytes()
    assert delivery.record() == asked
    delivery.reply(findings=[finding()])
    delivery.accept()
    delivery.ask(required_tools=[])
    delivery.reply("second", SECOND)
    delivery.accept("second")
    delivery.packet.unlink()
    delivery.ask()
    assert delivery.packet.read_bytes() == first and len(delivery.record()["rounds"]) == 1


@pytest.mark.parametrize("changed", [{"required_tools": ["browser"]}, {"required_skills": {}}, {"contracts": {}},
                                     {"allowed_paths": ["src", "docs"]}, {"checks": "observed"}])
def test_a_changed_plan_for_an_asked_candidate_is_named_and_not_used(delivery, capsys, changed):
    delivery.ask()
    assert shown(capsys).get("plan") == "used"
    packet, before = delivery.packet.read_bytes(), delivery.record()
    if changed == {"checks": "observed"}:
        changed = {"checks": [{**json.loads(packet)["checks"][0], "observed": "41 passed"}]}
    delivery.ask(**changed)
    result = shown(capsys)
    assert result.get("plan") == "differs from the plan of this question and was not used"
    assert (result["round"], result["eligible"]) == (1, [8, 9])
    assert delivery.packet.read_bytes() == packet and delivery.record() == before
    delivery.ask()
    assert shown(capsys).get("plan") == "used"


def test_a_check_that_fails_after_the_question_is_recorded_and_leaves_the_round(delivery, capsys):
    delivery.ask()
    answered(delivery, "first")
    packet, rounds = delivery.packet.read_bytes(), delivery.record()["rounds"]
    failed = {**json.loads(packet)["checks"][0], "id": "limit", "result": "failed", "observed": "1 failed"}
    delivery.ask(2, checks=[failed])
    assert "Targeted checks failed: limit. Next owner: worker" in told(capsys)
    record = delivery.record()
    assert [(row["id"], row["head"]) for row in record["failed_checks"]] == [("limit", delivery.head)]
    assert record["rounds"] == rounds and delivery.packet.read_bytes() == packet
    delivery.gate()


def test_missing_evidence_has_to_come_from_this_qualification(delivery, capsys):
    delivery.ask()
    wanted = [{"name": name, "supplied_by": by, "reason": "Not shown yet"} for name, by in (
        ("Change scope", "ci"), ("full-suite", "hook"), ("The rendered page", "review"))]
    delivery.reply(missing_evidence=wanted)
    delivery.accept()
    delivery.note()
    capsys.readouterr()
    delivery.gate()
    assert shown(capsys)["advisory"]["missing_evidence"] == wanted
    delivery.reply("second", SECOND, missing_evidence=[{"name": "Weekly load test", "supplied_by": "ci", "reason": "Load"}])
    delivery.accept("second")
    delivery.note()
    capsys.readouterr()
    delivery.gate(2)
    assert "does not produce: Weekly load test" in told(capsys)


# -- a corrected candidate --------------------------------------------------------------------------


def test_a_correction_gets_a_new_round_and_old_findings_keep_their_revision(delivery, capsys):
    first = delivery.head
    delivery.ask()
    delivery.reply(findings=[finding()])
    delivery.accept()
    delivery.note()
    round_one = json.dumps(delivery.record()["rounds"][0])
    delivery.correct()
    delivery.gate(2)
    delivery.ask()
    packet = json.loads(delivery.packet.read_text())
    assert packet["earlier_findings"] == [{**finding(), "id": "1.8.F1", "head": first, "base_head": delivery.base}]
    assert packet["candidate"]["head"] == delivery.head
    delivery.gate(2)
    delivery.reply("again", earlier_findings=fixed("1.8.F1"))
    delivery.accept("again")
    delivery.note()
    capsys.readouterr()
    delivery.gate()
    assert shown(capsys)["advisory"]["open_findings"] == []
    assert json.dumps(delivery.record()["rounds"][0]) == round_one
    delivery.head = first
    git(delivery.root, "checkout", "-q", first)
    delivery.gate(2)
    assert "1.8.F1" in told(capsys)


def test_a_change_of_only_the_head_or_only_the_base_needs_a_new_answer(delivery, capsys):
    delivery.target = delivery.base = commit(delivery.root, "part of the target later", {"src/watch": "between"})
    old_base = git(delivery.root, "rev-parse", "HEAD~1")
    delivery.head = commit(delivery.root, "candidate", {"src/watch": "final"})
    new_base, delivery.base, delivery.target = delivery.base, old_base, old_base
    delivery.ask()
    delivery.reply()
    delivery.accept()
    delivery.note()
    delivery.gate()
    # The target moves to a commit that the head already contains.
    delivery.target = new_base
    delivery.gate(2)
    assert "Authorized target moved" in told(capsys)
    assert delivery.cli(["ci-contract", "--repository-root", delivery.root, "--head", delivery.head, "--base", delivery.base,
                         "--advisory", delivery.journal]) == 2
    assert "Supply the authorized target" in told(capsys)
    delivery.base = new_base
    delivery.gate(2)
    assert "No advisory was asked for this head and base" in told(capsys)
    delivery.ask()
    delivery.accept(code=0)
    assert [len(row["answers"]) for row in delivery.record()["rounds"]] == [1, 0]
    delivery.gate(2)
    delivery.reply("rebased")
    delivery.accept("rebased")
    delivery.note()
    delivery.gate()
    delivery.correct()
    delivery.gate(2)
    delivery.ask()
    assert [row["number"] for row in delivery.record()["rounds"]] == [1, 2, 3]


@pytest.mark.parametrize("moment", ["before accept", "after accept"])
@pytest.mark.parametrize("change", ["text", "criterion"])
def test_a_changed_brief_makes_the_advisory_outdated(delivery, capsys, moment, change):
    def move():
        task = delivery.server.task
        if change == "text":
            task["brief"]["scope"] = "The watch loop and its journal"
        else:
            task["brief"]["acceptance_criteria"][0]["revision"] = 2
        task.update(brief_revision=3, version=13)

    delivery.ask()
    delivery.reply()
    if moment == "before accept":
        move()
    delivery.accept()
    delivery.note()
    if moment == "after accept":
        delivery.gate()
        move()
    capsys.readouterr()
    delivery.gate(2)
    assert "the advisory is outdated" in told(capsys)
    assert len(delivery.record()["rounds"][0]["answers"]) == 1
    delivery.ask()
    assert len(delivery.record()["rounds"]) == 2


def test_another_ci_contract_makes_the_advisory_outdated(delivery, capsys):
    delivery.ask()
    delivery.reply()
    delivery.accept()
    record = delivery.record()
    record["rounds"][0]["candidate"]["ci_contract_sha256"] = "0" * 64
    delivery.journal.write_text(json.dumps(record))
    delivery.note()
    delivery.gate(2)
    assert "the advisory is outdated" in told(capsys)


def test_a_schedule_run_leaves_the_advisory_valid(delivery):
    delivery.ask()
    delivery.server.task["version"] += 3
    delivery.reply()
    delivery.accept()
    delivery.note()
    delivery.server.task["version"] += 3
    delivery.gate()
    delivery.ask()
    assert len(delivery.record()["rounds"]) == 1


@pytest.mark.parametrize("stated, reason", [
    ([], "1.8.F1"), (fixed("1.8.F1", shown_by=" "), "Say what shows that finding 1.8.F1 is fixed"),
    (fixed("1.8.F1", "1.8.F1"), "once: 1.8.F1"), (fixed("1.8.F9"), "once: 1.8.F1")])
def test_an_earlier_finding_cannot_disappear(delivery, capsys, stated, reason):
    delivery.ask()
    delivery.reply(findings=[finding()])
    delivery.accept()
    delivery.correct()
    delivery.ask()
    delivery.reply("again", code=2, earlier_findings=stated)
    assert reason in told(capsys) and not (delivery.reviews / "again.json").exists()
    delivery.reply("again", earlier_findings=fixed("1.8.F1"))
    answer = json.loads((delivery.reviews / "again.json").read_text())
    answer["assessment"]["earlier_findings"] = stated
    (delivery.reviews / "again.json").write_text(json.dumps(answer))
    delivery.accept("again", 2)
    assert not delivery.record()["rounds"][1]["answers"]


def test_a_carried_finding_stays_open_until_an_answer_shows_it_fixed(delivery):
    first = delivery.head
    delivery.ask()
    delivery.reply(findings=[finding()])
    delivery.accept()
    for _ in range(2):
        delivery.correct()
        delivery.ask()
        assert [(row["id"], row["head"]) for row in json.loads(delivery.packet.read_text())["earlier_findings"]] == [("1.8.F1", first)]


@pytest.mark.parametrize("moment", ["asked", "clear"])
def test_a_late_answer_stays_with_its_revision_and_closes_the_gate(delivery, capsys, moment):
    first = delivery.head
    delivery.ask()
    delivery.reply("late", SECOND, findings=[finding()])
    delivery.correct()
    delivery.ask()
    if moment == "clear":
        delivery.reply("again")
        delivery.accept("again")
        delivery.note()
        delivery.gate()
    delivery.accept("late")
    delivery.note()
    capsys.readouterr()
    delivery.gate(2)
    assert "ask again" in told(capsys)
    rounds = delivery.record()["rounds"]
    assert [row["answer"]["reviewer"]["actor_id"] for row in rounds[0]["answers"]] == [9]
    delivery.ask()
    delivery.ask()
    assert len(delivery.record()["rounds"]) == 3
    carried = json.loads(delivery.packet.read_text())["earlier_findings"]
    assert [(row["id"], row["head"]) for row in carried] == [("1.9.F1", first)]
    delivery.reply("third", earlier_findings=fixed("1.9.F1"))
    delivery.accept("third")
    delivery.note()
    delivery.gate()


def leave_in(delivery, state):
    """Ask about the present candidate and leave its round never asked, clear, or asked without an answer."""
    delivery.ask(*([2] if state == "never asked" else []), **({"required_tools": ["browser"]} if state == "never asked" else {}))
    if state == "clear":
        answered(delivery, "earlier")
        delivery.gate()


@pytest.mark.parametrize("stated", ["open", "fixed"])
@pytest.mark.parametrize("before", ["never asked", "clear", "asked"])
def test_a_finding_of_a_later_candidate_is_carried_to_an_earlier_one(delivery, capsys, before, stated):
    first = delivery.head
    leave_in(delivery, before)
    second = delivery.correct()
    delivery.ask()
    answered(delivery, "second", findings=[finding()])
    delivery.return_to(first)
    kept = json.dumps(delivery.record()["rounds"])
    assert "ask again" in refused(delivery, capsys, "coordinator")
    delivery.ask()
    delivery.ask()
    assert carried(delivery) == [("2.8.F1", second, delivery.base)]
    rounds = delivery.record()["rounds"]
    assert json.dumps(rounds[:2]) == kept and [row["candidate"]["head"] for row in rounds] == [first, second, first]
    refused(delivery, capsys, "reviewer")
    answered(delivery, "again", earlier_findings=fixed("2.8.F1", state=stated))
    if stated == "open":
        assert "2.8.F1" in refused(delivery, capsys, "worker")
        assert view(delivery, capsys)["rounds"][2]["state"] == "blocked"
    else:
        delivery.gate()
    assert json.dumps(delivery.record()["rounds"][:2]) == kept


def test_a_finding_answered_open_closes_the_gate_after_a_return(delivery, capsys):
    first = delivery.head
    delivery.ask(2, required_tools=["browser"])
    delivery.correct()
    delivery.ask()
    answered(delivery, "first", findings=[finding()])
    delivery.return_to(first)
    delivery.ask()
    assert [name for name, *_ in carried(delivery)] == ["2.8.F1"]
    answered(delivery, "again", earlier_findings=fixed("2.8.F1", state="open"))
    code = delivery.cli(["ci-contract", *delivery.target_arguments(), "--advisory", delivery.journal])
    assert code == 2, "the gate opened although the reviewer stated the carried finding 2.8.F1 as open"


@pytest.mark.parametrize("before", ["never asked", "clear", "asked"])
def test_a_finding_shown_fixed_elsewhere_leaves_an_earlier_candidate_as_it_was(delivery, capsys, before):
    first = delivery.head
    leave_in(delivery, before)
    delivery.correct()
    delivery.ask()
    answered(delivery, "second", findings=[finding()])
    delivery.correct()
    delivery.ask()
    answered(delivery, "third", earlier_findings=fixed("2.8.F1"))
    delivery.gate()
    delivery.return_to(first)
    kept = delivery.record()["rounds"]
    if before == "clear":
        delivery.gate()
        delivery.ask()
        assert delivery.record()["rounds"] == kept
        return
    refused(delivery, capsys, "reviewer" if before == "asked" else "coordinator")
    delivery.ask()
    assert delivery.record()["rounds"][:3] == kept
    assert len(delivery.record()["rounds"]) == (3 if before == "asked" else 4) and not carried(delivery)
    answered(delivery, "again")
    delivery.gate()


def test_a_finding_stays_open_on_the_candidate_where_it_was_made(delivery, capsys):
    delivery.ask()
    answered(delivery, "first", findings=[finding()])
    first = delivery.head
    delivery.correct()
    delivery.ask()
    answered(delivery, "second", earlier_findings=fixed("1.8.F1"))
    delivery.gate()
    delivery.return_to(first)
    assert "1.8.F1" in refused(delivery, capsys, "worker")
    delivery.ask()
    assert len(delivery.record()["rounds"]) == 2
    third = delivery.correct()
    delivery.ask()
    assert not carried(delivery)
    answered(delivery, "third", findings=[finding("F2")])
    delivery.return_to(first)
    assert "ask again" in refused(delivery, capsys, "coordinator")
    delivery.ask()
    assert carried(delivery) == [("1.8.F1", first, delivery.base), ("3.8.F2", third, delivery.base)]
    answered(delivery, "fourth", earlier_findings=fixed("1.8.F1", "3.8.F2"))
    error = refused(delivery, capsys, "worker")
    assert "1.8.F1" in error and "3.8.F2" not in error
    delivery.expect(0, delivery.proceed_arguments("The finding is disputed"))
    delivery.note()
    delivery.gate()


def test_a_finding_left_open_on_a_candidate_stays_open_there(delivery, capsys):
    delivery.ask()
    answered(delivery, "first", findings=[finding()])
    second = delivery.correct()
    delivery.ask()
    answered(delivery, "second", earlier_findings=fixed("1.8.F1"))
    delivery.gate()
    answered(delivery, "second too", SECOND, earlier_findings=fixed("1.8.F1", state="open"))
    assert "1.8.F1" in refused(delivery, capsys, "worker")
    delivery.correct()
    delivery.ask()
    answered(delivery, "third", earlier_findings=fixed("1.8.F1"), findings=[finding("F2")])
    delivery.return_to(second)
    delivery.ask()
    assert [name for name, *_ in carried(delivery)] == ["1.8.F1", "3.8.F2"]
    answered(delivery, "fourth", earlier_findings=fixed("1.8.F1", "3.8.F2"))
    error = refused(delivery, capsys, "worker")
    assert "1.8.F1" in error and "3.8.F2" not in error


# -- in WorkChord -----------------------------------------------------------------------------------


def test_each_question_and_answer_is_noted_once(delivery, capsys):
    delivery.ask()
    delivery.reply()
    delivery.accept()
    delivery.server.lose_reply = True
    delivery.note(code=2)
    assert "I/O failed" in told(capsys)
    delivery.note()
    delivery.server.claimed = False
    delivery.note()
    notes = delivery.server.notes()
    assert [row["part"] for row in notes] == ["question", "answer"]
    assert notes[0]["packet"]["candidate"]["head"] == delivery.head and "answer_format" not in notes[0]["packet"]
    assert notes[1]["answer"] == delivery.record()["rounds"][0]["answers"][0]["answer"]


def test_a_lost_claim_holds_for_the_pm_and_the_next_worker_notes_the_rest(delivery, capsys):
    delivery.ask()
    delivery.note()
    delivery.reply(findings=[finding()])
    delivery.accept()
    kept = delivery.record()
    delivery.server.claimed = False
    delivery.note(code=2)
    assert "1 advisory entries are not noted" in told(capsys)
    delivery.server.assigned = 6
    delivery.note(code=2)
    error = told(capsys)
    assert "no longer holds the task's assignment" in error and "Next owner: pm" in error
    assert delivery.record() == kept
    delivery.server.keys["next-key"] = 6
    delivery.server.roster[6] = person(6, "worker", 26)
    delivery.server.claimed = True
    delivery.note("next-key")
    delivery.note("next-key")
    assert [(row["actor_id"], row["payload"]["advisory"]["part"]) for row in delivery.server.timeline] == [
        (5, "question"), (6, "answer")]


# -- what it cannot do ------------------------------------------------------------------------------


@pytest.mark.parametrize("wrap", ["{}", "The reviewer wrote: {} and I agree"])
@pytest.mark.parametrize("part", ["packet", "answer", "status"])
def test_a_merge_authorization_refuses_the_text_of_an_advisory(delivery, capsys, part, wrap):
    from app.cli.iteration_ci import Hold, digest
    from app.cli.iteration_supervisor import _independent_review

    delivery.ask()
    delivery.reply()
    path = delivery.packet if part == "packet" else delivery.reviews / "first.json"
    if part == "status":
        path = delivery.state / "status.json"
        path.write_text(json.dumps(view(delivery, capsys)))
    with pytest.raises(Hold, match="An advisory is not an independent review"):
        _independent_review({"independent_review": wrap.replace("{}", path.read_text())}, {}, path, None)
    assert _independent_review({"independent_review": "Checked an advisory and every criterion"}, {}, path, None) == {
        "independent_review_sha256": digest("Checked an advisory and every criterion")}


@pytest.fixture
def qualified(tmp_path, monkeypatch):
    """A candidate with its real CI receipt, and the ``run`` command for it."""
    from tests.test_iteration_publish import setup

    monkeypatch.setenv("WORKCHORD_CI_QUALIFICATION_ROOT", str(tmp_path / "trusted"))
    monkeypatch.delenv("WORKCHORD_API_PREFIX", raising=False)
    monkeypatch.setenv("PATH", os.path.dirname(sys.executable) + os.pathsep + os.environ["PATH"])
    monkeypatch.syspath_prepend(os.path.join(os.path.dirname(__file__), "../../scripts/ci"))
    args = setup(tmp_path)

    def run(ci_receipt=args.ci_receipt):
        return main([str(part) for part in (
            "run", "--repository-root", args.repository_root, "--authorization", args.authorization, "--ci-receipt", ci_receipt,
            "--submission", args.submission, "--journal", args.journal, "--title", "Candidate", "--body", "Evidence")])
    return args, run


def test_an_advisory_is_no_ci_receipt(qualified, tmp_path, capsys):
    args, run = qualified
    advisory = tmp_path / "advisory.json"
    for part in ("journal", "packet", "answer"):
        advisory.write_text(json.dumps({"kind": "workchord-advisory-v1", "part": part, "revision": args.head, "rounds": []}))
        assert run(advisory) == 2 and "CI receipt is not passed" in told(capsys)
        assert not args.journal.exists()
    assert run() == 2 and "authorize the scoped publication" in told(capsys) and args.journal.exists()


@pytest.mark.parametrize("moved, reason", [("head", "not passed for this exact candidate head"),
                                           ("base_head", "CI receipt must cover every required project CI check")])
def test_a_receipt_of_another_revision_stays_refused(qualified, capsys, moved, reason):
    from app.cli.iteration_publish import project_ci_contract

    args, run = qualified
    authorization = json.loads(args.authorization.read_text())
    if moved == "base_head":
        # The target reached this very head, so only the base differs from the receipt.
        authorization["base_head"] = args.head
    else:
        git(args.repository_root, "commit", "--allow-empty", "-qm", "moved")
        authorization["head"] = git(args.repository_root, "rev-parse", "HEAD")
    contract, checks = project_ci_contract(args.repository_root, authorization["head"], authorization["base_head"])
    authorization.update(ci_contract_sha256=contract, required_ci_checks=checks)
    args.authorization.write_text(json.dumps(authorization))
    assert run() == 2 and reason in told(capsys)
    assert not args.journal.exists()


# -- going on without it ----------------------------------------------------------------------------


def test_the_pm_can_go_on_for_one_candidate_and_findings_stay_open(delivery, capsys, monkeypatch):
    delivery.ask()
    delivery.reply(findings=[finding()])
    delivery.accept()
    delivery.note()
    for reason in ("", "  "):
        assert delivery.cli(delivery.proceed_arguments(reason), key=None) == 2
        assert "Give the PM's reason" in told(capsys)
    with monkeypatch.context() as patch:
        patch.setattr(iteration_advisory, "write_json_atomic", lambda *_: (_ for _ in ()).throw(KeyboardInterrupt))
        with pytest.raises(KeyboardInterrupt):
            delivery.cli(delivery.proceed_arguments("The finding is disputed"), key=None)
    assert not delivery.record()["rounds"][0]["proceeding"]
    for _ in range(2):
        assert delivery.cli(delivery.proceed_arguments("The finding is disputed"), key=None) == 0
    assert [(row["reason"], row["open_findings"]) for row in delivery.record()["rounds"][0]["proceeding"]] == [
        ("The finding is disputed", ["1.8.F1"])]
    delivery.gate(2)
    assert "does not hold 1 entries" in told(capsys)
    delivery.note()
    assert delivery.server.notes()[-1]["open_findings"] == ["1.8.F1"]
    delivery.gate()
    assert shown(capsys)["advisory"] == {"round": 1, "state": "proceeding", "missing_evidence": [], "not_supplied": [],
                                         "open_findings": ["1.8.F1"]}
    delivery.reply("second", SECOND, findings=[finding()])
    delivery.accept("second")
    delivery.note()
    delivery.gate(2)
    assert "1.9.F1" in told(capsys)
    assert delivery.cli(delivery.proceed_arguments("Both are disputed"), key=None) == 0
    delivery.note()
    delivery.gate()
    delivery.correct()
    delivery.gate(2)
    delivery.ask()
    delivery.note()
    refused(delivery, capsys, "reviewer")
    assert [row["id"] for row in json.loads(delivery.packet.read_text())["earlier_findings"]] == ["1.8.F1", "1.9.F1"]


def test_the_pm_can_go_on_without_evidence_that_nothing_produces(delivery, capsys):
    delivery.ask()
    wanted = [{"name": name, "supplied_by": by, "reason": "Not shown yet"} for name, by in (
        ("Backend (sqllite)", "ci"), ("Change scope", "ci"), ("full-suit", "hook"))]
    answered(delivery, "first", missing_evidence=wanted)
    assert "does not produce: Backend (sqllite)" in refused(delivery, capsys, "coordinator")
    delivery.expect(0, delivery.proceed_arguments("The named job does not exist"))
    delivery.note()
    capsys.readouterr()
    delivery.gate()
    result = shown(capsys)["advisory"]
    assert result["missing_evidence"] == wanted and result["not_supplied"] == ["Backend (sqllite)"]


def test_a_decision_holds_only_while_it_lists_every_open_finding(delivery, capsys):
    delivery.ask()
    answered(delivery, "first", findings=[finding()])
    first = delivery.head
    delivery.expect(0, delivery.proceed_arguments("The finding is disputed"))
    delivery.note()
    delivery.gate()
    delivery.correct()
    delivery.ask()
    answered(delivery, "second", earlier_findings=fixed("1.8.F1", state="open"), findings=[finding("F2")])
    delivery.return_to(first)
    refused(delivery, capsys, "coordinator")
    # A new record opens the gate, although the round of this candidate does not carry the later finding.
    record = delivery.journal.read_bytes()
    capsys.readouterr()
    delivery.expect(0, delivery.proceed_arguments("Both are disputed"))
    assert shown(capsys)["open_findings"] == ["1.8.F1", "2.8.F2"]
    delivery.note()
    delivery.gate()
    delivery.journal.write_bytes(record)
    # So does a round that shows it fixed. The first record then lists everything that is open again.
    delivery.ask()
    answered(delivery, "third", earlier_findings=fixed("2.8.F2") + fixed("1.8.F1"))
    capsys.readouterr()
    delivery.gate()
    assert shown(capsys)["advisory"]["open_findings"] == ["1.8.F1"]
    kept = delivery.record()
    delivery.expect(0, delivery.proceed_arguments("Again"))
    assert shown(capsys)["reason"] == "The finding is disputed" and delivery.record() == kept


def test_nobody_eligible_is_recorded_and_a_later_reviewer_is_asked_in_the_same_round(delivery, capsys):
    delivery.server.roster[8]["eligible_model_bindings"] = delivery.server.roster[9]["eligible_model_bindings"] = [model(tools=())]
    delivery.ask(2)
    error = told(capsys)
    assert "tool host-shell is not declared" in error and "Next owner: pm" in error
    entry, = delivery.record()["rounds"]
    assert not delivery.packet.exists() and entry["packet"] is None and entry["candidate"]["head"] == delivery.head
    delivery.gate(2)
    assert "Nobody was eligible" in told(capsys)
    assert delivery.cli(delivery.proceed_arguments(), key=None) == 0
    delivery.gate(2)
    delivery.note()
    delivery.gate()
    delivery.server.roster[9]["eligible_model_bindings"] = [model()]
    delivery.ask()
    entry, = delivery.record()["rounds"]
    assert entry["eligible"] == [9] and entry["asked_at"] and len(entry["proceeding"]) == 1


# -- who may advise ---------------------------------------------------------------------------------


def test_two_reviewers_answer_from_the_packet_alone(delivery, tmp_path, capsys):
    delivery.ask()
    packet = delivery.packet.read_text()
    for private in ("session-of-the-worker", "c" * 32, str(tmp_path), "coordinator-key"):
        assert private not in packet
    assert {"goal", "scope", "exclusions", "criteria", "changed_files", "checks", "answer_format"} <= json.loads(packet).keys()
    for index, (name, key, harness, found) in enumerate((("first", REVIEWER, "codex", []), ("second", SECOND, "claude-code", [finding()]))):
        checkout = tmp_path / f"reviewer-{index}"
        git(tmp_path, "clone", "-q", str(delivery.root), str(checkout))
        copied = tmp_path / f"packet-{index}.json"
        copied.write_text(packet)
        delivery.reply(name, key, packet=copied, root=checkout, harness=harness, findings=found, session=f"own-{index}")
    delivery.accept("first")
    delivery.note()
    delivery.gate()
    delivery.accept("second")
    delivery.note()
    delivery.gate(2)
    entry, = view(delivery, capsys)["rounds"]
    assert [(row["reviewer"]["actor_id"], row["reviewer"]["profile_id"], row["observed_model"], row["reviewer"]["harness"]["kind"])
            for row in entry["answers"]] == [(8, 28, "reviewer@high", "codex"), (9, 29, "reviewer@high", "claude-code")]
    assert [row["id"] for row in entry["open_findings"]] == ["1.9.F1"]


def test_a_finding_stays_open_while_one_counted_answer_leaves_it_open(delivery, capsys):
    delivery.ask()
    delivery.reply(findings=[finding()])
    delivery.reply("other", SECOND, findings=[finding()])
    delivery.accept()
    delivery.accept("other")
    assert [row["id"] for row in view(delivery, capsys)["rounds"][0]["open_findings"]] == ["1.8.F1", "1.9.F1"]
    delivery.correct()
    delivery.ask()
    delivery.reply("again", earlier_findings=fixed("1.8.F1", "1.9.F1"))
    delivery.accept("again")
    delivery.reply("other again", SECOND, earlier_findings=fixed("1.8.F1") + fixed("1.9.F1", state="open"))
    assert view(delivery, capsys)["rounds"][1]["state"] == "clear"
    delivery.accept("other again")
    seen = view(delivery, capsys)["rounds"][1]
    assert seen["state"] == "blocked" and [row["id"] for row in seen["open_findings"]] == ["1.9.F1"]


@pytest.mark.parametrize("stated", ["fixed", "open"])
def test_an_answer_that_does_not_count_says_nothing_about_a_carried_finding(delivery, capsys, stated):
    delivery.ask()
    answered(delivery, "first", findings=[finding()])
    delivery.correct()
    delivery.ask()
    delivery.reply("unfit", SECOND, observed_model="another@high", earlier_findings=fixed("1.8.F1", state=stated))
    delivery.accept("unfit", 2)
    entry = view(delivery, capsys)["rounds"][1]
    assert entry["state"] == "asked" and [row["id"] for row in entry["open_findings"]] == ["1.8.F1"]
    answered(delivery, "again", earlier_findings=fixed("1.8.F1"))
    delivery.gate()


def test_one_counted_answer_leaves_a_later_finding_open_on_an_earlier_candidate(delivery, capsys):
    first = delivery.head
    delivery.ask(2, required_tools=["browser"])
    delivery.correct()
    delivery.ask()
    answered(delivery, "first", findings=[finding()])
    answered(delivery, "other", SECOND, findings=[finding()])
    delivery.return_to(first)
    delivery.ask()
    answered(delivery, "again", earlier_findings=fixed("2.8.F1", "2.9.F1"))
    delivery.gate()
    answered(delivery, "other again", SECOND, earlier_findings=fixed("2.8.F1") + fixed("2.9.F1", state="open"))
    error = refused(delivery, capsys, "worker")
    assert "2.9.F1" in error and "2.8.F1" not in error


def test_only_blocking_findings_close_the_gate(delivery, capsys):
    delivery.ask()
    delivery.reply(findings=[finding("Q", kind="question"), finding("O", kind="optional")])
    delivery.accept()
    delivery.note()
    delivery.gate()
    assert [row["id"] for row in view(delivery, capsys)["rounds"][0]["answers"][0]["findings"]] == ["1.8.Q", "1.8.O"]


def test_a_second_client_does_not_make_a_contributor_independent(delivery, capsys):
    server = delivery.server
    server.runs.insert(0, {"id": 30, "actor_id": 9, "assignment_id": 20, "status": "failed", "harness_sessions": []})
    server.roster[6] = person(6, "verifier", 25)
    server.keys["same-profile"] = 6
    delivery.ask()
    delivery.reply("worker", WORKER, code=2, harness="another-client")
    assert "This actor contributed to the task, whatever client it uses" in told(capsys)
    delivery.reply("earlier", SECOND, code=2)
    assert not (delivery.reviews / "worker.json").exists() and not (delivery.reviews / "earlier.json").exists()
    delivery.reply("same", "same-profile", findings=[finding()])
    delivery.accept("same", 2)
    delivery.reply("shared session", session="session-of-the-worker", harness="another-client", findings=[finding()])
    delivery.accept("shared session", 2)
    named = json.loads((delivery.reviews / "same.json").read_text())
    for name, actor in (("names the worker", 5), ("names an earlier worker", 9)):
        named["reviewer"]["actor_id"] = actor
        (delivery.reviews / f"{name}.json").write_text(json.dumps(named))
        delivery.accept(name, 2)
    entry, = view(delivery, capsys)["rounds"]
    assert [(row["reviewer"]["actor_id"], row["counted"], row["not_counted_because"].split("; ")[-1]) for row in entry["answers"]] == [
        (6, False, "its profile contributed to this task or is unknown"), (8, False, "its runtime session worked on this task"),
        (5, False, "it has no enabled model reviewer@high"), (9, False, "the actor contributed to this task")]
    assert all(row["findings"] for row in entry["answers"]) and not entry["open_findings"] and entry["state"] == "asked"
    delivery.correct()
    delivery.ask()
    assert json.loads(delivery.packet.read_text())["earlier_findings"] == []


@pytest.mark.parametrize("change, reason", [
    ({"eligible_model_bindings": [model(tools=("browser",))]}, "tool host-shell is not declared"),
    ({"eligible_model_bindings": [model(tools=())]}, "tool host-shell is not declared"),
    ({"profile": {"skills": [{"skill_key": "backend-python", "level": 2}]}}, "skill backend-python is below level 3"),
    ({"profile": {"skills": []}}, "skill backend-python is below level 3"),
    ({"eligible_model_bindings": []}, "it has no enabled model"),
    ({"enabled": False}, "it is not an active verifier"), ({"lifecycle_state": "draining"}, "it is not an active verifier"),
    ({"project_access": False}, "it has no access to the project"), ({"profile_id": None}, "its profile"),
    ({"role": "worker"}, "it is not an active verifier"), ({"role": "pm"}, "it is not an active verifier")])
@pytest.mark.parametrize("moment", ["asked", "accepted"])
def test_an_unfit_reviewer_is_named_with_the_reason(delivery, capsys, change, reason, moment):
    if moment == "accepted":
        delivery.ask()
        delivery.reply(findings=[finding()])
    delivery.server.roster[8].update(change)
    if moment == "asked":
        delivery.ask()
        entry, = view(delivery, capsys)["rounds"]
        assert entry["eligible"] == [9]
        if change.get("role") is None:
            row, = entry["not_eligible"]
            assert row["actor_id"] == 8 and any(reason in text for text in row["reasons"])
        return
    delivery.accept(code=2)
    row, = delivery.record()["rounds"][0]["answers"]
    assert row["counted"] is False and reason in row["reason"]
    assert view(delivery, capsys)["rounds"][0]["open_findings"] == []
    delivery.reply("second", SECOND)
    delivery.accept("second")
    delivery.note()
    delivery.gate()


def test_the_reported_model_must_be_one_of_the_reviewer(delivery):
    delivery.ask()
    delivery.reply(observed_model="another@high")
    delivery.accept(code=2)
    assert delivery.record()["rounds"][0]["answers"][0]["reason"] == "it has no enabled model another@high"


@pytest.mark.parametrize("fact, reason", [
    ("same publisher", "its publisher contributed to this task"), ("unknown publisher", "its publisher is unknown"),
    ("unknown contributor publisher", "the publisher of a contributor is unknown"),
    ("contributor without a profile", "the profile of contributor 5 is unknown"),
    ("contributor not in the roster", "the profile of contributor 7 is unknown"),
    ("manual provenance", "contributors that its runs do not name"), ("replacement", "contributors that its runs do not name"),
    ("supersession", "contributors that its runs do not name"), ("too many runs", "contributors that its runs do not name")])
def test_what_cannot_be_shown_independent_refuses(delivery, capsys, monkeypatch, fact, reason):
    server = delivery.server
    server.strict = "publisher" in fact
    if fact in {"same publisher", "unknown publisher"}:
        for actor in (8, 9):
            server.roster[actor]["eligible_model_bindings"] = [model(publisher="work" if fact == "same publisher" else None)]
    elif fact == "unknown contributor publisher":
        server.roster[5]["eligible_model_bindings"] = []
    elif fact == "contributor without a profile":
        server.roster[5]["profile_id"] = None
    elif fact == "contributor not in the roster":
        server.assignments.append({"id": 21, "actor_id": 7, "task_id": 41, "state": "fulfilled", "purpose": "execution"})
    elif fact == "too many runs":
        monkeypatch.setattr(iteration_advisory, "RUNS_READ", 1)
    else:
        title = {"manual provenance": "manual_provenance_recorded", "replacement": "task_replacement_recorded",
                 "supersession": "task_supersession_recorded"}[fact]
        server.timeline.append({"title": title, "payload": {}})
    delivery.ask(2)
    assert reason in told(capsys) and not delivery.packet.exists()


def test_another_publisher_is_eligible_when_the_project_asks_for_one(delivery, capsys):
    delivery.server.strict = True
    delivery.ask()
    delivery.reply()
    delivery.accept()
    assert delivery.record()["rounds"][0]["eligible"] == [8, 9]


@pytest.mark.parametrize("change", ["disabled", "began a run", "lost the tool"])
def test_the_reviewer_is_judged_when_the_answer_is_accepted(delivery, change):
    delivery.ask()
    delivery.reply(findings=[finding()])
    if change == "began a run":
        delivery.server.runs.append({"id": 40, "actor_id": 8, "assignment_id": 23, "status": "failed", "harness_sessions": []})
    else:
        delivery.server.roster[8].update({"disabled": {"enabled": False}, "lost the tool": {
            "eligible_model_bindings": [model(tools=())]}}[change])
    delivery.accept(code=2)
    delivery.reply("second", SECOND)
    delivery.accept("second")
    delivery.note()
    delivery.gate()


def test_the_same_answer_is_kept_once_and_another_one_holds(delivery, capsys):
    delivery.ask()
    delivery.reply()
    saved = (delivery.reviews / "first.json").read_bytes()
    delivery.reply()
    assert (delivery.reviews / "first.json").read_bytes() == saved
    delivery.reply(code=2, findings=[finding()])
    assert "already holds another answer" in told(capsys) and (delivery.reviews / "first.json").read_bytes() == saved
    delivery.accept()
    kept = delivery.record()
    delivery.accept()
    delivery.reply("changed", findings=[finding()])
    delivery.accept("changed", 2)
    assert "the first answer is kept" in told(capsys) and delivery.record() == kept


@pytest.mark.parametrize("fault, reason", [
    ("other commit", "Review a clean checkout of exactly"), ("dirty", "Review a clean checkout of exactly"),
    ("packet", "The packet was changed after the question"), ("no criterion", "findings.0.criterion"),
    ("other criterion", "names no criterion of the packet"), ("no reproduction", "findings.0.reproduction"),
    ("blank reproduction", "findings.0.reproduction"), ("same id", "Give each finding its own id"),
    ("verdict", "verdict: Extra inputs"), ("no work", "checked"), ("credential", "Credential-shaped value"),
    ("not a verifier", "active verifier's own credential")])
def test_an_answer_that_could_not_count_is_refused_before_it_is_saved(delivery, capsys, fault, reason):
    delivery.ask()
    answer, packet, key = {}, delivery.packet, REVIEWER
    if fault == "other commit":
        commit(delivery.root, "later", {"src/watch": "later"})
    elif fault == "dirty":
        (delivery.root / "scratch").write_text("x")
    elif fault == "packet":
        packet = delivery.state / "changed.json"
        packet.write_text(delivery.packet.read_text().replace("The watch loop", "Everything"))
    elif fault == "not a verifier":
        delivery.server.keys["pm-key"], key = 4, "pm-key"
    else:
        without = finding()
        without.pop({"no criterion": "criterion", "no reproduction": "reproduction"}.get(fault, "observed"))
        answer = {"no criterion": {"findings": [without]}, "no reproduction": {"findings": [without]},
                  "other criterion": {"findings": [finding(criterion={**CRITERION, "revision": 9})]},
                  "blank reproduction": {"findings": [finding(reproduction=" \n")]}, "same id": {"findings": [finding(), finding()]},
                  "verdict": {"verdict": "pass"}, "no work": {"checked": ""},
                  "credential": {"findings": [finding(observed="Authorization: Bearer abcdefghijklmnop123")]}}[fault]
    delivery.reply(key=key, code=2, packet=packet, **answer)
    assert reason in told(capsys) and not (delivery.reviews / "first.json").exists()


def test_the_longest_answer_can_be_noted_whatever_is_decided_about_the_reviewer(delivery, capsys):
    tools = [f"tool-{index}-that-no-model-declares" for index in range(20)]
    delivery.server.roster[8]["eligible_model_bindings"] = [model(tools=tools)]
    delivery.ask(required_tools=tools)
    answer = delivery.reviews / "first.json"
    delivery.reply(findings=[finding()])
    longest = longest_observed(answer)
    answer.unlink()
    delivery.reply(code=2, findings=[finding(observed=words(longest + 1))])
    assert "Shorten the assessment: Value error, Task event payload must not exceed 32768 bytes" in told(capsys)
    assert not answer.exists() and longest > 20_000
    delivery.reply(findings=[finding(observed=words(longest))])
    delivery.server.roster[8]["eligible_model_bindings"] = [model(tools=())]
    delivery.accept(code=2)
    assert len(delivery.record()["rounds"][0]["answers"][0]["reason"]) == 300
    delivery.note()
    assert [row["part"] for row in delivery.server.notes()] == ["question", "answer"]


def test_a_packet_that_was_changed_with_its_digest_belongs_to_no_question(delivery, capsys):
    from app.cli.iteration_ci import digest

    delivery.ask()
    packet = json.loads(delivery.packet.read_text())
    packet.pop("packet_sha256")
    packet["criteria"][0]["text"] = "Anything"
    delivery.packet.write_text(json.dumps({**packet, "packet_sha256": digest(packet)}))
    delivery.reply()
    delivery.accept(code=2)
    assert "belongs to no question of this journal" in told(capsys)


def test_the_journal_and_the_answers_stay_outside_the_checkout(delivery, capsys):
    delivery.journal = delivery.root / "advisory.json"
    delivery.ask(2)
    assert "outside the candidate checkout" in told(capsys) and not delivery.journal.exists()


def test_a_request_needs_one_running_attempt(delivery, capsys):
    delivery.server.runs[0]["status"] = "succeeded"
    delivery.ask(2)
    assert "no single running attempt" in told(capsys) and not delivery.journal.exists()


def test_an_advisory_journal_belongs_to_one_task(delivery, capsys):
    delivery.ask()
    record = {**delivery.record(), "task_id": 42}
    delivery.journal.write_text(json.dumps(record))
    delivery.ask(2)
    assert "belongs to another task" in told(capsys) and delivery.record() == record


def test_a_reason_with_a_credential_is_not_recorded(delivery, capsys):
    delivery.ask()
    before = delivery.record()
    for reason, said in (("Use postgresql://operator:hidden@db/app", "Credential-shaped"), (words(40_000), "Shorten the reason")):
        assert delivery.cli(delivery.proceed_arguments(reason), key=None) == 2
        assert said in told(capsys) and delivery.record() == before


def test_a_text_over_the_limit_is_refused_before_it_is_searched(delivery, monkeypatch, capsys):
    searched, search = [], iteration_advisory.ensure_secret_free
    monkeypatch.setattr(iteration_advisory, "ensure_secret_free", lambda value: searched.append(value) or search(value))
    delivery.ask()
    before = delivery.record()
    searched.clear()
    secret = "Use postgresql://operator:hidden@db/app "
    assert delivery.cli(delivery.proceed_arguments(secret + words(200_000)), key=None) == 2
    assert "Shorten the reason" in told(capsys) and not searched
    assert delivery.cli(delivery.proceed_arguments(secret), key=None) == 2
    assert "Credential-shaped" in told(capsys) and len(searched) == 1
    assert delivery.record() == before


# -- several processes ------------------------------------------------------------------------------


@pytest.mark.allow_network
def test_two_requests_and_two_answers_at_the_same_moment(delivery, tmp_path):
    with delivery.processes(tmp_path) as start:
        def together(*commands):
            started = [start(arguments, key) for arguments, key in commands]
            results = [(process.communicate(timeout=60), process.returncode) for process in started]
            for (_, error), code in results:
                assert code == 0 or "busy" in error, error
            return [code for _, code in results]

        codes = together(*[(delivery.request_arguments(), ADMIN)] * 2)
        assert 0 in codes and len(delivery.record()["rounds"]) == 1
        together((delivery.answer_arguments("first", harness="codex"), REVIEWER),
                 (delivery.answer_arguments("second", harness="claude-code", findings=[finding()]), SECOND))
        accepts = [(delivery.accept_arguments(name), ADMIN) for name in ("first", "second")]
        for command, code in zip(accepts, together(*accepts), strict=True):
            if code:
                assert together(command) == [0]
    entry, = delivery.record()["rounds"]
    assert sorted(row["answer"]["reviewer"]["actor_id"] for row in entry["answers"]) == [8, 9]
    assert all(row["counted"] for row in entry["answers"])


def test_a_lock_that_both_processes_missed_is_tried_again(delivery, monkeypatch, capsys):
    from app.cli import iteration_publish
    from app.cli.iteration_ci import Hold

    lock, tried = iteration_publish._journal_lock, []

    def contended(path):
        tried.append(path)
        if len(tried) < limit:
            raise Hold("Publication journal is busy or unavailable; resume with the same journal")
        return lock(path)

    monkeypatch.setattr(iteration_publish, "_journal_lock", contended)
    limit = 3
    delivery.ask()
    assert len(tried) == 3 and len(delivery.record()["rounds"]) == 1
    before, limit = delivery.record(), 10_000
    delivery.reply()
    delivery.accept(code=2)
    assert "busy" in told(capsys) and delivery.record() == before


# -- hooks ------------------------------------------------------------------------------------------


class Hooks:
    """A candidate with a targeted and a full hook, and an advisory journal for it."""

    def __init__(self, tmp, *, host="", repository=""):
        self.tmp, self.root, self.remote = tmp, tmp / "candidate", tmp / "provider.git"
        self.root.mkdir()
        git(self.root, "init", "-qb", "trunk")
        git(tmp, "init", "-q", "--bare", str(self.remote))
        git(self.root, "remote", "add", "origin", str(self.remote))
        script = f"import sys, pathlib; pathlib.Path({str(tmp)!r}, 'ran-' + sys.argv[1]).touch()"
        text = "".join(f'[hooks.{name}]\nargv = ["runtime", "run.py", "{name}"]\nworkdir = "."\ninputs = ["run.py"]\nlockfiles = []\n'
                       f'timeout_seconds = 20\nreceipt = "{name}"\nafter = {json.dumps(after)}\nreuse = true\n'
                       for name, after in (("targeted", []), ("full", []), ("report", ["full"])))
        self.base = commit(self.root, "base", {"run.py": script})
        git(self.root, "push", "-q", "origin", "trunk:refs/heads/trunk")
        git(self.root, "switch", "--no-track", "-qc", "feature", "trunk")
        self.head = commit(self.root, "candidate", {".workchord/repository.toml": (
            f'remote = "origin"\nremote_url = {json.dumps(str(self.remote), ensure_ascii=False)}\nbase_branch = "trunk"\n'
            f'authorized_stages = ["verify"]\n{repository}\n{text}')})
        self.host, self.journal = tmp / "host.toml", tmp / "advisory.json"
        quoted = {name: json.dumps(str(tmp / name), ensure_ascii=False) for name in ("state", "evidence", "provider.git")}
        self.host.write_text(
            f'target_url = {quoted["provider.git"]}\ntarget_branch = "trunk"\nauthorized_stages = ["verify"]\n'
            f'state_root = {quoted["state"]}\nevidence_root = {quoted["evidence"]}\nmax_jobs = 2\nqueue_timeout_seconds = 20\n{host}\n'
            f'[tools]\nruntime = "{sys.executable}"\n[toolchain_probes]\nruntime = ["--version"]\n[toolchain_files]\nruntime = []\n')

    def write(self, *answers, head=None, **entry):
        candidate = {"head": head or self.head, "base_head": self.base}
        rows = [{"answer": {"reviewer": {"actor_id": 8 + index}, "assessment": {
            "findings": [], "earlier_findings": [], "missing_evidence": [], **answer}}, "counted": True}
            for index, answer in enumerate(answers)]
        self.journal.write_text(json.dumps({"kind": "workchord-advisory-v1", "part": "journal", "refusals": [], "rounds": [
            {"number": 1, "candidate": candidate, "packet": {"earlier_findings": []}, "answers": rows, "proceeding": [], **entry}]}))

    def run(self, *names, advisory=True):
        argv = ["run-hooks", "--repository", self.root, "--host-profile", self.host, "--head", self.head, "--base-head", self.base]
        argv += [part for name in names for part in ("--hook", name)] + (["--advisory", self.journal] if advisory else [])
        return main([str(part) for part in argv])

    def ran(self):
        return {path.name.removeprefix("ran-") for path in self.tmp.glob("ran-*")}


@pytest.fixture(params=["host", "repository"])
def hooks(request, tmp_path):
    return Hooks(tmp_path, **{request.param: 'require_advisory = ["full"]'})


def test_a_listed_hook_starts_only_after_a_clear_advisory(hooks, capsys):
    hooks.write()
    for names in ([], ["full"], ["report"], ["targeted", "report"]):
        assert hooks.run(*names, advisory=False) == 2
        assert "Supply --advisory; these hooks start only after an advisory: full" in told(capsys)
        assert hooks.run(*names) == 2 and "Next owner: reviewer" in told(capsys)
    hooks.write({"findings": [finding()]})
    assert hooks.run("report") == 2 and "Next owner: worker" in told(capsys)
    assert not hooks.ran()
    refusal, = json.loads(hooks.journal.read_text())["refusals"]
    assert (refusal["gate"], refusal["head"], refusal["base_head"]) == ("run-hooks", hooks.head, hooks.base)
    assert hooks.run("targeted", advisory=False) == 0 and hooks.run("targeted") == 0
    assert hooks.ran() == {"targeted"}
    capsys.readouterr()
    hooks.write({})
    assert hooks.run("report") == 0 and hooks.ran() == {"targeted", "full", "report"}
    out = capsys.readouterr()
    assert set(json.loads(out.out)["hooks"]) == {"full", "report"} and json.loads(out.err)["advisory"]["state"] == "clear"


@pytest.mark.parametrize("damage", ["missing", "unreadable", "no round", "another version", "another candidate"])
def test_a_listed_hook_does_not_start_on_a_journal_that_proves_nothing(hooks, capsys, damage):
    hooks.write({}, head="e" * 40 if damage == "another candidate" else None)
    record = json.loads(hooks.journal.read_text())
    if damage == "missing":
        hooks.journal.unlink()
    elif damage == "unreadable":
        hooks.journal.write_text("{")
    elif damage != "another candidate":
        hooks.journal.write_text(json.dumps({**record, **({"rounds": []} if damage == "no round" else {"kind": "workchord-advisory-v2"})}))
    assert hooks.run("full") == 2
    assert "Next owner: coordinator" in told(capsys) and not hooks.ran()


@pytest.mark.parametrize("names", ['["absent"]', '"full"', "[1]"])
def test_a_requirement_that_names_no_hook_refuses_every_call(tmp_path, capsys, names):
    hooks = Hooks(tmp_path, host=f"require_advisory = {names}")
    hooks.write({})
    assert hooks.run("targeted") == 2 and hooks.run("targeted", advisory=False) == 2
    assert "require_advisory in the host profile must list hooks of this candidate" in told(capsys) and not hooks.ran()


def test_the_hosts_list_counts_when_the_candidate_drops_its_own(tmp_path):
    hooks = Hooks(tmp_path, host='require_advisory = ["full"]', repository="require_advisory = []")
    assert hooks.run("full", advisory=False) == 2 and not hooks.ran()


def test_an_advisory_without_a_list_guards_the_selected_hooks(tmp_path):
    hooks = Hooks(tmp_path)
    hooks.write()
    assert hooks.run("targeted") == 2 and not hooks.ran()
    assert hooks.run("targeted", advisory=False) == 0 and hooks.ran() == {"targeted"}


def test_missing_evidence_of_a_hook_has_to_be_selected(hooks, capsys):
    hooks.write({"missing_evidence": [{"name": "report", "supplied_by": "hook", "reason": "Unshown"},
                                      {"name": "Backend (sqlite)", "supplied_by": "ci", "reason": "Unshown"}]})
    assert hooks.run("full") == 2 and "does not produce: report" in told(capsys) and not hooks.ran()
    assert hooks.run("report") == 0
    listed = json.loads(told(capsys))["advisory"]["missing_evidence"]
    assert [(row["name"], row["supplied_by"]) for row in listed] == [("report", "hook"), ("Backend (sqlite)", "ci")]


def test_a_hook_that_does_not_exist_is_listed_after_the_pms_decision(hooks, capsys):
    wanted = [{"name": "ful", "supplied_by": "hook", "reason": "Misspelled"}]
    hooks.write({"missing_evidence": wanted})
    assert hooks.run("full") == 2 and "does not produce: ful." in told(capsys) and not hooks.ran()
    hooks.write({"missing_evidence": wanted}, proceeding=[{"reason": "No such hook", "open_findings": []}])
    assert hooks.run("full") == 0 and hooks.ran() == {"full"}
    result = json.loads(told(capsys))["advisory"]
    assert (result["state"], result["missing_evidence"], result["not_supplied"]) == ("proceeding", wanted, ["ful"])


def test_a_refusal_stands_where_the_journal_cannot_be_written(hooks, monkeypatch, capsys):
    hooks.write()

    def denied(*_args, **_kwargs):
        raise PermissionError(13, "denied")

    monkeypatch.setattr(iteration_advisory, "write_json_atomic", denied)
    assert hooks.run("full") == 2 and "Next owner: reviewer" in told(capsys) and not hooks.ran()


def test_the_command_starts_as_installed(delivery):
    from tests.support.advisory import CLI

    result = subprocess.run([str(CLI), "advisory", "status", "--journal", str(delivery.journal)], capture_output=True, text=True,
                            env={"PATH": os.environ["PATH"]}, timeout=60)
    assert result.returncode == 2 and result.stderr.startswith("HOLD: ")
