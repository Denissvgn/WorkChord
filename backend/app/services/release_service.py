"""Release service for project-scoped shipping records."""

from app.utils.not_found import NotFoundError
from app.commands import PlanningConflict, commit_or_flush
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional, Sequence

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.authority import internal_authority, require_project
from app.models.agent import TaskEvent
from app.models.project import Project
from app.models.release import Release, ReleaseHistoryEntry, ReleaseStatus, release_tasks
from app.models.task import Task
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.schemas.release import (
    ReleaseArchiveRequest,
    ReleaseCreateRequest,
    ReleaseMoveRequest,
    ReleaseUpdateRequest,
)
from app.services.external_link_service import ExternalLinkConflictError, ExternalLinkService
from app.services.outbound_webhook_service import emit_outbound_webhook_event
from app.services.task_service import TaskService
from app.utils.time import utc_now


RELEASE_SHIPPED_EVENT_TYPE = "release_shipped"


@dataclass(frozen=True)
class ReleasePublicationResult:
    """What recording a published GitHub release did to one WorkChord release."""

    release: Release
    shipped: bool
    link_created: bool


class ReleaseRefusal(PlanningConflict):
    """An explicit, machine-readable refusal of a release move, archive or lookup.

    Nothing has changed when it is raised. ``status`` is the HTTP status REST
    answers with; MCP returns the same ``detail()`` payload.
    """

    def __init__(self, code: str, message: str, *, status: int = 409, **details: Any):
        super().__init__(code, message)
        self.status = status
        self.details = details

    def detail(self) -> dict[str, Any]:
        return {"code": self.code, "message": str(self), **self.details}


def normalize_release_version(version: Optional[str]) -> str:
    """The comparison key for a release version: trimmed and case-insensitive."""
    return (version or "").strip().lower()


class ReleaseService:
    """Service for release CRUD and task link validation."""

    def __init__(self, db: AsyncSession):
        self.db = db

    def _enum_value(self, value):
        """Normalize Pydantic enum values before assigning to string columns."""
        return value.value if hasattr(value, "value") else value

    def _release_options(self) -> tuple:
        """Return release relationship loading options used by responses."""
        return (selectinload(Release.tasks), selectinload(Release.deployments), selectinload(Release.history))

    def _is_shipped(self, release: Release) -> bool:
        """Return whether a release is currently in shipped state."""
        return release.status == ReleaseStatus.SHIPPED.value

    def _release_shipped_idempotency_key(self, release_id: int, task_id: int) -> str:
        """Build the stable idempotency key for one release/task shipped signal."""
        return f"release-shipped:{release_id}:{task_id}"

    async def _event_exists(self, idempotency_key: str) -> bool:
        """Return whether a task event idempotency key has already been recorded."""
        result = await self.db.execute(
            select(TaskEvent.id).where(TaskEvent.idempotency_key == idempotency_key)
        )
        return result.scalar_one_or_none() is not None

    def _release_shipped_payload(self, release: Release, source: Optional[dict] = None) -> dict:
        """Build the task timeline payload for a shipped release."""
        return {
            **({"source": source} if source else {}),
            "summary": f"Release shipped: {release.name}",
            "release_id": release.id,
            "release_name": release.name,
            "project_id": release.project_id,
            "version": release.version,
            "environment": release.environment,
            "target_date": release.target_date.isoformat() if release.target_date else None,
            "shipped_at": release.shipped_at.isoformat() if release.shipped_at else None,
        }

    async def _emit_release_shipped_events(
        self,
        release: Release,
        *,
        actor_type: str = "user",
        source: Optional[dict] = None,
    ) -> None:
        """Emit missing shipped events for linked release tasks."""
        if not self._is_shipped(release):
            return

        if release.shipped_at is None:
            release.shipped_at = utc_now()

        await self.db.flush()
        task_service = TaskService(self.db)
        for task in release.tasks:
            idempotency_key = self._release_shipped_idempotency_key(release.id, task.id)
            if await self._event_exists(idempotency_key):
                continue
            await task_service.record_task_event(
                task.id,
                RELEASE_SHIPPED_EVENT_TYPE,
                self._release_shipped_payload(release, source),
                actor_type=actor_type,
                idempotency_key=idempotency_key,
            )

    async def _project_exists(self, project_id: int) -> bool:
        """Return whether a project exists."""
        result = await self.db.execute(select(Project.id).where(Project.id == project_id))
        return result.scalar_one_or_none() is not None

    async def metric_task_ids(self, release, tasks=None):
        """The release's tasks and every task below them: the scope its metrics count."""
        from app.services.work_metrics import scoped_metric_tasks
        if tasks is None:
            tasks = await scoped_metric_tasks(self.db, project_id=release.project_id)
        selected = {task.id for task in release.tasks}
        changed = True
        while changed:
            expanded = selected | {task.id for task in tasks if task.parent_id in selected}
            changed, selected = expanded != selected, expanded
        return selected, tasks

    async def _attach_work_metrics(self, release, tasks=None):
        from app.services.work_metrics import aggregate_metrics
        selected, tasks = await self.metric_task_ids(release, tasks)
        values = await aggregate_metrics(self.db, project_id=release.project_id, task_ids=selected, release_scope=True)
        for key, value in values.items():
            setattr(release, key, value)
        release.target_overflow_tasks = sum(1 for task in tasks if task.id in selected and not task.is_summary and not task.is_deferred and task.status != "postponed" and task.canceled_at is None and task.end_date and release.target_date and task.end_date > release.target_date)
        return release

    async def get_by_id(self, release_id: int) -> Optional[Release]:
        """Get a release with linked tasks loaded."""
        result = await self.db.execute(
            select(Release)
            .options(*self._release_options())
            .where(Release.id == release_id)
        )
        release = result.scalar_one_or_none()
        return await self._attach_work_metrics(release) if release else None

    async def list_for_project(self, project_id: int) -> Optional[Sequence[Release]]:
        """List releases for a project in project-release order."""
        if not await self._project_exists(project_id):
            return None

        result = await self.db.execute(
            select(Release)
            .options(*self._release_options())
            .where(Release.project_id == project_id)
            .order_by(
                Release.target_date.asc().nulls_last(),
                Release.id.asc(),
            )
            .limit(MAX_BOUNDED_LIST_ITEMS + 1)
        )
        releases = list(result.scalars().all())
        if len(releases) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError(
                "project release list",
                MAX_BOUNDED_LIST_ITEMS,
            )
        from app.services.work_metrics import scoped_metric_tasks
        tasks = await scoped_metric_tasks(self.db, project_id=project_id)
        return [await self._attach_work_metrics(release, tasks) for release in releases]

    async def _validate_task_ids(
        self,
        project_id: int,
        task_ids: Sequence[int],
    ) -> list[Task]:
        """Validate that all task IDs exist once and belong to the release project."""
        if not task_ids:
            return []

        seen: set[int] = set()
        duplicates = sorted({task_id for task_id in task_ids if task_id in seen or seen.add(task_id)})
        if duplicates:
            duplicate_text = ", ".join(str(task_id) for task_id in duplicates)
            raise ValueError(f"Duplicate task IDs are not allowed: {duplicate_text}")

        result = await self.db.execute(select(Task).where(Task.id.in_(task_ids)))
        tasks = result.scalars().all()
        tasks_by_id = {task.id: task for task in tasks}
        missing_ids = [task_id for task_id in task_ids if task_id not in tasks_by_id]
        if missing_ids:
            missing_text = ", ".join(str(task_id) for task_id in missing_ids)
            raise NotFoundError(f"Task IDs not found: {missing_text}")

        invalid_project_ids = [
            task_id
            for task_id in task_ids
            if tasks_by_id[task_id].project_id != project_id
        ]
        if invalid_project_ids:
            invalid_text = ", ".join(str(task_id) for task_id in invalid_project_ids)
            raise ValueError(
                f"Task IDs must belong to project {project_id}: {invalid_text}"
            )

        return [tasks_by_id[task_id] for task_id in task_ids]

    async def create_for_project(
        self,
        project_id: int,
        data: ReleaseCreateRequest,
    ) -> Optional[Release]:
        """Create a release for a project."""
        if not await self._project_exists(project_id):
            return None

        # Every writer that can make a version eligible in a project holds the same project lock.
        if not await self._lock_projects([project_id]):
            return None
        await self._refuse_duplicate_eligible_version(
            project_id, data.version, self._enum_value(data.status), archived=False,
        )
        tasks = await self._validate_task_ids(project_id, data.task_ids)
        release = Release(
            project_id=project_id,
            name=data.name,
            description=data.description,
            status=self._enum_value(data.status),
            target_date=data.target_date,
            shipped_at=data.shipped_at,
            version=data.version,
            environment=data.environment,
        )
        release.tasks = tasks
        self.db.add(release)
        try:
            await self._emit_release_shipped_events(release)
            await self.db.flush()
            event_data = {
                "release_id": release.id,
                "project_id": release.project_id,
                "name": release.name,
                "status": release.status,
                "version": release.version,
                "environment": release.environment,
                "task_ids": [task.id for task in release.tasks],
            }
            await emit_outbound_webhook_event(
                self.db,
                commit=False,
                event_type="release.created",
                entity_type="release",
                entity_id=release.id,
                data=event_data,
            )
            if self._is_shipped(release):
                await emit_outbound_webhook_event(
                    self.db,
                    commit=False,
                    event_type="release.shipped",
                    entity_type="release",
                    entity_id=release.id,
                    data={
                        **event_data,
                        "shipped_at": release.shipped_at.isoformat() if release.shipped_at else None,
                    },
                )
            await commit_or_flush(self.db)
        except Exception:
            await self.db.rollback()
            raise
        return await self.get_by_id(release.id)

    async def _emit_update_events(
        self,
        release: Release,
        old_status: str,
        changes: dict[str, Any],
        extra: Optional[dict[str, Any]] = None,
    ) -> None:
        """Emit release.updated, and release.shipped when the release just became shipped."""
        event_data = {
            "release_id": release.id,
            "project_id": release.project_id,
            "name": release.name,
            "status": release.status,
            "version": release.version,
            "environment": release.environment,
            "task_ids": [task.id for task in release.tasks],
            "changes": changes,
            **(extra or {}),
        }
        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type="release.updated",
            entity_type="release",
            entity_id=release.id,
            data=event_data,
        )
        if old_status != ReleaseStatus.SHIPPED.value and self._is_shipped(release):
            await emit_outbound_webhook_event(
                self.db,
                commit=False,
                event_type="release.shipped",
                entity_type="release",
                entity_id=release.id,
                data={
                    **event_data,
                    "from_status": old_status,
                    "shipped_at": release.shipped_at.isoformat() if release.shipped_at else None,
                },
            )

    async def update(
        self,
        release_id: int,
        data: ReleaseUpdateRequest,
    ) -> Optional[Release]:
        """Apply a partial release update.

        The release row is locked first and then its project row, the order a
        move uses, so links are validated against the project the release is in
        when the update commits, and a version or status change is checked for a
        duplicate eligible version under the same lock as every other writer.
        """
        if await self.get_by_id(release_id) is None:
            return None
        release = await self._lock_release(release_id)
        if release is None:
            return None
        if release.archived_at is not None:
            raise ReleaseRefusal(
                "release_archived",
                f"Release {release.id} is archived; an archived release is a historical record and is not edited.",
            )
        await self._lock_projects([release.project_id])

        old_status = release.status
        update_data = data.model_dump(exclude_unset=True)
        if "version" in update_data or "status" in update_data:
            await self._refuse_duplicate_eligible_version(
                release.project_id,
                update_data.get("version", release.version),
                self._enum_value(update_data.get("status", release.status)),
                archived=False,
                exclude_release_id=release.id,
            )
        if "task_ids" in update_data:
            release.tasks = await self._validate_task_ids(
                release.project_id,
                update_data.pop("task_ids") or [],
            )

        for field, value in update_data.items():
            setattr(release, field, self._enum_value(value))

        try:
            await self._emit_release_shipped_events(release)
            await self._emit_update_events(
                release, old_status, {field: self._enum_value(value) for field, value in update_data.items()},
            )
            await commit_or_flush(self.db)
        except Exception:
            await self.db.rollback()
            raise
        return await self.get_by_id(release.id)

    def _authority(self):
        return self.db.info.get("authority")

    def _recorded_by(self) -> dict[str, Any]:
        """Who records a history entry, from the request or tool authority."""
        authority = self._authority()
        if authority is None:
            return {"recorded_by_principal_id": None, "recorded_by_actor_id": None, "source": None}
        return {
            "recorded_by_principal_id": authority.principal_id,
            "recorded_by_actor_id": authority.actor_id,
            "source": authority.source,
        }

    def _may_manage(self, project_id: int) -> bool:
        authority = self._authority()
        return authority is None or authority.allows(project_id, "manage")

    async def _version_matches(self, project_id: int, version: Optional[str]) -> list[Release]:
        """Every release in the project whose version has the same comparison key."""
        key = normalize_release_version(version)
        if not key:
            return []
        result = await self.db.execute(
            select(Release)
            .where(Release.project_id == project_id, func.lower(func.trim(Release.version)) == key)
            .order_by(Release.id.asc())
        )
        return list(result.scalars().all())

    async def find_eligible_by_version(self, project_id: int, version: str) -> Optional[Release]:
        """The one eligible release for a project and version, for automation.

        Archived and canceled releases are never selected. No eligible match and
        more than one eligible match are both explicit refusals, never a guess.
        A project that does not exist (or cannot be read) is refused the same way
        over REST and MCP.
        """
        key = normalize_release_version(version)
        if not key:
            raise ReleaseRefusal("release_version_required", "Give the release version to look up.", status=400)
        if not await self._project_exists(project_id):
            raise ReleaseRefusal(
                "project_not_found", f"Project {project_id} was not found.", status=404, project_id=project_id,
            )
        shown = version.strip()
        matches = await self._version_matches(project_id, version)
        eligible = [release for release in matches if release.is_eligible]
        if not eligible:
            raise ReleaseRefusal(
                "release_version_not_found",
                f"Project {project_id} has no eligible release with version {shown}.",
                status=404,
                project_id=project_id,
                version=shown,
                ineligible_release_ids=[release.id for release in matches],
            )
        if len(eligible) > 1:
            raise ReleaseRefusal(
                "release_version_ambiguous",
                f"Project {project_id} has {len(eligible)} eligible releases with version {shown}; "
                "archive the duplicates before automation selects one.",
                project_id=project_id,
                version=shown,
                candidate_release_ids=[release.id for release in eligible],
            )
        return await self.get_by_id(eligible[0].id)

    async def _hidden_linked_projects(self, release: Release) -> list[Optional[int]]:
        """The projects of linked tasks the caller cannot read, without naming the tasks."""
        visible = {task.id for task in release.tasks}
        with internal_authority(self.db):
            rows = await self.db.execute(
                select(release_tasks.c.task_id, Task.project_id)
                .join(Task, release_tasks.c.task_id == Task.id)
                .where(release_tasks.c.release_id == release.id)
            )
            return [project_id for task_id, project_id in rows.all() if task_id not in visible]

    async def _refuse_duplicate_eligible_version(
        self,
        project_id: int,
        version: Optional[str],
        status: Optional[str],
        *,
        archived: bool,
        exclude_release_id: Optional[int] = None,
    ) -> None:
        """Refuse a write that would leave two eligible releases with one version in a project.

        Callers hold the project row lock, so the check and the write cannot interleave
        with another writer's.
        """
        if archived or status == ReleaseStatus.CANCELED.value or not normalize_release_version(version):
            return
        with internal_authority(self.db):
            conflicts = [
                other.id for other in await self._version_matches(project_id, version)
                if other.id != exclude_release_id and other.is_eligible
            ]
        if conflicts:
            raise ReleaseRefusal(
                "release_version_conflict",
                f"Project {project_id} already has an eligible release with version {version.strip()}. "
                "Archive or cancel it first.",
                conflicting_release_ids=conflicts,
            )

    async def _lock_projects(self, project_ids) -> set[int]:
        """Lock project rows in ID order, the one order every release writer uses."""
        locked = await self.db.execute(
            select(Project.id)
            .where(Project.id.in_(sorted(set(project_ids))))
            .order_by(Project.id)
            .with_for_update(key_share=True)
        )
        return set(locked.scalars().all())

    async def _assess_move(self, release: Release, data: ReleaseMoveRequest) -> dict[str, Any]:
        """Every reason the move would be refused, computed without changing anything."""
        source, target = release.project_id, data.target_project_id
        refusals: list[ReleaseRefusal] = []
        if data.expected_project_id is not None and data.expected_project_id != source:
            refusals.append(ReleaseRefusal(
                "release_move_source_changed",
                f"Release {release.id} is now in project {source}, not project {data.expected_project_id}. Reload it first.",
                current_project_id=source,
            ))
        if target == source:
            refusals.append(ReleaseRefusal(
                "release_move_same_project", f"Release {release.id} is already in project {target}.", status=400,
            ))
        if release.archived_at is not None:
            refusals.append(ReleaseRefusal(
                "release_archived",
                f"Release {release.id} is archived; an archived release stays in the project it was archived in.",
            ))
        # Only tasks the caller can read are named; the rest are counted.
        visible = list(release.tasks)
        linked_ids = {task.id for task in visible}
        hidden_projects = await self._hidden_linked_projects(release)
        unlink = set(data.unlink_task_ids)
        not_linked = sorted(unlink - linked_ids)
        if not_linked:
            refusals.append(ReleaseRefusal(
                "release_move_unlink_not_linked",
                "Only tasks linked to the release can be unlinked: " + ", ".join(str(task_id) for task_id in not_linked),
                status=400,
                task_ids=not_linked,
            ))
        moving = target != source
        incompatible = [
            {"id": task.id, "title": task.title, "project_id": task.project_id}
            for task in visible
            if moving and task.id not in unlink and task.project_id != target
        ]
        hidden_incompatible = sum(1 for project_id in hidden_projects if moving and project_id != target)
        if incompatible or hidden_incompatible:
            refusals.append(ReleaseRefusal(
                "release_move_incompatible_links",
                f"{len(incompatible) + hidden_incompatible} linked task(s) belong to a project other than project {target}. "
                "Move those tasks to the destination first, or unlink them deliberately."
                + (f" {hidden_incompatible} of them you cannot read; ask the project owners to resolve them."
                   if hidden_incompatible else ""),
                incompatible_task_ids=[task["id"] for task in incompatible],
                hidden_incompatible_task_count=hidden_incompatible,
            ))
        conflicts: list[int] = []
        if moving and release.is_eligible:
            conflicts = [
                other.id for other in await self._version_matches(target, release.version)
                if other.id != release.id and other.is_eligible
            ]
            if conflicts:
                refusals.append(ReleaseRefusal(
                    "release_version_conflict",
                    f"Project {target} already has an eligible release with version {release.version.strip()}. "
                    "Archive or cancel it first, or keep this release where it is.",
                    conflicting_release_ids=conflicts,
                ))
        return {
            "refusals": refusals,
            "incompatible_tasks": incompatible,
            "hidden_incompatible_task_count": hidden_incompatible,
            "conflicting_release_ids": conflicts,
            "unlink": sorted(unlink & linked_ids),
        }

    async def check_move(self, release_id: int, data: ReleaseMoveRequest) -> Optional[dict[str, Any]]:
        """Report whether and why a move would be refused, so it can be resolved before any change."""
        release = await self.get_by_id(release_id)
        if release is None:
            return None
        authorized = self._may_manage(release.project_id) and self._may_manage(data.target_project_id)
        target_exists = await self._project_exists(data.target_project_id)
        refusals: list[ReleaseRefusal] = []
        assessment = {"incompatible_tasks": [], "hidden_incompatible_task_count": 0, "conflicting_release_ids": []}
        if not authorized:
            # The same code the move itself is refused with.
            refusals.append(ReleaseRefusal(
                "permission_denied",
                "Moving a release needs project management permission in both the source and the destination project.",
                status=403,
            ))
        if not target_exists:
            refusals.append(ReleaseRefusal(
                "release_move_target_not_found", f"Project {data.target_project_id} was not found.", status=404,
            ))
        else:
            assessment = await self._assess_move(release, data)
            refusals.extend(assessment["refusals"])
        return {
            "release_id": release.id,
            "source_project_id": release.project_id,
            "target_project_id": data.target_project_id,
            "can_move": not refusals,
            "authorized": authorized,
            "refusals": [refusal.detail() for refusal in refusals],
            "incompatible_tasks": assessment["incompatible_tasks"],
            "hidden_incompatible_task_count": assessment["hidden_incompatible_task_count"],
            "conflicting_release_ids": assessment["conflicting_release_ids"],
        }

    async def _lock_release(self, release_id: int) -> Optional[Release]:
        """Reload one release under a row lock so concurrent moves and archives serialize."""
        result = await self.db.execute(
            select(Release)
            .options(*self._release_options())
            .where(Release.id == release_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return result.scalar_one_or_none()

    async def record_github_publication(
        self,
        release_id: int,
        project_id: int,
        *,
        published_at: datetime,
        release_url: str,
        source: dict[str, Any],
        versions: Sequence[str] = (),
    ) -> Optional[ReleasePublicationResult]:
        """Ship a release because its GitHub release was published, once.

        The release row and then its project row are locked, the order every
        release writer uses, and eligibility is checked again under the lock: a
        release canceled, archived or moved after the lookup is refused, never
        shipped. A release that is already shipped keeps its status, shipped time
        and task timeline; only a missing GitHub link is added, so replays and
        redeliveries converge on one shipment and one link. Returns None when the
        release no longer exists.
        """
        release = await self._lock_release(release_id)
        if release is None:
            return None
        await self._lock_projects([release.project_id])
        if release.project_id != project_id or not release.is_eligible:
            raise ReleaseRefusal(
                "release_changed",
                f"Release {release.id} was moved, canceled or archived while its GitHub release was recorded; "
                "redeliver the GitHub event to try again.",
                release_id=release.id,
            )

        if versions and normalize_release_version(release.version) not in {
            normalize_release_version(version) for version in versions
        }:
            raise ReleaseRefusal(
                "release_version_changed",
                f"Release {release.id} no longer has the version its GitHub release names.",
                release_id=release.id,
            )

        old_status = release.status
        shipped = old_status != ReleaseStatus.SHIPPED.value
        if shipped:
            release.status = ReleaseStatus.SHIPPED.value
            release.shipped_at = published_at
            await self.db.flush()
            await self._emit_release_shipped_events(release, actor_type="github", source=source)
            await self._emit_update_events(
                release,
                old_status,
                {"status": release.status, "shipped_at": published_at.isoformat()},
                extra={"source": source},
            )
        try:
            link = await ExternalLinkService(self.db).create_release_github_link(
                release.id, release_url, commit=False,
            )
        except ExternalLinkConflictError:
            link = None
        await self.db.flush()
        return ReleasePublicationResult(await self.get_by_id(release.id), shipped, link is not None)

    def _release_event_data(self, release: Release, changes: dict[str, Any]) -> dict[str, Any]:
        return {
            "release_id": release.id,
            "project_id": release.project_id,
            "name": release.name,
            "status": release.status,
            "version": release.version,
            "environment": release.environment,
            "task_ids": [task.id for task in release.tasks],
            "changes": changes,
        }

    async def _finish(self, release: Release, changes: dict[str, Any], commit: bool, **extra: Any) -> None:
        await self.db.flush()
        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type="release.updated",
            entity_type="release",
            entity_id=release.id,
            data={**self._release_event_data(release, changes), **extra},
        )
        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()

    async def move(self, release_id: int, data: ReleaseMoveRequest, *, commit: bool = True) -> Optional[Release]:
        """Move a release to another project, keeping its ID, dates, notes, links and history.

        Both projects need management permission. The release row and both
        project rows are locked before the linked-task and version checks, so a
        concurrent move cannot slip a conflicting version in between the check
        and the change. Any refusal leaves everything unchanged.
        """
        release = await self.get_by_id(release_id)
        if release is None:
            return None
        require_project(self.db, release.project_id, "manage")
        require_project(self.db, data.target_project_id, "manage")
        release = await self._lock_release(release_id)
        if release is None:
            return None
        source = release.project_id
        require_project(self.db, source, "manage")
        if data.target_project_id not in await self._lock_projects([source, data.target_project_id]):
            raise ReleaseRefusal(
                "release_move_target_not_found", f"Project {data.target_project_id} was not found.", status=404,
            )
        assessment = await self._assess_move(release, data)
        if assessment["refusals"]:
            first, *others = assessment["refusals"]
            if others:
                first.details["other_refusals"] = [refusal.detail() for refusal in others]
            raise first
        visible = {task.id: task for task in release.tasks}
        try:
            for task_id in assessment["unlink"]:
                release.tasks.remove(visible[task_id])
            release.project_id = data.target_project_id
            release.history.append(ReleaseHistoryEntry(
                release_id=release.id,
                kind="moved",
                from_project_id=source,
                to_project_id=data.target_project_id,
                reason=(data.reason or "").strip() or None,
                details={
                    "unlinked_task_ids": assessment["unlink"],
                    "task_ids": [task.id for task in release.tasks],
                    "version": release.version,
                    "status": release.status,
                },
                **self._recorded_by(),
            ))
            await self._finish(release, {
                "project_id": {"from": source, "to": release.project_id},
                "unlinked_task_ids": assessment["unlink"],
            }, commit,
                # Webhook targets are workspace-wide; this names the project the release left,
                # so a subscriber that follows the source project learns it is no longer there.
                previous_project_id=source, moved=True)
        except Exception:
            await self.db.rollback()
            raise
        return await self.get_by_id(release.id)

    async def archive(self, release_id: int, data: ReleaseArchiveRequest, *, commit: bool = True) -> Optional[Release]:
        """Archive a historical release with provenance; its status, links and history stay."""
        release = await self.get_by_id(release_id)
        if release is None:
            return None
        require_project(self.db, release.project_id, "manage")
        release = await self._lock_release(release_id)
        if release is None:
            return None
        if release.archived_at is not None:
            raise ReleaseRefusal(
                "release_already_archived",
                f"Release {release.id} is already archived.",
                archived_at=release.archived_at.isoformat(),
            )
        reason = data.reason.strip()
        if not reason:
            raise ReleaseRefusal("release_archive_reason_required", "Say why the release is archived.", status=400)
        superseding = None
        if data.superseded_by_release_id is not None:
            if data.superseded_by_release_id == release.id:
                raise ReleaseRefusal("release_supersede_invalid", "A release cannot supersede itself.", status=400)
            superseding = (await self.db.execute(
                select(Release).where(Release.id == data.superseded_by_release_id)
            )).scalar_one_or_none()
            if superseding is None:
                raise ReleaseRefusal(
                    "release_supersede_invalid", f"Release {data.superseded_by_release_id} was not found.", status=404,
                )
            if superseding.archived_at is not None:
                raise ReleaseRefusal(
                    "release_supersede_invalid",
                    f"Release {superseding.id} is archived itself and cannot supersede another release.",
                )
        try:
            recorded_by = self._recorded_by()
            release.archived_at = utc_now()
            release.archive_reason = reason
            release.archived_by_principal_id = recorded_by["recorded_by_principal_id"]
            release.superseded_by_release_id = superseding.id if superseding else None
            release.history.append(ReleaseHistoryEntry(
                release_id=release.id,
                kind="archived",
                from_project_id=release.project_id,
                to_project_id=release.project_id,
                reason=reason,
                details={
                    "status": release.status,
                    "version": release.version,
                    "task_ids": [task.id for task in release.tasks],
                    "superseded_by_release_id": superseding.id if superseding else None,
                    "superseded_by_project_id": superseding.project_id if superseding else None,
                },
                **recorded_by,
            ))
            await self._finish(release, {
                "archived_at": release.archived_at.isoformat(),
                "superseded_by_release_id": release.superseded_by_release_id,
            }, commit)
        except Exception:
            await self.db.rollback()
            raise
        return await self.get_by_id(release.id)
