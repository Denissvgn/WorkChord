"""Run harness sessions migrate onto existing runs: begin-time sessions stay first and later ones are indexed."""

import importlib
import json

import pytest
from alembic import command
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.exc import IntegrityError

from app.models.agent import AgentActor, AgentHarnessSession, AgentRun, AgentTaskAssignment
from app.models.project import Project
from app.models.task import Task
from app.services.upgrade_service import alembic_config

MIGRATION = importlib.import_module("app.migrations.versions.20261202_0043_run_harness_sessions")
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
def test_existing_begin_time_sessions_and_review_sessions_survive_and_runs_gain_indexed_sessions(
    dialect, request, tmp_path, configure_database
):
    if dialect == "postgresql":
        url = request.getfixturevalue("postgres_database").url
        configure_database(url)
    else:
        path = tmp_path / "workchord_test_run_harness_sessions_upgrade.db"
        configure_database(f"sqlite+aiosqlite:///{path}")
        url = f"sqlite:///{path}"
    engine = create_engine(url)
    sessions, runs = AgentHarnessSession.__table__, AgentRun.__table__
    try:
        with engine.connect() as db:
            config = alembic_config(connection=db)
            command.upgrade(config, PREVIOUS)
            project = db.execute(Project.__table__.insert().values(name="Historical")).inserted_primary_key[0]
            task = db.execute(Task.__table__.insert().values(title="Historical", project_id=project, version=1)
                              ).inserted_primary_key[0]
            actor = db.execute(AgentActor.__table__.insert().values(
                name="historical-worker", display_name="Worker", role="worker", api_key_hash="0" * 64,
                scopes="[]")).inserted_primary_key[0]
            assignment = db.execute(AgentTaskAssignment.__table__.insert().values(
                task_id=task, actor_id=actor, purpose="verification", state="queued", task_version=1,
            )).inserted_primary_key[0]
            begin = {"kind": "claude-code", "session_id": "7f3c2a10"}
            run = db.execute(runs.insert().values(
                task_id=task, actor_id=actor, status="succeeded", run_metadata=json.dumps({"harness": begin}),
                harness_kind=begin["kind"], harness_session_id=begin["session_id"])).inserted_primary_key[0]
            # A review session declared before the upgrade, in the table as the previous revision made it.
            db.execute(sessions.insert().values(task_id=task, assignment_id=assignment, actor_id=actor, position=1,
                                                harness_kind="codex", harness_session_id="review-1"))
            db.commit()
            for attempt in range(2):
                command.upgrade(config, CURRENT)
                # The begin-time session is untouched and stays the run's first.
                assert db.execute(select(runs.c.harness_kind, runs.c.harness_session_id)).all() == [
                    ("claude-code", "7f3c2a10")]
                assert db.execute(select(sessions.c.assignment_id, sessions.c.run_id, sessions.c.harness_session_id)
                                  ).all() == [(assignment, None, "review-1")]
                schema = inspect(db)
                indexes = {index["name"]: index["column_names"] for index in schema.get_indexes("agent_harness_sessions")}
                assert indexes["ix_agent_harness_sessions_run_id"] == ["run_id"]
                assert indexes["ix_agent_harness_sessions_harness_session_id"] == ["harness_session_id"]
                assert {"ck_agent_harness_sessions_owner", "ck_agent_harness_sessions_position"} <= {
                    check["name"] for check in schema.get_check_constraints("agent_harness_sessions")}
                assert {"uq_agent_harness_sessions_run_pair", "uq_agent_harness_sessions_run_position"} <= {
                    unique["name"] for unique in schema.get_unique_constraints("agent_harness_sessions")}
                later = dict(task_id=task, run_id=run, actor_id=actor, position=2, harness_kind="claude-code",
                             harness_session_id="thread-2")
                db.execute(sessions.insert().values(**later))
                db.commit()
                found = db.execute(select(sessions.c.run_id).where(sessions.c.harness_session_id == "thread-2")).all()
                assert found == [(run,)]
                # A repeated pair, a taken position and a row naming no owner or both are refused.
                for refused in (dict(later, position=3), dict(later, harness_session_id="thread-3"),
                                dict(later, run_id=None, harness_session_id="thread-4", position=4),
                                dict(later, assignment_id=assignment, harness_session_id="thread-5", position=5)):
                    with pytest.raises(IntegrityError):
                        db.execute(sessions.insert().values(**refused))
                    db.rollback()
                with pytest.raises(RuntimeError, match="export them before downgrading"):
                    command.downgrade(config, PREVIOUS)
                db.rollback()
                db.execute(sessions.delete().where(sessions.c.run_id == run))
                db.commit()
                command.downgrade(config, PREVIOUS)
                columns = {column["name"] for column in inspect(db).get_columns("agent_harness_sessions")}
                assert "run_id" not in columns
                assert db.execute(select(sessions.c.harness_session_id)).all() == [("review-1",)]
    finally:
        engine.dispose()
