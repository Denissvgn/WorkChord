"""Elapsed delivery time of a task or an iteration, and the reports that add to it.

Elapsed seconds count overlapping work once, job seconds count every job in full. A value
that is not known is null, and ``missing`` names what a history lacks. Nothing here
measures effort, and nothing changes a schedule, an estimate or a status.
"""

import re
from datetime import datetime
from typing import Annotated, Any, Literal, Optional

from pydantic import AwareDatetime, BaseModel, BeforeValidator, ConfigDict, Field, field_validator, model_validator

from app.admin_read import redact_text
from app.utils.time import as_utc
from app.utils.url_policy import normalize_stored_display_url

MAX_REPORT_ENTRIES = 100
# The shape of a claim id, which proves a live lease and must never be stored in a report.
_CLAIM_ID = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{48}(?![0-9a-fA-F])")
Label = Annotated[str, Field(min_length=1, max_length=64, pattern=r"^[a-z0-9][a-z0-9._-]*$")]
ExternalId = Annotated[str, Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9][A-Za-z0-9._:/#-]*$")]
# Pydantic would read a number, also one in a text, as seconds since 1970.
_DATED = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _written_time(value: Any) -> Any:
    if value is not None and not (isinstance(value, str) and _DATED.match(value)):
        raise ValueError("Write the time as text in ISO 8601 form, with a zone.")
    return value


ReportedTime = Annotated[AwareDatetime, BeforeValidator(_written_time)]
WaitReason = Literal["authorization", "reviewer_availability", "quota", "failed_dependency", "publication_hold"]


def _harmless(value: str) -> str:
    if redact_text(value) != value or _CLAIM_ID.search(value):
        raise ValueError("This value looks like a credential or a claim. Report an identifier that is neither.")
    return value


class DeliveryStageKey(BaseModel):
    """The identity of one reported stage: the system that did the work, not the client that reports it."""

    model_config = ConfigDict(extra="forbid")

    source: Label = Field(description="The system that ran the work, such as local-ci. Never the reporting client; github is reserved.")
    instance: Label = Field(description="Which installation of the source, such as a host name.")
    external_id: ExternalId = Field(description="The source's own identifier of this job or wait.")
    attempt: int = Field(default=1, ge=1, le=10_000, strict=True)

    @field_validator("source")
    @classmethod
    def own_source(cls, value: str) -> str:
        if value == "github":
            raise ValueError("WorkChord reads GitHub itself. Report another source.")
        return _harmless(value)

    @field_validator("instance", "external_id")
    @classmethod
    def no_credential(cls, value: str) -> str:
        return _harmless(value)

    @property
    def key(self) -> tuple[str, str, str, int]:
        return self.source, self.instance, self.external_id, self.attempt


class DeliveryStageReport(DeliveryStageKey):
    """What one stage reports. Start and end may arrive in separate reports, in any order."""

    stage: Literal["local_qualification", "ci", "main_checks", "wait"] = Field(description=(
        "local_qualification: checks before the work was pushed or submitted. ci: checks of the pull request. main_checks: "
        "checks of its merge commit on the target branch, whatever that branch is called. wait: time spent waiting."))
    run_id: Optional[int] = Field(default=None, ge=1, description="The WorkChord attempt it belongs to, a run of this task.")
    revision: Optional[str] = Field(default=None, pattern=r"^([0-9a-f]{40}|[0-9a-f]{64})$",
                                    description="The full commit that was checked. Required except for a wait.")
    started_at: Optional[ReportedTime] = Field(default=None, description="A text in ISO 8601 form with a zone, not a number.")
    finished_at: Optional[ReportedTime] = Field(default=None, description="As started_at.")
    outcome: Optional[Literal["passed", "failed", "timed_out", "cancelled"]] = None
    reason: Optional[WaitReason] = Field(default=None, description="Why the delivery waited. Required for a wait.")
    evidence_url: Optional[str] = Field(default=None, max_length=1000, description=(
        "Where the wait is recorded, without a query. Required for a wait."))

    @field_validator("started_at", "finished_at")
    @classmethod
    def within_the_calendar(cls, value: Optional[datetime]) -> Optional[datetime]:
        try:
            return None if value is None else as_utc(value)
        except OverflowError:
            raise ValueError("This time lies outside the calendar in UTC.") from None

    @field_validator("evidence_url")
    @classmethod
    def plain_link(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        if "?" in value or "#" in value:
            raise ValueError("Use a link without a query or fragment.")
        return _harmless(normalize_stored_display_url(value))

    @model_validator(mode="after")
    def consistent(self) -> "DeliveryStageReport":
        if self.started_at is None and self.finished_at is None:
            raise ValueError("Report a start or an end.")
        if self.started_at is not None and self.finished_at is not None and self.finished_at < self.started_at:
            raise ValueError("The end is before the start.")
        if self.stage == "wait":
            if self.reason is None or self.evidence_url is None:
                raise ValueError("A wait needs its reason and a link to its evidence.")
            if self.outcome is not None or self.revision is not None:
                raise ValueError("A wait has no outcome and no revision.")
        elif self.reason is not None or self.evidence_url is not None:
            raise ValueError("Only a wait has a reason and an evidence link.")
        elif self.revision is None:
            raise ValueError("Name the full commit that was checked.")
        return self


class DeliveryStagesWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entries: list[DeliveryStageReport] = Field(default_factory=list, max_length=MAX_REPORT_ENTRIES)
    void: list[DeliveryStageKey] = Field(default_factory=list, max_length=MAX_REPORT_ENTRIES, description=(
        "Reported entries that count no longer. They stay listed. Needs edit access to the project."))

    @model_validator(mode="after")
    def something(self) -> "DeliveryStagesWrite":
        if not self.entries and not self.void:
            raise ValueError("Report at least one entry, or void one.")
        return self


class DeliveryStagesReceipt(BaseModel):
    task_id: int
    recorded: int = Field(description="Entries that added a fact.")
    unchanged: int = Field(description="Entries that said nothing new; repeating a report changes nothing.")
    voided: int


class DeliveryParty(BaseModel):
    """Who reported or voided an entry; an id only, because names are read elsewhere."""

    kind: Literal["agent", "person", "operator"]
    id: Optional[int] = None


class DeliveryTimeEntry(BaseModel):
    """One interval, moment or wait. A field that does not apply is null."""

    model_config = ConfigDict(from_attributes=True)

    task_id: int
    stage: str
    state: Literal["timed", "unfinished", "unknown", "released", "voided", "moment"] = Field(description=(
        "timed: counted. unfinished: no recorded end. unknown: its times cannot be used, see code. released: a run "
        "that recovery ended, so nobody knows when work stopped. voided: withdrawn by an editor. moment: an instant."))
    code: Optional[str] = None
    reason: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    queued_at: Optional[datetime] = None
    seconds: Optional[int] = None
    alone_seconds: Optional[int] = Field(default=None, description="For a wait: the part during which no stage ran.")
    outcome: Optional[str] = None
    pull_request: Optional[str] = None
    attempt: Optional[int] = None
    source: str
    instance: Optional[str] = None
    external_id: Optional[str] = None
    name: Optional[str] = None
    target: Optional[str] = None
    revision: Optional[str] = None
    run_id: Optional[int] = Field(default=None, description="The WorkChord attempt.")
    assignment_id: Optional[int] = None
    workflow_run: Optional[int] = Field(default=None, description="The GitHub workflow run of the job.")
    superseded: bool = False
    origin: Literal["workchord", "github", "reported"]
    evidence_url: Optional[str] = None
    reported_by: Optional[DeliveryParty] = None
    received_at: Optional[datetime] = None
    voided_by: Optional[DeliveryParty] = None
    voided_at: Optional[datetime] = None


class DeliveryStageTime(BaseModel):
    stage: str
    elapsed_seconds: Optional[int] = Field(description="Time covered by at least one job; null when nothing was timed.")
    job_seconds: Optional[int] = Field(description="The sum of all jobs, however much they overlap.")
    queue_elapsed_seconds: Optional[int] = Field(description=(
        "Time in which at least one job waited for a runner. Jobs that were cancelled before they got one count too."))
    queue_seconds: Optional[int] = Field(description="The sum of these waits.")
    timed: int
    unfinished: int
    unknown: int
    failed: int = Field(description="Failed and timed-out jobs. They stay in the totals.")
    failed_seconds: int
    superseded: int = Field(description="Jobs of an earlier revision. They stay in the totals.")
    superseded_seconds: int
    released: int
    voided: int


class DeliverySpan(BaseModel):
    """working + waiting only + unexplained is always the whole span."""

    state: Literal["complete", "open", "unknown"]
    code: Optional[str] = None
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
    seconds: Optional[int]
    working_seconds: Optional[int]
    waiting_only_seconds: Optional[int]
    unexplained_seconds: Optional[int] = Field(description="Time without any recorded fact. It is not called a wait.")
    largest_unexplained_seconds: Optional[int]


class DeliveryMissing(BaseModel):
    stage: str
    code: str
    runs: Optional[int] = Field(default=None, description="How many workflow runs were left unread.")


class DeliveryTimeResponse(BaseModel):
    task_id: int
    history: Literal["complete", "incomplete"]
    missing: list[DeliveryMissing]
    submitted_at: Optional[datetime]
    merged_at: Optional[datetime]
    first_commit_to_acceptance: DeliverySpan
    acceptance_to_deployment: DeliverySpan
    stages: list[DeliveryStageTime]
    largest_waits: list[DeliveryTimeEntry]
    open_waits: list[DeliveryTimeEntry]
    entries: list[DeliveryTimeEntry]
    entries_truncated: bool = Field(description="Whether more entries exist than are listed. The totals use all.")


class DeliverySample(BaseModel):
    count: int
    median_seconds: Optional[int]
    longest_seconds: Optional[int]


class DeliverySpanSample(DeliverySample):
    unknown: int = Field(description="Tasks whose span has ended but cannot be measured.")
    open: int = Field(description="Tasks not accepted yet.")


class DeliveryWaitSample(DeliverySample):
    reason: str
    open: int


class DeliveryIterationStage(DeliveryStageTime):
    tasks: int = Field(description="Tasks with a timed entry in this stage.")
    median_task_seconds: Optional[int]


class DeliveryTimeTask(BaseModel):
    task_id: int
    history: Literal["complete", "incomplete"]
    first_commit_to_acceptance: DeliverySpan
    acceptance_to_deployment: DeliverySpan
    largest_wait: Optional[DeliveryTimeEntry]


class IterationDeliveryTimeResponse(BaseModel):
    iteration_id: int
    tasks_counted: int = Field(description="Leaf tasks in the iteration now, without withdrawn ones.")
    canceled_tasks: int
    superseded_tasks: int
    complete_histories: int
    tasks_without_pull_request: int
    first_commit_to_acceptance: DeliverySpanSample
    acceptance_to_deployment: DeliverySpanSample
    stages: list[DeliveryIterationStage]
    waits: list[DeliveryWaitSample]
    largest_waits: list[DeliveryTimeEntry]
    open_waits: list[DeliveryTimeEntry]
    tasks: list[DeliveryTimeTask]


def entry_response(entry: Any) -> DeliveryTimeEntry:
    return DeliveryTimeEntry.model_validate(entry)
