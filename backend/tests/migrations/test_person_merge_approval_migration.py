"""Merge approvals gain people and operators: agents' rows keep their meaning and a downgrade keeps every row."""

import importlib

import pytest
from alembic import command
from sqlalchemy import JSON, column, create_engine, delete, inspect, select, table
from sqlalchemy.exc import IntegrityError

from app.models.agent import AgentActor, AgentTaskAssignment
from app.models.identity import Principal
from app.models.project import Project
from app.models.task import Task
from app.models.task_merge_approval import TaskMergeApproval
from app.services.upgrade_service import alembic_config
from app.utils.time import utc_now

MIGRATION = importlib.import_module("app.migrations.versions.20261209_0059_person_merge_approvals")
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
def test_agent_approvals_upgrade_and_a_downgrade_refuses_to_drop_people_approvals(
    dialect, request, tmp_path, configure_database
):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_person_merge_approvals.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    approvals = TaskMergeApproval.__table__
    common = dict(reviewed_task_version=2, brief_revision=1, artifact_revision=1, task_context_digest="0" * 64,
                  hold_reason="open", evidence={}, state="pending")
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            project = db.execute(Project.__table__.insert().values(name="Delivery")).inserted_primary_key[0]
            task = db.execute(Task.__table__.insert().values(title="Export", project_id=project, version=2)
                              ).inserted_primary_key[0]
            actor = db.execute(AgentActor.__table__.insert().values(
                name="reviewer", display_name="Reviewer", role="verifier", api_key_hash="0" * 64, scopes="[]",
            )).inserted_primary_key[0]
            assignment = db.execute(AgentTaskAssignment.__table__.insert().values(
                task_id=task, actor_id=actor, purpose="verification", state="queued", task_version=2,
            )).inserted_primary_key[0]
            person = db.execute(Principal.__table__.insert().values(kind="human", display_name="Reviewer")
                                ).inserted_primary_key[0]
            # The previous revision's table has no approver kind yet.
            legacy = table("task_merge_approvals", *(column(name) for name in (
                "task_id", "assignment_id", "actor_id", "created_at", *(name for name in common if name != "evidence"))),
                column("evidence", JSON))
            db.execute(legacy.insert().values(
                task_id=task, assignment_id=assignment, actor_id=actor, created_at=utc_now(), **common))
            db.commit()

            command.upgrade(config, CURRENT)
            assert db.execute(select(approvals.c.approver_kind, approvals.c.override_reason, approvals.c.assignment_id)
                              ).all() == [("agent", None, assignment)]
            checks = {check["name"] for check in inspect(db).get_check_constraints("task_merge_approvals")}
            assert {"ck_task_merge_approvals_approver_kind", "ck_task_merge_approvals_agent_identity",
                    "ck_task_merge_approvals_principal", "ck_task_merge_approvals_override_reason"} <= checks
            # A person's or operator's approval names its principal, an operator's its reason; an agent's its assignment.
            for refused in ({"approver_kind": "person", "principal_id": None},
                            {"approver_kind": "operator", "principal_id": person},
                            {"approver_kind": "agent", "principal_id": person},
                            {"approver_kind": "owner", "principal_id": person}):
                with pytest.raises(IntegrityError):
                    db.execute(approvals.insert().values(task_id=task, created_at=utc_now(), **common, **refused))
                db.rollback()
            db.execute(approvals.insert().values(task_id=task, approver_kind="operator", principal_id=person,
                                                 override_reason="Held for the release merge", created_at=utc_now(),
                                                 **common))
            db.commit()

            with pytest.raises(RuntimeError, match="recorded by people or operators"):
                command.downgrade(config, PREVIOUS)
            db.rollback()
            db.execute(delete(approvals).where(approvals.c.approver_kind != "agent"))
            db.commit()
            command.downgrade(config, PREVIOUS)
            columns = {column["name"]: column for column in inspect(db).get_columns("task_merge_approvals")}
            assert "approver_kind" not in columns and "override_reason" not in columns
            assert not columns["assignment_id"]["nullable"] and not columns["actor_id"]["nullable"]
            assert db.execute(select(approvals.c.assignment_id, approvals.c.actor_id)).all() == [(assignment, actor)]
    finally:
        engine.dispose()
