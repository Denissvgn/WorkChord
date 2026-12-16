"""Project allocation floors, dependent preservation and transactional rebuilds."""

from datetime import UTC, datetime
import sqlite3
from uuid import uuid4

from alembic import command
import pytest
from sqlalchemy import MetaData, Table, create_engine, event, text
from sqlalchemy.engine import Engine

from app.models.calendar import Calendar
from app.models.identity import CommandAudit, Principal, ProjectMembership
from app.models.project import Project
from app.models.task import Task
from app.models.time_entry import TimeEntry, TimeEntryRevision
from app.services.upgrade_service import alembic_config, run_alembic_upgrade
from tests.support import schema_snapshot
from tests.support.legacy_iteration import insert_legacy_iteration


def legacy_store(tmp_path, configure_database):
    path = tmp_path / "project-identity.db"
    configure_database(f"sqlite+aiosqlite:///{path}")
    engine = create_engine(f"sqlite:///{path}")
    with engine.connect() as db:
        command.upgrade(alembic_config(connection=db), "20261007_0008")
    return path, engine


def insert_legacy_project(db, **values):
    """Insert through the reflected legacy table so newer ORM columns stay out."""
    legacy = Table("projects", MetaData(), autoload_with=db)
    row = {}
    for column in Project.__table__.columns:
        if column.name not in legacy.c or column.default is None:
            continue
        default = column.default
        row[column.name] = default.arg(None) if default.is_callable else default.arg
    row.update(values)
    return db.execute(legacy.insert().values(**row))


def retained_entry(db, project_id):
    values = dict(project_id=project_id, task_id=None, principal_id=1, work_date=datetime(2026, 1, 1).date(),
        timezone="UTC", minutes=90, note="Retained private evidence", version=1, voided=False)
    result = db.execute(TimeEntry.__table__.insert().values(**values, request_id=str(uuid4()), creation_digest="a" * 64))
    db.execute(TimeEntryRevision.__table__.insert().values(**{key: value for key, value in values.items() if key != "task_id"},
        entry_id=result.inserted_primary_key[0], reason="Recorded"))


def seed_dependents(db):
    db.execute(Principal.__table__.insert().values(id=1, kind="human", display_name="Owner"))
    insert_legacy_project(db, id=5, name="Current project")
    db.execute(Calendar.__table__.insert().values(id=1, name="Calendar", year=2026))
    insert_legacy_iteration(db, id=1, name="Iteration", calendar_id=1, project_id=5,
        start_date=datetime(2026, 1, 1).date(), end_date=datetime(2026, 1, 31).date())
    db.execute(Task.__table__.insert().values(id=1, title="Deliverable", project_id=5, iteration_id=1))
    reviews = Table("task_review_records", MetaData(), autoload_with=db)
    db.execute(reviews.insert().values(
        task_id=1, original_task_id=1, task_version=1, principal_id=1,
        brief_revision=0, artifact_revision=0, verdict="accept", reason="Reviewed delivery",
        evidence="Verified deliverable", created_at=datetime(2026, 1, 1, tzinfo=UTC),
    ))
    db.execute(ProjectMembership.__table__.insert().values(principal_id=1, project_id=5, role="manager"))
    db.execute(CommandAudit.__table__.insert().values(principal_id=1, project_id=5, action="projects:edit",
        source="rest", correlation_id="creation", details={"entity_id": 5}))
    db.execute(text(
        "INSERT INTO external_links (entity_type, entity_id, provider, url) "
        "VALUES ('task', 1, 'github', 'https://github.com/example/repo/pull/1')"
    ))
    db.execute(text(
        "INSERT INTO github_status_automation_rules (name, enabled, github_event_type, from_status, target_status) "
        "VALUES ('Activate on open', true, 'github_pr_opened', 'planned', 'active')"
    ))
    retained_entry(db, 90)


def database_rows(engine):
    catalog = schema_snapshot(engine)
    with engine.connect() as db:
        return {name: [dict(row._mapping) for row in db.execute(text(f'SELECT * FROM "{name}"'))]
                for name in sorted(catalog) if name != "alembic_version"}


# Columns later revisions add, with the value every retained row receives.
LATER_COLUMNS = {
    "agent_runs": {"quota_mode": None},
    "initiatives": {"team_id": None, "team_version": 1},
    "agent_actors": {
        "quota_free_local": 0, "quota_revision": 0,
        "directory_archived_revision": None,
        "supplier_account_assignment_source": None,
        "supplier_account_assigned_at": None,
        "pm_write_generation": None,
    },
    "agent_task_assignments": {"pm_authority": None},
    "agent_model_bindings": {"archived_at": None},
    "projects": {"team_override_id": None, "team_version": 1, "require_different_review_publisher": 0, "routing_conflict_mode": "refuse"},
    "agent_model_catalog_entries": {"local_first": 0, "effort": "unknown", "qualification_keys": "[]", "archived_at": None},
    "tasks": {"execution_planning_window": None, "planned_actor_id": None, "planned_binding_id": None,
              "planned_binding_revision": None, "planned_team_revision": None},
    "team_member_profiles": {"merged_into_profile_id": None, "merged_at": None},
    "iterations": {
        "require_merged_prerequisites": 0,
        "prerequisite_repository": None,
        "prerequisite_branch": None,
        "closed_on": None,
        "released_hours": None,
    },
    "task_review_records": {"kind": "review", "reviewed_task_version": None},
    "github_status_automation_rules": {"project_id": None, "target_branch": None},
    "external_links": {"github_merge_observation": None},
    "workspace_memberships": {"granted_by_principal_id": None, "granted_at": None},
    "workspace_authority_state": {"admin_key_last_used_at": None, "admin_key_last_client": None},
    "user_sessions": {"elevated_until": None, "local_admin_confirmed_at": None},
    "oidc_login_attempts": {"purpose": "login", "session_id": None},
}


@pytest.mark.sqlite
@pytest.mark.parametrize("empty_projects", [False, True])
def test_upgrade_preserves_dependents_and_retained_allocation_floor(tmp_path, configure_database, empty_projects):
    path, engine = legacy_store(tmp_path, configure_database)
    try:
        with engine.begin() as db:
            if empty_projects:
                retained_entry(db, 90)
            else:
                seed_dependents(db)
        before_rows, before_catalog = database_rows(engine), schema_snapshot(engine)
        run_alembic_upgrade(backup=False, run_repairs=False)
        after_rows = database_rows(engine)
        assert after_rows.pop("agent_runtime_observations") == []
        assert after_rows.pop("agent_harness_sessions") == []
        for table in ("iteration_annual_calendars", "profile_annual_calendars",
                      "maintenance_windows", "maintenance_window_receipts"):
            assert after_rows.pop(table) == []
        assert after_rows.pop("team_member_capacity_adjustments") == []
        assert after_rows.pop("task_replacements") == []
        assert after_rows.pop("release_history_entries") == []
        assert after_rows.pop("project_github_repositories") == []
        for table in ("task_postponements", "task_reactivation_requirements", "task_merge_approvals", "task_approvals"):
            assert after_rows.pop(table) == []
        for table in ("model_cards", "model_card_catalog_links"):
            assert after_rows.pop(table) == []
        for table in ("release_deployments", "local_admin_codes"):
            assert after_rows.pop(table) == []
        for table in ("supplier_accounts", "supplier_quota_windows", "supplier_quota_window_states",
                      "supplier_quota_ledger", "supplier_run_charges", "supplier_weight_samples",
                      "supplier_model_settings", "supplier_cost_allocations", "supplier_dispatch_holds",
                      "supplier_limit_notices", "iteration_model_targets"):
            assert after_rows.pop(table) == []
        for table in ("routing_qualification_keys", "routing_qualification_key_revisions",
                      "routing_calibration_contracts", "routing_calibration_contract_revisions"):
            assert after_rows.pop(table) == []
        for table in ("pm_harness_installations", "pm_harness_sessions", "pm_project_owners"):
            assert after_rows.pop(table) == []
        for table in ("operating_teams", "operating_team_events", "operating_team_members"):
            assert after_rows.pop(table) == []
        for table, columns in LATER_COLUMNS.items():
            for row in after_rows[table]:
                for column, value in columns.items():
                    assert row.pop(column) == value
        assert after_rows == before_rows
        after_catalog = schema_snapshot(engine)
        allocation = after_catalog["team_members"]
        assert allocation["columns"].pop("allocation_token") == {"type": {"family": "text"}, "nullable": False}
        allocation["unique_constraints"].remove(("allocation_token",))
        profiles = after_catalog["team_member_profiles"]
        assert profiles["columns"].pop("profile_token") == {"type": {"family": "text"}, "nullable": False}
        profiles["unique_constraints"].remove(("profile_token",))
        # A later revision lets a merged profile stay as a tombstone pointing to the profile it was merged into.
        assert profiles["columns"].pop("merged_into_profile_id") == {"type": {"family": "integer"}, "nullable": True}
        assert profiles["columns"].pop("merged_at")["nullable"] is True
        profiles["foreign_keys"].remove((("merged_into_profile_id",), "team_member_profiles", ("id",), None))
        profiles["indexes"].remove(("ix_team_member_profiles_merged_into_profile_id", ("merged_into_profile_id",), False))
        # Later revisions: the profile a trusted-local session works as, and comments it writes.
        assert after_catalog["user_sessions"]["columns"].pop("local_profile_id") == {"type": {"family": "integer"}, "nullable": True}
        for table in ("task_comments", "task_comment_revisions"):
            comments = after_catalog[table]["columns"]
            assert comments.pop("author_profile_id") == {"type": {"family": "integer"}, "nullable": True}
            assert comments["principal_id"]["nullable"] is True
            comments["principal_id"]["nullable"] = False
        # The access level and label of a session, and of the pairing request that issued it.
        for table, column in (("user_sessions", "access"), ("native_connections", "requested_access")):
            rebuilt = after_catalog[table]
            assert rebuilt["columns"].pop(column) == {"type": {"family": "text"}, "nullable": False}
            assert rebuilt["columns"].pop("client_label") == {"type": {"family": "text"}, "nullable": True}
            rebuilt["checks"].remove(f"ck_{table}_{column}")
        # A later revision keeps a run's declared harness session in searchable columns.
        runs = after_catalog["agent_runs"]
        for column in ("harness_kind", "harness_session_id"):
            assert runs["columns"].pop(column) == {"type": {"family": "text"}, "nullable": True}
        runs["indexes"].remove(("ix_agent_runs_harness_session_id", ("harness_session_id",), False))
        # Later revisions record review provenance and the execution planning window.
        assert runs["columns"].pop("execution_provenance") == {"type": {"family": "json"}, "nullable": True}
        assert after_catalog["agent_task_assignments"]["columns"].pop("review_selection") == {"type": {"family": "json"}, "nullable": True}
        assert after_catalog["agent_task_assignments"]["columns"].pop("pm_authority") == {"type": {"family": "json"}, "nullable": True}
        bindings = after_catalog["agent_model_bindings"]
        assert bindings["columns"].pop("archived_at")["nullable"] is True
        bindings["checks"].remove("ck_model_binding_archive_disabled")
        catalog = after_catalog["agent_model_catalog_entries"]
        assert catalog["columns"].pop("archived_at")["nullable"] is True
        catalog["checks"].remove("ck_model_catalog_archive_disabled")
        assert after_catalog["agent_model_catalog_entries"]["columns"].pop("publisher_key") == {"type": {"family": "text"}, "nullable": True}
        assert after_catalog["agent_model_catalog_entries"]["columns"].pop("local_first") == {"type": {"family": "boolean"}, "nullable": False}
        assert after_catalog["agent_model_catalog_entries"]["columns"].pop("effort") == {"type": {"family": "text"}, "nullable": False}
        after_catalog["agent_model_catalog_entries"]["checks"].remove("ck_agent_model_catalog_effort")
        assert after_catalog["agent_model_catalog_entries"]["columns"].pop("qualification_keys") == {"type": {"family": "json"}, "nullable": False}
        # A later revision keeps model cards and the catalog entries they describe.
        assert "ck_model_cards_state" in after_catalog.pop("model_cards")["checks"]
        after_catalog.pop("model_card_catalog_links")
        # A later revision keeps the deployment's declared qualification keys.
        assert "ck_routing_qualification_keys_state" in after_catalog.pop("routing_qualification_keys")["checks"]
        assert "ck_routing_qualification_key_revisions_action" in after_catalog.pop(
            "routing_qualification_key_revisions")["checks"]
        # A later revision keeps the deployment's calibration contracts.
        assert "ck_routing_calibration_contracts_approval" in after_catalog.pop("routing_calibration_contracts")["checks"]
        assert "ck_routing_calibration_contract_revisions_action" in after_catalog.pop(
            "routing_calibration_contract_revisions")["checks"]
        assert after_catalog["projects"]["columns"].pop("require_different_review_publisher") == {"type": {"family": "boolean"}, "nullable": False}
        # A later revision lets a project refuse or only warn about inconsistent task routing.
        assert after_catalog["projects"]["columns"].pop("routing_conflict_mode") == {"type": {"family": "text"}, "nullable": False}
        after_catalog["projects"]["checks"].remove("ck_projects_routing_conflict_mode")
        assert after_catalog["tasks"]["columns"].pop("execution_planning_window") == {"type": {"family": "json"}, "nullable": True}
        iteration_columns = after_catalog["iterations"]["columns"]
        assert iteration_columns.pop("require_merged_prerequisites") == {"type": {"family": "boolean"}, "nullable": False}
        for column in ("prerequisite_repository", "prerequisite_branch"):
            assert iteration_columns.pop(column) == {"type": {"family": "text"}, "nullable": True}
        # A later revision records which annual calendars an iteration or profile spans.
        for table in ("iteration_annual_calendars", "profile_annual_calendars"):
            assert after_catalog.pop(table)["columns"]["calendar_id"]["nullable"] is False
        # A later revision records coordinated maintenance windows and their receipts.
        assert "ck_maintenance_windows_state" in after_catalog.pop("maintenance_windows")["checks"]
        assert "ck_maintenance_window_receipts_kind" in after_catalog.pop("maintenance_window_receipts")["checks"]
        # A later revision adds the advisory runtime observation table.
        assert after_catalog.pop("agent_runtime_observations")["checks"] == ["ck_agent_runtime_observations_kind"]
        # Later revisions keep the harness sessions declared for an assignment or a run.
        assert after_catalog.pop("agent_harness_sessions")["checks"] == [
            "ck_agent_harness_sessions_owner", "ck_agent_harness_sessions_position"]
        # A later revision records dated adjustments on capacity rows.
        assert after_catalog.pop("team_member_capacity_adjustments")["checks"] == [
            "ck_team_member_capacity_adjustments_dates", "ck_team_member_capacity_adjustments_percent"]
        # A later revision records audited clean-replacement dispositions, and a later one supersessions.
        assert after_catalog.pop("task_replacements")["checks"] == [
            "ck_task_replacements_disposition", "ck_task_replacements_distinct", "ck_task_replacements_replacement_basis"]
        # A later revision lets a delivery prerequisite name the branch its code must merge on.
        assert after_catalog["delivery_dependencies"]["columns"].pop("target_branch") == {"type": {"family": "text"}, "nullable": True}
        # A later revision tells an owner's override acceptance apart from an ordinary review.
        assert after_catalog["task_review_records"]["columns"].pop("kind") == {"type": {"family": "text"}, "nullable": False}
        assert after_catalog["task_review_records"]["columns"].pop("reviewed_task_version") == {
            "type": {"family": "integer"}, "nullable": True,
        }
        # A later revision records postponed tasks and their reactivation requirements.
        assert after_catalog.pop("task_postponements")["checks"] == [
            "ck_task_postponements_from_status", "ck_task_postponements_reactivation"]
        assert after_catalog.pop("task_reactivation_requirements")["checks"] == [
            "ck_task_reactivation_requirements_date", "ck_task_reactivation_requirements_decision",
            "ck_task_reactivation_requirements_kind", "ck_task_reactivation_requirements_target"]
        # A later revision records owner approvals, each with its recorder.
        assert after_catalog.pop("task_approvals")["checks"] == [
            "ck_task_approvals_agent_recorder", "ck_task_approvals_person_recorder", "ck_task_approvals_recorded_by_kind"]
        # A later revision records which runtime instance acknowledged each team member's handoff.
        members = after_catalog["agent_team_topology_members"]["columns"]
        for column in (
            "issued_runtime_instance_id",
            "acknowledged_runtime_instance_id",
            "previous_runtime_instance_id",
            "rejected_runtime_instance_id",
        ):
            assert members.pop(column) == {"type": {"family": "text"}, "nullable": True}
        for column in ("runtime_identity_changed_at", "rejected_runtime_instance_at"):
            assert members.pop(column)["nullable"] is True
        # A later revision remembers the privileged extra scopes an operator confirmed keeping.
        assert members.pop("confirmed_privileged_scopes") == {"type": {"family": "text"}, "nullable": False}
        for field in ("quota_free_local", "quota_revision"):
            assert not after_catalog["agent_actors"]["columns"].pop(field)["nullable"]
        assert after_catalog["agent_runs"]["columns"].pop("quota_mode")["nullable"]
        for table, field in (("projects", "team_override_id"), ("initiatives", "team_id")):
            assert after_catalog[table]["columns"].pop(field)["nullable"]
            assert not after_catalog[table]["columns"].pop("team_version")["nullable"]
            after_catalog[table]["indexes"].remove((f"ix_{table}_{field}", (field,), False))
            after_catalog[table]["foreign_keys"].remove(((field,), "operating_teams", ("id",), "RESTRICT"))
        for table in ("operating_teams", "operating_team_events", "operating_team_members"):
            assert after_catalog.pop(table)["columns"]["id"]["nullable"] is False
        for field in ("planned_actor_id", "planned_binding_id", "planned_binding_revision", "planned_team_revision"):
            assert after_catalog["tasks"]["columns"].pop(field)["nullable"]
        for field, table in (("planned_actor_id", "agent_actors"), ("planned_binding_id", "agent_model_bindings")):
            after_catalog["tasks"]["foreign_keys"].remove(((field,), table, ("id",), "RESTRICT"))
        teams = after_catalog["agent_team_topologies"]["columns"]
        assert teams.pop("display_name") == {"type": {"family": "text"}, "nullable": True}
        assert teams.pop("name_revision") == {"type": {"family": "integer"}, "nullable": False}
        iterations = after_catalog["iterations"]["columns"]
        assert iterations.pop("closed_on") == {"type": {"family": "date"}, "nullable": True}
        assert iterations.pop("released_hours") == {"type": {"family": "float"}, "nullable": True}
        rules = after_catalog["github_status_automation_rules"]
        assert rules["columns"].pop("project_id") == {"type": {"family": "integer"}, "nullable": True}
        assert rules["columns"].pop("target_branch") == {"type": {"family": "text"}, "nullable": True}
        rules["foreign_keys"].remove((("project_id",), "projects", ("id",), "CASCADE"))
        assert after_catalog["external_links"]["columns"].pop("github_merge_observation") == {
            "type": {"family": "json"}, "nullable": True,
        }
        # A later revision records release archive provenance and the history of release moves.
        assert after_catalog.pop("release_history_entries")["checks"] == ["ck_release_history_entries_kind"]
        assert after_catalog.pop("project_github_repositories")["checks"] == []
        # A later revision keeps non-closing merge approvals.
        assert after_catalog.pop("task_merge_approvals")["columns"]["task_id"]["nullable"] is False
        release_catalog = after_catalog["releases"]
        for column in ("archived_at", "archive_reason", "archived_by_principal_id", "superseded_by_release_id"):
            assert release_catalog["columns"].pop(column)["nullable"] is True
        release_catalog["checks"].remove("ck_releases_archive_provenance")
        release_catalog["checks"].remove("ck_releases_not_self_superseded")
        release_catalog["foreign_keys"].remove((("archived_by_principal_id",), "principals", ("id",), "SET NULL"))
        release_catalog["foreign_keys"].remove((("superseded_by_release_id",), "releases", ("id",), "SET NULL"))
        # A later revision records each deployment of a release and its receipt digest.
        assert after_catalog.pop("release_deployments")["checks"] == [
            "ck_release_deployments_decision", "ck_release_deployments_downtime", "ck_release_deployments_receipt"]
        # A later revision records who granted a workspace role and when.
        memberships = after_catalog["workspace_memberships"]
        assert memberships["columns"].pop("granted_by_principal_id") == {"type": {"family": "integer"}, "nullable": True}
        assert memberships["columns"].pop("granted_at")["nullable"] is True
        memberships["foreign_keys"].remove((("granted_by_principal_id",), "principals", ("id",), "RESTRICT"))
        # A later revision records the last use of the static admin key.
        authority_state = after_catalog["workspace_authority_state"]
        assert authority_state["columns"].pop("admin_key_last_used_at")["nullable"] is True
        assert authority_state["columns"].pop("admin_key_last_client") == {"type": {"family": "text"}, "nullable": True}
        # A later revision holds admin elevation on a session and stores local admin codes.
        sessions = after_catalog["user_sessions"]["columns"]
        for column in ("elevated_until", "local_admin_confirmed_at"):
            assert sessions.pop(column)["nullable"] is True
        attempts = after_catalog["oidc_login_attempts"]
        assert attempts["columns"].pop("purpose") == {"type": {"family": "text"}, "nullable": False}
        assert attempts["columns"].pop("session_id") == {"type": {"family": "integer"}, "nullable": True}
        attempts["checks"].remove("ck_oidc_login_attempts_purpose")
        attempts["foreign_keys"].remove((("session_id",), "user_sessions", ("id",), "CASCADE"))
        assert after_catalog.pop("local_admin_codes")["checks"] == []
        # A later revision keeps supplier accounts, their quota windows and the quota ledger,
        # and links each agent actor to the account it draws on.
        actor_catalog = after_catalog["agent_actors"]
        assert actor_catalog["columns"].pop("pm_write_generation") == {"type": {"family": "integer"}, "nullable": True}
        assert "credential_hash" in after_catalog.pop("pm_harness_installations")["columns"]
        assert "expires_at" in after_catalog.pop("pm_harness_sessions")["columns"]
        assert "revision" in after_catalog.pop("pm_project_owners")["columns"]
        assert actor_catalog["columns"].pop("directory_archived_revision")["nullable"] is True
        assert actor_catalog["columns"].pop("supplier_account_assignment_source")["nullable"] is True
        assert actor_catalog["columns"].pop("supplier_account_assigned_at")["nullable"] is True
        assert actor_catalog["columns"].pop("supplier_account_id") == {"type": {"family": "integer"}, "nullable": True}
        assert actor_catalog["columns"].pop("supplier_account_opt_out") == {"type": {"family": "boolean"}, "nullable": False}
        assert actor_catalog["columns"].pop("session_limit_observed_at")["nullable"] is True
        assert actor_catalog["columns"].pop("session_limited_until")["nullable"] is True
        actor_catalog["foreign_keys"].remove((("supplier_account_id",), "supplier_accounts", ("id",), "SET NULL"))
        actor_catalog["indexes"].remove(("ix_agent_actors_supplier_account_id", ("supplier_account_id",), False))
        assert "ck_supplier_accounts_kind_unit" in after_catalog.pop("supplier_accounts")["checks"]
        assert after_catalog.pop("supplier_quota_windows")["checks"] == [
            "ck_supplier_quota_windows_limit", "ck_supplier_quota_windows_revision"]
        assert "ck_supplier_quota_window_states_span" in after_catalog.pop("supplier_quota_window_states")["checks"]
        assert after_catalog.pop("supplier_quota_ledger")["checks"] == ["ck_supplier_quota_ledger_kind"]
        # A later revision keeps what each run charged to its account and the weight samples around runs.
        assert "ck_supplier_run_charges_flag" in after_catalog.pop("supplier_run_charges")["checks"]
        assert after_catalog.pop("supplier_weight_samples")["checks"] == ["ck_supplier_weight_samples_hours"]
        # A later revision keeps each catalog model's consumption weight per account.
        assert "ck_supplier_model_settings_weight" in after_catalog.pop("supplier_model_settings")["checks"]
        # A later revision keeps each API agent's cost allocation, weekly dispatch holds and limit notices.
        assert after_catalog.pop("supplier_cost_allocations")["checks"] == [
            "ck_supplier_cost_allocations_amount", "ck_supplier_cost_allocations_revision"]
        assert after_catalog.pop("supplier_dispatch_holds")["checks"] == ["ck_supplier_dispatch_holds_reason"]
        assert after_catalog.pop("supplier_limit_notices")["checks"] == ["ck_supplier_limit_notices_kind"]
        # A later revision keeps each iteration's planning target per catalog model and supplier account.
        assert after_catalog.pop("iteration_model_targets")["checks"] == [
            "ck_iteration_model_targets_percent", "ck_iteration_model_targets_revision"]
        assert after_catalog == before_catalog
        with engine.begin() as db:
            assert "AUTOINCREMENT" in db.scalar(text("SELECT sql FROM sqlite_master WHERE name='projects'"))
            inserted = db.execute(Project.__table__.insert().values(name="Unrelated new scope"))
            assert inserted.inserted_primary_key[0] == 91
            db.execute(Project.__table__.delete().where(Project.id == 91))
            inserted = db.execute(Project.__table__.insert().values(name="Next scope"))
            assert inserted.inserted_primary_key[0] == 92
            assert db.exec_driver_sql("PRAGMA foreign_key_check").fetchall() == []
        run_alembic_upgrade(backup=False, run_repairs=False)
        assert path.exists()
    finally:
        engine.dispose()


@pytest.mark.sqlite
@pytest.mark.parametrize("failure_point", ["drop table projects", "create index ix_projects_status"])
def test_failed_rebuild_rolls_back_schema_and_all_dependent_rows(tmp_path, configure_database, failure_point):
    path, engine = legacy_store(tmp_path, configure_database)
    with engine.begin() as db:
        seed_dependents(db)
    before_rows, before_catalog = database_rows(engine), schema_snapshot(engine)
    before_bytes = path.read_bytes()

    def fail(_connection, _cursor, statement, _parameters, _context, _many):
        if statement.lower().replace('"', '').strip().startswith(failure_point):
            raise RuntimeError("Injected table replacement failure")

    event.listen(Engine, "before_cursor_execute", fail)
    try:
        with pytest.raises(RuntimeError, match="replacement failure"):
            run_alembic_upgrade(backup=False, run_repairs=False)
    finally:
        event.remove(Engine, "before_cursor_execute", fail)
    try:
        assert database_rows(engine) == before_rows
        assert schema_snapshot(engine) == before_catalog
        assert path.read_bytes() == before_bytes
        with sqlite3.connect(path) as db:
            assert db.execute("SELECT version_num FROM alembic_version").fetchone()[0] == "20261007_0008"
        run_alembic_upgrade(backup=False, run_repairs=False)
    finally:
        engine.dispose()


@pytest.mark.sqlite
def test_direct_upgrade_preserves_enabled_foreign_keys(tmp_path, configure_database):
    _, engine = legacy_store(tmp_path, configure_database)
    try:
        with engine.begin() as db:
            seed_dependents(db)
        with engine.connect() as db:
            db.exec_driver_sql("PRAGMA foreign_keys=ON")
            db.commit()
            command.upgrade(alembic_config(connection=db), "head")
            assert db.exec_driver_sql("PRAGMA foreign_keys").scalar_one() == 1
            assert db.exec_driver_sql("PRAGMA foreign_key_check").fetchall() == []
            assert db.scalar(text("SELECT project_id FROM tasks WHERE id=1")) == 5
    finally:
        engine.dispose()


@pytest.mark.sqlite
def test_direct_upgrade_refuses_to_commit_a_callers_pending_writes(tmp_path, configure_database):
    path, engine = legacy_store(tmp_path, configure_database)
    try:
        with engine.connect() as db:
            insert_legacy_project(db, name="Pending caller state")
            with pytest.raises(RuntimeError, match="pending writes"):
                command.upgrade(alembic_config(connection=db), "head")
            db.rollback()
        with sqlite3.connect(path) as db:
            assert db.execute("SELECT count(*) FROM projects").fetchone()[0] == 0
            assert db.execute("SELECT version_num FROM alembic_version").fetchone()[0] == "20261007_0008"
    finally:
        engine.dispose()
