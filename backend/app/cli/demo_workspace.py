"""Seed a throwaway demo workspace so every admin state can be rendered.

Run it against a freshly migrated, empty database, with ``WORKCHORD_DEMO_MODE=true``
and the published demo admin key (see ``app.demo_mode``)::

    python -m app.cli.demo_workspace seed

It writes projects, an iteration with tasks, people and a hybrid profile, a model
catalog with bindings, and an agent team with one member in each connection
state, then records the demo marker. It refuses a database that already holds
data, or that is already marked as a demo. No agent key it creates is kept: the
members cannot be driven, only looked at.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import sys
from datetime import date, timedelta
from types import SimpleNamespace
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.demo_mode import (
    DEMO_ADMIN_API_KEY,
    DEMO_MARKER_CATEGORY,
    DEMO_MARKER_KEY,
    DemoWorkspaceRefusal,
    has_demo_marker,
)
from app.models.agent import (
    AgentActor,
    AgentModelCatalogEntry,
    AgentRun,
    AgentTaskAssignment,
    AgentTeamTopologyMember,
)
from app.models.calendar import Calendar
from app.models.iteration import Iteration
from app.models.external_link import ExternalLink
from app.models.project import Project
from app.models.system_settings import SystemSetting
from app.models.operating_teams import OperatingTeam, OperatingTeamMember
from app.models.task import Task
from app.models.task_brief import TaskBriefRevision, TaskProgressRecord
from app.models.triage import TriageItem
from app.models.team_member import TeamMember, TeamMemberProfile, TeamMemberProfileSkill
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.agent_team_setup import (
    AgentTeamApplyRequest,
    AgentTeamMaster,
    AgentTeamPlanRequest,
    AgentTeamRuntimeAcknowledgement,
)
from app.services.agent_team_setup_service import AgentTeamSetupService
from app.schemas.task_brief import TaskBrief
from app.services import merge_approval_service
from app.services.delivery_merge_gate import merge_hold
from app.services.identity_service import IdentityService, initialize_control_plane
from app.services.task_brief_service import render_brief
from app.utils.github_links import parse_github_url
from app.utils.time import utc_now

TOPOLOGY_KEY = "demo-agent-team"
SERVER_URL = "http://localhost:8001"

# Tables a new database must not hold rows of. Migrations seed labels, templates, saved views and
# the first calendar; none of those count as data.
USER_DATA_MODELS = (
    Project,
    Iteration,
    Task,
    TeamMember,
    TeamMemberProfile,
    AgentActor,
    AgentModelCatalogEntry,
    AgentTeamTopologyMember,
    OperatingTeam,
    TriageItem,
)

# One catalog entry per kind of model a team uses, plus one that is switched off. The keys are
# provider-neutral labels; the aliases name no real model.
MODEL_CATALOG: tuple[dict[str, Any], ...] = (
    {"key": "demo.planner.high", "alias": "demo-planner@high", "tier": 3, "effort": "high", "cost": "high", "latency": "slow", "context": "large", "qualifications": []},
    {"key": "demo.builder.medium", "alias": "demo-builder@medium", "tier": 2, "effort": "medium", "cost": "medium", "latency": "balanced", "context": "medium", "qualifications": []},
    {"key": "demo.builder.low", "alias": "demo-builder@low", "tier": 1, "effort": "low", "cost": "low", "latency": "fast", "context": "medium", "qualifications": []},
    {"key": "demo.reviewer.medium", "alias": "demo-reviewer@medium", "tier": 2, "effort": "medium", "cost": "medium", "latency": "balanced", "context": "large", "qualifications": []},
    {"key": "demo.local.small", "alias": "demo-local@unknown", "tier": 1, "effort": "unknown", "cost": "low", "latency": "fast", "context": "small", "qualifications": [], "local_first": True},
    {"key": "demo.retired.legacy", "alias": "demo-legacy@high", "tier": 2, "effort": "high", "cost": "high", "latency": "slow", "context": "medium", "qualifications": [], "enabled": False},
)

# actor_key, display name, role, profile key, scope preset, model, connection state to seed.
TEAM: tuple[tuple[str, str, str, str, str, str, str], ...] = (
    ("planner", "Planning Controller", "pm", "pm-planning-agent", "pm-v1", "demo.planner.high", "connected"),
    ("builder-ready", "Builder, acknowledged", "worker", "backend-implementation-agent", "worker-v1", "demo.builder.medium", "acknowledged"),
    ("builder-quiet", "Builder, not seen lately", "worker", "docs-wiki-agent", "worker-v1", "demo.builder.medium", "stale"),
    ("builder-moved", "Builder, runtime replaced", "worker", "frontend-implementation-agent", "worker-v1", "demo.builder.low", "changed"),
    ("builder-refused", "Builder, identity refused", "worker", "go-rust-agent-developer", "worker-v1", "demo.local.small", "refused"),
    ("reviewer-waiting", "Reviewer, waiting", "verifier", "qa-verification-agent", "verifier-v1", "demo.reviewer.medium", "waiting"),
    ("reviewer-unsent", "Reviewer, key delivery unconfirmed", "verifier", "security-scope-agent", "verifier-v1", "demo.reviewer.medium", "unconfirmed"),
)
ASSIGNMENT_MODES = {"pm": ["ownership"], "worker": ["execution"], "verifier": ["verification"]}
SKILL_FALLBACK = {"pm": "workchord-pm", "worker": "workchord-worker", "verifier": "workchord-reviewer"}


class DemoSink:
    """Keeps each member's key in memory only, so the seed can acknowledge runtimes and then forgets them."""

    reference = "agent-team-secure-sink"
    available = True

    def __init__(self, fail_for: set[str]) -> None:
        self.keys: dict[str, str] = {}
        self.fail_for = fail_for

    async def deliver(self, *, credential_ref: str, actor_key: str, actor_name: str, api_key: str) -> str:
        if actor_key in self.fail_for:
            raise RuntimeError("The demo credential sink is set to leave this delivery unconfirmed")
        self.keys[actor_key] = api_key
        return ("d" * 63) + str(len(self.keys) % 10)


def _operator() -> AgentActor:
    """The system principal the setup service expects; it is never stored."""
    return AgentActor(
        id=0, name="demo-seed", display_name="Demo seed", api_key_hash="demo-seed",
        scopes='["admin"]', enabled=True, lifecycle_state="active", role="pm", created_at=utc_now(),
    )


async def database_state(db: AsyncSession) -> str:
    """``demo`` for a seeded demo, ``empty`` for a new database, ``foreign`` for anything else."""
    if await has_demo_marker(db):
        return "demo"
    from app.services.operating_teams import TEAM_POLICY_KEY
    # Only the exact workspace policy seeded by normal database repair belongs
    # to an empty installation. Any operator setting still fences the database.
    for setting in (await db.scalars(select(SystemSetting).limit(2))).all():
        if (setting.key != TEAM_POLICY_KEY or setting.category != "workspace"
                or setting.value_json is not True or setting.is_secret or setting.secret_ciphertext is not None):
            return "foreign"
    for model in USER_DATA_MODELS:
        if await db.scalar(select(func.count()).select_from(model)):
            return "foreign"
    return "empty"


async def refuse_unless_empty(db: AsyncSession) -> None:
    state = await database_state(db)
    if state == "demo":
        raise DemoWorkspaceRefusal(
            "This database is already a seeded demo workspace; start from a new database to seed it again."
        )
    if state == "foreign":
        raise DemoWorkspaceRefusal(
            "This database already holds data and is not a demo workspace; the demo seed only runs on an empty database."
        )


async def _seed_models(db: AsyncSession) -> None:
    for entry in MODEL_CATALOG:
        db.add(AgentModelCatalogEntry(
            key=entry["key"], provider="demo-provider", configured_model_alias=entry["alias"],
            reasoning_tier=entry["tier"], effort=entry["effort"], context_tier=entry["context"],
            modality_tags=["text"], cost_tier=entry["cost"], latency_tier=entry["latency"],
            local_first=entry.get("local_first", False), qualification_keys=entry["qualifications"],
            enabled=entry.get("enabled", True), revision=1,
        ))
    await db.commit()


def _manifest(template: dict[str, Any]) -> AgentTeamMaster:
    """The team manifest, filled with this server's own role packages from the setup template."""
    packages = {role: template[section]["skill_package"] if role == "pm" else template[section][0]["skill_package"]
                for role, section in (("pm", "controller"), ("worker", "workers"), ("verifier", "verifiers"))}
    sink = template["credential_sink_ref"]

    def member(key: str, display: str, role: str, profile: str, preset: str, model: str) -> dict[str, Any]:
        return {
            "actor_key": key, "actor_name": f"demo-{key}", "assignment_modes": ASSIGNMENT_MODES[role],
            "credential_ref": f"{sink}/{key}", "default_model_binding_key": model, "display_name": display,
            "model_binding_keys": [model], "profile_key": profile, "role": role, "runtime_ref": f"runtime://{key}",
            "scope_preset": preset, "skill_package": packages[role],
        }

    members = [member(key, display, role, profile, preset, model) for key, display, role, profile, preset, model, _ in TEAM]
    payload = {
        **{name: template[name] for name in ("schema_version", "credential_sink_ref", "required_server_features", "readiness_policy")},
        "topology_key": TOPOLOGY_KEY,
        "server_url": SERVER_URL,
        "controller": next(m for m in members if m["role"] == "pm"),
        "workers": [m for m in members if m["role"] == "worker"],
        "verifiers": [m for m in members if m["role"] == "verifier"],
    }
    return AgentTeamMaster.model_validate(payload)


async def _seed_team(db: AsyncSession) -> None:
    await initialize_control_plane(db)
    await db.commit()
    sink = DemoSink({key for key, *_, state in TEAM if state == "unconfirmed"})
    service = AgentTeamSetupService(db, credential_sink=sink)
    template = (await service.starting_points(_operator(), server_url=SERVER_URL))["template"]
    manifest = _manifest(template)
    # Provision first, so that the same existing-identity rule applies to the demo.
    from app.services.agent_service import AgentService
    from app.services.agent_profile_catalog_service import AgentProfileCatalogService
    from app.services.supplier_quota_service import SupplierQuotaService
    from app.schemas.supplier_quota import SupplierAccountCreate
    from app.schemas.agent import AgentActorCreate
    from app.schemas.agent_team_setup import ROLE_SCOPE_PRESETS

    account = await SupplierQuotaService(db).create_account(SupplierAccountCreate(
        kind="subscription", key="demo-subscription", provider="demo-provider", name="Demo subscription"))
    for member in manifest.all_members:
        profile = await AgentProfileCatalogService(db).apply_preset(member.profile_key)
        actor, credential, _ = await AgentService(db).create_actor(AgentActorCreate(
            name=member.actor_name, display_name=member.display_name, role=member.role,
            scopes=list(ROLE_SCOPE_PRESETS[member.scope_preset]), profile_id=profile.id,
            model_binding={"model_catalog_key": member.default_model_binding_key},
            quota={"free_local": True} if member.default_model_binding_key == "demo.local.small"
            else {"account_id": account["id"]},
        ))
        sink.keys[member.actor_key] = credential
    plan = await service.plan(_operator(), AgentTeamPlanRequest(manifest=manifest, expected_topology_revision=0))
    approved = tuple(action.action_id for action in plan.actions)
    await service.apply(
        _operator(),
        AgentTeamApplyRequest(
            manifest=manifest, expected_topology_revision=0, plan_digest=plan.plan_digest,
            approved_action_ids=approved,
            confirmed_action_ids=tuple(a.action_id for a in plan.actions if a.requires_explicit_confirmation),
        ),
        command=AgentPlanningCommandContext(
            idempotency_key="demo-workspace-team", rationale="Seed the demo agent team",
            correlation_id="demo-workspace-team",
        ),
    )
    states = {key: state for key, *_, state in TEAM}
    status = await service.status(_operator(), topology_key=TOPOLOGY_KEY)
    handoffs = {member.actor_key: member.handoff for member in status.members if member.handoff is not None}
    for key, state in states.items():
        if state in {"waiting", "unconfirmed"}:
            continue
        handoff = handoffs[key]
        await db.rollback()
        await service.acknowledge_runtime(
            sink.keys[key],
            AgentTeamRuntimeAcknowledgement(
                topology_key=handoff.topology_key, topology_revision=handoff.topology_revision,
                actor_key=handoff.actor_key, role=handoff.role, skill_package=handoff.skill_package,
                profile_revision=handoff.profile_revision, model_binding_revisions=handoff.model_binding_revisions,
                server_features=handoff.required_server_features,
                supported_assignment_modes=handoff.supported_assignment_modes,
                runtime_instance_id=handoff.runtime_instance_id,
            ),
        )
        await db.commit()
    await _shape_connection_states(db, states)


async def _shape_connection_states(db: AsyncSession, states: dict[str, str]) -> None:
    """Move acknowledged members to the observation and identity conditions the demo shows."""
    now = utc_now()
    records = {
        row.actor_key: row
        for row in (await db.execute(select(AgentTeamTopologyMember))).scalars()
    }
    for key, state in states.items():
        record = records[key]
        if record.actor_id is None:
            continue
        seen: Any = now
        if state == "acknowledged":
            seen = None
        elif state == "stale":
            seen = now - timedelta(hours=6)
        elif state == "changed":
            record.previous_runtime_instance_id = "rti-" + "1" * 32
            record.runtime_identity_changed_at = now - timedelta(minutes=40)
        elif state == "refused":
            record.rejected_runtime_instance_id = "rti-" + "2" * 32
            record.rejected_runtime_instance_at = now - timedelta(minutes=15)
        elif state in {"waiting", "unconfirmed"}:
            seen = None
            if state == "unconfirmed":
                record.credential_delivery_state = "uncertain"
            record.lifecycle_state = "onboarding"
            await db.execute(update(AgentActor).where(AgentActor.id == record.actor_id)
                             .values(enabled=False, lifecycle_state="onboarding"))
        await db.execute(update(AgentActor).where(AgentActor.id == record.actor_id).values(last_seen_at=seen))
    await db.commit()


async def _seed_planning(db: AsyncSession) -> None:
    calendar = await db.scalar(select(Calendar).order_by(Calendar.id).limit(1))
    today = date.today()
    if calendar is None:
        calendar = Calendar(name="Demo calendar", year=today.year)
        db.add(calendar)
        await db.flush()
    monday = today - timedelta(days=today.weekday())
    people = [
        TeamMemberProfile(seed_key="demo-person-alice", display_name="Alice Rivera", email="alice@example.test",
                          headline="Backend engineer", profile_kind="human", automation_enabled=False),
        TeamMemberProfile(seed_key="demo-person-ben", display_name="Ben Okafor", email="ben@example.test",
                          headline="Frontend engineer", profile_kind="human", automation_enabled=False),
        TeamMemberProfile(seed_key="demo-person-dana", display_name="Dana Kim", email="dana@example.test",
                          headline="Engineer who delegates to an assistant", profile_kind="hybrid",
                          automation_enabled=True, assignment_modes=["execution"],
                          summary="A hybrid profile: a person who also lets an agent take assigned work."),
    ]
    db.add_all(people)
    await db.flush()
    db.add_all([
        TeamMemberProfileSkill(profile_id=people[0].id, category="backend", skill_key="python", skill_name="Python", level=4),
        TeamMemberProfileSkill(profile_id=people[1].id, category="frontend", skill_key="react", skill_name="React", level=4),
        TeamMemberProfileSkill(profile_id=people[2].id, category="backend", skill_key="postgresql", skill_name="PostgreSQL", level=3),
    ])
    projects = [
        Project(name="Harbor Redesign", description="Rework the booking flow.", status="active", health="on_track",
                start_date=monday - timedelta(days=14), target_date=monday + timedelta(days=42)),
        Project(name="Mobile Companion", description="A read-only companion for the plan.", status="planned",
                health="unknown", start_date=monday + timedelta(days=14), target_date=monday + timedelta(days=90)),
    ]
    iterations = [
        Iteration(name="Demo iteration", calendar_id=calendar.id, project=projects[0],
                  start_date=monday, end_date=monday + timedelta(days=11)),
        Iteration(name="Demo iteration, next", calendar_id=calendar.id, project=projects[0],
                  start_date=monday + timedelta(days=14), end_date=monday + timedelta(days=25)),
    ]
    db.add_all([*projects, *iterations])
    await db.flush()
    members = [
        TeamMember(name=person.display_name, position=person.headline or "Engineer", profile=person,
                   iteration=iterations[0])
        for person in people
    ]
    db.add_all(members)
    await db.flush()
    parent = Task(title="Booking flow", status="active", priority=2, iteration=iterations[0], project=projects[0],
                  start_date=monday, end_date=monday + timedelta(days=9))
    db.add(parent)
    await db.flush()
    specs = (
        ("Map the current booking steps", "closed", 3, 0, 1, 1),
        ("Draft the new step order", "resolved", 2, 1, 2, 1),
        ("Build the date picker", "active", 2, 1, 3, 2),
        ("Store a held booking", "active", 1, 0, 3, 3),
        ("Write the booking API tests", "planned", 3, 2, 5, 2),
        ("Review the flow with support", "planned", 4, None, 7, 1),
    )
    for index, (title, status, priority, owner, start, days) in enumerate(specs):
        db.add(Task(
            title=title, status=status, priority=priority, iteration=iterations[0], project=projects[0],
            parent_id=parent.id, assignee=members[owner] if owner is not None else None,
            effort_days=days, effort_hours=days * 8,
            start_date=monday + timedelta(days=start - 1 if start > 0 else 0),
            end_date=monday + timedelta(days=start - 1 + days),
        ))
    db.add(Task(title="Sketch the companion screens", status="planned", priority=3, iteration=None,
                project=projects[1], effort_days=2, effort_hours=16))
    await db.commit()


DELIVERY_TASK_TITLE = "Draft the new step order"
DELIVERY_REPOSITORY = "https://github.com/demo-org/harbor-booking"
DELIVERY_PULL_REQUEST = f"{DELIVERY_REPOSITORY}/pull/12"
DELIVERY_SHA = hashlib.sha1(b"demo-workspace-delivery").hexdigest()
DELIVERY_COMMIT = f"{DELIVERY_REPOSITORY}/commit/{DELIVERY_SHA}"
DELIVERY_APPROVER_KEY = "reviewer-waiting"
DELIVERY_AUTHOR_KEY = "builder-ready"


async def _seed_delivery(db: AsyncSession) -> None:
    """Make the resolved task a delivery that was independently approved while its pull request is still open.

    Everything is written directly, with no call to GitHub: the run names the pull request and the commit, the
    link holds an observation of the open pull request, and the approval comes from the seeded verifier
    through the merge approval service, so its context digest is the one the task detail route checks.
    """
    task = await db.scalar(select(Task).where(Task.title == DELIVERY_TASK_TITLE))
    verifier = await db.scalar(select(AgentActor).where(AgentActor.name == f"demo-{DELIVERY_APPROVER_KEY}"))
    author = await db.scalar(select(AgentActor).where(AgentActor.name == f"demo-{DELIVERY_AUTHOR_KEY}"))
    brief = TaskBrief.model_validate({
        "goal": "Settle the order of the booking steps so the date picker can follow it.",
        "context": "Support reported that guests leave before they reach the payment step.",
        "scope": "Write the step order and the reason for each move.",
        "exclusions": "No screen changes in this task.",
        "acceptance_criteria": [
            {"id": "order-written", "text": "The new step order is written down with a reason for each move.",
             "verification": "Read the linked pull request."},
            {"id": "support-read", "text": "Support has read the order and agrees with it.",
             "verification": "Find the support note in the pull request."},
        ],
        "verification": "Open the pull request and read the step order document.",
        "artifact_expectations": "A pull request that adds the step order document.",
    }).model_dump(mode="json")
    task.brief, task.brief_revision, task.brief_provenance = brief, 1, "structured"
    task.description = render_brief(brief)
    task.artifact_revision = 1
    task.progress = {
        "criteria": [{"criterion_id": item["id"], "criterion_revision": item["revision"], "state": "completed",
                      "evidence": "Covered by the step order document in the pull request."}
                      for item in brief["acceptance_criteria"]],
        "artifacts": [DELIVERY_PULL_REQUEST, DELIVERY_COMMIT], "brief_revision": 1, "artifact_revision": 1,
    }
    db.add_all([
        TaskBriefRevision(task_id=task.id, original_task_id=task.id, revision=1, task_version=task.version,
                          payload=brief, provenance="structured"),
        TaskProgressRecord(task_id=task.id, original_task_id=task.id, task_version=task.version, brief_revision=1,
                           artifact_revision=1, payload=task.progress),
    ])
    run = AgentRun(task_id=task.id, actor_id=author.id, status="succeeded", pr_url=DELIVERY_PULL_REQUEST,
                   commit_url=DELIVERY_COMMIT, summary="Wrote the new step order.",
                   started_at=utc_now() - timedelta(hours=2), ended_at=utc_now() - timedelta(hours=1))
    link = parse_github_url(DELIVERY_PULL_REQUEST)
    db.add_all([run, ExternalLink(
        entity_type="task", entity_id=task.id, provider="github", external_key=link.external_key, url=link.url,
        title="Write the new booking step order", status="open",
        metadata_json={**link.metadata_json, "head_sha": DELIVERY_SHA, "base_ref": "main"},
    )])
    assignment = AgentTaskAssignment(task_id=task.id, actor_id=verifier.id, purpose="verification", state="queued",
                                     task_version=task.version)
    db.add(assignment)
    await db.flush()
    hold = await merge_hold(db, task)
    # The approval is recorded as the verifier's own request would record it, under the agent's principal.
    previous = db.info.get("authority")
    db.info["authority"] = await IdentityService(db).actor_context(verifier)
    try:
        await merge_approval_service.record_approval(
            db, task=task, assignment=assignment, actor=verifier,
            data=SimpleNamespace(expected_task_version=task.version,
                                 reason="Both criteria hold for the open pull request.",
                                 evidence={"pull_request": DELIVERY_PULL_REQUEST}, observed_model=None,
                                 reviewed_packet_sha256=None),
            candidate={"digest": hashlib.sha256(DELIVERY_COMMIT.encode()).hexdigest(), "run_id": run.id,
                       "pr_url": DELIVERY_PULL_REQUEST},
            submitted_run=run, hold=hold,
        )
        await db.flush()
    finally:
        if previous is None:
            db.info.pop("authority", None)
        else:
            db.info["authority"] = previous
    await db.commit()


async def _seed_triage(db: AsyncSession) -> None:
    """Two open items that need details: one with no project, one with no priority and no label."""
    project = await db.scalar(select(Project).where(Project.name == "Harbor Redesign"))
    db.add_all([
        TriageItem(title="Guests cannot find the cancel button", source="demo",
                   description="Reported by support. No project is named yet.", priority_hint=2, labels=["support"]),
        TriageItem(title="Confirmation email repeats the price twice", source="demo",
                   description="Reported by a guest. It has no priority and no label yet.", project_hint_id=project.id,
                   labels=[]),
    ])
    await db.commit()


async def _seed_operating_team(db: AsyncSession) -> None:
    from app.models.project import Initiative

    team = OperatingTeam(name="Harbor team")
    db.add(team)
    await db.flush()
    people = await db.scalars(select(TeamMemberProfile.id).where(TeamMemberProfile.profile_kind == "human"))
    db.add_all([OperatingTeamMember(team_id=team.id, person_id=pid) for pid in people])
    actors = list(await db.scalars(select(AgentActor).where(AgentActor.enabled)))
    db.add_all([OperatingTeamMember(team_id=team.id, agent_id=actor.id) for actor in actors])
    initiative = Initiative(name="Guest experience", team_id=team.id)
    db.add(initiative)
    await db.flush()
    await db.execute(update(Project).where(Project.name == "Harbor Redesign").values(initiative_id=initiative.id))
    await db.execute(update(Project).where(Project.name == "Mobile Companion").values(team_override_id=team.id))
    iteration = await db.scalar(select(Iteration).where(Iteration.name == "Demo iteration"))
    worker = next(actor for actor in actors if actor.name == "demo-builder-ready")
    db.add(TeamMember(name=worker.display_name, position="Engineer", profile_id=worker.profile_id, iteration=iteration))
    brief = TaskBrief.model_validate({
        "goal": "Check the booking flow", "scope": "Review date selection",
        "acceptance_criteria": [{"text": "Date selection feedback is documented."}],
        "verification": "Check the booking form with a keyboard.",
    }).model_dump(mode="json")
    db.add(Task(title="Check keyboard date selection", status="planned", priority=3, iteration=iteration,
                project_id=iteration.project_id, brief=brief, brief_revision=1, brief_provenance="structured",
                description=render_brief(brief), effort_hours=2))
    await db.commit()


async def _record_marker(db: AsyncSession) -> None:
    db.add(SystemSetting(key=DEMO_MARKER_KEY, category=DEMO_MARKER_CATEGORY,
                         value_json={"seeded_at": utc_now().isoformat()}, is_secret=False))
    await db.commit()


async def seed_demo_workspace(db: AsyncSession) -> None:
    """Seed the demo workspace, or refuse. The marker goes in first, so a half-seeded database is never mistaken for a real one."""
    await refuse_unless_empty(db)
    await _record_marker(db)
    await _seed_models(db)
    await _seed_planning(db)
    await _seed_team(db)
    await _seed_operating_team(db)
    await _seed_delivery(db)
    await _seed_triage(db)


async def _main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["seed"])
    parser.parse_args(argv)
    from app.config import get_settings
    from app.database import async_session_maker, close_database

    settings = get_settings()
    if not settings.workchord_demo_mode:
        print("Refused: set WORKCHORD_DEMO_MODE=true to seed a demo workspace.", file=sys.stderr)
        return 2
    try:
        async with async_session_maker() as db:
            await seed_demo_workspace(db)
    except DemoWorkspaceRefusal as refusal:
        print(f"Refused: {refusal}", file=sys.stderr)
        return 3
    finally:
        await close_database()
    print(json.dumps({"seeded": True, "admin_api_key": DEMO_ADMIN_API_KEY}))
    return 0


def main() -> None:
    raise SystemExit(asyncio.run(_main(sys.argv[1:])))


if __name__ == "__main__":
    main()
