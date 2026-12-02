"""Read the current review and check the acting reviewer's work on the task."""

from sqlalchemy import and_, literal, or_, select

from app.models.task import Task
from app.models.task_acceptance import acceptance_exists, qualifying_acceptance, reviewer_contributed
from app.models.task_brief import TaskReviewRecord
from app.services.identity_service import acting_principal_id


async def acting_reviewer_contributed(db):
    authority = db.info.get("authority")
    principal_id = await acting_principal_id(db, create=False)
    profile_id = literal(getattr(authority, "profile_id", None))
    return reviewer_contributed(Task.__table__, literal(principal_id), profile_id)


async def has_current_acceptance(db, task, *, independent_only=False):
    if task.status != "closed" or task.canceled_at or task.accepted_version != task.version:
        return False
    return bool(await db.scalar(select(acceptance_exists(Task.__table__, independent_only=independent_only))
                                .where(Task.id == task.id)))


async def current_verdict(db, task_id, version):
    task, review = Task.__table__, TaskReviewRecord.__table__
    accepted = qualifying_acceptance(task, review, independent_only=False)
    rejected = and_(review.c.verdict == "reject", review.c.task_version == task.c.version,
                    review.c.brief_revision == task.c.brief_revision, review.c.artifact_revision == task.c.artifact_revision)
    return await db.scalar(select(TaskReviewRecord).join(Task, Task.id == TaskReviewRecord.task_id)
                           .where(Task.id == task_id, Task.version == version, or_(accepted, rejected))
                           .order_by(TaskReviewRecord.id.desc()).limit(1))
