"""A start refused for a missing date says what to do next, as far as cheap facts can tell.

The plans are those of ``test_rebaseline_reason_preview``: one person works half days in two projects'
iterations, and "today" is Monday 2027-01-04. ``New`` is the unscheduled task whose start is asked for;
``Waiter`` waits for it from the backlog, so that ``New`` is its root blocker.
"""

from dataclasses import replace
from datetime import date, datetime, UTC

import pytest
from sqlalchemy import event, select

from app import mcp_server
from app.authority import Authority, AuthorityError
from app.commands import PlanningConflict, command_transaction
from app.config import get_settings
from app.models.agent import AgentTaskAssignment
from app.models.identity import Principal
from app.models.iteration import Iteration
from app.models.task import Task, TaskDependency
from app.schemas.task import TaskBulkOperationRequest
from app.services import work_metrics
from app.services.capacity_service import CapacityService
from app.services.delivery_dependency_service import DeliveryDependencyService
from app.services.pm_ownership_service import PMOwnership
from app.services.scheduler_service import SchedulerService
from app.services.task_bulk_operation_service import TaskBulkOperationService
from app.services.task_root_blocker_service import TaskRootBlockerService
from app.services.task_service import TaskService
from app.services.task_status_service import schedule_refusal
from tests.test_capacity_adjustments import FIRST, SECOND
from tests.test_iteration_date_move import human
from tests.test_publish_over_existing_commitment import committed
from tests.test_rebaseline_reason_preview import (
    AGENT, OPERATOR, REASON, ask, client, database_rows, half_days, introduce, join, moving_plan, planned, revisions,
)
from tests.test_review_provenance import database_engines
from tests.test_team_pm_dispatch import db_session_factory as db_session_factory  # noqa: F401

LANGUAGES = ("en", "ru")

# The sentences a person reads, written out in full.
TEXT = {
    "L": {"en": "Not started: this task lacks a scheduled start or end date.",
          "ru": "Задача не начата: у неё нет запланированной даты начала или окончания."},
    "G": {"en": "Calculate the schedule of the task's iteration, check the dates or reasons it shows, then apply it "
                "(Plan, Schedule).",
          "ru": "Рассчитайте расписание итерации этой задачи, проверьте показанные даты или причины их отсутствия и "
                "примените его (страница «План», раздел «Расписание»)."},
    "A": {"en": "Ask someone who can edit every project in the task's iteration to calculate and apply the "
                "iteration's schedule.",
          "ru": "Попросите того, кто может редактировать все проекты в итерации этой задачи, рассчитать и применить "
                "расписание итерации."},
    "R": {"en": "If the new dates add commitments beyond someone's capacity on a day, Plan asks for a rebaseline "
                "reason. It lets this iteration's committed tasks take their new dates. It adds no capacity, so "
                "applying can still be refused.",
          "ru": "Если новые даты добавят на какой-то день обязательства сверх мощности исполнителя, «План» попросит "
                "причину пересмотра базового плана. С ней зафиксированные задачи этой итерации получат новые даты. "
                "Мощности она не добавляет, поэтому применение всё равно могут отклонить."},
    "C1": {"en": "Resolve this first.", "ru": "Сначала устраните это."},
    "I1": {"en": "First give it a positive effort estimate; without one the schedule sets no dates.",
           "ru": "Сначала укажите положительную оценку трудозатрат: без неё расписание не назначит дат."},
    "I2": {"en": "First assign it to a capacity row in its iteration; without that the schedule sets no dates.",
           "ru": "Сначала назначьте исполнителя из строк мощности этой итерации: без него расписание не назначит дат."},
    "I3": {"en": "First give it a positive effort estimate and assign it to a capacity row in its iteration; without "
                 "both the schedule sets no dates.",
           "ru": "Сначала укажите положительную оценку трудозатрат и назначьте исполнителя из строк мощности этой "
                 "итерации: без этого расписание не назначит дат."},
    "K": {"en": "Add it to an iteration, then have that iteration's schedule calculated and applied (Plan, Schedule).",
          "ru": "Добавьте её в итерацию; затем нужно рассчитать и применить расписание этой итерации (страница «План», "
                "раздел «Расписание»)."},
    "KA": {"en": "Ask someone who can edit the task's project to add it to an iteration, then have that iteration's "
                 "schedule calculated and applied.",
           "ru": "Попросите того, кто может редактировать проект задачи, добавить её в итерацию; затем нужно "
                 "рассчитать и применить расписание этой итерации."},
    "BACKLOG": {"en": "Not started: this task is in no iteration, so no schedule includes it.",
                "ru": "Задача не начата: она не входит ни в одну итерацию, поэтому расписание её не учитывает."},
    "Z": {"en": "Its iteration is closed. Schedule this work in an open iteration, or remove the dependency on this "
                "task.",
          "ru": "Её итерация закрыта. Запланируйте эту работу в открытой итерации или уберите зависимость от этой "
                "задачи."},
    "X": {"en": "Task cannot be transitioned until execution dates are scheduled. Auto-Schedule is currently refused: "
                "the iteration is closed.",
          "ru": "Задача не может быть переведена пока не спланированы сроки исполнения. Auto-Schedule сейчас "
                "отклоняется: итерация закрыта."},
}
ASK_WITH = {"en": "Ask someone who can edit every project in the task's iteration to {steps}, then calculate and apply "
                  "the iteration's schedule.",
            "ru": "Попросите того, кто может редактировать все проекты в итерации этой задачи, {steps}, а затем "
                  "рассчитать и применить расписание итерации."}
STEPS = {
    "estimate": {"en": "add a positive effort estimate", "ru": "указать положительную оценку трудозатрат"},
    "row": {"en": "assign it to a capacity row in that iteration",
            "ru": "назначить исполнителя из строк мощности этой итерации"},
    "resolve": {"en": "resolve this", "ru": "устранить это"},
}
REFUSED_ON_PLAN = {"en": "Applying the schedule on Plan is refused now: ",
                   "ru": "Применить расписание на странице «План» сейчас нельзя: "}


@pytest.fixture(autouse=True)
def fixed_working_date(monkeypatch):
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 4, 12, tzinfo=UTC))
    yield
    get_settings.cache_clear()


def words(*names, language):
    return " ".join(TEXT[name][language] for name in names)


def ask_with(*steps, language):
    listed = [STEPS[step][language] for step in steps]
    joined = listed[-1] if len(listed) == 1 else \
        f"{', '.join(listed[:-1])} {'and' if language == 'en' else 'и'} {listed[-1]}"
    return ASK_WITH[language].format(steps=joined)


def speak(monkeypatch, language):
    monkeypatch.setenv("APP_UI_LANGUAGE", language)
    get_settings.cache_clear()


class World:
    """One plan, the task in question, and the task waiting for it."""

    def __init__(self, plan, factory, monkeypatch):
        self.plan, self.factory, self.monkeypatch = plan, factory, monkeypatch
        self.there, self.here = plan.projects[0].id, plan.projects[1].id

    async def add(self, *tasks):
        async with self.factory() as db:
            db.add_all(tasks)
            await db.commit()
        return tasks

    def task(self, **changes):
        task = planned(self.plan.current, self.plan.projects[1], "New", 4)
        for name, value in changes.items():
            setattr(task, name, value)
        return task

    async def subject(self, waiter_project=None, **changes):
        """``New`` and the backlog task that waits for it."""
        task = self.task(**changes)
        async with self.factory() as db:
            db.add(task)
            waiter = Task(title="Waiter", status="planned", priority=3, project_id=waiter_project or self.here,
                          effort_hours=4)
            db.add(waiter)
            await db.flush()
            db.add(TaskDependency(task_id=waiter.id, depends_on_id=task.id))
            await db.commit()
        self.new, self.waiter = task.id, waiter.id
        return task

    def person(self, here="editor", there=None):
        roles = {key: value for key, value in ((self.here, here), (self.there, there)) if value}
        return Authority(principal_id=1, kind="human", workspace_role="member", projects=roles)

    def agent(self, *scopes, source="mcp", role="worker", ownership=None):
        return Authority(principal_id=1, kind="agent", actor_id=1, actor_role=role, projects={self.here: "editor"},
                         scopes=frozenset({"work:execute", "tasks:read", *scopes}), source=source,
                         pm_ownership=ownership)

    async def single(self, authority, task_id=None):
        async with self.factory() as db:
            db.info["authority"] = authority
            task = await TaskService(db).get_by_id(task_id or self.new)
            with pytest.raises(ValueError) as refused:
                await TaskService(db).change_status(task.id, "active", expected_version=task.version)
        return str(refused.value)

    async def bulk(self, authority, *task_ids):
        ids = list(task_ids or [self.new])
        async with self.factory() as db:
            versions = dict((await db.execute(select(Task.id, Task.version).where(Task.id.in_(ids)))).all())
        revision = await revisions(self.factory, self.plan.current.iteration_id)
        async with self.factory() as db:
            db.info["authority"] = authority
            answer = await TaskBulkOperationService(db).run(TaskBulkOperationRequest(
                task_ids=ids, action="change_status", payload={"status": "active"}, dry_run=True,
                expected_versions=versions,
                expected_revisions={self.plan.current.iteration_id: revision["expected_revision"]}))
        return [result.error for result in answer.results]

    async def root(self, authority, language="en"):
        async with self.factory() as db:
            db.info["authority"] = authority
            found = await TaskRootBlockerService(db).root_blocker(self.waiter, language=language)
        assert (found["task_id"], found["code"]) == (self.new, "execution_dates_missing")
        return found["next_action"]

    async def answers(self, authority, start, root):
        """The single and the bulk start say ``start`` in both languages, and the root blocker says ``root``."""
        for language in LANGUAGES:
            speak(self.monkeypatch, language)
            said = await self.single(authority)
            assert said == start(language)
            assert await self.bulk(authority) == [said]
            assert await self.root(authority, language) == root(language)


@pytest.fixture
def world(db_session, db_session_factory, profile_factory, team_member_factory, monkeypatch):
    async def build(percent=50):
        plan = await half_days(db_session, db_session_factory, monkeypatch, profile_factory, team_member_factory,
                               percent)
        await db_session.commit()
        return World(plan, db_session_factory, monkeypatch)
    return build


def says(*names):
    return lambda language: words(*names, language=language)


def own_commitment(world, hours=4, title="Own", day=FIRST, **changes):
    task = committed(world.plan.current, world.plan.projects[1], title, day, hours)
    for name, value in changes.items():
        setattr(task, name, value)
    return task


# ---------------------------------------------------------------- what is ready, and the rebaseline reason
@database_engines
@pytest.mark.parametrize("state, rebaseline", [
    ("no commitment", False),
    ("releasable", True),
    ("blocked", False), ("deferred", False), ("summary", False), ("canceled", False),
    ("other iteration", False),
    ("over capacity", False),
])
async def test_a_reason_is_named_only_where_plan_could_use_one(world, state, rebaseline):
    scene = await world()
    await scene.subject()
    if state == "releasable":
        await scene.add(own_commitment(scene))
    elif state == "over capacity":
        await scene.add(own_commitment(scene, 6), own_commitment(scene, 6, "Second"))
    elif state == "other iteration":
        await scene.add(committed(scene.plan.other, scene.plan.projects[0], "Elsewhere", FIRST, 4))
    elif state != "no commitment":
        await scene.add(own_commitment(scene, **{
            "blocked": {"blocked_reason": "Waiting"}, "deferred": {"is_deferred": True},
            "summary": {"is_summary": True}, "canceled": {"canceled_at": work_metrics.utc_now()},
        }[state]))

    await scene.answers(scene.person(), says("L", "G", *(["R"] if rebaseline else [])), says("G"))
    # Someone who may only execute never reads of a reason.
    await scene.answers(scene.person("executor"), says("L", "A"), says("A"))


# ---------------------------------------------------------------- what the task still lacks
MISSING = {
    "estimate": ({"effort_hours": None}, "I1", ["estimate"]),
    "estimate of zero": ({"effort_hours": 0}, "I1", ["estimate"]),
    "assignee": ({"assignee_id": None}, "I2", ["row"]),
    "both": ({"effort_hours": None, "assignee_id": None}, "I3", ["estimate", "row"]),
}


@database_engines
@pytest.mark.parametrize("missing", list(MISSING))
async def test_missing_inputs_are_named_to_whoever_can_give_them(world, missing):
    changes, sentence, steps = MISSING[missing]
    scene = await world()
    await scene.subject(**changes)
    await scene.add(own_commitment(scene),
                    planned(scene.plan.current, scene.plan.projects[0], "Planned there", 4))

    await scene.answers(scene.person("editor", "editor"), says("L", sentence, "G"), says(sentence, "G"))
    # Editing the task is not yet the right to schedule its iteration.
    await scene.answers(scene.person("editor", "viewer"), says("L", sentence, "A"), says(sentence, "A"))
    await scene.answers(
        scene.person("executor", "viewer"),
        lambda language: f"{TEXT['L'][language]} {ask_with(*steps, language=language)}",
        lambda language: ask_with(*steps, language=language))


# ---------------------------------------------------------------- a schedule that cannot be applied now
def shared_reason(language):
    """The reason as someone reads it who has no role in the other project: its iteration is not named."""
    days = ["2027-01-04", "2027-01-08", "2027-01-11", "2027-01-15"]
    if language == "en":
        return (f"Argon is allocated beyond available capacity on {days[0]} to {days[1]}, {days[2]} to {days[3]}; "
                "shared by iterations Library January.")
    return (f"Argon занят(а) более чем доступно (с {days[0]} по {days[1]}, с {days[2]} по {days[3]}); итерации с "
            "общей занятостью: Library January.")


async def blocked_world(world, monkeypatch, cause):
    scene = await world(100 if cause == "overallocation" else 50)
    if cause == "calendar":
        async with scene.factory() as db:
            (await db.get(Iteration, scene.plan.current.iteration_id)).end_date = date(2028, 1, 7)
            await db.commit()
    if cause in {"profile", "quota"}:
        read = CapacityService.schedule_issues
        issue = {"profile": {"code": "capacity_profile_required"},
                 "quota": {"code": "supplier_quota_overcommitted", "account_name": "Supplier", "quota_unit": "percent",
                           "percent_base": "weekly_window", "window_key": "weekly", "planned_units": 150,
                           "available_units": 100, "planned_percent": 150}}[cause]

        async def with_issue(self, iteration, members, **kwargs):
            await read(self, iteration, members, **kwargs)
            return [{"profile_id": None, "message": "x", **issue}]

        monkeypatch.setattr(CapacityService, "schedule_issues", with_issue)
    return scene


def blocker_words(said, language, *, then):
    """The reasons between the fixed beginning and what follows them."""
    head = f"{TEXT['L'][language]} {REFUSED_ON_PLAN[language]}"
    assert said.startswith(head) and said.endswith(f". {then}"), said
    return said[len(head):-len(then) - 1]


@database_engines
@pytest.mark.parametrize("cause", ["overallocation", "calendar", "profile", "quota"])
async def test_a_refused_schedule_is_named_and_no_reason_is_offered(world, monkeypatch, cause):
    scene = await blocked_world(world, monkeypatch, cause)
    await scene.subject()
    await scene.add(own_commitment(scene))
    for language in LANGUAGES:
        speak(monkeypatch, language)
        for authority, then, root in (
            (scene.person(), words("C1", "G", language=language), words("G", language=language)),
            (scene.person("executor"), ask_with("resolve", language=language), words("A", language=language)),
        ):
            said = await scene.single(authority)
            reasons = blocker_words(said, language, then=then)
            assert reasons and TEXT["R"][language] not in said
            if cause == "overallocation":
                assert reasons == shared_reason(language)
            assert await scene.bulk(authority) == [said]
            assert await scene.root(authority, language) == root


@database_engines
async def test_a_refused_schedule_and_missing_inputs_are_said_together(world, monkeypatch):
    scene = await world(100)
    await scene.subject(effort_hours=None)
    for language in LANGUAGES:
        speak(monkeypatch, language)
        also = {"en": TEXT["I1"]["en"].replace("First", "Also"), "ru": TEXT["I1"]["ru"].replace("Сначала", "Также")}
        head = f"{TEXT['L'][language]} {REFUSED_ON_PLAN[language]}{shared_reason(language)}"
        said = await scene.single(scene.person())
        assert said == f"{head} {TEXT['C1'][language]} {also[language]} {TEXT['G'][language]}"
        assert await scene.bulk(scene.person()) == [said]
        said = await scene.single(scene.person("executor"))
        assert said == f"{head} {ask_with('estimate', 'resolve', language=language)}"
        assert await scene.bulk(scene.person("executor")) == [said]
        # Editing the task without the right to schedule: the input first, then whom to ask.
        said = await scene.single(scene.agent("tasks:write"))
        assert said == f"{head} {TEXT['I1'][language]} {ask_with('resolve', language=language)}"
        assert await scene.root(scene.person(), language) == words("I1", "G", language=language)
        assert await scene.root(scene.person("executor"), language) == ask_with("estimate", language=language)


@database_engines
async def test_three_steps_are_listed_for_someone_who_can_do_none(world, monkeypatch):
    scene = await world(100)
    await scene.subject(effort_hours=None)
    async with scene.factory() as db:
        # A second unassigned task keeps the shared person over-allocated; ``New`` itself lacks both inputs.
        (await db.get(Task, scene.new)).assignee_id = None
        await db.commit()
    for language in LANGUAGES:
        speak(monkeypatch, language)
        said = await scene.single(scene.person("executor"))
        assert said.endswith(ask_with("estimate", "row", "resolve", language=language))


@database_engines
async def test_a_capacity_check_that_is_refused_offers_no_reason(world, monkeypatch):
    scene = await world()
    await scene.subject()
    await scene.add(own_commitment(scene))

    async def refused(self, iteration, members, **kwargs):
        raise PlanningConflict("profile_unavailable", "Profile not found or inaccessible.")

    monkeypatch.setattr(CapacityService, "schedule_issues", refused)
    await scene.answers(scene.person(), says("L", "G"), says("G"))


# ---------------------------------------------------------------- who may schedule
@database_engines
async def test_editing_one_project_of_two_is_not_enough(world, db_session_factory, actor_factory, db_session):
    scene = await world()
    await scene.subject()
    await scene.add(planned(scene.plan.current, scene.plan.projects[0], "Planned there", 4, priority=2))

    await scene.answers(scene.person("editor", "viewer"), says("L", "A"), says("A"))
    await scene.answers(scene.person("editor", "editor"), says("L", "G"), says("G"))
    await join(db_session, actor_factory, [(scene.plan.projects[0], "viewer"), (scene.plan.projects[1], "editor")])
    await db_session.commit()
    preview, apply = await ask(db_session_factory, scene.plan.current.iteration_id, headers=AGENT)
    assert (preview.status_code, apply.status_code) == (403, 403)

    # With no role in the other project the start never reaches the dates: the lock refuses it, as before.
    with pytest.raises(AuthorityError) as refused:
        await scene.single(scene.person("editor"))
    assert refused.value.code == "incomplete_authorized_graph"
    with pytest.raises(AuthorityError):
        await scene.bulk(scene.person("editor"))
    assert await scene.root(scene.person("editor")) == words("A", language="en")


@database_engines
async def test_reading_every_project_is_needed_and_editing_each_the_apply_may_write(world):
    """Running committed work is written by a reason only: without the right to edit it the reason goes unsaid."""
    scene = await world()
    await scene.subject()
    await scene.add(committed(scene.plan.current, scene.plan.projects[0], "Running there", SECOND, 1))

    await scene.answers(scene.person("editor", "viewer"), says("L", "G"), says("G"))
    await scene.answers(scene.person("editor", "editor"), says("L", "G", "R"), says("G"))
    assert await scene.root(scene.person("editor")) == words("A", language="en")


async def plan_answers(api, scene, **extra):
    """The status codes of the preview and then the apply of the task's iteration over the real routes."""
    iteration = scene.plan.current.iteration_id
    body = {**await revisions(scene.factory, iteration), **extra}
    previewed = await api.post(f"/api/iterations/{iteration}/schedule/preview", json=body)
    applied = await api.post(f"/api/iterations/{iteration}/schedule", json=body)
    return previewed.status_code, applied.status_code


@database_engines
@pytest.mark.parametrize("there, named, without, with_one", [
    ("viewer", ("L", "G"), (200, 409), (403, 403)),
    ("editor", ("L", "G", "R"), (200, 409), (200, 200)),
])
async def test_an_apply_that_needs_a_reason_names_it_only_to_who_may_give_it(
    world, db_session, there, named, without, with_one
):
    """Plan asks for a reason here. A reader of the running work's project is not told of one, and Plan's own answer
    to giving one is a refusal."""
    scene = await world()
    rows = moving_plan(scene.plan)
    await scene.add(*rows, committed(scene.plan.current, scene.plan.projects[0], "Running there", SECOND, 1))
    new = next(task for task in rows if task.title == "New")
    person = await human(db_session, {scene.here: "editor", scene.there: there})

    async with person() as api:
        assert await alone(api, scene, new.id) == words(*named, language="en")
        assert await plan_answers(api, scene) == without
        assert await plan_answers(api, scene, rebaseline_reason=REASON) == with_one


@database_engines
@pytest.mark.parametrize("there, named, answer", [("executor", "A", 403), ("editor", "G", 200)])
async def test_an_agent_is_told_to_apply_only_with_the_right_to_edit_the_iterations_project(
    world, db_session, db_session_factory, actor_factory, there, named, answer
):
    """The iteration belongs to a project other than the task's: the agent's own preview needs the right there."""
    scene = await world()
    await scene.subject()
    async with scene.factory() as db:
        (await db.get(Iteration, scene.plan.current.iteration_id)).project_id = scene.there
        await db.commit()
    await join(db_session, actor_factory, [(scene.plan.projects[1], "editor"), (scene.plan.projects[0], there)])
    await db_session.commit()

    async with client(AGENT) as api:
        response = await api.get(f"/api/tasks/{scene.waiter}/actions")
        previewed = await api.post(
            f"/api/agent/planning/iterations/{scene.plan.current.iteration_id}/schedule/preview",
            headers={"Idempotency-Key": "preview-1", "X-Agent-Rationale": "Plan the late work.",
                     "X-Correlation-ID": "preview-1"})
    roots = [blocker["root_blocker"] for action in response.json()["actions"] for blocker in action["blockers"]
             if blocker.get("root_blocker")]
    assert roots and {root["next_action"] for root in roots} == {words(named, language="en")}
    assert previewed.status_code == answer, previewed.text


# ---------------------------------------------------------------- the words against the real preview and apply
# "Today" is Thursday here, so that the iteration has days behind it and days ahead.
TODAY, PAST, DAY_AFTER, AHEAD = date(2027, 1, 7), date(2027, 1, 4), date(2027, 1, 5), date(2027, 1, 11)
# Every case is asked as a reader, an executor and an editor of the other project and as someone with no role there;
# a few also as its reviewer and manager, who edit what a reader and an editor do.
ROLES = ("viewer", "executor", "editor", None)
EVERY_ROLE = ("viewer", "executor", "reviewer", "editor", "manager", None)


def waiting_work(row, project, day=AHEAD, **changes):
    """Planned work with a saved commitment on ``day``, or with no date and none when ``day`` is None."""
    task = committed(row, project, "There", day or AHEAD, 1, "planned")
    if day is None:
        task.start_date = task.end_date = task.baseline_start_date = task.baseline_end_date = None
        task.baseline_revision = 0
    for name, value in changes.items():
        setattr(task, name, value)
    return task


def never_committed(task):
    task.baseline_revision, task.baseline_start_date, task.baseline_end_date = 0, None, None
    return task


def running(row, project, day=AHEAD, status="active", **changes):
    """Started work with a saved commitment on ``day``."""
    task = committed(row, project, "There", day, 1, status)
    for name, value in changes.items():
        setattr(task, name, value)
    return task


def parent_of(row, project, *children, dates=(None, None), **changes):
    """A closed summary with the given stored dates over ``children``."""
    parent = Task(title="Parent", iteration_id=row.iteration_id, project_id=project.id, status="closed",
                  is_summary=True, start_date=dates[0], end_date=dates[1])
    for name, value in changes.items():
        setattr(parent, name, value)
    parent.children = list(children)
    return parent


def closed_child(row, project, day=AHEAD, **changes):
    return running(row, project, day, "closed", **changes)


NOW = datetime(2027, 1, 6, tzinfo=UTC)
# What lies in the other project, or in the iteration itself, when the start is refused.
THERE = {
    "nothing": lambda row, there: [],
    "planned, undated": lambda row, there: [waiting_work(row, there, None)],
    "planned, dated, not committed": lambda row, there: [never_committed(waiting_work(row, there))],
    "planned, committed": lambda row, there: [waiting_work(row, there)],
    "planned, committed, overdue": lambda row, there: [waiting_work(row, there, PAST)],
    # The day and the effort this run gives it, so that the apply changes nothing of it.
    "planned, committed where this apply puts it": lambda row, there: [
        waiting_work(row, there, date(2027, 1, 8), calculated_effort_days=1.0)],
    "planned, committed, undated": lambda row, there: [waiting_work(row, there, start_date=None, end_date=None)],
    "planned, no estimate, undated": lambda row, there: [waiting_work(row, there, None, effort_hours=None)],
    "planned, no estimate, dated": lambda row, there: [
        never_committed(waiting_work(row, there, effort_hours=None))],
    "planned, no estimate, undated, effort days left": lambda row, there: [
        waiting_work(row, there, None, effort_hours=None, calculated_effort_days=2.0)],
    "planned, no estimate, one date": lambda row, there: [
        never_committed(waiting_work(row, there, effort_hours=None, end_date=None))],
    "planned, no assignee, dated": lambda row, there: [never_committed(waiting_work(row, there, assignee_id=None))],
    "planned, blocked": lambda row, there: [waiting_work(row, there, blocked_reason="Waiting")],
    "planned, deferred": lambda row, there: [waiting_work(row, there, is_deferred=True)],
    "planned, canceled": lambda row, there: [waiting_work(row, there, canceled_at=NOW)],
    "postponed": lambda row, there: [waiting_work(row, there, status="postponed")],
    "running, committed": lambda row, there: [running(row, there)],
    "running, committed, overdue": lambda row, there: [running(row, there, PAST)],
    "running, committed, started late": lambda row, there: [
        running(row, there, PAST, actual_start_date=DAY_AFTER, end_date=AHEAD, baseline_end_date=AHEAD)],
    "running, committed, undated": lambda row, there: [running(row, there, start_date=None, end_date=None)],
    "running, not committed": lambda row, there: [never_committed(running(row, there))],
    "running, not committed, overdue": lambda row, there: [never_committed(running(row, there, PAST))],
    "running, not committed, undated": lambda row, there: [
        never_committed(running(row, there, start_date=None, end_date=None))],
    "running, not committed, one date": lambda row, there: [never_committed(running(row, there, end_date=None))],
    "running, not committed, blocked": lambda row, there: [
        never_committed(running(row, there, blocked_reason="Waiting"))],
    "running, not committed, deferred": lambda row, there: [never_committed(running(row, there, is_deferred=True))],
    "running, not committed, canceled": lambda row, there: [never_committed(running(row, there, canceled_at=NOW))],
    "running, committed, blocked": lambda row, there: [running(row, there, blocked_reason="Waiting")],
    "running, committed, deferred": lambda row, there: [running(row, there, is_deferred=True)],
    "running, committed, canceled": lambda row, there: [running(row, there, canceled_at=NOW)],
    "resolved, committed": lambda row, there: [running(row, there, status="resolved")],
    "resolved, not committed": lambda row, there: [never_committed(running(row, there, status="resolved"))],
    "resolved, not committed, undated": lambda row, there: [
        never_committed(running(row, there, status="resolved", start_date=None, end_date=None))],
    "closed, committed": lambda row, there: [closed_child(row, there)],
    "closed, not committed": lambda row, there: [never_committed(closed_child(row, there))],
    "parent without dates, closed child": lambda row, there: [parent_of(row, there, closed_child(row, there))],
    "parent with old dates, closed child": lambda row, there: [
        parent_of(row, there, closed_child(row, there), dates=(PAST, PAST))],
    "parent with its children's dates": lambda row, there: [
        parent_of(row, there, closed_child(row, there), closed_child(row, there, TODAY), dates=(TODAY, AHEAD))],
    "parent without dates, canceled child": lambda row, there: [
        parent_of(row, there, waiting_work(row, there, canceled_at=NOW))],
    "parent without dates, blocked child": lambda row, there: [
        parent_of(row, there, waiting_work(row, there, blocked_reason="Waiting"), status="planned")],
    "parent with old dates, deferred child": lambda row, there: [
        parent_of(row, there, closed_child(row, there, is_deferred=True), dates=(PAST, PAST))],
    "parent with old dates, postponed child": lambda row, there: [
        parent_of(row, there, waiting_work(row, there, status="postponed"), dates=(PAST, PAST))],
    "deferred parent with old dates, closed child": lambda row, there: [
        parent_of(row, there, closed_child(row, there), dates=(PAST, PAST), is_deferred=True)],
    "parents of parents under a deferred one": lambda row, there: [
        parent_of(row, there, parent_of(row, there, closed_child(row, there), dates=(PAST, PAST)), is_deferred=True)],
    "parent without dates, undated child": lambda row, there: [
        parent_of(row, there, closed_child(row, there, start_date=None, end_date=None))],
    "planned parent with planned work": lambda row, there: [
        parent_of(row, there, waiting_work(row, there, None), status="planned")],
    "queued assignment on planned work": lambda row, there: [waiting_work(row, there)],
    "the iteration belongs to the other project": lambda row, there: [],
}

# Where the words say to ask although the same person's apply would be accepted. Every other case of the table
# says to ask only where the apply is refused.
_NO_EDIT_THERE = {"viewer", "executor", "reviewer"}
ASKED_THOUGH_ACCEPTED = {
    # Planned work counts as written whether or not this apply moves or can place it: that takes a calculation.
    "planned, committed where this apply puts it": _NO_EDIT_THERE,
    "planned, no estimate, undated": _NO_EDIT_THERE,
    "planned, no assignee, dated": _NO_EDIT_THERE,
    # The words ask for the edit right on the iteration's own project, as an agent's preview and apply do; a
    # person's apply accepts an executor or a reviewer of it.
    "the iteration belongs to the other project": {"executor", "reviewer"},
}


ASKED_IN_EVERY_ROLE = ("nothing", "planned, committed", "running, committed", "parent without dates, closed child",
                       "the iteration belongs to the other project")


async def outcome(scene, authority, *, apply, reason=None):
    """The real preview or apply of the iteration for this caller, rolled back."""
    async with scene.factory() as db:
        db.info["authority"] = authority
        try:
            async with command_transaction(db, mode="preview"):
                await SchedulerService(db).schedule_iteration(
                    scene.plan.current.iteration_id, commit=False, rebaseline_reason=reason,
                    commit_baseline=apply, check_publish=not apply)
        except AuthorityError:
            return "refused"
        except PlanningConflict:
            return "conflict"
    return "accepted"


@database_engines
@pytest.mark.parametrize("case", THERE)
async def test_the_next_step_never_leads_into_a_permission_refusal(
    world, db_session, actor_factory, monkeypatch, case
):
    monkeypatch.setattr(work_metrics, "utc_now", lambda: datetime(2027, 1, 7, 12, tzinfo=UTC))
    scene = await world()
    await scene.subject()
    row, there = scene.plan.current, scene.plan.projects[0]
    # A commitment in the task's own project, so that the reason is worth a word wherever it may be given.
    await scene.add(own_commitment(scene, 1, day=date(2027, 1, 14)))
    work = await scene.add(*THERE[case](row, there))
    async with scene.factory() as db:
        person = Principal(kind="human", display_name="Planner")
        db.add(person)
        await db.commit()
    if case == "queued assignment on planned work":
        actor = await actor_factory()
        await db_session.commit()
        await scene.add(AgentTaskAssignment(task_id=work[0].id, actor_id=actor.id, task_version=1))
    owned_there = case == "the iteration belongs to the other project"
    if owned_there:
        async with scene.factory() as db:
            (await db.get(Iteration, row.iteration_id)).project_id = scene.there
            await db.commit()

    led_into_refusal, asked_though_accepted, reason_unsaid = [], set(), set()
    roles = EVERY_ROLE if case in ASKED_IN_EVERY_ROLE else ROLES
    for role in roles:
        if owned_there and role is None:
            continue  # The task's iteration is hidden from this caller, and the task with it.
        authority = replace(scene.person("editor", role), principal_id=person.id)
        next_step = await scene.root(authority)
        told_to_apply = TEXT["G"]["en"] in next_step
        assert told_to_apply != (TEXT["A"]["en"] in next_step), (role, next_step)
        try:
            said = await scene.single(authority)
        except AuthorityError:
            said = ""  # The start is refused for permission before it reaches the dates.
        else:
            assert (TEXT["G"]["en"] in said) == told_to_apply, (role, said)
        reason_named = TEXT["R"]["en"] in said

        applied = await outcome(scene, authority, apply=True)
        if told_to_apply:
            previewed = await outcome(scene, authority, apply=False)
            if "refused" in (previewed, applied):
                led_into_refusal.append((role, "told to apply", previewed, applied))
        elif applied == "accepted":
            asked_though_accepted.add(role)
        if not told_to_apply:
            assert not reason_named, role
            continue
        applied = await outcome(scene, authority, apply=True, reason=REASON)
        if reason_named:
            previewed = await outcome(scene, authority, apply=False, reason=REASON)
            if "refused" in (previewed, applied):
                led_into_refusal.append((role, "told of the reason", previewed, applied))
        elif applied == "accepted":
            reason_unsaid.add(role)

    assert not led_into_refusal
    assert asked_though_accepted == ASKED_THOUGH_ACCEPTED.get(case, set()) & set(roles)
    assert not reason_unsaid


@database_engines
@pytest.mark.parametrize("source", ["mcp", "agent_rest"])
async def test_an_agent_schedules_only_with_planning_write(world, source):
    scene = await world()
    await scene.subject()
    await scene.add(own_commitment(scene))

    await scene.answers(scene.agent("tasks:write", source=source), says("L", "A"), says("A"))
    await scene.answers(scene.agent("planning:write", source=source), says("L", "G", "R"), says("G"))
    other_owner = PMOwnership(topology_id=1, topology_revision=1, primary_actor_id=999, by_project={})
    manager = scene.agent("planning:write", source=source, role="pm", ownership=other_owner)
    with pytest.raises(AuthorityError) as refused:
        await scene.single(manager)
    assert refused.value.code == "pm_project_owner_required"
    assert await scene.root(manager) == words("A", language="en")


@database_engines
async def test_the_task_actions_of_an_agent_carry_the_next_step_over_rest_and_mcp(
    world, db_session, db_session_factory, actor_factory, monkeypatch
):
    scene = await world()
    await scene.subject()
    await join(db_session, actor_factory, [(scene.plan.projects[1], "editor")])
    await db_session.commit()

    async with client(AGENT) as api:
        response = await api.get(f"/api/tasks/{scene.waiter}/actions")
    assert response.status_code == 200, response.text
    roots = [blocker["root_blocker"] for action in response.json()["actions"] for blocker in action["blockers"]
             if blocker.get("root_blocker")]
    assert roots and {root["next_action"] for root in roots} == {words("G", language="en")}

    monkeypatch.setattr(mcp_server, "_session_factory", db_session_factory)
    monkeypatch.setattr(mcp_server, "_current_agent_key", lambda: AGENT["X-Agent-API-Key"])
    result = await mcp_server.create_mcp_server().call_tool("agent_get_task_actions", {"task_id": scene.waiter})
    assert words("G", language="en") in str(result)


@database_engines
async def test_local_people_and_operators_schedule_and_an_observer_asks(world):
    scene = await world()
    await scene.subject()

    local = Authority(principal_id=None, kind="local", local=True)
    await scene.answers(local, says("L", "G"), says("G"))
    await scene.answers(Authority(principal_id=None, kind="system"), says("L", "G"), says("G"))
    observer = Authority(principal_id=1, kind="local", local=True, read_only=True)
    with pytest.raises(AuthorityError):
        await scene.single(observer)
    assert await scene.root(observer) == words("A", language="en")
    async with scene.factory() as db:
        # A trusted-local request that carries no authority at all.
        task = await TaskService(db).get_by_id(scene.new)
        assert await schedule_refusal(db, task, "en") == words("L", "G", language="en")


# ---------------------------------------------------------------- dates, backlog, closed iterations
@database_engines
@pytest.mark.parametrize("dates", [{"start_date": FIRST}, {"end_date": FIRST}], ids=["start only", "end only"])
async def test_one_date_alone_is_still_a_missing_date(world, dates):
    scene = await world()
    await scene.subject(**dates)
    await scene.add(own_commitment(scene))

    await scene.answers(scene.person(), says("L", "G", "R"), says("G"))


@database_engines
async def test_backlog_work_is_to_be_added_to_an_iteration(world, monkeypatch):
    scene = await world()
    await scene.subject(iteration_id=None, assignee_id=None)

    for authority, step in ((scene.person(), "K"), (scene.person("executor"), "KA")):
        for language in LANGUAGES:
            speak(monkeypatch, language)
            assert await scene.single(authority) == words("BACKLOG", step, language=language)
            async with scene.factory() as db:
                db.info["authority"] = authority
                answer = await TaskBulkOperationService(db).run(TaskBulkOperationRequest(
                    task_ids=[scene.new], action="change_status", payload={"status": "active"}, dry_run=True))
            assert answer.results[0].error == words("BACKLOG", step, language=language)
            assert await scene.root(authority, language) == words(step, language=language)


@database_engines
async def test_a_closed_iteration_keeps_its_words_and_its_root_blocker_says_where_to_go(world, monkeypatch):
    scene = await world()
    await scene.subject()
    async with scene.factory() as db:
        (await db.get(Iteration, scene.plan.current.iteration_id)).closed_on = FIRST
        await db.commit()

    for authority in (scene.person(), scene.person("executor")):
        await scene.answers(authority, says("X"), says("Z"))


@database_engines
@pytest.mark.parametrize("cause", ["row of another iteration", "earliest start after the end"])
async def test_a_schedule_that_gives_no_dates_still_leads_to_plan(world, db_session_factory, cause):
    scene = await world()
    if cause == "row of another iteration":
        await scene.subject(assignee_id=scene.plan.other.id)
    else:
        await scene.subject(min_start_date=date(2027, 3, 1))

    await scene.answers(scene.person(), says("L", "G"), says("G"))
    async with client() as api:
        response = await api.post(f"/api/iterations/{scene.plan.current.iteration_id}/schedule/preview",
                                  json=await revisions(db_session_factory, scene.plan.current.iteration_id))
    result = response.json()["schedule_result"]
    if cause == "row of another iteration":
        assert [item["reason"] for item in result["unscheduled"]] == ["assignee_not_in_iteration"]
    else:
        assert "schedule_outside_allocation" in [issue["code"] for issue in result["capacity_issues"]]


@database_engines
async def test_a_root_blocker_is_judged_by_its_own_project_and_iteration(world):
    scene = await world()
    await scene.subject(waiter_project=scene.there)

    assert await scene.root(scene.person("viewer", "editor")) == words("A", language="en")
    assert await scene.root(scene.person("editor", "editor")) == words("G", language="en")


# ---------------------------------------------------------------- bulk answers as the single start does
CAUSES = ["canceled", "blocked", "summary", "deferred", "delivery prerequisite", "approval",
          "blocked and deferred", "deferred and delivery prerequisite", "delivery prerequisite and approval"]


async def held(scene, cause):
    """``New`` without dates, held by ``cause``."""
    changes = {}
    if "canceled" in cause:
        changes["canceled_at"] = work_metrics.utc_now()
    if "blocked" in cause:
        changes["blocked_reason"] = "Waiting for a part"
    if "summary" in cause:
        changes["is_summary"] = True
    if "deferred" in cause:
        changes["is_deferred"] = True
    await scene.subject(**changes)
    if "delivery prerequisite" in cause or "approval" in cause:
        earlier = planned(scene.plan.current, scene.plan.projects[1], "Earlier", 4)
        gated = planned(scene.plan.current, scene.plan.projects[1], "Approved first", 4)
        gated.brief = {"schema_version": 1, "goal": "Agree the plan", "owner_approval_gate": True}
        await scene.add(earlier, gated)
        async with scene.factory() as db:
            if "delivery prerequisite" in cause:
                version = (await db.get(Task, scene.new)).version
                db.info["authority"] = Authority(principal_id=None, kind="system")
                await DeliveryDependencyService(db).add(scene.new, "task", earlier.id, version, "main")
            if "approval" in cause:
                db.add(TaskDependency(task_id=scene.new, depends_on_id=gated.id))
            await db.commit()


async def started(api, scene, task_ids, *, dry_run=True):
    async with scene.factory() as db:
        versions = dict((await db.execute(select(Task.id, Task.version).where(Task.id.in_(task_ids)))).all())
    revision = await revisions(scene.factory, scene.plan.current.iteration_id)
    return await api.post("/api/tasks/bulk-operations", json={
        "task_ids": task_ids, "action": "change_status", "payload": {"status": "active"}, "dry_run": dry_run,
        "expected_versions": {str(key): value for key, value in versions.items()},
        "expected_revisions": {str(scene.plan.current.iteration_id): revision["expected_revision"]}})


async def alone(api, scene, task_id):
    async with scene.factory() as db:
        version = await db.scalar(select(Task.version).where(Task.id == task_id))
    response = await api.put(f"/api/tasks/{task_id}/status", json={"status": "active", "expected_version": version})
    assert response.status_code >= 400, response.text
    detail = response.json()["detail"]
    return detail if isinstance(detail, str) else detail["message"]


@database_engines
@pytest.mark.parametrize("cause", CAUSES)
async def test_a_bulk_start_holds_a_task_for_the_reason_its_single_start_gives(world, monkeypatch, cause):
    scene = await world()
    await held(scene, cause)

    for language in LANGUAGES:
        speak(monkeypatch, language)
        async with client() as api:
            said = await alone(api, scene, scene.new)
            response = await started(api, scene, [scene.new])
        assert response.status_code == 200, response.text
        assert [result["error"] for result in response.json()["results"]] == [said]
        assert TEXT["L"][language] not in said


@database_engines
async def test_a_bulk_start_holds_a_task_from_someone_who_may_not_execute(world, db_session):
    scene = await world()
    await scene.subject()
    # A reviewer may send a bulk request but not execute; a viewer's whole request is refused, as before.
    reviewer = await human(db_session, {scene.here: "reviewer"})

    async with reviewer() as api:
        said = await alone(api, scene, scene.new)
        response = await started(api, scene, [scene.new])
    assert response.status_code == 200, response.text
    assert [result["error"] for result in response.json()["results"]] == [said]
    assert TEXT["L"]["en"] not in said


@database_engines
async def test_a_bulk_start_of_several_tasks_names_each_and_saves_nothing(world, db_session_factory):
    scene = await world()
    await held(scene, "deferred")
    free = planned(scene.plan.current, scene.plan.projects[1], "Free", 4)
    await scene.add(free)
    ids = [scene.new, free.id]
    await introduce(scene.plan.current.iteration_id)
    before = await database_rows(db_session_factory)

    async with client() as api:
        dry = await started(api, scene, ids)
        real = await started(api, scene, ids, dry_run=False)

    assert dry.status_code == 200, dry.text
    assert real.status_code == 400, real.text
    detail = real.json()["detail"]
    assert detail["code"] == "bulk_command_rejected"
    for results in (dry.json()["results"], detail["results"]):
        assert [(item["task_id"], item["error"]) for item in results] == [
            (scene.new, "Remove deferral before executing work."), (free.id, words("L", "G", language="en"))]
    assert await database_rows(db_session_factory) == before


# ---------------------------------------------------------------- the reason against the rule Plan follows
@database_engines
@pytest.mark.parametrize("case", ["fits beside", "overflow not increased", "overflow added"])
async def test_the_reason_sentence_against_the_rule_of_plan(world, db_session_factory, case):
    scene = await world()
    if case == "overflow added":
        rows = moving_plan(scene.plan)
        await scene.add(*rows)
        new = next(task for task in rows if task.title == "New")
    else:
        new = scene.task()
        hours = 2 if case == "fits beside" else 6
        await scene.add(new, own_commitment(scene, hours),
                        committed(scene.plan.other, scene.plan.projects[0], "Else", FIRST, hours if hours == 6 else 2))

    expected = ["L", "G"] if case == "overflow not increased" else ["L", "G", "R"]
    assert await scene.single(scene.person("editor", "editor"), new.id) == words(*expected, language="en")

    preview, apply = await ask(db_session_factory, scene.plan.current.iteration_id)
    assert preview.status_code == 200
    assert apply.status_code == (409 if case == "overflow added" else 200), apply.text
    if case == "overflow added":
        _, apply = await ask(db_session_factory, scene.plan.current.iteration_id, rebaseline_reason=REASON)
        assert apply.status_code == 200, apply.text


# ---------------------------------------------------------------- what is unaffected, what is read and written
@database_engines
async def test_dated_and_manual_work_starts_as_before(world, db_session):
    scene = await world()
    dated, manual = scene.task(start_date=FIRST, end_date=FIRST), scene.task(title="By hand")
    await scene.add(dated, manual)
    person = await human(db_session, {scene.here: "editor"})

    async with person() as api:
        response = await api.put(f"/api/tasks/{dated.id}/status",
                                 json={"status": "active", "expected_version": 1})
        assert response.status_code == 200, response.text
        response = await api.post(f"/api/tasks/{manual.id}/commands",
                                  json={"action": "start_manual", "reason": "By hand", "expected_version": 1})
        assert response.status_code == 200, response.text
        response = await api.post(f"/api/tasks/{manual.id}/commands",
                                  json={"action": "resolve_manual", "reason": "Done",
                                        "expected_version": response.json()["version"]})
        assert response.status_code == 200, response.text


@database_engines
async def test_a_refusal_reads_one_statement_calculates_nothing_and_writes_nothing(
    world, db_session_factory, monkeypatch
):
    scene = await world()
    await scene.subject()
    second = planned(scene.plan.current, scene.plan.projects[1], "Second", 4)
    await scene.add(own_commitment(scene), second)

    async def calculated(*args, **kwargs):
        raise AssertionError("a refusal calculated a schedule")

    monkeypatch.setattr(SchedulerService, "schedule_iteration", calculated)
    await introduce(scene.plan.current.iteration_id)
    before = await database_rows(db_session_factory)
    async with db_session_factory() as db:
        engine = db.bind.sync_engine
    seen = []

    def count(connection, cursor, statement, *args):
        if "GROUP BY tasks.project_id, iterations.closed_on" in " ".join(statement.split()):
            seen.append(statement)

    event.listen(engine, "before_cursor_execute", count)
    try:
        async with client() as api:
            await alone(api, scene, scene.new)
            assert len(seen) == 1
            response = await started(api, scene, [scene.new, second.id])
            assert [bool(item["error"]) for item in response.json()["results"]] == [True, True]
            assert len(seen) == 2
        await scene.root(scene.person())
        assert len(seen) == 3
    finally:
        event.remove(engine, "before_cursor_execute", count)
    assert await database_rows(db_session_factory) == before
