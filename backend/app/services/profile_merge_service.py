"""Merge a duplicate profile into another one: a preview of everything that moves, then an apply.

The merge is an operator action. Its preview lists every conflict it finds, every capacity
row, agent actor and task that moves, and the iteration revisions it was read at, together
with a digest of all of it. The apply takes shared planning, the profiles, the affected
iterations and the moving actors under lock, reads everything again and applies only when
the digest is unchanged and no blocking conflict remains.

The merged profile is never deleted: it stays as a tombstone that points to the surviving
profile, so every reference to it (history, events, sessions, links) still resolves. It takes
no new work or links afterwards.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

from sqlalchemy import func, select

from app.authority import AuthorityError, internal_authority
from app.commands import PlanningConflict, atomic_command, lock_backlog_project, lock_iterations, lock_planning
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentTaskAssignment
from app.models.capacity import ProfileAbsence, ProfileAvailability
from app.models.identity import CommandAudit, PrincipalProfileLink
from app.models.iteration import Iteration
from app.models.project import Initiative, Project
from app.models.task import Task
from app.models.team_member import (
    TeamMember,
    TeamMemberCapacityAdjustment,
    TeamMemberProfile,
    TeamMemberProfileSkill,
    Vacation,
)
from app.services.execution_planning_window import LIVE_ASSIGNMENT_STATES
from app.schemas.team import (
    TeamMemberProfileMerge,
    TeamMemberProfileMergePreview,
)
from app.utils.time import utc_now

# Preview lists at most this many tasks; the total is always reported. Only live assignments
# (LIVE_ASSIGNMENT_STATES) move their reviewer: finished ones are history and keep their reference.
PREVIEW_TASK_LIMIT = 500
MERGE_AUDIT_ACTION = "team_member_profile_merged"


class ProfileMergeRefused(PlanningConflict):
    """A refused merge, or a write to a merged profile, with the facts the caller can act on."""

    def __init__(self, code: str, message: str, **extra: Any):
        super().__init__(code, message)
        self.extra = extra

    def detail(self):
        body = super().detail()
        body.update(self.extra)
        return body


def refuse_merged_profile(profile: TeamMemberProfile | None) -> None:
    """Refuse new work or a new link on a merged profile; name the profile that replaced it."""
    if profile is not None and profile.merged_into_profile_id is not None:
        raise ProfileMergeRefused(
            "profile_merged",
            f"This profile was merged into profile {profile.merged_into_profile_id}. Use that profile instead.",
            merged_into_profile_id=profile.merged_into_profile_id,
        )


def _calendar_key(setting: ProfileAvailability | None) -> tuple[int | None, tuple[int, ...]]:
    if setting is None or setting.calendar_id is None:
        return (None, ())
    return (setting.calendar_id, tuple(sorted(calendar.id for calendar in setting.additional_calendars)))


@dataclass
class MergeFacts:
    """What a merge of ``source`` into ``survivor`` would move, read in one transaction."""

    preview: dict[str, Any]
    source_rows: list[TeamMember] = field(default_factory=list)
    source_actors: list[AgentActor] = field(default_factory=list)
    owned_tasks: list[Task] = field(default_factory=list)
    referenced_tasks: dict[int, list[str]] = field(default_factory=dict)
    reviewer_assignments: list[AgentTaskAssignment] = field(default_factory=list)
    projects: list[Project] = field(default_factory=list)
    initiatives: list[Initiative] = field(default_factory=list)
    absences: list[ProfileAbsence] = field(default_factory=list)
    skills_added: list[TeamMemberProfileSkill] = field(default_factory=list)
    backlog_project_ids: list[int] = field(default_factory=list)

    @property
    def blocking(self) -> list[dict[str, Any]]:
        return [item for item in self.preview["conflicts"] if item["blocking"]]


def preview_digest(preview: dict[str, Any]) -> str:
    """A digest of everything the preview lists except the revisions, which the apply checks apart."""
    canonical = {key: value for key, value in preview.items() if key not in {"expected_revisions", "preview_digest"}}
    encoded = json.dumps(canonical, sort_keys=True, default=str, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


class ProfileMergeService:
    """Preview and apply the merge of one profile into another."""

    def __init__(self, db):
        self.db = db

    def _require_operator(self, *, write: bool) -> None:
        """An operator action: a workspace operator or a trusted-local person, never an agent credential."""
        authority = self.db.info.get("authority")
        if authority is None:
            return
        if authority.kind == "agent" or write and authority.read_only or not (authority.operator or authority.is_local_person):
            raise AuthorityError("operator_required", "Workspace operator permission is required.")

    async def _profiles(self, survivor_id: int, source_id: int, *, lock: bool = False):
        if survivor_id == source_id:
            raise ProfileMergeRefused("profile_merge_same_profile", "A profile cannot be merged into itself.")
        ids = sorted({survivor_id, source_id})
        query = select(TeamMemberProfile).where(TeamMemberProfile.id.in_(ids)).order_by(TeamMemberProfile.id)
        if lock:
            query = query.with_for_update()
        with internal_authority(self.db):
            found = {profile.id: profile for profile in (await self.db.scalars(
                query.execution_options(populate_existing=True))).all()}
        if survivor_id not in found or source_id not in found:
            raise LookupError("Team member profile not found")
        survivor, source = found[survivor_id], found[source_id]
        for profile in (survivor, source):
            refuse_merged_profile(profile)
        return survivor, source

    async def preview(self, survivor_id: int, source_profile_id: int) -> TeamMemberProfileMergePreview:
        """Everything the merge would move and every conflict, without changing anything."""
        self._require_operator(write=False)
        survivor, source = await self._profiles(survivor_id, source_profile_id)
        facts = await self._facts(survivor, source)
        return TeamMemberProfileMergePreview(**facts.preview)

    async def _facts(self, survivor: TeamMemberProfile, source: TeamMemberProfile) -> MergeFacts:
        db = self.db
        pair = (survivor.id, source.id)
        with internal_authority(db):
            rows = list((await db.scalars(select(TeamMember).where(TeamMember.profile_id.in_(pair))
                                          .order_by(TeamMember.id))).all())
            source_rows = [row for row in rows if row.profile_id == source.id]
            survivor_rows = [row for row in rows if row.profile_id == survivor.id]
            source_row_ids = [row.id for row in source_rows]
            vacations = dict((await db.execute(
                select(Vacation.team_member_id, func.count()).where(Vacation.team_member_id.in_(source_row_ids))
                .group_by(Vacation.team_member_id))).all()) if source_row_ids else {}
            adjustments = dict((await db.execute(
                select(TeamMemberCapacityAdjustment.team_member_id, func.count())
                .where(TeamMemberCapacityAdjustment.team_member_id.in_(source_row_ids),
                       TeamMemberCapacityAdjustment.withdrawn_at.is_(None))
                .group_by(TeamMemberCapacityAdjustment.team_member_id))).all()) if source_row_ids else {}

            actors = list((await db.scalars(select(AgentActor).where(AgentActor.profile_id.in_(pair))
                                            .order_by(AgentActor.id))).all())
            source_actors = [actor for actor in actors if actor.profile_id == source.id]
            models: dict[int, list[str]] = {actor.id: [] for actor in actors}
            if actors:
                for actor_id, key in (await db.execute(
                    select(AgentModelBinding.actor_id, AgentModelCatalogEntry.key)
                    .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
                    .where(AgentModelBinding.actor_id.in_([actor.id for actor in actors]),
                           AgentModelBinding.enabled.is_(True))
                    .order_by(AgentModelBinding.actor_id, AgentModelCatalogEntry.key))).all():
                    models[actor_id].append(key)
            live = dict((await db.execute(
                select(AgentTaskAssignment.actor_id, func.count())
                .where(AgentTaskAssignment.actor_id.in_([actor.id for actor in source_actors]),
                       AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES))
                .group_by(AgentTaskAssignment.actor_id))).all()) if source_actors else {}
            reviewer_assignments = list((await db.scalars(
                select(AgentTaskAssignment).where(AgentTaskAssignment.reviewer_profile_id == source.id,
                                                  AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES))
                .order_by(AgentTaskAssignment.id))).all())

            owned_tasks = list((await db.scalars(select(Task).where(Task.owner_profile_id == source.id)
                                                 .order_by(Task.id))).all())
            assigned_tasks = list((await db.scalars(select(Task).where(Task.assignee_id.in_(source_row_ids))
                                                    .order_by(Task.id))).all()) if source_row_ids else []
            reviewed_ids = sorted({assignment.task_id for assignment in reviewer_assignments})
            reviewed_tasks = list((await db.scalars(select(Task).where(Task.id.in_(reviewed_ids))
                                                    .order_by(Task.id))).all()) if reviewed_ids else []
            projects = list((await db.scalars(select(Project).where(Project.owner_profile_id == source.id)
                                              .order_by(Project.id))).all())
            initiatives = list((await db.scalars(select(Initiative).where(Initiative.owner_profile_id == source.id)
                                                 .order_by(Initiative.id))).all())
            absences = list((await db.scalars(select(ProfileAbsence).where(ProfileAbsence.profile_id == source.id)
                                              .order_by(ProfileAbsence.id))).all())
            availability = {profile_id: await db.get(ProfileAvailability, profile_id) for profile_id in pair}
            signs_in = await db.scalar(select(PrincipalProfileLink.principal_id)
                                       .where(PrincipalProfileLink.profile_id == source.id))
            skills = list((await db.scalars(select(TeamMemberProfileSkill)
                                            .where(TeamMemberProfileSkill.profile_id.in_(pair))
                                            .order_by(TeamMemberProfileSkill.id))).all())
            repointed = list((await db.scalars(select(TeamMemberProfile.id)
                                               .where(TeamMemberProfile.merged_into_profile_id == source.id)
                                               .order_by(TeamMemberProfile.id))).all())

            iteration_ids = {row.iteration_id for row in rows if row.iteration_id is not None}
            iteration_ids.update(task.iteration_id for task in owned_tasks if task.iteration_id is not None)
            iterations = {item.id: item for item in (await db.scalars(
                select(Iteration).where(Iteration.id.in_(sorted(iteration_ids)))
                .execution_options(populate_existing=True))).all()} if iteration_ids else {}

        conflicts: list[dict[str, Any]] = []

        def conflict(code, blocking, message, **extra):
            conflicts.append({"code": code, "blocking": blocking, "message": message, "iteration_id": None,
                              "iteration_name": None, "row_ids": [], "details": {}, **extra})

        from app.services.operating_teams import profile_referenced
        if await profile_referenced(db, source.id):
            conflict("profile_in_team", True, "Remove the source profile from operating teams before merging.")
        if survivor.profile_kind != source.profile_kind:
            conflict("profile_kind_differs", True,
                     f"The profiles are of different kinds ({source.profile_kind} and {survivor.profile_kind}). "
                     "Merge only profiles of the same kind.",
                     details={"source_kind": source.profile_kind, "survivor_kind": survivor.profile_kind})
        survivor_by_iteration = {row.iteration_id: row for row in survivor_rows if row.iteration_id is not None}
        for row in source_rows:
            other = survivor_by_iteration.get(row.iteration_id)
            if other is not None:
                iteration = iterations.get(row.iteration_id)
                conflict("rows_share_iteration", True,
                         "Both profiles have a capacity row in this iteration, and a profile has at most one row per"
                         " iteration. Move the work off one of the rows and remove it, or transfer its capacity, first.",
                         iteration_id=row.iteration_id, iteration_name=iteration.name if iteration else None,
                         row_ids=[other.id, row.id])
        if signs_in is not None:
            conflict("merged_profile_signs_in", True,
                     "A sign-in is linked to the profile being merged. Merge in the other direction so that profile"
                     " survives, or unlink the sign-in first.", details={"principal_id": signs_in})
        if _calendar_key(availability[source.id]) != _calendar_key(availability[survivor.id]):
            conflict("availability_differs", True,
                     "The profiles use different default working calendars. Give both the same calendar first, so the"
                     " moved rows keep the capacity they plan with.",
                     details={"source_calendar_id": _calendar_key(availability[source.id])[0],
                              "survivor_calendar_id": _calendar_key(availability[survivor.id])[0]})
        if source.seed_key and survivor.seed_key:
            conflict("seed_key_kept_on_merged_profile", False,
                     f"Team setup links members by profile key. The key '{source.seed_key}' stays on the merged"
                     f" profile; point those members at '{survivor.seed_key}' in the team manifest before its next"
                     " apply, or the apply reports profile drift for the moved agents.",
                     details={"source_seed_key": source.seed_key, "survivor_seed_key": survivor.seed_key})
        if source.automation_enabled != survivor.automation_enabled:
            conflict("automation_differs", False,
                     "The profiles differ in whether recommendations may use them; the surviving profile keeps its own"
                     " setting.", details={"survivor_automation_enabled": survivor.automation_enabled})
        accounts = sorted({actor.supplier_account_id for actor in actors if actor.supplier_account_id is not None})
        if len(accounts) > 1:
            conflict("quota_accounts_differ", False,
                     "The agents of the two profiles draw on different supplier accounts. Quota planning uses the first"
                     " dispatchable agent of the surviving profile for its rows.", details={"account_ids": accounts})

        survivor_skill_keys = {skill.skill_key for skill in skills if skill.profile_id == survivor.id}
        source_skills = [skill for skill in skills if skill.profile_id == source.id]
        skills_added = [skill for skill in source_skills if skill.skill_key not in survivor_skill_keys]
        survivor_models = {key for actor in actors if actor.profile_id == survivor.id for key in models[actor.id]}
        source_models = {key for actor in source_actors for key in models[actor.id]}

        references: dict[int, list[str]] = {}
        task_rows: dict[int, Task] = {}
        for kind, tasks in (("owner", owned_tasks), ("assignee", assigned_tasks), ("reviewer", reviewed_tasks)):
            for task in tasks:
                task_rows[task.id] = task
                references.setdefault(task.id, [])
                if kind not in references[task.id]:
                    references[task.id].append(kind)
        listed = sorted(task_rows)[:PREVIEW_TASK_LIMIT]
        backlog_projects = sorted({task.project_id for task in owned_tasks
                                   if task.iteration_id is None and task.project_id is not None})

        preview = {
            "survivor_profile_id": survivor.id,
            "survivor_name": survivor.display_name,
            "source_profile_id": source.id,
            "source_name": source.display_name,
            "can_apply": not any(item["blocking"] for item in conflicts),
            "conflicts": conflicts,
            "rows": [{"id": row.id, "iteration_id": row.iteration_id,
                      "iteration_name": iterations[row.iteration_id].name if row.iteration_id in iterations else None,
                      "name": row.name, "availability_percent": row.availability_percent,
                      "vacations": vacations.get(row.id, 0), "adjustments": adjustments.get(row.id, 0)}
                     for row in source_rows],
            "actors": [{"id": actor.id, "name": actor.name, "display_name": actor.display_name, "role": actor.role,
                        "enabled": actor.enabled, "models": models[actor.id],
                        "supplier_account_id": actor.supplier_account_id, "live_assignments": live.get(actor.id, 0)}
                       for actor in source_actors],
            "tasks": [{"id": task_id, "title": task_rows[task_id].title, "status": task_rows[task_id].status,
                       "iteration_id": task_rows[task_id].iteration_id, "references": references[task_id]}
                      for task_id in listed],
            "tasks_total": len(task_rows),
            "tasks_truncated": len(task_rows) > len(listed),
            "owned_project_ids": [project.id for project in projects],
            "owned_initiative_ids": [initiative.id for initiative in initiatives],
            "absences": len(absences),
            "skills_added": [skill.skill_key for skill in skills_added],
            "skills_kept_on_merged_profile": [skill.skill_key for skill in source_skills
                                              if skill.skill_key in survivor_skill_keys],
            "assignment_modes_added": [mode for mode in (source.assignment_modes or [])
                                       if mode not in (survivor.assignment_modes or [])],
            "models_after": sorted(survivor_models | source_models),
            "models_added": sorted(source_models - survivor_models),
            "seed_key_moves": source.seed_key if source.seed_key and not survivor.seed_key else None,
            "merged_profiles_repointed": repointed,
            "expected_revisions": {iteration_id: iterations[iteration_id].revision
                                   for iteration_id in sorted(iterations)},
        }
        # Everything the apply changes is part of the digest, so a change since the preview is caught.
        preview["preview_digest"] = preview_digest({
            **preview,
            "_task_ids": sorted(task_rows),
            "_reviewer_assignment_ids": [assignment.id for assignment in reviewer_assignments],
            "_absence_ids": [absence.id for absence in absences],
            "_profiles": [(profile.id, profile.display_name, profile.email, profile.profile_kind, profile.seed_key,
                           profile.automation_enabled, list(profile.assignment_modes or []))
                          for profile in (survivor, source)],
        })
        return MergeFacts(
            preview=preview, source_rows=source_rows, source_actors=source_actors, owned_tasks=owned_tasks,
            referenced_tasks={task_id: references[task_id] for task_id in sorted(task_rows)},
            reviewer_assignments=reviewer_assignments, projects=projects, initiatives=initiatives,
            absences=absences, skills_added=skills_added, backlog_project_ids=backlog_projects,
        )

    @atomic_command
    async def merge(self, survivor_id: int, data: TeamMemberProfileMerge) -> dict[str, Any]:
        """Apply a previewed merge under planning locks, or refuse without changing anything."""
        from app.services.snapshot_service import SnapshotService
        from app.services.supplier_quota_service import lock_actors
        from app.services.task_service import TaskService

        self._require_operator(write=True)
        await lock_planning(self.db)
        survivor, source = await self._profiles(survivor_id, data.source_profile_id, lock=True)
        facts = await self._facts(survivor, source)
        scope = sorted(facts.preview["expected_revisions"])
        if set(data.expected_revisions) != set(scope):
            raise ProfileMergeRefused(
                "planning_scope_changed",
                "The iterations this merge affects changed since the preview. Preview the merge again.",
                expected_iteration_ids=scope)
        await lock_iterations(self.db, scope, expected=data.expected_revisions, require_expected=True)
        for project_id in facts.backlog_project_ids:
            await lock_backlog_project(self.db, project_id)
        await lock_actors(self.db, [actor.id for actor in facts.source_actors])
        # Read again under every lock: the apply moves exactly what is current, and only as previewed.
        facts = await self._facts(survivor, source)
        if facts.preview["preview_digest"] != data.preview_digest:
            raise ProfileMergeRefused(
                "profile_merge_preview_stale",
                "The profiles changed since the preview. Preview the merge again and review what moves.")
        if facts.blocking:
            raise ProfileMergeRefused(
                "profile_merge_conflicts",
                "The merge has conflicts to resolve first. Resolve each blocking conflict, then preview again.",
                conflicts=facts.blocking)

        for iteration_id in scope:
            await SnapshotService(self.db).create_snapshot(iteration_id, "before_profile_merge")
        tasks = TaskService(self.db)
        with internal_authority(self.db):
            open_tasks = list((await self.db.scalars(
                select(Task).where(Task.iteration_id.in_(scope), Task.status != "closed").order_by(Task.id))).all()
            ) if scope else []
        reserved = {task.id: task for task in open_tasks}
        reserved.update({task.id: task for task in facts.owned_tasks})
        for task_id in sorted(reserved):
            await tasks.reserve_task_version(reserved[task_id], reserved[task_id].version)

        for row in facts.source_rows:
            row.profile_id, row.name, row.email = survivor.id, survivor.display_name, survivor.email
        for absence in facts.absences:
            absence.profile_id = survivor.id
        for skill in facts.skills_added:
            skill.profile_id = survivor.id
        modes_added = facts.preview["assignment_modes_added"]
        if modes_added:
            survivor.assignment_modes = [*(survivor.assignment_modes or []), *modes_added]
        for actor in facts.source_actors:
            actor.profile_id = survivor.id
        for assignment in facts.reviewer_assignments:
            assignment.reviewer_profile_id = survivor.id
        for task in facts.owned_tasks:
            task.owner_profile_id = survivor.id
        for owned in [*facts.projects, *facts.initiatives]:
            owned.owner_profile_id = survivor.id
        seed_key = facts.preview["seed_key_moves"]
        if seed_key:
            source.seed_key = None
            await self.db.flush()
            survivor.seed_key = seed_key
        repointed = facts.preview["merged_profiles_repointed"]
        if repointed:
            with internal_authority(self.db):
                for tombstone in (await self.db.scalars(
                        select(TeamMemberProfile).where(TeamMemberProfile.id.in_(repointed)))).all():
                    tombstone.merged_into_profile_id = survivor.id
        source.merged_into_profile_id, source.merged_at = survivor.id, utc_now()
        source.automation_enabled = False

        for task_id, references in facts.referenced_tasks.items():
            await tasks.record_task_event(task_id, "task.profile_merged", {
                "from_profile_id": source.id, "to_profile_id": survivor.id, "references": references,
                "reason": data.reason})
        authority = self.db.info.get("authority")
        audit = CommandAudit(
            principal_id=getattr(authority, "principal_id", None),
            action=MERGE_AUDIT_ACTION,
            source=getattr(authority, "source", None) or "operator",
            correlation_id=getattr(authority, "correlation_id", None) or uuid4().hex,
            reason=data.reason,
            details={
                "survivor_profile_id": survivor.id, "merged_profile_id": source.id,
                "preview_digest": data.preview_digest, "expected_revisions": {
                    str(key): value for key, value in data.expected_revisions.items()},
                "row_ids": [row.id for row in facts.source_rows],
                "actor_ids": [actor.id for actor in facts.source_actors],
                "owned_task_ids": [task.id for task in facts.owned_tasks],
                "referenced_task_ids": sorted(facts.referenced_tasks),
                "reviewer_assignment_ids": [assignment.id for assignment in facts.reviewer_assignments],
                "project_ids": [project.id for project in facts.projects],
                "initiative_ids": [initiative.id for initiative in facts.initiatives],
                "absence_ids": [absence.id for absence in facts.absences],
                "skills_added": facts.preview["skills_added"],
                "assignment_modes_added": modes_added,
                "models_added": facts.preview["models_added"],
                "seed_key_moved": seed_key,
                "merged_profiles_repointed": repointed,
                "warnings": [item["code"] for item in facts.preview["conflicts"]],
            },
        )
        self.db.add(audit)
        await self.db.flush()
        return {"survivor_id": survivor.id, "merged_profile_id": source.id, "audit_id": audit.id,
                "preview": facts.preview}
