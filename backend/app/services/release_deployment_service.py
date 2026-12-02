"""Record deployments of a release and the digest of their acceptance receipts."""

from hashlib import sha256
from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authority import require_project
from app.commands import commit_or_flush
from app.models.release import Release, ReleaseDeployment
from app.schemas.release import ReleaseDeploymentCreate

# Facts that must agree for a repeated submission to be the same deployment.
RECORDED_FACTS = (
    "environment",
    "source_revision",
    "deployed_at",
    "downtime_seconds",
    "recovery_point_reference",
    "acceptance_decision",
    "receipt_digest",
)


class ReleaseDeploymentConflictError(Exception):
    """The deployment was already recorded with different facts."""


def deployment_key(environment: str, source_revision: str, deployed_at) -> str:
    """The stable identity of one deployment: where, what and when."""
    identity = f"{environment}\n{source_revision}\n{deployed_at.isoformat()}"
    return sha256(identity.encode()).hexdigest()


class ReleaseDeploymentService:
    """Record and list the deployments of one release within its project."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def _release(self, project_id: int, release_id: int) -> Optional[Release]:
        # Reads are scoped to the caller's projects, so a release in a project the
        # caller cannot read is reported as missing, like any other.
        return await self.db.scalar(
            select(Release).where(Release.id == release_id, Release.project_id == project_id)
        )

    async def list_for_release(self, project_id: int, release_id: int) -> Optional[Sequence[ReleaseDeployment]]:
        if await self._release(project_id, release_id) is None:
            return None
        result = await self.db.scalars(
            select(ReleaseDeployment)
            .where(ReleaseDeployment.release_id == release_id, ReleaseDeployment.project_id == project_id)
            .order_by(ReleaseDeployment.deployed_at.desc(), ReleaseDeployment.id.desc())
        )
        return list(result.all())

    async def _existing(self, release_id: int, key: str) -> Optional[ReleaseDeployment]:
        return await self.db.scalar(
            select(ReleaseDeployment).where(
                ReleaseDeployment.release_id == release_id,
                ReleaseDeployment.deployment_key == key,
            )
        )

    @staticmethod
    def _same_deployment(existing: ReleaseDeployment, data: ReleaseDeploymentCreate) -> bool:
        return all(getattr(existing, field) == getattr(data, field) for field in RECORDED_FACTS)

    def _replay(self, existing: ReleaseDeployment, data: ReleaseDeploymentCreate) -> tuple[ReleaseDeployment, bool]:
        if not self._same_deployment(existing, data):
            raise ReleaseDeploymentConflictError(
                "This deployment is already recorded with different facts; "
                "a distinct deployment needs its own environment, revision or time."
            )
        return existing, False

    async def record(
        self,
        project_id: int,
        release_id: int,
        data: ReleaseDeploymentCreate,
        *,
        recorded_via: str,
    ) -> Optional[tuple[ReleaseDeployment, bool]]:
        """Record one deployment, or return the one already recorded for it.

        Returns None when the release is not in the project or not visible.
        """
        release = await self._release(project_id, release_id)
        if release is None:
            return None
        # A replay writes nothing, so check the write permission explicitly
        # rather than relying on the flush-time check alone.
        require_project(self.db, release.project_id, "edit")
        key = deployment_key(data.environment, data.source_revision, data.deployed_at)
        existing = await self._existing(release.id, key)
        if existing is not None:
            return self._replay(existing, data)
        deployment = ReleaseDeployment(
            release_id=release.id,
            project_id=release.project_id,
            deployment_key=key,
            recorded_via=recorded_via,
            **{field: getattr(data, field) for field in RECORDED_FACTS},
        )
        try:
            async with self.db.begin_nested():
                self.db.add(deployment)
                await self.db.flush()
        except IntegrityError:
            # A concurrent submission of the same deployment won the insert.
            existing = await self._existing(release.id, key)
            if existing is None:
                raise
            return self._replay(existing, data)
        await commit_or_flush(self.db)
        return deployment, True
