"""Owner approvals get their own table: each names its recorder, and a downgrade never drops a recorded one."""

import importlib
from datetime import date

import pytest
from alembic import command
from sqlalchemy import create_engine, delete, inspect, select
from sqlalchemy.exc import IntegrityError

from app.models.identity import Principal
from app.models.project import Project
from app.models.task import Task
from app.models.task_approval import TaskApproval
from app.services.upgrade_service import alembic_config
from app.utils.time import utc_now

MIGRATION = importlib.import_module("app.migrations.versions.20261209_0060_task_approvals")
PREVIOUS, CURRENT = MIGRATION.down_revision, MIGRATION.revision


@pytest.mark.parametrize(
    "dialect",
    [
        pytest.param("sqlite", marks=pytest.mark.sqlite),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgresql, pytest.mark.integration, pytest.mark.allow_network]
        ),
    ],
)
def test_the_table_checks_each_recorder_and_a_downgrade_refuses_to_drop_approvals(
    dialect, request, tmp_path, configure_database
):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_task_approvals.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    approvals = TaskApproval.__table__
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            assert "task_approvals" not in inspect(db).get_table_names()
            command.upgrade(config, CURRENT)
            project = db.execute(Project.__table__.insert().values(name="Delivery")).inserted_primary_key[0]
            task = db.execute(Task.__table__.insert().values(title="Design", project_id=project, version=2)
                              ).inserted_primary_key[0]
            person = db.execute(Principal.__table__.insert().values(kind="human", display_name="Operator")
                                ).inserted_primary_key[0]
            db.commit()
            common = dict(task_id=task, approver_name="Workspace owner", approved_on=date(2026, 12, 8), task_version=2,
                          brief_revision=1, artifact_revision=1, reason="The owner approved it", created_at=utc_now())
            checks = {check["name"] for check in inspect(db).get_check_constraints("task_approvals")}
            assert {"ck_task_approvals_recorded_by_kind", "ck_task_approvals_agent_recorder",
                    "ck_task_approvals_person_recorder"} <= checks
            # A person's record names their principal, a PM agent's its actor, and every record a known kind.
            for refused in ({"recorded_by_kind": "person"}, {"recorded_by_kind": "pm_agent", "recorded_by_principal_id": person},
                            {"recorded_by_kind": "worker", "recorded_by_principal_id": person}):
                with pytest.raises(IntegrityError):
                    db.execute(approvals.insert().values(**common, **refused))
                db.rollback()
            db.execute(approvals.insert().values(**common, recorded_by_kind="person", recorded_by_principal_id=person))
            db.execute(approvals.insert().values(**common, recorded_by_kind="operator_key"))
            db.commit()
            assert [row.recorded_by_kind for row in db.execute(select(approvals).order_by(approvals.c.id))] == [
                "person", "operator_key"]

            with pytest.raises(RuntimeError, match="recorded owner approvals"):
                command.downgrade(config, PREVIOUS)
            db.rollback()
            db.execute(delete(approvals))
            db.commit()
            command.downgrade(config, PREVIOUS)
            assert "task_approvals" not in inspect(db).get_table_names()
    finally:
        engine.dispose()
