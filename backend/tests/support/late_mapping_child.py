"""Map two classes between the statements of one session, in a process of its own: a mapped class cannot be taken back.

Prints the rows that a caller with project 1 reads through each of them.
"""

import asyncio
import json

from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import Mapped, mapped_column

from app.authority import Authority
from app.database import Base
from app.main import app  # noqa: F401 - maps every class of the application
from app.models.project import Project


async def main():
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    seen = {}
    async with AsyncSession(engine) as db:
        db.info["authority"] = Authority(7, "human", projects={1: "viewer"})
        await db.scalars(select(Project.id))

        class Later(Base):
            __tablename__ = "rows_mapped_later"
            id: Mapped[int] = mapped_column(primary_key=True)
            project_id: Mapped[int]

        connection = await db.connection()
        await connection.run_sync(Later.__table__.create)
        await connection.execute(insert(Later.__table__), [{"id": 1, "project_id": 1}, {"id": 2, "project_id": 2}])
        seen["its own table"] = list(await db.scalars(select(Later.id)))
        tables = len(Base.metadata.tables)

        class Second(Base):
            __table__ = Later.__table__

        assert len(Base.metadata.tables) == tables
        seen["a table that is mapped already"] = list(await db.scalars(select(Second.id)))
    await engine.dispose()
    print(json.dumps(seen))


if __name__ == "__main__":
    asyncio.run(main())
