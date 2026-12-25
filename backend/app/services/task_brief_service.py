"""Canonical brief rendering, conservative legacy conversion and evidence commands."""

import re
from dataclasses import replace
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import func, select

from app.utils.not_found import NotFoundError
from app.authority import AuthorityError, require_owner_override, require_project
from app.commands import atomic_command
from app.models.task import Task
from app.refusal_next_steps import ReviewRefused, next_step_for
from app.models.task_brief import TaskBriefRevision, TaskProgressRecord, TaskReviewRecord
from app.services import owner_acceptance
from app.services.accepted_prerequisites import require_closed_prerequisites
from app.services.identity_service import acting_principal_id
from app.services.task_review_projection import acting_reviewer_contributed
from app.schemas.task_brief import ClosedAcceptanceWrite, TaskBrief, OwnerAcceptanceWrite, ProgressWrite, TaskReviewWrite
from app.schemas.task_routing import DEFAULT_FAILED_RUN_LIMIT


HEADINGS = {
    "context and sources": "context", "контекст и источники": "context",
    "goal": "goal", "цель": "goal", "context": "context", "контекст": "context",
    "scope": "scope", "объем работ": "scope", "объём работ": "scope",
    "out of scope": "exclusions", "exclusions": "exclusions", "вне рамок": "exclusions",
    "acceptance criteria": "acceptance_criteria", "acceptance": "acceptance_criteria",
    "критерии приемки": "acceptance_criteria", "критерии приёмки": "acceptance_criteria",
    "verification": "verification", "проверка": "verification",
    "artifacts": "artifact_expectations", "expected artifacts": "artifact_expectations",
    "артефакты": "artifact_expectations",
}
LABELS = {
    "goal": "Goal", "context": "Context", "scope": "Scope", "exclusions": "Out of scope",
    "verification": "Verification", "artifact_expectations": "Expected artifacts",
}


def _render_rung(rung: dict) -> str:
    text = rung["catalog_key"]
    if rung.get("effort") and rung["effort"] != "unknown":
        text += f" at {rung['effort']} effort"
    if rung.get("harness"):
        text += f" in {rung['harness']}"
    return text


def render_routing(routing: dict | None) -> str:
    """Render the structured routing as the brief's Routing section body."""
    if not routing:
        return ""
    lines = []
    if routing.get("first_rung"):
        lines.append(f"First rung: {_render_rung(routing['first_rung'])}.")
    after = (routing.get("after_last_rung") or "").strip().rstrip(".")
    runs = routing.get("escalate_after_failed_runs", DEFAULT_FAILED_RUN_LIMIT)
    ladder = " -> ".join(_render_rung(rung) for rung in routing.get("escalation") or [])
    if ladder:
        lines.append(f"Escalation after {runs} failed acceptance runs: {ladder}" + (f"; then {after}." if after else "."))
    elif after:
        lines.append(f"Escalation: none; after {runs} failed acceptance runs {after}.")
    reviewer = routing.get("reviewer")
    if reviewer:
        line = f"Reviewer: {_render_rung(reviewer)}"
        if reviewer.get("publisher_key"):
            line += f", publisher {reviewer['publisher_key']}"
        if reviewer.get("profile_id"):
            line += f", reviewer profile {reviewer['profile_id']}"
        lines.append(line + ".")
        instructions = (reviewer.get("instructions") or "").strip()
        if instructions and instructions[-1] not in ".!?":
            instructions += "."
        lines.append(f"Independent review by {reviewer['catalog_key']}" + (f": {instructions}" if instructions else "."))
    if (routing.get("notes") or "").strip():
        lines.append(routing["notes"].strip())
    return "\n".join(lines)


def evidence_brief(brief: dict | None) -> dict | None:
    """The part of a stored brief that the brief revision and criterion evidence bind to.

    Routing says who executes and reviews, and the owner-approval gate when dependants may start;
    neither says what is accepted, so both are left out.
    """
    if brief is None:
        return None
    return {key: value for key, value in brief.items() if key not in {"routing", "owner_approval_gate"}}


def brief_payload(brief: TaskBrief) -> dict:
    """The stored JSON form; a brief without routing or a start gate keeps the shape it had before they existed."""
    payload = brief.model_dump(mode="json")
    if payload.get("routing") is None:
        payload.pop("routing", None)
    if not payload.get("owner_approval_gate"):
        payload.pop("owner_approval_gate", None)
    return payload


def render_brief(brief: TaskBrief | dict) -> str:
    """Derive Markdown from canonical fields without projecting progress as acceptance."""
    data = brief.model_dump() if isinstance(brief, TaskBrief) else brief
    sections = []
    for field in ("goal", "context", "scope", "exclusions", "acceptance_criteria", "verification", "routing", "artifact_expectations"):
        if field == "acceptance_criteria":
            criteria = data.get(field, [])
            if criteria:
                lines = [f"- [ ] {item['text']}" + (f"\n  Verification: {item['verification']}" if item.get("verification") else "") for item in criteria]
                sections.append("## Acceptance criteria\n" + "\n".join(lines))
        elif field == "routing":
            body = render_routing(data.get("routing"))
            if body:
                sections.append(f"## Routing\n{body}")
        elif data.get(field):
            sections.append(f"## {LABELS[field]}\n{data[field]}")
    if data.get("owner_approval_gate"):
        sections.append("## Start gate\nWork that depends on this task starts only after the owner's approval of it is recorded.")
    return "\n\n".join(sections)


def tolerant_brief_for_read(brief: dict | None) -> tuple[dict | None, list[str]]:
    """The stored brief as a read may show it, with notes for what could not be shown.

    A brief that no longer validates (the structured routing was valid when it was written and the schema has
    moved on) is shown without its routing; one that is still invalid is shown as no brief. The stored row is
    not changed, and writes stay strict.
    """
    if not isinstance(brief, dict):
        return brief, []
    try:
        TaskBrief.model_validate(brief)
        return brief, []
    except ValueError:
        pass
    if brief.get("routing") is not None:
        without_routing = {key: value for key, value in brief.items() if key != "routing"}
        try:
            TaskBrief.model_validate(without_routing)
            return without_routing, ["The stored routing no longer passes validation and is not shown. Write the routing again."]
        except ValueError:
            pass
    return None, ["The stored brief no longer passes validation and is not shown. Write the brief again."]


def brief_definition_blockers(brief: dict) -> list[str]:
    """Shared structured definition requirements for every agent projection.

    A brief that a read cannot show (it no longer validates) is one blocker, so a task whose agents would see no brief is
    never offered, claimed or dispatched; the task read itself stays tolerant.
    """
    brief, _ = tolerant_brief_for_read(brief)
    if brief is None:
        return ["brief_unreadable"]
    blockers = [f"brief_{field}" for field in ("goal", "scope") if not brief.get(field, "").strip()]
    if not brief.get("acceptance_criteria"):
        blockers.append("brief_acceptance_criteria")
    if not brief.get("verification", "").strip() and not all(item.get("verification", "").strip() for item in brief.get("acceptance_criteria", [])):
        blockers.append("brief_verification")
    return blockers


def import_legacy_brief(task_id: int, description: str | None) -> tuple[TaskBrief, list[str]]:
    """Conservatively parse supported headings and preserve every unparsed line."""
    original = description or ""
    if len(original) > 100_000:
        raise ValueError("Legacy description exceeds the 100000 character conversion limit")
    fields: dict = {"acceptance_criteria": []}
    blocks: dict[str, list[str]] = {}
    notes: list[str] = []
    section = "context"
    occurrence: dict[str, int] = {}
    fence = None
    for line in original.splitlines():
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if marker or fence is not None:
            blocks.setdefault("context", []).append(line)
            if marker:
                if fence is None:
                    fence = marker[1][0]
                    notes.append("Code blocks were retained as context; review their examples separately.")
                elif marker[1][0] == fence:
                    fence = None
            continue
        heading = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if heading:
            label = heading[1].strip().rstrip(":").casefold()
            if label in HEADINGS:
                section = HEADINGS[label]
                continue
            notes.append(f"Unrecognized heading retained: {heading[1]}")
            section = "context"
        checkbox = re.match(r"^([-*])\s+\[([ xX])\]\s+(.+)$", line)
        bullet = re.match(r"^[-*]\s+(.+)$", line) if section == "acceptance_criteria" else None
        if checkbox or bullet:
            if section != "acceptance_criteria":
                notes.append("Checklist items outside acceptance sections are proposed criteria and need review.")
            text = checkbox[3] if checkbox else bullet[1]
            occurrence[text] = occurrence.get(text, 0) + 1
            fields["acceptance_criteria"].append({
                "id": uuid5(NAMESPACE_URL, f"workchord:task:{task_id}:criterion:{text}:{occurrence[text]}").hex,
                "text": text, "revision": 1,
            })
            if checkbox and checkbox[2].lower() == "x":
                notes.append("Legacy checkmarks were retained in the original text; they do not establish acceptance.")
        else:
            if re.match(r"^\s+[-*]\s", line):
                notes.append("Nested list content needs review and was retained in context.")
            if section == "acceptance_criteria" and line.strip():
                notes.append("Unparsed acceptance text was retained in context and needs review.")
            target = "context" if section == "acceptance_criteria" else section
            blocks.setdefault(target, []).append(line)
    fields.update({key: "\n".join(lines).strip() for key, lines in blocks.items()})
    return TaskBrief.model_validate(fields), list(dict.fromkeys(notes))


def clear_acceptance(task: Task) -> None:
    """Invalidate the current projection while immutable verdict history remains."""
    task.accepted_at = task.accepted_by_principal_id = task.accepted_version = None


def clear_execution_evidence(task: Task) -> None:
    """A changed execution context needs fresh progress; history remains immutable."""
    task.progress = None
    clear_acceptance(task)


def brief_from_draft(draft, *, title=None, context=None) -> TaskBrief:
    """Project old draft/template fields into the canonical input contract."""
    from app.schemas.task_brief import BriefCriterion
    def value(key, default=None):
        return draft.get(key, default) if isinstance(draft, dict) else getattr(draft, key, default)
    def lines(key):
        items = value(key, []) or []
        return "\n".join(f"- {item}" for item in items) if isinstance(items, list) else str(items)
    context_parts = [context if context is not None else value("description", "") or ""]
    for key, label in (("suggested_checklist", "Implementation checklist"), ("risks", "Risks"),
                       ("implementation_notes", "Implementation notes"), ("open_questions", "Open questions")):
        if lines(key):
            context_parts.append(f"## {label}\n{lines(key)}")
    return TaskBrief(goal=title or value("title", "") or "", context="\n\n".join(part for part in context_parts if part),
        scope=lines("scope"), exclusions=lines("out_of_scope"), verification=lines("verification"), artifact_expectations=lines("expected_artifacts"),
        acceptance_criteria=[BriefCriterion(text=item) for item in value("acceptance_criteria", []) or []])


# Why an owner may accept a task as owner: the project's publisher policy, or their own work by hand.
PUBLISHER_POLICY, OWN_WORK = "publisher_policy", "own_work"


def _accountable_review_override(authority):
    return bool(authority and authority.kind in {"human", "system"} and authority.operator
                and authority.review_override and authority.reason)


class TaskBriefService:
    def __init__(self, db):
        self.db = db

    @property
    def tasks(self):
        from app.services.task_service import TaskService
        return TaskService(self.db)

    async def apply_brief(self, task: Task, brief: TaskBrief, *, provenance="structured", enforce=True, resolve_routing=True) -> bool:
        """Apply one canonical representation under the task command's existing fence.

        A changed routing is filled from the model catalog and, unless the caller checks it
        after its own changes (enforce=False), checked against the task's assignee.
        """
        require_project(self.db, task.project_id, "edit")
        previous = task.brief or {}
        old = {item["id"]: item for item in previous.get("acceptance_criteria", [])}
        if "routing" not in brief.model_fields_set and previous.get("routing") is not None:
            # A writer that does not send routing keeps it; an explicit null clears it.
            from app.schemas.task_routing import TaskRouting
            brief = brief.model_copy(update={"routing": TaskRouting.model_validate(previous["routing"])})
        if "owner_approval_gate" not in brief.model_fields_set and previous.get("owner_approval_gate"):
            # A writer that does not send the start gate keeps it; an explicit false clears it.
            brief = brief.model_copy(update={"owner_approval_gate": True})
        if brief.routing is not None and brief.routing.first_rung is None and not brief.routing.escalation and brief.routing.reviewer is None:
            # A routing that names no rung and no reviewer is stored as no routing.
            brief = brief.model_copy(update={"routing": None})
        routing_changed = brief.routing is not None and brief.routing.model_dump(mode="json") != previous.get("routing")
        if routing_changed and resolve_routing:
            from app.services.task_routing_service import resolve_routing as fill_routing
            brief = brief.model_copy(update={"routing": await fill_routing(self.db, brief.routing)})
            routing_changed = brief.routing.model_dump(mode="json") != previous.get("routing")
        routing_changed = routing_changed or (brief.routing is None and previous.get("routing") is not None)
        payload = brief_payload(brief)
        for criterion in payload["acceptance_criteria"]:
            prior = old.get(criterion["id"])
            if prior:
                material = any(prior.get(key, "") != criterion[key] for key in ("text", "verification"))
                if criterion["revision"] != prior["revision"]:
                    raise ValueError("Use the current criterion revision; the server increments it when its content changes")
                criterion["revision"] = prior["revision"] + int(material)
            elif criterion["revision"] != 1:
                raise ValueError("A new criterion starts at revision 1")
        if payload == task.brief:
            return False
        if (previous.get("routing") or {}).get("first_rung") != (payload.get("routing") or {}).get("first_rung"):
            from app.services.operating_teams import clear_planned_choice
            clear_planned_choice(task)
        gate_changed = bool(payload.get("owner_approval_gate")) != bool(previous.get("owner_approval_gate"))
        if task.brief is not None and evidence_brief(payload) == evidence_brief(task.brief):
            # Only the routing or the owner-approval start gate changed. Routing names who executes and
            # reviews and the gate when dependants may start, not what is accepted, so the brief
            # revision, criterion progress and every record bound to them stay valid. Acceptance
            # is cleared, as for an assignee change, because the version it was given at moves on.
            # The description is rendered again and the timeline keeps both routings.
            previous_routing = task.brief.get("routing")
            await self.tasks.reserve_task_version(task, task.version)
            task.brief = payload
            task.description = render_brief(payload)
            clear_acceptance(task)
            if payload.get("routing") != previous_routing:
                await self.tasks.record_task_event(task.id, "brief_routing_changed", {
                    "version": task.version, "brief_revision": task.brief_revision, "provenance": provenance,
                    "previous_routing": previous_routing, "routing": payload.get("routing")})
            if gate_changed:
                await self._record_gate_change(task, payload, provenance)
            if routing_changed and enforce:
                from app.services.task_routing_service import enforce_routing
                await enforce_routing(self.db, task, changed=True)
            return True
        if task.brief is None:
            task.legacy_description = task.description
            if task.description:
                try:
                    _, task.brief_migration_notes = import_legacy_brief(task.id, task.description)
                except ValueError:
                    task.brief_migration_notes = ["Original text retained; automatic conversion was not available."]
        await self.tasks.reserve_task_version(task, task.version)
        task.brief = payload
        task.brief_revision = max(task.brief_revision or 0, await self.db.scalar(select(func.max(TaskBriefRevision.revision)).where(TaskBriefRevision.original_task_id == task.id)) or 0) + 1
        task.brief_provenance = provenance
        task.description = render_brief(payload)
        task.progress = None
        clear_acceptance(task)
        self.db.add(TaskBriefRevision(task_id=task.id, original_task_id=task.id, revision=task.brief_revision, task_version=task.version,
            principal_id=getattr(self.db.info.get("authority"), "principal_id", None), payload=payload, provenance=provenance))
        await self.tasks.record_task_event(task.id, "brief_changed", {"brief_revision": task.brief_revision, "version": task.version, "provenance": provenance})
        if gate_changed:
            await self._record_gate_change(task, payload, provenance)
        if routing_changed and enforce:
            from app.services.task_routing_service import enforce_routing
            await enforce_routing(self.db, task, changed=True)
        return True

    async def _record_gate_change(self, task, payload, provenance):
        gate = bool(payload.get("owner_approval_gate"))
        await self.tasks.record_task_event(task.id, "brief_approval_gate_changed", {
            "version": task.version, "brief_revision": task.brief_revision, "provenance": provenance,
            "owner_approval_gate": gate,
            "summary": ("Work that depends on this task now starts only after the owner's approval of it is recorded."
                        if gate else "Work that depends on this task no longer waits for the owner's approval of it.")})

    async def restore_brief(self, task, snapshot):
        """Keep restored legacy images inside an already adopted canonical boundary."""
        import copy
        payload = copy.deepcopy(snapshot.get("brief"))
        if payload is None:
            if task.brief is None:
                return
            imported, notes = import_legacy_brief(task.id, snapshot.get("description"))
            payload = imported.model_dump(mode="json")
            task.brief_migration_notes = notes
        current_criteria = {criterion["id"]: criterion["revision"] for criterion in (task.brief or {}).get("acceptance_criteria", [])}
        for criterion in payload.get("acceptance_criteria", []):
            criterion["revision"] = current_criteria.get(criterion["id"], 1)
        # A restored image restores its routing exactly, including having none.
        payload.setdefault("routing", None)
        await self.apply_brief(task, TaskBrief.model_validate(payload), provenance="restored", enforce=False, resolve_routing=False)
        task.description = render_brief(task.brief)
        if "legacy_description" in snapshot:
            task.legacy_description = snapshot["legacy_description"]

    @atomic_command
    async def write(self, task_id, data):
        task = await self._locked(task_id, data.expected_version)
        await self.apply_brief(task, data.brief)
        await self.db.flush()
        return await self.tasks.get_by_id(task_id)

    async def conversion(self, task_id, data):
        task = await self.tasks.get_by_id(task_id)
        if task is None:
            raise NotFoundError("Task not found or inaccessible")
        self.tasks.ensure_expected_version(task, data.expected_version)
        if task.brief is not None:
            return {"brief": task.brief, "notes": task.brief_migration_notes or [], "already_converted": True}
        brief, notes = import_legacy_brief(task.id, task.description)
        if data.apply:
            from app.commands import command_transaction
            async with command_transaction(self.db):
                task = await self._locked(task_id, data.expected_version)
                brief, notes = import_legacy_brief(task.id, task.description)
                await self.apply_brief(task, brief, provenance="legacy_converted")
                task.brief_migration_notes = notes
        return {"brief": brief.model_dump(mode="json"), "notes": notes, "already_converted": False}

    async def routing_check(self, task_id, assignee_id=None, *, use_current_assignee=True, routing=None):
        """Check a routing for the task's current or a proposed assignee without changing anything.

        ``routing`` is a proposed routing, resolved against the model catalog like a saved one; the stored routing
        is checked when it is omitted. Nothing is written either way.
        """
        from app.services.task_routing_service import check_routing, resolve_routing, stored_routing_invalid_check
        task = await self.tasks.get_by_id(task_id)
        if task is None:
            raise LookupError("Task not found or inaccessible")
        if assignee_id is not None:
            await self.tasks.require_iteration_assignee(assignee_id, task.iteration_id)
        effective = task.assignee_id if use_current_assignee and assignee_id is None else assignee_id
        if routing is not None:
            proposed = await resolve_routing(self.db, routing)
            return await check_routing(self.db, task=task, project_id=task.project_id, assignee_id=effective,
                                       routing=proposed, brief_text=task.description)
        try:
            return await check_routing(self.db, task=task, project_id=task.project_id, assignee_id=effective,
                                       routing=(task.brief or {}).get("routing"), brief_text=task.description)
        except ValueError:
            return stored_routing_invalid_check(task, effective)

    async def routing_conversion(self, task_id, data):
        """Preview or apply moving routing that a brief carries as text into its structured routing."""
        from app.services.task_routing_service import convert_text_routing
        task = await self.tasks.get_by_id(task_id)
        if task is None:
            raise LookupError("Task not found or inaccessible")
        self.tasks.ensure_expected_version(task, data.expected_version)
        if not data.apply:
            return await convert_text_routing(self.db, task, override=data.routing)
        from app.commands import command_transaction
        async with command_transaction(self.db):
            task = await self._locked(task_id, data.expected_version)
            result = await convert_text_routing(self.db, task, override=data.routing, apply=True)
            await self.db.flush()
        return result

    async def _locked(self, task_id, version):
        await self.tasks._lock_task_scope(task_id)
        task = await self.tasks.get_by_id(task_id)
        if task is None:
            raise NotFoundError("Task not found or inaccessible")
        self.tasks.ensure_expected_version(task, version)
        from app.services.snapshot_service import SnapshotService
        await SnapshotService(self.db).create_snapshot(task.iteration_id, "before_brief_command")
        return task

    @atomic_command
    async def write_progress(self, task_id: int, data: ProgressWrite, *, fenced_submission=False, candidate=None):
        task = await self._locked(task_id, data.expected_version)
        require_project(self.db, task.project_id, "execute")
        authority = self.db.info.get("authority")
        if authority and authority.kind == "agent" and not fenced_submission:
            raise AuthorityError("agent_protocol_required", "Submit criterion evidence through assigned work with its current claim fence.")
        if task.canceled_at or task.status in {"closed", "postponed"} or task.is_summary:
            raise ValueError("Progress requires open leaf work")
        criteria = {item["id"]: item for item in (task.brief or {}).get("acceptance_criteria", [])}
        for item in data.criteria:
            if item.criterion_id not in criteria or criteria[item.criterion_id]["revision"] != item.criterion_revision:
                raise ValueError("Progress references a missing or stale criterion")
            if item.state == "completed" and not item.evidence.strip():
                raise ValueError("Completed criteria require evidence")
        await self.tasks.reserve_task_version(task, data.expected_version)
        principal_id = await acting_principal_id(self.db)
        task.artifact_revision = max(task.artifact_revision or 0, await self.db.scalar(select(func.max(TaskProgressRecord.artifact_revision)).where(TaskProgressRecord.original_task_id == task.id)) or 0) + 1
        task.progress = {"criteria": [item.model_dump() for item in data.criteria], "artifacts": data.artifacts,
                         "brief_revision": task.brief_revision, "artifact_revision": task.artifact_revision}
        clear_acceptance(task)
        history_payload = task.progress
        if fenced_submission:
            history_payload = {**task.progress, "criterion_texts": [criteria[item.criterion_id] for item in data.criteria],
                               **({"candidate": candidate} if candidate is not None else {})}
        self.db.add(TaskProgressRecord(task_id=task.id, original_task_id=task.id, task_version=task.version, brief_revision=task.brief_revision,
            artifact_revision=task.artifact_revision, principal_id=principal_id,
            payload=history_payload))
        await self.tasks.record_task_event(task.id, "criterion_progress_recorded", {"artifact_revision": task.artifact_revision, "version": task.version})
        await self.db.flush()
        return task

    async def require_review(self, task: Task, *, accepting: bool, merge_gate: bool = True, defer_prerequisites: bool = False,
                             probe: str | None = None):
        """One independence and evidence boundary for human and assigned-agent review.

        Acceptance also needs a verified merge of the delivery pull request. Only the
        assigned verifier's non-closing approval checks everything else without it.
        ``defer_prerequisites`` is for a real acceptance: closed prerequisites are then
        judged when its command finishes. Availability probes leave it off.
        ``probe`` is the ground ``owner_acceptance_ground`` returned, for a read that asks what an
        owner acceptance would meet. A command never passes it: its grants are on the command.
        """
        require_project(self.db, task.project_id, "review")
        from app.services.task_replacement_service import require_acceptable
        await require_acceptable(self.db, task, accepting=accepting)
        from app.commands import current_command
        from app.services.review_provenance import different_publisher_required
        policy = await different_publisher_required(self.db, task.project_id)
        if policy:
            command = current_command(self.db)
            key = (task.id, task.version, task.brief_revision, task.artifact_revision)
            # An owner override grants acceptance of exactly this task state in this command;
            # it never satisfies a rejection and never changes the project's policy.
            owner_override = accepting and (probe is not None or command is not None and key in command.owner_acceptance_overrides)
            if not owner_override and (command is None or key not in command.verified_publishers):
                raise AuthorityError("verified_publisher_review_required", "Use an assigned agent verifier for formal review. Work requires attributable agent execution or an authenticated manual executor and current artifact evidence.")
        authority = self.db.info.get("authority")
        self_review_override = override = _accountable_review_override(authority)
        command = current_command(self.db)
        if probe is not None or command is not None and task.id in command.owner_acceptance_tasks:
            # On an owner override the header waives only self-review independence;
            # criterion evidence and every other acceptance check still apply.
            override = False
        if authority and authority.kind == "agent" and authority.actor_role != "verifier":
            raise AuthorityError("independent_review_required", "Execution cannot accept its own work.")
        # The policy keeps its own rule for self-executed work, so this grant never applies under it.
        own_work = accepting and not policy and (
            probe == OWN_WORK or command is not None
            and (task.id, task.brief_revision, task.artifact_revision) in command.own_work_acceptances)
        if not self_review_override and not own_work and await self._acting_contributed(task):
            if not policy and await owner_acceptance.is_own_manual_work(self.db, task):
                # An ordinary review of the caller's own work is refused, but they may accept it as owner.
                await self._require_finished_leaf(task)
                raise AuthorityError("independent_review_required",
                    "You did this work yourself, so this cannot be an independent review.",
                    extra={"next_step": next_step_for(None, task_id=task.id, variant="accept_own_work")})
            raise AuthorityError("independent_review_required", "Another reviewer must review this work.")
        if task.canceled_at or task.is_summary or task.status != "resolved":
            raise ReviewRefused("review_requires_resolved_leaf", "Review requires resolved, uncanceled leaf work", task_id=task.id)
        if not accepting:
            return
        from app.services.delivery_dependency_service import DeliveryDependencyService
        if not await DeliveryDependencyService(self.db).ready(task.id, for_acceptance=True):
            raise ReviewRefused("delivery_prerequisites_not_accepted", "Delivery prerequisites must be accepted before this work can be accepted", task_id=task.id)
        if merge_gate:
            from app.services.delivery_merge_gate import require_merged_delivery
            await require_merged_delivery(self.db, task)
            # Work may start on a prerequisite that is accepted and awaiting its merge; it is
            # accepted only after every prerequisite closed. A non-closing approval waits with it.
            await require_closed_prerequisites(self.db, task, defer=defer_prerequisites)
        from app.models.autonomy import AgentWorkPackage
        package = await self.db.scalar(select(AgentWorkPackage).where(AgentWorkPackage.execution_task_id == task.id)
            .order_by(AgentWorkPackage.id.desc()).limit(1))
        if package is not None and package.state != "passed":
            raise AuthorityError("package_verification_required", "The authoritative work package must pass its verification protocol.")
        if task.brief and package is not None:
            from app.autonomy.canonical import sha256_hex
            if (package.task_context_version, package.task_brief_revision, package.task_artifact_revision, package.task_brief_digest) != (task.version, task.brief_revision, task.artifact_revision, sha256_hex(task.brief)):
                raise AuthorityError("package_context_stale", "Work-package verification is bound to another task, brief or artifact revision.")
        if task.brief and not override:
            progress = task.progress or {}
            if progress.get("brief_revision") != task.brief_revision:
                raise ReviewRefused("brief_evidence_stale", "Current brief evidence is required before acceptance", task_id=task.id,
                    step="record_own_evidence" if own_work else None)
            reported = {item["criterion_id"]: item for item in progress.get("criteria", [])}
            for criterion in task.brief.get("acceptance_criteria", []):
                item = reported.get(criterion["id"], {})
                if item.get("criterion_revision") != criterion["revision"] or item.get("state") != "completed" or not item.get("evidence", "").strip():
                    raise ReviewRefused("criterion_evidence_missing", "Every current criterion requires completed progress and evidence", task_id=task.id,
                        step="record_own_evidence" if own_work else None)

    async def record_review(self, task, *, reviewed_task_version, verdict, reason, evidence=""):
        from app.commands import current_command
        principal_id = await acting_principal_id(self.db)
        command = current_command(self.db)
        overridden = (_accountable_review_override(self.db.info.get("authority")) or
                      command is not None and any(key[0] == task.id for key in command.owner_acceptance_overrides))
        record = TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=task.version, brief_revision=task.brief_revision,
            artifact_revision=task.artifact_revision, principal_id=principal_id, reviewed_task_version=reviewed_task_version,
            verdict=verdict, kind="owner_override" if overridden and verdict == "accept" else "review", reason=reason, evidence=evidence)
        self.db.add(record)
        return record

    async def _acting_contributed(self, task) -> bool:
        return bool(await self.db.scalar(select(await acting_reviewer_contributed(self.db)).where(Task.id == task.id)))

    async def _require_finished_leaf(self, task):
        """Refuse an owner's acceptance of work that is not ready for one, with a step that works in its state."""
        from app.services.task_replacement_service import require_acceptable
        from app.services.work_metrics import effective_work_flags
        # A replaced task cannot be reopened or finished, so its replacement is named before anything else.
        await require_acceptable(self.db, task, accepting=False)
        if task.canceled_at:
            raise ReviewRefused("review_requires_resolved_leaf", "This task is canceled, so it cannot be accepted.",
                                task_id=task.id, step="reopen_canceled_work")
        if task.blocked_reason:
            # Blocked work can be neither finished nor accepted.
            raise ReviewRefused("task_blocked", f"This task is blocked: {task.blocked_reason}", task_id=task.id)
        if task.is_summary or task.status != "resolved":
            step = None
            if not task.is_summary and task.status == "active" and await owner_acceptance.is_own_manual_work(self.db, task):
                step = "resume_deferred_work" if effective_work_flags(task)["effective_is_deferred"] else "finish_own_work"
            raise ReviewRefused("review_requires_resolved_leaf", "Review requires resolved, uncanceled leaf work",
                                task_id=task.id, step=step)

    async def owner_acceptance_ground(self, task) -> str:
        """Why the caller may accept this task as owner, or the refusal with the step that works for them.

        Under the different-publisher policy an owner may set that policy aside for one task. Without it
        the ordinary review is open to every owner who did not contribute, so an owner acceptance is
        only for work the owner did by hand.
        """
        from app.commands import PlanningConflict
        from app.services.review_provenance import different_publisher_required
        require_owner_override(self.db)
        if await different_publisher_required(self.db, task.project_id):
            return PUBLISHER_POLICY
        await self._require_finished_leaf(task)
        if owner_acceptance.is_recorded_executor(self.db, task):
            foreign = await owner_acceptance.foreign_execution(self.db, task)
            if foreign is None:
                return OWN_WORK
            raise AuthorityError("independent_review_required", owner_acceptance.REFUSALS[foreign])
        if await self._acting_contributed(task):
            raise AuthorityError("independent_review_required",
                "You contributed to this work but are not its recorded executor, so another reviewer must review it.")
        raise PlanningConflict("owner_override_not_required",
            "This project does not require a different review publisher. Use an ordinary review.")

    async def owner_accept(self, task_id: int, data: OwnerAcceptanceWrite):
        """Accept one resolved task as an owner override of review independence.

        It sets aside the different-publisher policy, which stays on, or, in a project without
        that policy, the independent review of work the owner did by hand. The grant covers this
        task at the supplied revisions for this command only; every other review check still applies.
        """
        authority = require_owner_override(self.db)
        reason = data.reason.strip()
        if not reason:
            raise AuthorityError("override_reason_required", "An owner override needs a reason.", 422)
        # The command audit records the override's own reason, whatever the request headers said.
        # The command flushes its writes before the caller's authority is restored.
        self.db.info["authority"] = replace(authority, reason=reason[:2000])
        try:
            return await self._owner_accept(task_id, data, reason)
        finally:
            self.db.info["authority"] = authority

    @atomic_command
    async def _owner_accept(self, task_id, data, reason):
        from app.commands import current_command
        command = current_command(self.db)
        command.owner_acceptance_tasks.add(task_id)
        task = await self._locked(task_id, data.expected_version)
        if (task.brief_revision, task.artifact_revision) != (data.brief_revision, data.artifact_revision):
            raise ValueError("Brief or artifact revision is stale. Read the task again, then accept its current state.")
        if await self.owner_acceptance_ground(task) == OWN_WORK:
            command.own_work_acceptances.add((task.id, task.brief_revision, task.artifact_revision))
        command.owner_acceptance_overrides.add((task.id, task.version, task.brief_revision, task.artifact_revision))
        task, _, _ = await self.tasks.change_status(task.id, "closed", reason=reason, expected_version=task.version,
            review_evidence=data.evidence, commit=False)
        if task is None or task.status != "closed":
            raise ReviewRefused("review_requires_resolved_leaf", "Review requires resolved, uncanceled leaf work", task_id=task_id)
        await self.tasks.record_task_event(task.id, "owner_acceptance_override",
            {"version": task.version, "brief_revision": task.brief_revision, "artifact_revision": task.artifact_revision,
             "reason": reason})
        # Audit every write under the override's reason, also inside an enclosing request command.
        await self.db.flush()
        return task

    async def review(self, task_id: int, data: TaskReviewWrite):
        """Accept or reject resolved work; an accept waits on no merge hold here and is refused by one."""
        task, _ = await self.review_or_hold(task_id, data, hold_on_merge=False)
        return task

    def held_acceptance_approver(self) -> tuple[str, str | None]:
        """Who records accepted, awaiting merge: the independent reviewer, or an operator with a recorded reason.

        An operator's review override needs its written reason; an integration credential
        is never a reviewer, so it needs the override as well.
        """
        authority = self.db.info.get("authority")
        attributable = authority is not None and not authority.read_only and (
            authority.principal_id is not None or authority.is_local_person and authority.profile_id is not None)
        if not attributable:
            raise AuthorityError("attributable_reviewer_required",
                "Recording accepted, awaiting merge needs an attributable person or operator identity.")
        if _accountable_review_override(authority):
            return "operator", authority.reason
        if authority.kind == "system" or authority.review_override:
            raise AuthorityError("accountable_review_required",
                "An operator records accepted, awaiting merge with the review override and a written reason; a person"
                " who did not contribute to the work records it with an ordinary review.")
        return "person", None

    async def require_held_acceptance(self, task: Task, *, defer_prerequisites: bool = False) -> tuple[str, str | None]:
        """Every acceptance check except the delivery merge, for a person's or operator's accept on a merge hold."""
        approver = self.held_acceptance_approver()
        await self.require_review(task, accepting=True, merge_gate=False, defer_prerequisites=defer_prerequisites)
        from app.services.delivery_merge_gate import identified_submission
        await identified_submission(self.db, task)
        return approver

    @atomic_command
    async def review_or_hold(self, task_id: int, data: TaskReviewWrite, *, hold_on_merge: bool = True):
        """Review resolved work; with ``hold_on_merge`` an accept on a merge hold records accepted, awaiting merge.

        Returns the task and, for a held accept, its pending approval. The task then stays
        Implemented and closes when WorkChord verifies the merge of exactly that delivery.
        """
        task = await self._locked(task_id, data.expected_version)
        authority = self.db.info.get("authority")
        if authority and authority.kind == "agent":
            raise AuthorityError("agent_protocol_required", "Use the assigned verification command.")
        if (task.brief_revision, task.artifact_revision) != (data.brief_revision, data.artifact_revision):
            raise ValueError("Brief or artifact revision is stale")
        accepting = data.verdict == "accept"
        hold = None
        if accepting and hold_on_merge and task.status == "resolved" and not task.is_summary:
            from app.services.delivery_merge_gate import merge_hold
            hold = await merge_hold(self.db, task)
        if hold is not None:
            from app.services import merge_approval_service as approvals
            kind, override_reason = await self.require_held_acceptance(task, defer_prerequisites=True)
            approval, created = await approvals.record_held_acceptance(
                self.db, task=task, data=data, hold=hold, approver_kind=kind, override_reason=override_reason)
            if created:
                await self.tasks.record_task_event(task.id, "held_acceptance_recorded", {
                    **approvals.approval_event(approval, hold, task_version=task.version, rationale=data.reason),
                    "summary": "Accepted, awaiting merge: the task stays Implemented and closes when its delivery merge is verified",
                })
                await self.db.flush()
            return task, approval
        await self.require_review(task, accepting=accepting, defer_prerequisites=True)
        task, _, _ = await self.tasks.change_status(task.id, "closed" if accepting else "active",
            reason=data.reason, expected_version=task.version, review_evidence=data.evidence, review_rework=data.verdict == "reject", commit=False)
        if accepting and task is not None:
            from app.services import merge_approval_service as approvals
            await approvals.mark_closed_by_review(self.db, task)
            await self.db.flush()
        return task, None

    async def record_closed_acceptance(self, task_id: int, data: ClosedAcceptanceWrite):
        """Record an acceptance that was really given for work that is already closed.

        Closing is terminal, so work closed without an acceptance record could never get one.
        The same reviewer independence, publisher policy and accountable override rules as an
        accepting review apply; the status, dates and progress stay as they are. The task's
        version advances and the review history and timeline name the principal and evidence.
        """
        authority = self.db.info.get("authority")
        # The header override is judged on the request's own reason, before the audit takes the body's.
        accountable = _accountable_review_override(authority)
        reason = data.reason.strip()
        if authority is not None:
            self.db.info["authority"] = replace(authority, reason=reason[:2000])
        try:
            return await self._record_closed_acceptance(task_id, data, reason, accountable)
        finally:
            if authority is not None:
                self.db.info["authority"] = authority

    @atomic_command
    async def _record_closed_acceptance(self, task_id, data, reason, accountable):
        from app.commands import PlanningConflict
        from app.services.review_provenance import different_publisher_required
        from app.services.task_replacement_service import require_acceptable
        from app.utils.time import utc_now
        task = await self._locked(task_id, data.expected_version)
        require_project(self.db, task.project_id, "review")
        authority = self.db.info.get("authority")
        if authority is not None and authority.kind == "agent":
            raise AuthorityError("agent_protocol_required", "An assigned verifier records acceptance through its verification command.")
        if authority is not None and authority.kind == "system" and not accountable:
            raise AuthorityError("accountable_review_required", "System acceptance requires an explicit operator override and reason.")
        if task.canceled_at or task.is_summary or task.status != "closed":
            raise ValueError("Recording acceptance needs closed, uncanceled leaf work. Accept resolved work with POST /api/tasks/{task_id}/review.")
        if task.accepted_at is not None and task.accepted_by_principal_id is not None and task.accepted_version == task.version:
            raise PlanningConflict("acceptance_already_recorded", "This task's acceptance is already recorded.")
        if (task.brief_revision, task.artifact_revision) != (data.brief_revision, data.artifact_revision):
            raise ValueError("Brief or artifact revision is stale")
        await require_acceptable(self.db, task, accepting=True)
        principal_id = await acting_principal_id(self.db)
        if principal_id is None:
            raise AuthorityError("attributable_reviewer_required", "Recording acceptance needs an attributable person or operator identity.")
        if not accountable and await self.db.scalar(select(await acting_reviewer_contributed(self.db)).where(Task.id == task.id)):
            raise AuthorityError("independent_review_required", "Another reviewer must record this acceptance.")
        policy = await different_publisher_required(self.db, task.project_id)
        if policy:
            # No assigned verifier can review closed work, so under the policy only an owner may decide.
            require_owner_override(self.db)
        reviewed_version = task.version
        await self.tasks.reserve_task_version(task, data.expected_version)
        task.accepted_at = utc_now()
        task.accepted_by_principal_id = principal_id
        task.accepted_version = task.version
        self.db.info.setdefault("closed_acceptance_records", set()).add((task.id, task.version))
        await self.db.flush()
        kind = "owner_override" if accountable or policy else "review"
        self.db.add(TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=task.version,
            brief_revision=task.brief_revision, artifact_revision=task.artifact_revision, principal_id=principal_id,
            reviewed_task_version=reviewed_version, verdict=data.verdict, kind=kind, reason=reason, evidence=data.evidence))
        await self.tasks.record_task_event(task.id, "closed_acceptance_recorded",
            {"version": task.version, "reviewed_task_version": reviewed_version, "verdict": data.verdict, "kind": kind,
             "brief_revision": task.brief_revision, "artifact_revision": task.artifact_revision,
             "reason": reason, "evidence": data.evidence})
        await self.db.flush()
        return await self.tasks.get_by_id(task.id)
