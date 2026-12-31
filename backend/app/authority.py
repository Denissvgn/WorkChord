"""Principal-bound authorization shared by transport adapters and ORM commands."""

from collections.abc import Callable
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, field, replace
from datetime import datetime
from types import MappingProxyType
from typing import TYPE_CHECKING, Any
from uuid import uuid4

from sqlalchemy import and_, event, false, func, inspect, or_, select, true
from sqlalchemy.orm import Session, with_loader_criteria
from sqlalchemy.sql.elements import TextClause

from app.config import get_settings

if TYPE_CHECKING:
    from app.services.pm_ownership_service import PMOwnership


# An agent credential reaches the /api/tasks routes with any one of these scopes;
# the domain command then checks the project role. MCP tools over the same
# commands require the same alternatives.
AGENT_TASK_READ_SCOPES = ("tasks:read", "planning:read", "admin")
AGENT_TASK_WRITE_SCOPES = ("tasks:write", "planning:write", "admin")


class AuthorityError(RuntimeError):
    def __init__(self, code="permission_denied", message="You do not have permission for this action.", status=403, *, extra=None):
        self.code, self.status = code, status
        # Fields the caller can act on, such as where to re-authenticate.
        self.extra = dict(extra or {})
        super().__init__(message)

    def detail(self):
        from app.refusal_next_steps import with_next_step
        return with_next_step({"code": self.code, "message": str(self), **self.extra})


def refuse_person_without_agent_key(authority) -> None:
    """Refuse a signed-in person, or a paired observer, on a route only an agent key opens.

    Their session is valid, so the answer is 403, not 401: a 401 tells the browser the session
    ended. No role opens such a route to them, so the refusal names no next step. Anyone else
    returns and keeps the caller's 401, including a trusted-local request without a session
    credential: there the missing agent key is the missing credential.
    """
    if authority is None or not (authority.kind == "human" or authority.kind == "local" and authority.read_only):
        return
    raise AuthorityError("agent_key_required", "This request needs an agent key; signing in does not provide one.")


@dataclass(frozen=True)
class Authority:
    principal_id: int | None
    kind: str
    workspace_role: str | None = None
    projects: dict[int, str] = field(default_factory=dict)
    actor_id: int | None = None
    actor_role: str | None = None
    session_id: int | None = None
    profile_id: int | None = None
    source: str = "rest"
    correlation_id: str = field(default_factory=lambda: uuid4().hex)
    reason: str | None = None
    review_override: bool = False
    local: bool = False
    scopes: frozenset[str] = frozenset()
    # A paired observer: it reads what its principal (or the local workspace) can
    # read and is denied every other action, operator or not.
    read_only: bool = False
    # Until when this session may make sensitive admin writes: set by a fresh
    # re-authentication or a local admin code, never extended by use.
    elevated_until: datetime | None = None
    # A trusted-local session whose operator confirmed admin access with a code
    # minted on the server machine.
    local_admin_confirmed: bool = False
    # Whether that confirmed admin access applies to this request: a write must
    # also carry the session's CSRF token.
    local_admin: bool = False
    # Why a confirmed trusted-local write is not admin: the request-integrity
    # reason (origin_not_allowed or csrf_missing) and the Origin header it came with.
    local_integrity: tuple[str, str | None] | None = None
    # An agent's admin:read on one of the listed admin reads, for this request
    # only: it reads like an admin and changes nothing (app.admin_read).
    admin_read: bool = False
    pm_ownership: "PMOwnership | None" = None

    @property
    def is_local_person(self):
        """A person on a trusted-local workspace: the local browser or a signed-in person.

        ``local`` alone also holds for agent credentials on such a workspace, which
        keeps their workspace-wide reads; a check that stands in for the person at
        the machine (their identity, profile or owner decisions) uses this instead.
        """
        return self.local and self.kind != "agent"

    @property
    def no_membership(self):
        """An agent on a managed workspace whose principal holds no project role.

        Every project read of such an agent comes back empty and every project
        resource answers as not found. The server reports this with a notice and
        a next step (``app.project_access``); it never grants a role by itself.
        """
        return self.kind == "agent" and not self.local and not self.operator and not self.admin_read and not self.projects

    @property
    def operator(self):
        # A trusted-local agent holding the admin scope acts as an operator.
        return (self.workspace_role in {"owner", "operator"} or self.kind == "system"
                or self.local and self.kind == "agent" and "admin" in self.scopes
                or self.is_local_person and self.local_admin)

    def allows(self, project_id, action="read"):
        if not self.allows_project_role(project_id, action):
            return False
        return (action == "read" or self.pm_ownership is None or self.operator
                or self.pm_ownership.owner(project_id)[0] == self.actor_id)

    def allows_project_role(self, project_id, action):
        if self.read_only and action != "read":
            return False
        if self.kind == "agent":
            if action == "review" and self.actor_role != "verifier":
                return False
            required = {"read": {"tasks:read", "planning:read", "team:read", "work:execute", "verification:read"},
                        "create": {"tasks:write", "planning:write"}, "edit": {"tasks:write", "planning:write", "team:write"},
                        "execute": {"work:execute"}, "review": {"verification:write"}, "manage": {"planning:write"}}
            if "admin" not in self.scopes and not self.scopes.intersection(required.get(action, set())):
                return False
        if self.operator or self.local:
            return True
        role = self.projects.get(project_id)
        if project_id is None:
            return self.workspace_role == "member" and action in {"read", "create", "edit", "execute"}
        allowed = {
            "read": {"viewer", "editor", "executor", "reviewer", "manager"},
            "create": {"editor", "manager"}, "edit": {"editor", "manager"},
            "execute": {"editor", "executor", "manager"},
            "review": {"reviewer", "manager"}, "manage": {"manager"},
        }
        return role in allowed.get(action, set())


def require_project(db, project_id, action="read"):
    authority = db.info.get("authority")
    if authority is None:
        if get_settings().workchord_auth_mode == "trusted_local":
            return
        raise AuthorityError("authentication_required", "Sign in to continue.", 401)
    if not authority.allows_project_role(project_id, action):
        raise AuthorityError()
    if action != "read" and authority.pm_ownership is not None and not authority.operator:
        authority.pm_ownership.require(authority.actor_id, project_id)


def require_operator(db):
    """Require a workspace admin for a command on this session.

    The same predicate as the HTTP admin check. A read-only credential passes
    here only to read: the transport and the ORM write guard refuse its writes.
    """
    from app.http_authority import require_workspace_admin_authority
    return require_workspace_admin_authority(db.info.get("authority"), write=False)


def may_override_as_owner(authority) -> bool:
    """Whether the caller is a signed-in workspace owner or operator.

    An operator API key, an agent, a trusted-local browser and a paired observer are
    not attributable to one accountable person, so none of them qualifies.
    """
    return (authority is not None and authority.kind == "human" and authority.principal_id is not None
            and not authority.read_only and authority.workspace_role in {"owner", "operator"})


def require_owner_override(db):
    """Only a signed-in workspace owner or operator may accept work as an owner override."""
    authority = db.info.get("authority")
    if not may_override_as_owner(authority):
        raise AuthorityError("owner_acceptance_required",
            "Only a signed-in workspace owner or operator can accept work as an owner override.")
    return authority


def command_accepts_own_work(session, authority, task) -> bool:
    """Whether the running command granted this owner the acceptance of exactly this work of their own."""
    command = session.info.get("command")
    return (command is not None and may_override_as_owner(authority)
            and (task.id, task.brief_revision, task.artifact_revision) in command.own_work_acceptances)


@contextmanager
def internal_authority(db):
    """Allow identity resolution or verified automation inside a trusted server boundary."""
    previous = db.info.get("authority_internal", False)
    db.info["authority_internal"] = True
    try:
        yield
    finally:
        db.info["authority_internal"] = previous


@asynccontextmanager
async def attributed_command(db, *, reason, correlation_id):
    """Give one command's audit rows its own reason and correlation id, one for each object it writes.

    Writes that are already pending are flushed first, so they keep their earlier
    attribution. The command flushes its own writes before this context ends.
    """
    await db.flush()
    authority = db.info.get("authority")
    if authority is None:
        yield
        return
    # An earlier command of the same transaction may have written these objects already.
    audited = db.info.pop("authority_audited", {})
    db.info["authority"] = replace(authority, reason=reason[:2000], correlation_id=correlation_id[:128])
    try:
        yield
    finally:
        db.info["authority"] = authority
        db.info["authority_audited"] = audited


# The scope of a catalog author: it writes the model cards and their links.
CATALOG_WRITE_SCOPE = "catalog:write"
# The session key a supplier measurement command sets to the measuring agent's id.
SUPPLIER_MEASUREMENT_GRANT = "supplier_measurement_actor"
AGENT_PROTOCOL_SOURCES = frozenset({"agent_rest", "mcp"})


@dataclass(frozen=True)
class ProjectlessWrite:
    """Which agent, short of an operator, may write a table that belongs to no project.

    The agent writes through the agent protocol (REST or MCP) and holds ``scope``
    (``admin`` includes it), or, for a table a command opens to one agent, is the
    agent ``grant`` names in the session. Removing rows needs ``deletes``. ``rows``
    narrows an entry to the project-less rows of a shared table; such an entry
    never covers a bulk statement, whose rows it cannot see.
    """

    scope: str | None = None
    grant: str | None = None
    deletes: bool = False
    rows: Callable[[Any], bool] | None = None

    def covers(self, obj):
        return self.rows is None or self.rows(obj)

    def permits(self, session, authority, *, deleting=False):
        if authority.kind != "agent" or authority.source not in AGENT_PROTOCOL_SOURCES:
            return False
        if deleting and not self.deletes:
            return False
        if self.scope is not None and not authority.scopes.intersection({self.scope, "admin"}):
            return False
        if self.grant is not None and (authority.actor_id is None or session.info.get(self.grant) != authority.actor_id):
            return False
        return self.scope is not None or self.grant is not None

    def refusal(self, table):
        if self.scope is not None:
            return AuthorityError("agent_scope_required", f"Writing {table} needs the {self.scope} scope.")
        return AuthorityError("agent_scope_required", f"Only the command that opened {table} to this agent may write it.")


def _model_card_audit(obj):
    return obj.task_id is None and obj.event_type == "agent.model_card_changed"


_SUPPLIER_MEASUREMENT = ProjectlessWrite(grant=SUPPLIER_MEASUREMENT_GRANT)
# Project-less tables an agent writes. An agent that is not an operator is
# refused on these unless its entry permits the write; project roles never
# apply to them.
PROJECTLESS_WRITES = {
    "model_cards": ProjectlessWrite(scope=CATALOG_WRITE_SCOPE),
    # Changing a card's catalog keys removes the links it no longer names.
    "model_card_catalog_links": ProjectlessWrite(scope=CATALOG_WRITE_SCOPE, deletes=True),
    # The audit event of a card change belongs to no task.
    "task_events": ProjectlessWrite(scope=CATALOG_WRITE_SCOPE, rows=_model_card_audit),
    # An agent records its own harness measurement into the windows of its own supplier account.
    "supplier_accounts": _SUPPLIER_MEASUREMENT,
    "supplier_quota_windows": _SUPPLIER_MEASUREMENT,
    "supplier_quota_window_states": _SUPPLIER_MEASUREMENT,
    "supplier_quota_ledger": _SUPPLIER_MEASUREMENT,
}


# Tables a caller reads only with a workspace role. Every name is a mapped
# table; a test keeps it so, because a wrong name silently disables the rule.
WORKSPACE_READ_TABLES = frozenset({"operating_teams", "operating_team_members", "initiatives", "work_templates", "labels", "label_groups", "request_sources"})

# Tables every identified caller reads, whatever its roles. Model catalog
# entries are secret-free capability declarations: routing, readiness, begin,
# review provenance and quota reads of agents and people with only project
# roles resolve their bindings through them. The condition covers reads only;
# a bulk write to these tables still needs an operator.
SHARED_READ_TABLES = frozenset({"agent_model_catalog_entries"})


@dataclass(frozen=True)
class _ReadScope:
    """Everything about a caller that decides its row conditions, and nothing else.

    It is the only argument of ``_build_scope_conditions`` and the key the built
    conditions are kept by. Do not pass that function the authority, the session
    or a single value beside this one: a condition could then depend on something
    the key does not hold, and a caller could get the rows of another. A rule that
    needs one more value adds a field here, which makes it part of the key.
    """

    # A mapped class without a condition is unrestricted, so a class mapped later must change the key.
    mappers: frozenset
    projects: tuple[int, ...]
    workspace_read: bool
    # The projects whose team a PM agent reads. Empty for everybody else, and for writes.
    managed: tuple[int, ...]
    person: bool
    principal_id: int | None
    actor_id: int | None
    profile_id: int | None
    session_id: int | None


def _read_scope(authority, *, reading):
    from app.database import Base
    workspace_read = authority.workspace_role is not None
    managed = ()
    if (reading and not workspace_read and authority.kind == "agent" and authority.actor_role == "pm"
            and authority.actor_id is not None):
        managed = tuple(pid for pid in authority.projects if authority.allows(pid, "manage"))
    return _ReadScope(
        mappers=Base.registry.mappers,
        projects=tuple(pid for pid in authority.projects if authority.allows(pid, "read")),
        workspace_read=workspace_read,
        managed=managed,
        person=authority.kind == "human",
        principal_id=authority.principal_id,
        actor_id=authority.actor_id,
        profile_id=authority.profile_id,
        session_id=authority.session_id,
    )


def _pm_team_read_scope(actor_id, managed, tables):
    """Peers on the caller's live team with a role in a project the PM manages."""
    members = tables["agent_team_topology_members"]
    controller = members.alias("controller")
    peer = members.alias("peer")
    topology = tables["agent_team_topologies"]
    principals = tables["principals"]
    roles = tables["project_memberships"]
    actors = tables["agent_actors"]
    peers = (select(peer.c.actor_id)
             .select_from(controller.join(topology, topology.c.id == controller.c.topology_id)
                          .join(peer, peer.c.topology_id == topology.c.id)
                          .join(principals, principals.c.agent_actor_id == peer.c.actor_id)
                          .join(roles, roles.c.principal_id == principals.c.id))
             .where(controller.c.actor_id == actor_id, controller.c.role == "pm",
                    controller.c.lifecycle_state != "disabled", topology.c.state != "disabled",
                    peer.c.lifecycle_state != "disabled", principals.c.enabled.is_(True),
                    roles.c.project_id.in_(managed)).correlate(None))
    profiles = select(actors.c.profile_id).where(actors.c.id.in_(peers)).correlate(None)
    return peers, profiles


def _scope_conditions(authority, *, reading=False):
    """The row condition of every scoped model for this caller, built anew."""
    return _build_scope_conditions(_read_scope(authority, reading=reading))


def _kept_scope_conditions(session, authority, *, reading):
    """The same conditions, built once for consecutive statements of one caller in one transaction.

    Only the last ones are kept, in the session itself. They are used for an equal
    scope only, so replacing the session's authority needs no further step here.
    """
    scope = _read_scope(authority, reading=reading)
    kept = session.info.get("scope_conditions")
    if kept is None or kept[0] != scope:
        kept = session.info["scope_conditions"] = (scope, _build_scope_conditions(scope))
    return kept[1]


def _build_scope_conditions(scope):
    from app.database import Base
    tables = Base.metadata.tables
    projects, workspace_read = scope.projects, scope.workspace_read
    team = _pm_team_read_scope(scope.actor_id, scope.managed, tables) if scope.managed else None
    iterations = tables["iterations"]
    task = tables["tasks"]
    project_condition = iterations.c.project_id.in_(projects)
    if workspace_read:
        project_condition = or_(project_condition, iterations.c.project_id.is_(None))
    iteration_ids = select(iterations.c.id).where(project_condition)
    task_condition = and_(or_(task.c.iteration_id.in_(iteration_ids), and_(task.c.iteration_id.is_(None), task.c.project_id.in_(projects))),
                          or_(task.c.project_id.in_(projects), task.c.project_id.is_(None)))
    task_ids = select(task.c.id).where(task_condition)
    conditions = {}
    for mapper in scope.mappers:
        table = mapper.local_table
        c = table.c
        name = table.name
        condition = None
        if name in {"time_entries", "time_entry_revisions"}:
            condition = and_(c.principal_id == scope.principal_id, c.project_id.in_(projects)) if scope.person and scope.principal_id is not None else false()
        elif name in {"task_deletion_fences", "planning_state"}:
            condition = false()
        elif name in {"task_subscriptions", "inbox_notifications"}:
            condition = and_(c.principal_id == scope.principal_id, c.task_id.in_(task_ids)) if scope.principal_id is not None else false()
        elif name == "projects":
            condition = c.id.in_(projects)
        elif name == "iterations":
            condition = project_condition
        elif name == "tasks":
            condition = task_condition
        elif name == "task_dependencies":
            condition = and_(c.task_id.in_(task_ids), c.depends_on_id.in_(task_ids))
        elif name == "release_history_entries":
            releases = tables["releases"]
            condition = c.release_id.in_(select(releases.c.id).where(releases.c.project_id.in_(projects)))
        elif name == "saved_views":
            condition = or_(c.owner_principal_id == scope.principal_id if scope.principal_id is not None else false(),
                            c.created_by_session_id == scope.session_id if scope.session_id is not None else false(),
                            c.scope.in_(["shared", "system"]) if workspace_read else false())
        elif name == "plan_shares":
            condition = or_(c.owner_principal_id == scope.principal_id if scope.principal_id is not None else false(),
                            c.created_by_session_id == scope.session_id if scope.session_id is not None else false())
        elif "project_id" in c:
            condition = c.project_id.in_(projects)
            if "iteration_id" in c:
                condition = or_(condition, and_(c.project_id.is_(None), c.iteration_id.in_(iteration_ids)))
            elif workspace_read:
                condition = or_(condition, c.project_id.is_(None))
        elif "iteration_id" in c:
            condition = c.iteration_id.in_(iteration_ids)
            if workspace_read and c.iteration_id.nullable:
                condition = or_(condition, c.iteration_id.is_(None))
        elif "original_task_id" in c:
            condition = c.original_task_id.in_(task_ids)
        elif "task_id" in c:
            condition = c.task_id.in_(task_ids)
        elif name == "triage_items":
            condition = or_(c.project_hint_id.in_(projects), c.iteration_hint_id.in_(iteration_ids))
            if workspace_read:
                condition = or_(condition, and_(c.project_hint_id.is_(None), c.iteration_hint_id.is_(None)))
        elif name == "user_sessions":
            condition = c.principal_id == scope.principal_id if scope.principal_id is not None else c.id == scope.session_id
        elif name == "calendars":
            direct = select(iterations.c.calendar_id).where(project_condition)
            annual = tables["iteration_annual_calendars"]
            selected = direct.union(select(annual.c.calendar_id).where(annual.c.iteration_id.in_(iteration_ids)))
            condition = true() if workspace_read else c.id.in_(selected)
        elif name in {"profile_availability", "profile_absences"}:
            condition = c.profile_id == scope.profile_id if scope.profile_id is not None else false()
        elif name == "team_member_profiles":
            condition = true() if workspace_read else c.id == scope.profile_id
        elif name == "team_member_profile_skills":
            condition = true() if workspace_read else c.profile_id == scope.profile_id
        elif "team_member_id" in c:
            members = tables["team_members"]
            condition = c.team_member_id.in_(select(members.c.id).where(members.c.iteration_id.in_(iteration_ids)))
        elif name in WORKSPACE_READ_TABLES:
            condition = true() if workspace_read else false()
        elif name in SHARED_READ_TABLES:
            condition = true()
        elif "principal_id" in c and name not in {"principals", "identity_subjects"}:
            condition = c.principal_id == scope.principal_id
        elif "actor_id" in c and not workspace_read:
            condition = c.actor_id == scope.actor_id
        # Extend only roster evidence. Keep other actor records and all writes self-scoped.
        if team is not None:
            peers, profiles = team
            if name in {"agent_team_topology_members", "agent_model_bindings"}:
                condition = or_(condition, c.actor_id.in_(peers))
            elif name == "team_member_profiles":
                condition = or_(condition, c.id.in_(profiles))
            elif name == "team_member_profile_skills":
                condition = or_(condition, c.profile_id.in_(profiles))
        if condition is not None:
            conditions[mapper.class_] = condition
    return MappingProxyType(conditions)


@event.listens_for(Session, "do_orm_execute")
def scope_orm_operation(state):
    authority = state.session.info.get("authority")
    if authority is None or state.session.info.get("authority_internal"):
        return
    if authority.read_only and (state.is_insert or state.is_update or state.is_delete):
        raise AuthorityError("read_only_credential", "This credential can only read.")
    if authority.admin_read and state.is_select:
        return
    if (state.is_insert or state.is_update or state.is_delete) and authority.kind == "agent" and not authority.operator:
        table_name = getattr(getattr(state.statement, "table", None), "name", None)
        projectless = PROJECTLESS_WRITES.get(table_name)
        if projectless is not None and projectless.rows is None:
            if not projectless.permits(state.session, authority, deleting=state.is_delete):
                raise projectless.refusal(table_name)
            return
        if state.is_insert and authority.pm_ownership is not None:
            ownership = authority.pm_ownership
            if ownership.by_project or ownership.primary_actor_id != authority.actor_id:
                raise AuthorityError("unscoped_write_denied", "Use a project-scoped command for this change.")
    if (not authority.operator and (state.is_insert or state.is_update)
            and getattr(getattr(state.statement, "table", None), "name", None) == "projects"):
        _guard_bulk_project_review_policy(state)
    if isinstance(state.statement, TextClause) and not authority.operator and not authority.local:
        raise AuthorityError("unscoped_query_denied", "This operation requires an explicit resource scope.")
    if authority.operator or authority.local:
        if authority.kind == "agent" and (state.is_update or state.is_delete):
            _check_bulk_write(state, authority)
        return
    conditions = _kept_scope_conditions(state.session, authority, reading=state.is_select)
    if state.is_select:
        state.statement = state.statement.options(*[with_loader_criteria(model, predicate, include_aliases=True)
                                                    for model, predicate in conditions.items()])
    elif state.is_update or state.is_delete:
        _check_bulk_write(state, authority)
        mapper = state.bind_arguments.get("mapper")
        if mapper is not None and mapper.class_ in conditions and mapper.local_table.name not in SHARED_READ_TABLES:
            state.statement = state.statement.where(conditions[mapper.class_])
        elif not authority.operator:
            raise AuthorityError("unscoped_write_denied", "This write requires an explicit resource scope.")


def _guard_bulk_project_review_policy(state):
    """Protect policy columns in explicit SQLAlchemy writes as well as ORM flushes."""
    column = "require_different_review_publisher"
    statement = state.statement
    pairs = list((getattr(statement, "_values", {}) or {}).items())
    pairs.extend(getattr(statement, "_ordered_values", ()) or ())
    for group in getattr(statement, "_multi_values", ()) or ():
        for row in group:
            if isinstance(row, dict):
                pairs.extend(row.items())
    parameters = state.parameters
    if parameters:
        for row in parameters if isinstance(parameters, (list, tuple)) else [parameters]:
            if isinstance(row, dict):
                pairs.extend(row.items())
    # Each policy column with the value a non-operator may insert.
    permitted = {column: False, "routing_conflict_mode": "refuse"}
    for key, value in pairs:
        name = getattr(key, "key", key)
        if name in permitted:
            # Existing-row changes and expression-valued inserts need the operator.
            if state.is_update or getattr(value, "value", value) != permitted[name] or not isinstance(getattr(value, "value", value), type(permitted[name])):
                raise AuthorityError("operator_required", "Changing the project's review policy requires an operator.")
    if set(permitted) & set(getattr(statement, "_select_names", None) or ()):
        raise AuthorityError("operator_required", "Importing the project's review policy requires an operator.")


def _check_bulk_write(state, authority):
    table = getattr(state.statement, "table", None)
    name = getattr(table, "name", "")
    action = "edit"
    if name == "tasks":
        values = getattr(state.statement, "_values", {}) or {}
        keys = {getattr(key, "name", str(key)) for key in values}
        if keys and keys <= {"version", "updated_at", "context_revision"}:
            if authority.kind == "agent":
                action = "review" if authority.actor_role == "verifier" else "execute"
        for column, value in values.items():
            if getattr(column, "name", str(column)) == "status" and getattr(value, "value", None) == "closed":
                action = "review"
                if authority.kind == "agent" and authority.actor_role != "verifier":
                    raise AuthorityError("independent_review_required", "Execution cannot accept its own work.")
            elif getattr(column, "name", str(column)) == "status" and getattr(value, "value", None) in {"active", "resolved"}:
                action = "execute"
    ownership = authority.pm_ownership
    project_delegated = ownership is not None and (ownership.by_project or ownership.primary_actor_id != authority.actor_id)
    workspace_is_local = authority.local
    if not authority.operator and (not workspace_is_local or project_delegated) and table is not None:
        from app.database import Base
        if name == "projects":
            project_column, source = table.c.id, table
        elif name == "application_snapshots":
            target = Base.metadata.tables["iterations"]
            project_column = func.coalesce(table.c.project_id, target.c.project_id)
            source = table.outerjoin(target, table.c.iteration_id == target.c.id)
        elif "project_id" in table.c:
            project_column = table.c.project_id
            source = table
        elif name == "triage_items":
            target = Base.metadata.tables["iterations"]
            project_column = func.coalesce(table.c.project_hint_id, target.c.project_id)
            source = table.outerjoin(target, table.c.iteration_hint_id == target.c.id)
        elif "iteration_id" in table.c:
            target = Base.metadata.tables["iterations"]
            project_column = target.c.project_id
            source = table.join(target, table.c.iteration_id == target.c.id)
        elif "task_id" in table.c:
            target = Base.metadata.tables["tasks"]
            project_column = target.c.project_id
            source = table.join(target, table.c.task_id == target.c.id)
        else:
            if ownership is not None:
                ownership.require(authority.actor_id, None)
            if workspace_is_local:
                return
            raise AuthorityError("unscoped_write_denied", "This write requires explicit owner or operator authority.")
        projects = state.session.connection().execute(select(project_column).select_from(source).where(*state.statement._where_criteria).distinct()).scalars().all()
        keys = {getattr(key, "name", str(key)) for key in (getattr(state.statement, "_values", {}) or {})}
        reserved_only = name == "tasks" and keys and keys <= {"version", "updated_at", "context_revision"}
        derived_write = name in {"application_snapshots", "outbound_webhook_events", "outbound_webhook_deliveries", "task_events", "task_status_logs"}
        if name == "iterations" and keys == {"revision"} or reserved_only or derived_write:
            if any(not any(authority.allows(project_id, purpose) for purpose in ["edit", "execute", "review"]) for project_id in projects):
                raise AuthorityError()
            return
        if any(not authority.allows(project_id, action) for project_id in projects):
            raise AuthorityError()


def _object_project(session, obj):
    from app.database import Base
    table = inspect(type(obj)).local_table
    if table.name == "projects":
        return obj.id
    if table.name == "triage_items":
        if obj.project_hint_id is not None:
            return obj.project_hint_id
        if obj.iteration_hint_id is not None:
            iterations = Base.metadata.tables["iterations"]
            return session.connection().execute(select(iterations.c.project_id).where(iterations.c.id == obj.iteration_hint_id)).scalar_one_or_none()
    if table.name == "task_events" and obj.task_id is None:
        import json
        payload = json.loads(obj.payload or "{}")
        triage_id = payload.get("triage_item_id") if isinstance(payload, dict) else None
        if triage_id in session.info.get("command_triage_projects", {}):
            return session.info["command_triage_projects"][triage_id]
    value = getattr(obj, "project_id", None)
    if value is not None:
        return value
    entity_type, entity_id = getattr(obj, "entity_type", None), getattr(obj, "entity_id", None)
    if table.name == "outbound_webhook_deliveries":
        event_table = Base.metadata.tables["outbound_webhook_events"]
        row = session.connection().execute(select(event_table.c.entity_type, event_table.c.entity_id).where(event_table.c.id == obj.event_id)).first()
        if row:
            entity_type, entity_id = row
    if entity_type == "triage_item" and entity_id in session.info.get("command_triage_projects", {}):
        return session.info["command_triage_projects"][entity_id]
    targets = {"task": "tasks", "project": "projects", "iteration": "iterations", "release": "releases"}
    if entity_type in targets and entity_id is not None:
        if entity_type == "project":
            return entity_id
        target = Base.metadata.tables[targets[entity_type]]
        column = target.c.id if entity_type == "project" else target.c.project_id
        value = session.connection().execute(select(column).where(target.c.id == entity_id)).scalar_one_or_none()
        if value is None and entity_type == "task":
            value = session.info.get("command_task_projects", {}).get(entity_id)
        return value
    for key, target in (("iteration_id", "iterations"), ("task_id", "tasks"), ("original_task_id", "tasks"), ("milestone_id", "project_milestones"), ("release_id", "releases")):
        foreign_id = getattr(obj, key, None)
        if foreign_id is not None:
            target_table = Base.metadata.tables[target]
            if "project_id" in target_table.c:
                return session.connection().execute(select(target_table.c.project_id).where(target_table.c.id == foreign_id)).scalar_one_or_none()
    return None


@event.listens_for(Session, "before_flush")
def authorize_domain_writes(session, _flush_context, _instances):
    authority = session.info.get("authority")
    if authority is None or session.info.get("authority_internal"):
        return
    if authority.read_only and (session.new or session.deleted
                                or any(session.is_modified(obj, include_collections=True) for obj in session.dirty)):
        # No personal-row or protocol exemption applies to an observer.
        raise AuthorityError("read_only_credential", "This credential can only read.")
    from app.models.identity import CommandAudit
    from app.models.task import Task
    from app.models.agent import AgentTaskAssignment
    protocol = authority.kind == "agent" and authority.source in AGENT_PROTOCOL_SOURCES
    rework_actors = {obj.actor_id for obj in session.new if isinstance(obj, AgentTaskAssignment) and obj.task_id in session.info.get("review_rework_tasks", set())}
    pending = session.info.setdefault("authority_audit_pending", [])
    # The objects already audited in this transaction, keyed by id() and held
    # so that a freed object's id cannot be reused by a later write, which
    # would then go unaudited.
    seen = session.info.setdefault("authority_audited", {})
    for obj in list(session.new) + list(session.dirty) + list(session.deleted):
        if isinstance(obj, CommandAudit) or not session.is_modified(obj, include_collections=True) and obj not in session.deleted:
            continue
        table = inspect(type(obj)).local_table.name
        changed = {attr.key for attr in inspect(obj).attrs if attr.history.has_changes()}
        if table == "projects" and not authority.operator and obj not in session.deleted:
            if (obj in session.new and obj.require_different_review_publisher
                    or obj not in session.new and "require_different_review_publisher" in changed):
                raise AuthorityError("operator_required", "Changing the project's review publisher policy requires an operator.")
            if (obj in session.new and obj.routing_conflict_mode not in (None, "refuse")
                    or obj not in session.new and "routing_conflict_mode" in changed):
                raise AuthorityError("operator_required", "Changing the project's routing conflict mode requires an operator.")
        if (table == "agent_actors" and obj in session.dirty and obj not in session.deleted
                and changed <= {"queue_revision", "updated_at"}):
            if obj.id in session.info.get("domain_queue_actors", set()):
                continue
            if protocol and (obj.id == authority.actor_id or obj.id in rework_actors):
                continue
            if protocol and authority.actor_role == "pm" and "queue_revision" in changed:
                command = session.info.get("command")
                advance = (authority.actor_id, obj.id, obj.queue_revision)
                if command is not None and command.dispatch_queue_revisions.get(advance) in authority.scopes:
                    del command.dispatch_queue_revisions[advance]
                    continue
        if table == "agent_actors" and obj.id == authority.actor_id and changed <= {"last_seen_at"} and obj not in session.deleted and obj not in session.new:
            continue
        if table in {"planning_state", "profile_availability", "profile_absences"} and not authority.operator:
            raise AuthorityError("availability_command_required", "Use the versioned availability commands.")
        owned_personal = (table == "user_sessions" and obj.principal_id == authority.principal_id and authority.principal_id is not None
                          or table == "saved_views" and obj.scope == "personal" and
                          (obj.owner_principal_id == authority.principal_id and authority.principal_id is not None or obj.created_by_session_id == authority.session_id and authority.session_id is not None))
        if table in {"task_subscriptions", "inbox_notifications"} and obj.principal_id == authority.principal_id:
            owned_personal = True
        if table in {"time_entries", "time_entry_revisions"}:
            if authority.kind != "human" or obj.principal_id != authority.principal_id or not authority.allows(obj.project_id, "read"):
                raise AuthorityError("time_entry_author_required", "Time records are private to their author.")
            owned_personal = True
        if table in {"task_comments", "task_comment_revisions"} and obj in session.new and (obj.principal_id != authority.principal_id
                or obj.principal_id is None and (not authority.is_local_person or obj.author_profile_id is None or obj.author_profile_id != authority.profile_id)):
            raise AuthorityError("comment_authorship_required", "Discussion authorship must match the current account.")
        if protocol and table == "agent_idempotency_records" and obj.actor_id == authority.actor_id:
            owned_personal = True
        projectless = PROJECTLESS_WRITES.get(table)
        if projectless is not None and projectless.covers(obj) and authority.kind == "agent" and not authority.operator:
            if not projectless.permits(session, authority, deleting=obj in session.deleted):
                raise projectless.refusal(table)
            owned_personal = True
        project_id = _object_project(session, obj)
        action = "edit"
        if table == "projects" and obj in session.deleted and not authority.allows(project_id, "manage"):
            raise AuthorityError()
        if table == "task_approvals":
            # An owner's approval is a planning record: an operator or the project's PM agent writes it.
            action = "manage"
        if table == "execution_usage_records":
            approved = (obj.run_identity, obj.report_id, obj.sequence, obj.digest)
            if obj not in session.new or approved not in session.info.get("usage_report_authorizations", set()):
                raise AuthorityError("usage_command_required", "Use the attributable execution usage command.")
            action = "read"
        if protocol and table == "agent_runs" and obj.actor_id == authority.actor_id:
            action = "execute"
        if (protocol and table == "external_links" and obj in session.new and obj.entity_type == "task"
                and (obj.entity_id, obj.url) in session.info.get("work_link_authorizations", set())):
            # A fenced begin or submit records the worker's own branch, commits, and pull request.
            action = "execute"
        if protocol and table == "agent_task_assignments":
            if obj.actor_id == authority.actor_id and obj not in session.new:
                action = "review" if obj.purpose == "verification" else "execute"
            elif obj in session.new and obj.task_id in session.info.get("review_rework_tasks", set()):
                action = "review"
        if (protocol and table == "agent_harness_sessions" and obj in session.new
                and obj.actor_id == authority.actor_id):
            # The assigned verifier declares the runtime session of its own review;
            # a run's owner declares the later sessions of its own run.
            action = "review" if obj.assignment_id is not None else "execute"
        if protocol and table == "triage_items" and obj in session.new:
            announced = session.info.get("claim_bound_discovery") or {}
            if (announced.get("remaining", 0) > 0 and announced.get("actor_id") == authority.actor_id
                    and "triage:write" in authority.scopes and obj.source == "agent-discovery"
                    and obj.project_hint_id == announced.get("project_hint_id")
                    and obj.iteration_hint_id == announced.get("iteration_hint_id")):
                announced["remaining"] -= 1
                action = "execute"
        derived = table in {"task_comments", "task_comment_revisions", "task_brief_revisions", "task_progress_records", "task_review_records", "task_merge_approvals", "task_status_logs", "task_events", "outbound_webhook_events", "outbound_webhook_deliveries", "application_snapshots", "task_routing_assessments", "agent_run_events"}
        if derived and not authority.allows(project_id, action):
            action = "execute" if authority.allows(project_id, "execute") else "review"
        if isinstance(obj, Task):
            if (protocol and obj in session.dirty and obj not in session.deleted
                    and changed == {"blocked_reason"} and obj.claimed_by == authority.actor_id):
                command = session.info.get("command")
                blocker = (authority.actor_id, obj.id, obj.claim_generation, obj.blocked_reason)
                if command is not None and blocker in command.worker_blockers:
                    command.worker_blockers.remove(blocker)
                    action = "execute"
            claim_fields = {"claimed_by", "claim_id", "claim_generation", "claim_expires_at", "version", "updated_at", "execution_mode"}
            prior_claims = inspect(obj).attrs.claimed_by.history.deleted
            if protocol and changed <= claim_fields and ("execution_mode" not in changed or obj.execution_mode == "scheduled") and obj.claimed_by in {None, authority.actor_id} and all(prior in {None, authority.actor_id} for prior in prior_claims):
                action = "execute"
            if changed <= {"progress", "artifact_revision", "accepted_at", "accepted_by_principal_id", "accepted_version", "version", "updated_at"}:
                action = "execute"
            if (changed <= {"accepted_at", "accepted_by_principal_id", "accepted_version", "version", "updated_at"}
                    and obj.status == "closed" and (obj.id, obj.accepted_version) in session.info.get("closed_acceptance_records", set())):
                # Recording the acceptance of closed work is a review decision; the command checked it.
                action = "review"
            preservations = session.info.get("observation_acceptance_preservations", {})
            if changed <= {"accepted_version", "version", "updated_at"} and (obj.id, obj.accepted_version) in preservations:
                # A recorded provider observation carried the current acceptance to the
                # revision it reserved; it needs only the authority the observation needs.
                # The grant covers exactly that move, once.
                accepted_history = inspect(obj).attrs.accepted_version.history
                previous = (accepted_history.deleted or accepted_history.unchanged or [None])[0]
                if previous is not None and previous == preservations[(obj.id, obj.accepted_version)]:
                    del preservations[(obj.id, obj.accepted_version)]
                    action = "edit"
            history = inspect(obj).attrs.status.history
            rollup = obj.id in session.info.get("derived_rollups", set()) and obj.is_summary
            if history.has_changes() and obj.status in {"active", "resolved"}:
                action = "review" if obj.id in session.info.get("review_rework_tasks", set()) and obj.status == "active" else "execute"
                command = session.info.get("command")
                if (protocol and authority.actor_role == "pm" and "recovery:write" in authority.scopes
                        and obj.status == "active" and "resolved" in history.deleted and command is not None
                        and (authority.actor_id, obj.id) in command.evidence_returns):
                    action = "manage"
            if history.has_changes() and obj.status == "closed" and not rollup:
                action = "review"
                if authority.kind == "system" and (not authority.review_override or not authority.reason):
                    raise AuthorityError("accountable_review_required", "System acceptance requires an explicit operator override and reason.")
                if authority.kind == "agent" and authority.actor_role != "verifier":
                    raise AuthorityError("independent_review_required", "Execution cannot accept its own work.")
                if obj.executed_by_principal_id is not None and obj.executed_by_principal_id == authority.principal_id:
                    own_work = command_accepts_own_work(session, authority, obj)
                    if not own_work and (not authority.operator or not authority.review_override or not authority.reason):
                        raise AuthorityError("independent_review_required", "Use another reviewer or an explicit accountable operator override.")
            command = session.info.get("command")
            if (history.has_changes() and not rollup and command is not None
                    and command.reopened_tasks.get(obj.id) in history.deleted
                    and obj.status in {"active", "planned"}):
                # Reopening returns closed or canceled work to work: the reopen command checked manage for exactly
                # this task, so its status change needs manage, not execute. No other command or task is covered.
                action = "manage"
            if (history.has_changes() and not rollup and command is not None
                    and obj.id in command.postponement_transitions):
                # Postponing and reactivating are planning decisions, authorized as manage
                # whether the work returns to planned or to resolved.
                action = "manage"
            if rollup:
                previous_status = history.deleted[0] if history.deleted else None
                transition = (project_id, obj.id, previous_status, obj.status)
                if command is not None and transition in command.reopen_rollups:
                    command.reopen_rollups.remove(transition)
                    action = "manage"
                elif not authority.allows(project_id, action):
                    action = "execute" if authority.allows(project_id, "execute") else "review"
        if not owned_personal and not authority.allows(project_id, action):
            raise AuthorityError()
        global_tables = {"system_settings", "principals", "identity_subjects", "workspace_memberships", "workspace_authority_state",
                         "project_memberships", "principal_profile_links", "outbound_webhook_targets", "agent_model_bindings", "agent_actors",
                         "team_member_profiles", "team_member_profile_skills", "calendars", "maintenance_windows",
                         "maintenance_window_receipts"}
        if table in global_tables and not authority.operator and not (authority.local and table in {"calendars", "team_member_profiles", "team_member_profile_skills"}):
            raise AuthorityError("operator_required", "Workspace operator permission is required.")
        if isinstance(obj, Task) and inspect(obj).attrs.project_id.history.deleted:
            for old in inspect(obj).attrs.project_id.history.deleted:
                if not authority.allows(old, "edit"):
                    raise AuthorityError()
        if table == "releases" and obj not in session.new and inspect(obj).attrs.project_id.history.deleted:
            # A release leaves one project for another only with management authority in both.
            for old in inspect(obj).attrs.project_id.history.deleted:
                if not authority.allows(old, "manage") or not authority.allows(obj.project_id, "manage"):
                    raise AuthorityError()
        if isinstance(obj, Task):
            session.info.setdefault("command_task_projects", {})[obj.id] = obj.project_id
        if id(obj) not in seen:
            seen[id(obj)] = obj
            fields = [attr.key for attr in inspect(obj).mapper.column_attrs if inspect(obj).attrs[attr.key].history.has_changes()]
            audit_action = "delete" if table == "projects" and obj in session.deleted else action
            pending.append((obj, table, project_id, audit_action, fields))


@event.listens_for(Session, "after_transaction_end")
def forget_transaction_state(session, transaction):
    # One audit row per object and transaction: a later transaction on the
    # same session audits its own writes again. It also builds its own row
    # conditions. A savepoint or a flush has a parent and forgets nothing.
    if transaction.parent is None:
        session.info.pop("authority_audited", None)
        session.info.pop("scope_conditions", None)


@event.listens_for(Session, "after_soft_rollback")
def discard_failed_flush_audits(session, _transaction):
    # A failed flush leaves its queued entries behind. A later successful
    # flush in the same outer transaction must not audit the refused writes.
    pending = session.info.pop("authority_audit_pending", [])
    seen = session.info.get("authority_audited", {})
    for obj, *_ in pending:
        seen.pop(id(obj), None)


@event.listens_for(Session, "after_flush_postexec")
def append_command_audit(session, _flush_context):
    authority = session.info.get("authority")
    if authority is None:
        return
    from app.models.identity import CommandAudit
    from app.models.project import Project
    pending = session.info.pop("authority_audit_pending", [])
    scopes = sorted({row[2] for row in pending if row[2] is not None})
    live_scopes = set()
    for offset in range(0, len(scopes), 500):
        live_scopes.update(session.connection().execute(select(Project.id).where(Project.id.in_(scopes[offset:offset + 500]))).scalars())
    command = session.info.get("command")
    owner_overrides = sorted(command.owner_acceptance_tasks) if command is not None else []
    for obj, table, project_id, action, fields in pending:
        details = {"entity_id": getattr(obj, "id", None), "changed_fields": fields,
                   "review_override": authority.review_override}
        pm_writer = session.info.get("pm_writer")
        if pm_writer is not None:
            details.update(pm_installation_id=pm_writer.installation_id, pm_session_generation=pm_writer.generation)
        if owner_overrides:
            # Every write of this command belongs to an owner's override of publisher independence.
            details["owner_acceptance_override_task_ids"] = owner_overrides
        live_project_id = project_id
        if project_id is not None and project_id not in live_scopes:
            live_project_id = None
            details["original_project_id"] = project_id
        session.add(CommandAudit(principal_id=authority.principal_id, project_id=live_project_id,
            action=f"{table}:{action}", source=authority.source, correlation_id=authority.correlation_id,
            reason=authority.reason, details=details))
