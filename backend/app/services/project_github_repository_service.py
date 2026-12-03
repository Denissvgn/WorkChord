"""Which GitHub repositories belong to which project."""

import re
from typing import Optional, Sequence

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authority import AuthorityError, internal_authority, require_project
from app.commands import atomic_command
from app.models.github import ProjectGitHubRepository
from app.models.project import Project
from app.services.release_service import ReleaseRefusal

_REPOSITORY = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/[A-Za-z0-9._-]{1,100}$")


def repository_key(full_name: str) -> str:
    """The case-insensitive identity of a GitHub repository."""
    return full_name.strip().casefold()


class ProjectGitHubRepositoryService:
    """Manage the repositories whose published GitHub releases ship a project's releases."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_project(self, project_id: int) -> Optional[Sequence[ProjectGitHubRepository]]:
        """The project's repositories, or None when the project does not exist."""
        if await self.db.scalar(select(Project.id).where(Project.id == project_id)) is None:
            return None
        require_project(self.db, project_id, "read")
        result = await self.db.execute(
            select(ProjectGitHubRepository)
            .where(ProjectGitHubRepository.project_id == project_id)
            .order_by(ProjectGitHubRepository.repo_key)
        )
        return result.scalars().all()

    async def projects_for_repository(self, full_name: str) -> list[int]:
        """Every project mapped to the repository. The mapping is unique, so at most one."""
        with internal_authority(self.db):
            result = await self.db.execute(
                select(ProjectGitHubRepository.project_id).where(
                    ProjectGitHubRepository.repo_key == repository_key(full_name)
                )
            )
            return list(result.scalars().all())

    @atomic_command
    async def replace_for_project(
        self, project_id: int, full_names: Sequence[str]
    ) -> Optional[Sequence[ProjectGitHubRepository]]:
        """Make the given repositories the project's complete set.

        Changing the mapping needs project management permission, and adding a repository needs operator permission. A repository
        mapped to another project is refused: one repository ships releases of
        one project only.
        """
        locked = await self.db.execute(
            select(Project.id).where(Project.id == project_id).with_for_update(key_share=True)
        )
        if locked.scalar_one_or_none() is None:
            return None
        require_project(self.db, project_id, "manage")

        wanted: dict[str, str] = {}
        for name in full_names:
            shown = name.strip()
            if not _REPOSITORY.match(shown):
                raise ReleaseRefusal(
                    "github_repository_invalid",
                    f"{shown or 'An empty value'} is not a GitHub repository; use owner/name.",
                    status=400,
                )
            wanted.setdefault(repository_key(shown), shown)

        with internal_authority(self.db):
            taken = (await self.db.execute(
                select(ProjectGitHubRepository.repo_key, ProjectGitHubRepository.project_id)
                .where(ProjectGitHubRepository.repo_key.in_(wanted), ProjectGitHubRepository.project_id != project_id)
            )).all()
        if taken:
            raise ReleaseRefusal(
                "github_repository_mapped_elsewhere",
                "A GitHub repository can ship the releases of one project only; "
                f"{', '.join(wanted[key] for key, _ in taken)} is mapped to another project.",
                repositories=[wanted[key] for key, _ in taken],
            )

        current = {
            row.repo_key: row
            for row in (await self.db.execute(
                select(ProjectGitHubRepository).where(ProjectGitHubRepository.project_id == project_id)
            )).scalars()
        }
        authority = self.db.info.get("authority")
        if any(key not in current for key in wanted) and authority is not None and not (authority.operator or authority.local):
            # The mapping is workspace-wide: claiming a repository decides whose releases its tags ship,
            # so only an operator adds one. A project manager may still remove one from their project.
            raise AuthorityError("operator_required", "Workspace operator permission is required to map a repository.")
        stale = [key for key in current if key not in wanted]
        if stale:
            await self.db.execute(delete(ProjectGitHubRepository).where(
                ProjectGitHubRepository.project_id == project_id, ProjectGitHubRepository.repo_key.in_(stale),
            ))
        for key, shown in wanted.items():
            if key not in current:
                self.db.add(ProjectGitHubRepository(project_id=project_id, repo_full_name=shown, repo_key=key))
        try:
            await self.db.flush()
        except IntegrityError as exc:
            raise ReleaseRefusal(
                "github_repository_mapped_elsewhere",
                "A GitHub repository can ship the releases of one project only.",
            ) from exc
        return await self.list_for_project(project_id)
