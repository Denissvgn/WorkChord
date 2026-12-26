"""Put an independent reviewer's advisory between a frozen candidate and its expensive qualification.

The coordinator asks, a reviewer answers from the packet alone, the coordinator
checks the reviewer and keeps the answer, and the worker notes both in
WorkChord. The journal's state then opens or refuses one thing: the start of an
expensive qualification. An advisory is never a verdict and carries none, so it
opens no formal review, replaces no qualification, authorizes no merge and
closes no task.

A finding belongs to the round, and so to the head and base, in which it was
made. Rounds are only added; what stands now is worked out from all of them.
"""

from __future__ import annotations

from contextlib import ExitStack, contextmanager, suppress
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import random
import sqlite3
import sys
import time
from typing import Annotated, Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.autonomy.canonical import ensure_secret_free
from app.ci_scope import changed_paths
from app.cli import iteration_publish as publication
from app.cli.iteration_ci import (
    Hold, digest, journal_text, load_json, naming_files_beside, project_ci_jobs, write_json_atomic,
)
from app.cli.iteration_hooks import hook_dependencies
from app.cli.iteration_profiles import load_profiles
from app.cli.iteration_supervisor import _task_basis
from app.schemas.agent import TaskEventCreate


MARK = "workchord-advisory-v1"
EVENT = "agent.checkpoint"
REASON_LENGTH = 300
# Contributions that the runs and assignments of a task do not name.
OTHER_CONTRIBUTIONS = {"manual_provenance_recorded", "task_replacement_recorded", "task_supersession_recorded"}
RUNS_READ = 200


class AdvisoryHold(Hold):
    """The advisory needs someone's step; the message names who."""

    def __init__(self, message: str, owner: str):
        super().__init__(f"{message}. Next owner: {owner}")
        self.owner = owner


# -- what people write ----------------------------------------------------------------------------

Text = Annotated[str, Field(pattern=r"\S")]
Revision = Annotated[str, Field(pattern=r"^[0-9a-f]{40}$")]


class _Written(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class TargetedCheck(_Written):
    id: Text
    command: Text
    head: Revision
    base_head: Revision
    result: Literal["passed", "failed"]
    observed: str = ""


class RequestPlan(_Written):
    """What the PM supplies: where the change may go, which contracts it touches, and what a reviewer needs."""

    allowed_paths: list[Text]
    contracts: dict[str, Literal["changed", "unchanged"]] = {}
    checks: list[TargetedCheck]
    required_tools: list[Text]
    required_skills: dict[str, int]


class CriterionReference(_Written):
    id: Text
    revision: int


class AdvisoryFinding(_Written):
    id: Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,40}$")]
    kind: Literal["blocking", "question", "optional"]
    criterion: CriterionReference
    statement: Text
    reproduction: Text
    expected: Text
    observed: Text


class EarlierFinding(_Written):
    id: Text
    state: Literal["fixed", "open"]
    shown_by: str = ""


class MissingEvidence(_Written):
    name: Text
    supplied_by: Literal["ci", "hook", "review"]
    reason: Text


class AdvisoryAssessment(_Written):
    observed_model: Text
    checked: Text
    findings: list[AdvisoryFinding]
    earlier_findings: list[EarlierFinding]
    missing_evidence: list[MissingEvidence]


def _validated(model, value, what, owner):
    try:
        return model.model_validate(value).model_dump(mode="json")
    except ValidationError as exc:
        # The value itself can be long or private, so only its place and the rule are repeated.
        wrong = "; ".join(f"{'.'.join(map(str, row['loc']))}: {row['msg']}" for row in exc.errors()[:5])
        raise AdvisoryHold(f"Correct {what} ({wrong})", owner) from None


# -- the journal and what stands in it --------------------------------------------------------------


def _clock():
    return datetime.now(timezone.utc).isoformat()


def _read_part(path, part, purpose):
    value = load_json(path, purpose)
    if value.get("kind") != MARK or value.get("part") != part:
        raise Hold(f"Expected {purpose} in the format {MARK}")
    return value


@contextmanager
def _locked_journal(path):
    """Take the journal's lock. Two processes that try at the same instant can both be refused, so try a little longer."""
    with naming_files_beside(path.parent), ExitStack() as stack:
        for attempts_left in reversed(range(20)):
            try:
                stack.enter_context(publication._journal_lock(path))
                break
            except Hold:
                if not attempts_left:
                    raise
                time.sleep(random.uniform(0.02, 0.1))
        yield


@contextmanager
def _open_journal(path):
    """Hold the journal's lock while it is read, decided on and written."""
    with _locked_journal(path):
        yield _read_part(path, "journal", "the advisory journal")


def _counted(entry):
    return [answer for answer in entry["answers"] if answer["counted"]]


def _finding_id(entry, answer, finding):
    return f"{entry['number']}.{answer['answer']['reviewer']['actor_id']}.{finding['id']}"


def _carried(entry):
    return {row["id"] for row in (entry["packet"] or {}).get("earlier_findings", [])}


def _made(entry):
    """The blocking findings of the round's counted answers, with the head and base on which they were made."""
    revision = {key: entry["candidate"][key] for key in ("head", "base_head")}
    return {(name := _finding_id(entry, answer, row)): {**row, "id": name, **revision} for answer in _counted(entry)
            for row in answer["answer"]["assessment"]["findings"] if row["kind"] == "blocking"}


def _open_findings(journal, candidate):
    """The blocking findings that no round shows fixed, and those made or left open on this very candidate."""
    found, fixed, own = {}, set(), set()
    for entry in journal["rounds"]:
        stated = [row for answer in _counted(entry) for row in answer["answer"]["assessment"]["earlier_findings"]]
        left_open = {row["id"] for row in stated if row["state"] == "open"}
        found |= _made(entry)
        fixed |= {row["id"] for row in stated} - left_open
        if entry["candidate"] == candidate:
            own |= _made(entry).keys() | left_open
    return {name: row for name, row in found.items() if name in own or name not in fixed}


def _outdated(journal, entry):
    """Whether the round misses an open finding, or was never asked and is no longer the last one."""
    if entry["packet"] is None:
        return entry is not journal["rounds"][-1]
    return bool(_open_findings(journal, entry["candidate"]).keys() - _carried(entry) - _made(entry).keys())


def _decision(journal, candidate):
    """The PM's latest record for this candidate that lists every finding open for it now."""
    standing = _open_findings(journal, candidate).keys()
    records = [record for entry in journal["rounds"] if entry["candidate"] == candidate for record in entry["proceeding"]]
    return next((record for record in reversed(records) if standing <= set(record["open_findings"])), None)


def _round_state(journal, entry):
    """The state of one round, who acts next, and why."""
    standing = _open_findings(journal, entry["candidate"])
    if _decision(journal, entry["candidate"]):
        return "proceeding", "coordinator", "The PM decided to go on without an advisory"
    if _outdated(journal, entry):
        return "outdated", "coordinator", "The round misses an open finding of another round, or was never asked; ask again"
    if entry["packet"] is None:
        return "nobody_eligible", "pm", "Nobody was eligible to advise on this candidate"
    if not _counted(entry):
        return "asked", "reviewer", "The advisory is asked and not answered"
    if standing:
        return "blocked", "worker", f"Blocking findings are open: {', '.join(sorted(standing))}"
    return "clear", "coordinator", "No blocking finding is open"


def _current_round(journal, head, base):
    matching = [entry for entry in journal["rounds"]
                if (entry["candidate"]["head"], entry["candidate"]["base_head"]) == (head, base)]
    if not matching:
        raise AdvisoryHold("No advisory was asked for this head and base", "coordinator")
    return matching[-1]


# -- what WorkChord keeps ---------------------------------------------------------------------------


def _entries(journal):
    """Every question, answer and decision as the payload of its task event."""
    for entry in journal["rounds"]:
        common = {"kind": MARK, "round": entry["number"]}
        if entry["packet"]:
            # A carried finding is in the event of the answer that made it, and the form never changes in this version.
            packet = {key: value for key, value in entry["packet"].items() if key != "answer_format"}
            packet["earlier_findings"] = sorted(_carried(entry))
            yield {**common, "part": "question", "asked_at": entry["asked_at"], "packet": packet}
        for answer in entry["answers"]:
            yield {**common, "part": "answer", **answer}
        for record in entry["proceeding"]:
            yield {**common, "part": "proceeding", "candidate": entry["candidate"], **record}


def _require_event(entry, owner, shorten):
    """Refuse now what the server would refuse as an event later, or what must not be kept."""
    try:
        # The size comes first, because the search can need seconds for one endless word.
        TaskEventCreate(event_type=EVENT, payload={"advisory": entry})
        ensure_secret_free(entry)
    except ValidationError as exc:
        raise AdvisoryHold(f"Shorten {shorten}: {exc.errors()[0]['msg']}", owner) from None
    except ValueError as exc:
        raise AdvisoryHold(f"Remove what must not be kept: {exc}", owner) from None


def _not_noted(journal, timeline):
    noted = [item["payload"].get("advisory") for item in timeline if item["title"] == EVENT]
    return [entry for entry in _entries(journal) if entry not in noted]


# -- who may advise ---------------------------------------------------------------------------------


def _reviewer_facts(client, task):
    """Read once what decides about every reviewer; what cannot be resolved refuses all of them."""
    runs = client._read("agent/runs", {"task_id": task["id"], "limit": RUNS_READ})
    roster = {row["id"]: row for row in client._read("agent/actors", {"include_disabled": "true"})}
    strict = client._read(f"projects/{task['project_id']}")["require_different_review_publisher"]
    contributors = {run["actor_id"] for run in runs}
    contributors |= {row["actor_id"] for row in client.assignments(task["id"], "execution") if row["state"] in {"accepted", "fulfilled"}}
    profiles = {actor: (roster.get(actor) or {}).get("profile_id") for actor in contributors}
    general = [f"the profile of contributor {actor} is unknown" for actor, profile in sorted(profiles.items()) if not profile]
    if len(runs) >= RUNS_READ or {item["title"] for item in client.timeline(task["id"])} & OTHER_CONTRIBUTIONS:
        general.append("the task has contributors that its runs do not name")
    publishers = {(binding.get("model_catalog") or {}).get("publisher_key") for actor in contributors
                  for binding in (roster.get(actor) or {}).get("eligible_model_bindings") or [{}]}
    if strict and None in publishers:
        general.append("the publisher of a contributor is unknown")
    return {"roster": roster, "contributors": contributors, "profiles": set(profiles.values()), "general": general,
            "publishers": publishers if strict else None,
            "sessions": {row["session_id"] for run in runs for row in run["harness_sessions"]},
            "running": [run for run in runs if run["status"] == "running"]}


def _binding_problems(binding, facts, tools):
    problems = [f"tool {tool} is not declared" for tool in tools if tool not in (binding["tool_tags"] or [])]
    if facts["publishers"] is not None:
        publisher = (binding["model_catalog"] or {}).get("publisher_key")
        if not publisher:
            problems.append("its publisher is unknown")
        elif publisher in facts["publishers"]:
            problems.append("its publisher contributed to this task")
    return problems


def _reviewer_problems(facts, actor_id, packet, *, alias=None, session=None):
    """Why this actor cannot advise on the packet; empty when it can."""
    row = facts["roster"].get(actor_id)
    if row is None:
        return ["the actor is not in the roster"]
    problems = list(facts["general"])
    if row["role"] != "verifier" or row["enabled"] is not True or row["lifecycle_state"] != "active":
        problems.append("it is not an active verifier")
    if row["project_access"] is not True:
        problems.append("it has no access to the project")
    if actor_id in facts["contributors"]:
        problems.append("the actor contributed to this task")
    elif not row["profile_id"] or row["profile_id"] in facts["profiles"]:
        problems.append("its profile contributed to this task or is unknown")
    if session is not None and session in facts["sessions"]:
        problems.append("its runtime session worked on this task")
    levels = {skill["skill_key"]: skill["level"] for skill in (row["profile"] or {}).get("skills", [])}
    problems += [f"skill {name} is below level {level}" for name, level in packet["required_skills"].items()
                 if levels.get(name, 0) < level]
    bindings = [binding for binding in row["eligible_model_bindings"]
                if alias is None or (binding["model_catalog"] or {}).get("configured_model_alias") == alias]
    if not bindings:
        return [*problems, "it has no enabled model" + (f" {alias}" if alias else "")]
    return problems + min((_binding_problems(binding, facts, packet["required_tools"]) for binding in bindings), key=len)


# -- the steps --------------------------------------------------------------------------------------


def _outside(root, *paths):
    if any(path.resolve().is_relative_to(root) for path in paths):
        raise Hold("Keep the advisory's files outside the candidate checkout")


def _show(**result):
    print(json.dumps(result, sort_keys=True))


def _check_plan(plan, root, head, base):
    """Hold for the worker unless the frozen change is what the plan says and its targeted checks passed."""
    if not plan["checks"]:
        raise AdvisoryHold("Name the targeted checks of this candidate and their results", "worker")
    moved = [check["id"] for check in plan["checks"] if (check["head"], check["base_head"]) != (head, base)]
    if moved:
        raise AdvisoryHold(f"Run the targeted checks again for this head and base: {', '.join(moved)}", "worker")
    changed = changed_paths(base, head, root)
    outside = [path for path in changed
               if not any(path == allowed or path.startswith(allowed.rstrip("/") + "/") for allowed in plan["allowed_paths"])]
    if outside:
        raise AdvisoryHold(f"The candidate changes files outside the allowed paths: {', '.join(outside[:10])}", "worker")
    for path, stated in plan["contracts"].items():
        known = publication._git(root, "ls-tree", "--name-only", head, "--", path)
        if (path in changed) != (stated == "changed") or not (known or path in changed):
            raise AdvisoryHold(f"Contract {path} was stated as {stated}, which the candidate does not show", "worker")
    return changed


def _keep_failed_checks(journal, plan):
    failed = [{key: check[key] for key in ("id", "command", "head", "base_head", "observed")}
              for check in plan["checks"] if check["result"] == "failed"]
    known = [{key: value for key, value in row.items() if key != "recorded_at"} for row in journal["failed_checks"]]
    journal["failed_checks"] += [{**row, "recorded_at": _clock()} for row in failed if row not in known]
    return [row["id"] for row in failed]


def _ask_question(args):
    root = args.repository_root.resolve()
    _outside(root, args.journal, args.packet)
    publication.require_frozen_candidate(args)
    plan = _validated(RequestPlan, load_json(args.plan, "the advisory plan"), "the advisory plan", "coordinator")
    _require_event(plan, "coordinator", "the advisory plan")
    contract, _ = project_ci_jobs(root, args.head, args.base)
    with _locked_journal(args.journal), ExitStack() as resources:
        client = _coordinator(resources)
        scope = {"instance": client.origin, "repository": args.target_repository, "task_id": args.task_id}
        journal = (_read_part(args.journal, "journal", "the advisory journal") if args.journal.exists() else
                   {"kind": MARK, "part": "journal", **scope, "rounds": [], "failed_checks": [], "refusals": []})
        if any(journal[key] != value for key, value in scope.items()):
            raise Hold("This advisory journal belongs to another task, repository or WorkChord instance")
        changed = _check_plan(plan, root, args.head, args.base)
        if failed := _keep_failed_checks(journal, plan):
            write_json_atomic(args.journal, journal)
            raise AdvisoryHold(f"Targeted checks failed: {', '.join(failed)}", "worker")
        task = client.task(args.task_id)
        candidate = {"head": args.head, "base_head": args.base, "ci_contract_sha256": contract, **_task_basis(task)}
        entry = next((row for row in reversed(journal["rounds"]) if row["candidate"] == candidate), None)
        if entry is None or _outdated(journal, entry):
            entry = {"number": len(journal["rounds"]) + 1, "candidate": candidate, "recorded_at": _clock(), "asked_at": None,
                     "packet": None, "eligible": [], "not_eligible": [], "answers": [], "proceeding": []}
            journal["rounds"].append(entry)
        if entry["packet"] is None:
            _fill_round(client, journal, entry, task, plan, changed)
            write_json_atomic(args.journal, journal)
        state, owner, reason = _round_state(journal, entry)
        if entry["packet"] is None:
            names = "; ".join(f"{row['actor_id']}: {', '.join(row['reasons'])}" for row in entry["not_eligible"])
            raise AdvisoryHold(f"No reviewer is eligible, so nothing was asked ({names or 'the roster has no verifier'})", "pm")
        write_json_atomic(args.packet, entry["packet"])
    _show(round=entry["number"], state=state, next_owner=owner, reason=reason, eligible=entry["eligible"],
          not_eligible=entry["not_eligible"], packet_sha256=entry["packet"]["packet_sha256"],
          plan="used" if entry["plan_sha256"] == digest(plan) else "differs from the plan of this question and was not used")
    return 0


def _fill_round(client, journal, entry, task, plan, changed):
    """Ask in this round, or keep in it that nobody could be asked."""
    facts = _reviewer_facts(client, task)
    if task["status"] != "active" or len(facts["running"]) != 1:
        raise AdvisoryHold("The task has no single running attempt whose candidate could be advised on", "pm")
    needs = {key: plan[key] for key in ("required_tools", "required_skills")}
    problems = {row["id"]: _reviewer_problems(facts, row["id"], needs) for row in facts["roster"].values()
                if row["role"] == "verifier"}
    entry["eligible"] = sorted(actor for actor, reasons in problems.items() if not reasons)
    entry["not_eligible"] = [{"actor_id": actor, "reasons": reasons} for actor, reasons in sorted(problems.items()) if reasons]
    if not entry["eligible"]:
        return
    brief = task["brief"]
    packet = {
        "kind": MARK, "part": "packet", "round": entry["number"], "candidate": entry["candidate"],
        **{key: journal[key] for key in ("instance", "repository", "task_id")}, "title": task["title"],
        **{key: brief.get(key) for key in ("goal", "scope", "exclusions")},
        "criteria": [{key: row.get(key) for key in ("id", "revision", "text", "verification")}
                     for row in brief["acceptance_criteria"]],
        "changed_files": changed, "contracts": plan["contracts"], "checks": plan["checks"], **needs,
        "contributors": sorted(facts["contributors"]),
        "earlier_findings": list(_open_findings(journal, entry["candidate"]).values()),
        "answer_format": AdvisoryAssessment.model_json_schema(),
    }
    entry.update(packet={**packet, "packet_sha256": digest(packet)}, plan_sha256=digest(plan), asked_at=_clock())
    _require_event(next(row for row in _entries({"rounds": [entry]}) if row["part"] == "question"), "coordinator",
                   "the brief's goal, scope, exclusions and criteria, or the plan's checks")


def _check_assessment(assessment, packet):
    criteria = {(row["id"], row["revision"]) for row in packet["criteria"]}
    names = [row["id"] for row in assessment["findings"]]
    if len(set(names)) != len(names):
        raise AdvisoryHold("Give each finding its own id", "reviewer")
    for finding in assessment["findings"]:
        if (finding["criterion"]["id"], finding["criterion"]["revision"]) not in criteria:
            raise AdvisoryHold(f"Finding {finding['id']} names no criterion of the packet at its revision", "reviewer")
    stated = [row["id"] for row in assessment["earlier_findings"]]
    expected = [row["id"] for row in packet["earlier_findings"]]
    if sorted(stated) != sorted(expected):
        raise AdvisoryHold(f"State each earlier finding of the packet once: {', '.join(expected) or 'none'}; "
                           f"stated: {', '.join(stated) or 'none'}", "reviewer")
    for row in assessment["earlier_findings"]:
        if row["state"] == "fixed" and not row["shown_by"].strip():
            raise AdvisoryHold(f"Say what shows that finding {row['id']} is fixed", "reviewer")


def _require_notable(answer):
    """The answer's event must fit whatever the coordinator will decide about the reviewer."""
    longest = {"accepted_at": _clock(), "counted": False, "reason": "\0" * REASON_LENGTH}
    _require_event({"kind": MARK, "round": 10 ** 9, "part": "answer", "answer": answer, **longest}, "reviewer",
                   "the assessment")


def _write_answer(args):
    root = args.repository_root.resolve()
    _outside(root, args.packet, args.answer)
    packet = _read_part(args.packet, "packet", "the advisory packet")
    if digest({key: value for key, value in packet.items() if key != "packet_sha256"}) != packet["packet_sha256"]:
        raise AdvisoryHold("The packet was changed after the question", "coordinator")
    head = packet["candidate"]["head"]
    if publication._git(root, "rev-parse", "HEAD") != head or publication._git(root, "status", "--porcelain", "--untracked-files=all"):
        raise AdvisoryHold(f"Review a clean checkout of exactly {head}", "reviewer")
    assessment = _validated(AdvisoryAssessment, load_json(args.assessment, "the assessment"), "the assessment", "reviewer")
    _check_assessment(assessment, packet)
    with ExitStack() as resources:
        client = _agent(packet, resources)
        capabilities = client.get("/agent/capabilities")
    actor = capabilities["actor"]
    if actor["id"] in packet["contributors"]:
        raise AdvisoryHold("This actor contributed to the task, whatever client it uses, and cannot advise on it", "coordinator")
    if (actor["role"] != "verifier" or actor["enabled"] is not True or actor["lifecycle_state"] != "active"
            or "verification:write" not in capabilities["scopes"]):
        raise AdvisoryHold("An advisory needs an active verifier's own credential", "coordinator")
    answer = {"kind": MARK, "part": "answer", "packet_sha256": packet["packet_sha256"], "answered_at": _clock(),
              "reviewer": {"actor_id": actor["id"], "profile_id": actor.get("profile_id"),
                           "harness": {"kind": args.harness, "session_id": args.session}},
              "assessment": assessment}
    _require_notable(answer)
    if args.answer.exists():
        saved = load_json(args.answer, "the advisory answer")
        if {**saved, "answered_at": None} != {**answer, "answered_at": None}:
            raise AdvisoryHold("This file already holds another answer, which is kept", "reviewer")
        answer = saved
    else:
        write_json_atomic(args.answer, answer)
    _show(packet_sha256=answer["packet_sha256"], reviewer=answer["reviewer"], answer_sha256=digest(answer))
    return 0


class AdvisoryReviewer(_Written):
    actor_id: int
    profile_id: int | None
    harness: dict[str, str | None]


class AdvisoryAnswer(_Written):
    """The reviewer's file. It is read again as a whole, because only the reviewer's own process wrote it."""

    kind: Literal["workchord-advisory-v1"]
    part: Literal["answer"]
    packet_sha256: str
    answered_at: str
    reviewer: AdvisoryReviewer
    assessment: AdvisoryAssessment


def _accept_answer(args):
    answer = _validated(AdvisoryAnswer, load_json(args.answer, "the advisory answer"), "the advisory answer", "reviewer")
    with _open_journal(args.journal) as journal, ExitStack() as resources:
        entry = next((row for row in journal["rounds"]
                      if row["packet"] and row["packet"]["packet_sha256"] == answer["packet_sha256"]), None)
        if entry is None:
            raise AdvisoryHold("The answer belongs to no question of this journal", "coordinator")
        _check_assessment(answer["assessment"], entry["packet"])
        _require_notable(answer)
        reviewer = answer["reviewer"]
        kept = next((row for row in entry["answers"] if row["answer"]["reviewer"]["actor_id"] == reviewer["actor_id"]), None)
        if kept is None:
            client = _coordinator(resources, journal)
            problems = _reviewer_problems(
                _reviewer_facts(client, client.task(journal["task_id"])), reviewer["actor_id"], entry["packet"],
                alias=answer["assessment"]["observed_model"], session=reviewer["harness"].get("session_id"))
            kept = {"answer": answer, "accepted_at": _clock(), "counted": not problems,
                    "reason": "; ".join(problems)[:REASON_LENGTH] or None}
            entry["answers"].append(kept)
            write_json_atomic(args.journal, journal)
        elif kept["answer"] != answer:
            raise AdvisoryHold("This reviewer already answered this question; the first answer is kept", "reviewer")
        state, owner, reason = _round_state(journal, entry)
    _show(round=entry["number"], state=state, next_owner=owner, reason=reason, counted=kept["counted"],
          not_counted_because=kept["reason"])
    return 0 if kept["counted"] else 2


def _proceed_without(args):
    """Record the PM's word that this one candidate goes on without a clear advisory."""
    if not args.proceed_without.strip():
        raise AdvisoryHold("Give the PM's reason for going on without an advisory", "pm")
    if not args.head or not args.base:
        raise Hold("Name the candidate's --head and --base")
    with _open_journal(args.journal) as journal:
        entry = _current_round(journal, args.head, args.base)
        record = _decision(journal, entry["candidate"])
        if record is None:
            record = {"reason": args.proceed_without, "recorded_at": _clock(),
                      "open_findings": sorted(_open_findings(journal, entry["candidate"]))}
            entry["proceeding"].append(record)
            _require_event([row for row in _entries({"rounds": [entry]}) if row["part"] == "proceeding"][-1], "pm", "the reason")
            write_json_atomic(args.journal, journal)
    _show(round=entry["number"], state="proceeding", next_owner="worker", **record)
    return 0


def _note_events(args):
    with naming_files_beside(args.journal.parent), ExitStack() as resources:
        journal = _read_part(args.journal, "journal", "the advisory journal")
        client = _agent(journal, resources)
        try:
            context = client.get(f"/agent/tasks/{journal['task_id']}/context")
        except publication.WorkChordReadUnavailable:
            raise
        except Hold as exc:
            raise AdvisoryHold("This worker no longer holds the task's assignment, so it cannot note the advisory. The journal "
                               "keeps it; the PM decides whether a new attempt notes it", "pm") from exc
        missing = _not_noted(journal, context["timeline"])
        claim = next((row for row in client.worker_claims() if row["task_id"] == journal["task_id"]), None)
        gone = AdvisoryHold(f"The claim of the task is gone and {len(missing)} advisory entries are not noted; "
                            "the PM must recover the assignment", "pm")
        if missing and claim is None:
            raise gone
        for entry in missing:
            body = {"event_type": EVENT, "payload": {"advisory": entry},
                    **{key: claim[key] for key in ("claim_id", "claim_generation")}}
            response = client.client.post(f"{client.origin}/agent/tasks/{journal['task_id']}/events", json=body,
                                          headers={"Idempotency-Key": f"advisory-{digest(entry)}"})
            if response.is_server_error:
                response.raise_for_status()
            if response.status_code == 409:
                raise gone
            if not response.is_success:
                raise AdvisoryHold(f"WorkChord refused to note the advisory ({response.status_code})", "pm")
    _show(noted=len(missing), entries=len(list(_entries(journal))))
    return 0


def _coordinator(resources, journal=None):
    origin, key = os.environ.get("WORKCHORD_BASE_URL"), os.environ.get("WORKCHORD_ADMIN_API_KEY")
    if journal is not None:
        return publication.coordinator_client(journal, None, resources)
    if not origin or not key:
        raise Hold("Set WORKCHORD_BASE_URL and WORKCHORD_ADMIN_API_KEY in the coordinator process")
    client = publication.CoordinatorReadbackClient(origin, key)
    resources.callback(client.client.close)
    return client


def _agent(record, resources):
    return publication._worker_client(record, None, resources)


# -- the two gates ----------------------------------------------------------------------------------


@contextmanager
def _gate(path, name, head, base):
    """Refuse by default, and keep each refusal in a journal that can be read."""
    if not path.is_file():
        raise AdvisoryHold("The advisory journal is missing", "coordinator")
    try:
        with _open_journal(path) as journal:
            try:
                yield journal
            except (Hold, httpx.HTTPError) as exc:
                reason = _owned(exc).journal_text
                journal["refusals"].append({"gate": name, "head": head, "base_head": base, "at": _clock(), "reason": reason})
                with suppress(OSError):
                    # The refusal stands, also where the journal cannot be written.
                    write_json_atomic(path, journal)
                raise
    except AdvisoryHold:
        raise
    except (Hold, httpx.HTTPError, OSError, sqlite3.Error, AttributeError, KeyError, TypeError, ValueError) as exc:
        raise _owned(exc) from exc


def _owned(exc):
    """The same refusal with an owner. Only a hold's own words are repeated."""
    if isinstance(exc, AdvisoryHold):
        return exc
    hold = AdvisoryHold(str(exc) if isinstance(exc, Hold) else f"The advisory cannot be read ({journal_text(exc)})", "coordinator")
    hold.journal_text = f"{journal_text(exc)}. Next owner: coordinator"
    return hold


def _open_gate(journal, entry, available, supplier):
    """Hold unless the round lets the qualification start; then say what it still has to show."""
    state, owner, reason = _round_state(journal, entry)
    if state not in {"clear", "proceeding"}:
        raise AdvisoryHold(reason, owner)
    evidence = [row for answer in _counted(entry) for row in answer["answer"]["assessment"]["missing_evidence"]]
    absent = sorted({row["name"] for row in evidence if row["supplied_by"] == supplier} - set(available))
    if absent and state != "proceeding":
        raise AdvisoryHold(f"The advisory asks for evidence that this qualification does not produce: {', '.join(absent)}",
                           "coordinator")
    return {"round": entry["number"], "state": state, "missing_evidence": evidence, "not_supplied": absent,
            "open_findings": sorted(_open_findings(journal, entry["candidate"]))}


def check_contract_gate(args, contract, jobs):
    """Let ``ci-contract`` name the jobs of a candidate only when its advisory allows the qualification to start."""
    if not all((args.target_repository, args.target_branch, args.remote)):
        raise AdvisoryHold("Supply the authorized target repository, branch and remote with --advisory", "coordinator")
    with _gate(args.advisory, "ci-contract", args.head, args.base) as journal, ExitStack() as resources:
        if journal["repository"] != args.target_repository:
            raise AdvisoryHold("The advisory journal belongs to another repository", "coordinator")
        entry = _current_round(journal, args.head, args.base)
        client = _coordinator(resources, journal)
        candidate = {"head": args.head, "base_head": args.base, "ci_contract_sha256": contract,
                     **_task_basis(client.task(journal["task_id"]))}
        entry = next((row for row in reversed(journal["rounds"]) if row["candidate"] == candidate), None)
        if entry is None:
            raise AdvisoryHold("The brief or the CI contract changed since the question; the advisory is outdated", "coordinator")
        result = _open_gate(journal, entry, jobs, "ci")
        if missing := _not_noted(journal, client.timeline(journal["task_id"])):
            raise AdvisoryHold(f"WorkChord does not hold {len(missing)} entries of the advisory yet; the worker notes them", "worker")
    return result


def check_hook_gate(args):
    """Hold ``run-hooks`` before it starts a hook that a profile lets run only after an advisory."""
    root = args.repository.resolve()
    if args.host_profile.resolve().is_relative_to(root):
        return  # run-hooks refuses this profile itself.
    profiles = load_profiles(root, None, args.host_profile)
    hooks = profiles["repository"].get("hooks", {})
    named = set()
    for profile, owner in (("host", "host owner"), ("repository", "worker")):
        names = profiles[profile].get("require_advisory", [])
        if not isinstance(names, list) or not all(isinstance(name, str) and name in hooks for name in names):
            raise AdvisoryHold(f"require_advisory in the {profile} profile must list hooks of this candidate", owner)
        named.update(names)
    if not named and args.advisory is None:
        return
    chosen, left = set(), list(args.hook or hooks)
    while left:
        name = left.pop()
        if name in hooks and name not in chosen:
            chosen.add(name)
            left += hook_dependencies(name, hooks[name])
    gated = sorted(chosen & named) if named else sorted(chosen)
    if not gated:
        return
    if args.advisory is None:
        raise AdvisoryHold(f"Supply --advisory; these hooks start only after an advisory: {', '.join(gated)}", "coordinator")
    with _gate(args.advisory, "run-hooks", args.head, args.base_head) as journal:
        result = _open_gate(journal, _current_round(journal, args.head, args.base_head), chosen, "hook")
    # Standard output stays the result of the hooks.
    print(json.dumps({"advisory": result}, sort_keys=True), file=sys.stderr)


# -- reading the journal ----------------------------------------------------------------------------


def _seconds_to_first_finding(entry):
    """From the question to the acceptance of the first blocking finding, both on the coordinator's clock."""
    accepted = [row["accepted_at"] for row in _counted(entry)
                if any(finding["kind"] == "blocking" for finding in row["answer"]["assessment"]["findings"])]
    if not accepted:
        return None
    seconds = (datetime.fromisoformat(min(accepted)) - datetime.fromisoformat(entry["asked_at"])).total_seconds()
    return seconds if seconds >= 0 else "unknown"


def _round_view(journal, entry):
    state, owner, reason = _round_state(journal, entry)
    answers = [{"reviewer": row["answer"]["reviewer"], "observed_model": row["answer"]["assessment"]["observed_model"],
                "accepted_at": row["accepted_at"], "reviewer_states_answered_at": row["answer"]["answered_at"],
                "counted": row["counted"], "not_counted_because": row["reason"],
                "findings": [{**finding, "id": _finding_id(entry, row, finding)}
                             for finding in row["answer"]["assessment"]["findings"]],
                "missing_evidence": row["answer"]["assessment"]["missing_evidence"]} for row in entry["answers"]]
    return {"round": entry["number"], "candidate": entry["candidate"], "state": state, "next_owner": owner, "reason": reason,
            "asked_at": entry["asked_at"], "eligible": entry["eligible"], "not_eligible": entry["not_eligible"],
            "answers": answers, "proceeding": entry["proceeding"],
            "open_findings": list(_open_findings(journal, entry["candidate"]).values()),
            "seconds_to_first_blocking_finding": _seconds_to_first_finding(entry)}


def _print_rounds(args):
    journal = _read_part(args.journal, "journal", "the advisory journal")
    order = [(entry["asked_at"], "asked", entry["number"]) for entry in journal["rounds"] if entry["asked_at"]]
    order += [(answer["accepted_at"], "accepted", entry["number"]) for entry in journal["rounds"] for answer in entry["answers"]]
    order += [(record["recorded_at"], "proceeding", entry["number"]) for entry in journal["rounds"] for record in entry["proceeding"]]
    order += [(row["at"], f"refused by {row['gate']}", row["head"]) for row in journal["refusals"]]
    _show(kind=MARK, part="status", task_id=journal["task_id"], repository=journal["repository"],
          rounds=[_round_view(journal, entry) for entry in journal["rounds"]], failed_checks=journal["failed_checks"],
          order=[{"at": at, "event": event, "of": of} for at, event, of in sorted(order, key=lambda row: row[0])],
          refusals=journal["refusals"])
    return 0


def advisory(args):
    if args.action == "request":
        return _ask_question(args)
    if args.action == "answer":
        return _write_answer(args)
    if args.action == "accept":
        return _accept_answer(args) if args.answer else _proceed_without(args)
    return _note_events(args) if args.action == "note" else _print_rounds(args)


def add_arguments(commands):
    command = commands.add_parser("advisory", help="Ask an independent reviewer before expensive qualification")
    actions = command.add_subparsers(dest="action", required=True)
    request = actions.add_parser("request", help="Coordinator: freeze the candidate and write the reviewer's packet")
    request.add_argument("--plan", type=Path, required=True, help="Allowed paths, contracts, targeted checks, tools and skills")
    request.add_argument("--packet", type=Path, required=True, help="Where to write the packet")
    request.add_argument("--task-id", type=int, required=True)
    request.add_argument("--repository-root", type=Path, default=Path.cwd())
    for name in ("head", "base", "target-repository", "target-branch", "remote"):
        request.add_argument(f"--{name}", required=True)
    answer = actions.add_parser("answer", help="Reviewer: check the packet and write the answer, with the reviewer's own key")
    answer.add_argument("--packet", type=Path, required=True)
    answer.add_argument("--assessment", type=Path, required=True, help="Findings, earlier findings and missing evidence")
    answer.add_argument("--answer", type=Path, required=True, help="Where to write the reviewer's file")
    answer.add_argument("--repository-root", type=Path, default=Path.cwd(), help="The reviewer's checkout of the candidate")
    answer.add_argument("--harness", required=True, help="The reviewer's client, for example codex")
    answer.add_argument("--session", help="The session id of that client")
    accept = actions.add_parser("accept", help="Coordinator: check the reviewer and keep the answer, or the PM's decision")
    source = accept.add_mutually_exclusive_group(required=True)
    source.add_argument("--answer", type=Path)
    source.add_argument("--proceed-without", metavar="REASON", help="The PM's reason to go on without an advisory")
    accept.add_argument("--head", help="With --proceed-without: the candidate")
    accept.add_argument("--base", help="With --proceed-without: its base")
    note = actions.add_parser("note", help="Worker: note every question and answer on the task, under the live claim")
    status = actions.add_parser("status", help="Show the rounds, findings and next owner without any service")
    for action in (request, accept, note, status):
        action.add_argument("--journal", type=Path, required=True)
