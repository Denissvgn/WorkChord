"""Supplier accounts, their quota windows, agent measurements and the quota ledger."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Any, Literal, Optional

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.task_domain import RefusalNextStep

# Amounts keep six decimal places and at most 15 significant digits (exact on every database).
Amount = Annotated[Decimal, Field(ge=0, max_digits=15, decimal_places=6, allow_inf_nan=False)]
SignedAmount = Annotated[Decimal, Field(max_digits=15, decimal_places=6, allow_inf_nan=False)]
Percent = Annotated[Decimal, Field(ge=0, le=100, max_digits=9, decimal_places=6, allow_inf_nan=False)]
PositiveAmount = Annotated[Decimal, Field(gt=0, max_digits=15, decimal_places=6, allow_inf_nan=False)]
AccountKey = Annotated[str, Field(min_length=1, max_length=120, pattern=r"^[a-z0-9][a-z0-9._-]*$")]
WindowKey = Annotated[str, Field(min_length=1, max_length=60, pattern=r"^[a-z0-9][a-z0-9._-]*$")]
Slug = Annotated[str, Field(min_length=1, max_length=120, pattern=r"^[a-z0-9][a-z0-9._-]*$")]
HarnessKind = Annotated[str, Field(min_length=1, max_length=40, pattern=r"^[a-z0-9][a-z0-9._-]{0,39}$")]
Currency = Annotated[str, Field(pattern=r"^[A-Z]{3}$")]
Reason = Annotated[str, Field(min_length=1, max_length=2000)]
CatalogKeys = Annotated[list[Annotated[str, Field(min_length=1, max_length=120)]], Field(max_length=50)]


QuotaMode = Literal["subscription", "api", "free_local"]


class AgentQuotaSource(BaseModel):
    """Approve a paid account, local execution, or both for a mixed runtime."""

    model_config = ConfigDict(extra="forbid")
    account_id: int | None = Field(default=None, gt=0)
    free_local: bool = False


class AgentQuotaRepair(AgentQuotaSource):
    account_id: int | None = Field(gt=0)
    free_local: bool
    expected_revision: str = Field(min_length=1, max_length=64)
    reason: Reason


class BindingQuotaCoverage(BaseModel):
    binding_id: int
    catalog_key: str
    configured_model_alias: str | None = None
    effort: str | None = None
    local_first: bool
    mode: QuotaMode | None
    reason: str | None


class AgentQuotaCoverage(BaseModel):
    actor_id: int
    name: str
    role: str
    enabled: bool
    account_id: int | None
    free_local: bool
    revision: str
    reason: str | None
    mode: QuotaMode | None
    local_runs: int
    local_seconds: int
    bindings: list[BindingQuotaCoverage]


class MeasuredWindow(BaseModel):
    """One weekly window as the harness shows it: percent used and when it resets."""

    model_config = ConfigDict(extra="forbid")
    key: WindowKey
    used_percent: Percent
    resets_at: AwareDatetime
    applies_to: Optional[CatalogKeys] = None


class SupplierQuotaMeasurement(BaseModel):
    """What the connected agent read from its harness usage display."""

    model_config = ConfigDict(extra="forbid")
    windows: list[MeasuredWindow] = Field(default_factory=list, max_length=10)
    observed_at: AwareDatetime
    session_limited_until: Optional[AwareDatetime] = None
    # The harness that measured, e.g. claude-code; defaults to the one the agent last declared on a run.
    harness: Optional[HarnessKind] = None

    @field_validator("windows")
    @classmethod
    def unique_windows(cls, value: list[MeasuredWindow]) -> list[MeasuredWindow]:
        if len({window.key for window in value}) != len(value):
            raise ValueError("Each window may be measured once per measurement")
        return value


class SupplierAccountCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: Optional[AccountKey] = None
    name: str = Field(min_length=1, max_length=255)
    provider: Slug
    harness: Optional[HarnessKind] = None
    kind: Literal["subscription", "api"]
    currency: Optional[Currency] = None
    billing_cycle_day: Optional[int] = Field(default=None, ge=1, le=28)
    month_limit: Optional[PositiveAmount] = None
    default_target_utilization_percent: Optional[Percent] = None
    default_run_percent: Optional[Percent] = None
    default_run_charge: Optional[Amount] = None
    # API only: work stops once less than this is left; null is 1% of the month limit.
    min_reservation: Optional[Amount] = None
    reason: Optional[Reason] = None

    @model_validator(mode="after")
    def validate_kind(self):
        if self.kind == "api":
            if self.currency is None or self.month_limit is None:
                raise ValueError("An API account needs its currency and the month limit a person sets")
        else:
            if any(value is not None for value in (self.currency, self.billing_cycle_day, self.month_limit,
                                                   self.default_run_charge, self.min_reservation)):
                raise ValueError("A subscription account is measured in percent: no currency, billing day, "
                                 "month limit, run charge or minimum reservation")
            if self.key is None and self.harness is None:
                raise ValueError("A subscription account needs a key or the harness its agents run in")
        return self


class SupplierAccountUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)
    key: Optional[AccountKey] = None
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    harness: Optional[HarnessKind] = None
    state: Optional[Literal["active", "disabled"]] = None
    billing_cycle_day: Optional[int] = Field(default=None, ge=0, le=28, description="0 returns to the calendar month")
    default_target_utilization_percent: Optional[Percent] = None
    default_run_percent: Optional[Percent] = None
    default_run_charge: Optional[Amount] = None
    min_reservation: Optional[Amount] = Field(default=None, description="API only; null returns to 1% of the total")
    reason: Optional[Reason] = None


class SupplierAllocationSet(BaseModel):
    """An API agent's share of the account's month total, in the account currency; raising it needs a reason."""

    model_config = ConfigDict(extra="forbid")
    amount: Amount
    reason: Optional[Reason] = None
    expected_revision: Optional[int] = Field(default=None, ge=1)


class SupplierWindowUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: Optional[int] = Field(default=None, ge=1)
    limit: Optional[PositiveAmount] = None
    applies_to: Optional[CatalogKeys] = None
    reason: Optional[Reason] = None


class SupplierObservationCreate(BaseModel):
    """A person's observation of a window: exactly one of used or remaining."""

    model_config = ConfigDict(extra="forbid")
    window_key: WindowKey
    used: Optional[Amount] = None
    remaining: Optional[SignedAmount] = None
    resets_at: Optional[AwareDatetime] = None
    observed_at: Optional[AwareDatetime] = None
    reason: Optional[Reason] = None

    @model_validator(mode="after")
    def one_amount(self):
        if (self.used is None) == (self.remaining is None):
            raise ValueError("Enter exactly one of used or remaining")
        return self


class SupplierCorrectionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    window_key: WindowKey
    amount: SignedAmount
    reason: Reason
    run_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("amount")
    @classmethod
    def nonzero(cls, value: Decimal) -> Decimal:
        if value == 0:
            raise ValueError("A correction changes the amount used")
        return value


class SupplierActorLink(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: Optional[int] = Field(default=None, ge=1)
    expected_account_id: Optional[int] = Field(
        default=None, gt=0,
        description="Require the actor's current account to match. An explicit null requires an unassigned actor.",
    )
    reason: Optional[Reason] = None


class SupplierAccountMerge(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_account_id: int = Field(gt=0)
    expected_revision: Optional[int] = Field(default=None, ge=1)
    reason: Optional[Reason] = None


class QuotaObservation(BaseModel):
    """How far the recorded quota evidence can be trusted for a start. It holds no amounts.

    Only ``current`` and ``not_applicable`` allow a start. ``current`` covers what
    WorkChord recorded: it cannot know whether the provider shows a newer figure
    (reason ``newer_reading_unknown``), so compare the live reading before dispatch.
    A client that finds no observation treats it as not known.
    """

    state: Literal["current", "expired", "reset", "unavailable", "exhausted", "paused", "not_applicable",
                   "restricted"]
    reason: Optional[str]
    # ``booked`` is WorkChord's own cost record of an API account; ``assumed`` follows from a passed reset.
    confidence: Literal["measured", "person", "estimated", "assumed", "booked", "none"]
    source: Optional[Literal["measured", "person", "estimated", "window_reset"]]
    observed_at: Optional[datetime]
    age_seconds: Optional[int]
    # When this state ends by itself: the reading's validity, the reset of used-up quota or the session limit.
    expires_at: Optional[datetime]
    resets_at: Optional[datetime]
    window_key: Optional[str]
    revision: Optional[int]
    next_action: Literal["none", "report_reading", "wait_for_reset", "wait_for_session", "link_account",
                         "review_cost_limit"]


class SupplierWindowStateResponse(BaseModel):
    starts_at: datetime
    resets_at: datetime
    used: Optional[Decimal]
    estimated: Optional[Decimal]
    reserved: Optional[Decimal]
    remaining: Optional[Decimal]
    used_percent: Decimal
    remaining_percent: Decimal
    source: Literal["measured", "person", "estimated", "window_reset"]
    observed_at: Optional[datetime]
    age_seconds: Optional[int]
    stale: bool
    # True when the stored instance has passed its reset time and this is the next instance, not yet written.
    reset_pending: bool
    revision: Optional[int]


class SupplierWindowResponse(BaseModel):
    key: str
    applies_to: list[str]
    limit: Optional[Decimal]
    revision: int
    state: Optional[SupplierWindowStateResponse]
    observation: Optional[QuotaObservation] = None


class SupplierActorSummary(BaseModel):
    id: int
    name: str
    display_name: str
    enabled: bool
    session_limited_until: Optional[datetime]
    assignment_source: Literal["admin", "automatic", "unknown"] = "unknown"


class SupplierAccountResponse(BaseModel):
    id: int
    key: str
    name: str
    provider: str
    harness: Optional[str]
    kind: Literal["subscription", "api"]
    quota_unit: Literal["percent", "cost"]
    currency: Optional[str]
    billing_cycle_day: Optional[int]
    default_target_utilization_percent: Decimal
    default_run_percent: Decimal
    default_run_charge: Optional[Decimal]
    state: Literal["active", "disabled"]
    created_by: Literal["auto", "person"]
    revision: int
    created_at: datetime
    updated_at: datetime
    amounts_visible: bool
    # Runs of the last 7 days by flag (unmeasured, unreported, partial, unconvertible); hidden from planning readers.
    flagged_runs: Optional[dict[str, int]] = None
    windows: list[SupplierWindowResponse]
    actors: list[SupplierActorSummary]
    # API only: the smallest reservation; hidden from planning readers.
    min_reservation: Optional[Decimal] = None
    # API only: the month total, what was spent and reserved, and each agent's allocation.
    cost_limits: Optional["SupplierCostLimits"] = None
    # Subscription only: weekly windows used up, holding new work until their reset.
    dispatch_holds: list["SupplierDispatchHoldResponse"] = Field(default_factory=list)
    # The latest limits reached, newest first: one per window instance and limit.
    limit_notices: list["SupplierLimitNoticeResponse"] = Field(default_factory=list)


class SupplierAllocationResponse(BaseModel):
    actor_id: int
    actor_name: str
    revision: int
    # Amounts are hidden from planning readers, who see percentages.
    amount: Optional[Decimal]
    spent: Optional[Decimal]
    reserved: Optional[Decimal]
    remaining: Optional[Decimal]
    # Hidden from worker agents: with the amount it would reveal the account total.
    share_of_total_percent: Optional[Decimal]
    spent_percent: Decimal
    limit_reached: bool
    updated_at: datetime


class SupplierCostLimits(BaseModel):
    currency: Optional[str]
    resets_at: datetime
    total: Optional[Decimal]
    spent: Optional[Decimal]
    reserved: Optional[Decimal]
    remaining: Optional[Decimal]
    min_reservation: Optional[Decimal]
    allocated: Optional[Decimal]
    unallocated: Optional[Decimal]
    # Hidden from worker agents, who see only their own allocation.
    spent_percent: Optional[Decimal]
    reserved_percent: Optional[Decimal]
    allocated_percent: Optional[Decimal]
    # No work is handed to the account's agents: less than the smallest reservation is left.
    limit_reached: bool
    allocations: list[SupplierAllocationResponse]


class SupplierDispatchHoldResponse(BaseModel):
    id: int
    reason: Literal["weekly_exhausted"]
    window_key: str
    applies_to: list[str]
    used_percent: Decimal
    resets_at: datetime
    since: datetime


class SupplierLimitNoticeResponse(BaseModel):
    id: int
    limit_kind: Literal["total", "allocation", "weekly"]
    limit_ref: str
    actor_id: Optional[int]
    window_state_id: int
    created_at: datetime
    details: dict[str, Any]


class SupplierLedgerEntryResponse(BaseModel):
    id: int
    account_id: int
    window_key: Optional[str]
    window_state_id: Optional[int]
    kind: str
    amount: Decimal
    used_after: Optional[Decimal]
    source_ref: str
    run_id: Optional[int]
    actor_id: Optional[int]
    catalog_entry_id: Optional[int]
    estimate: bool
    price_snapshot: Optional[dict[str, Any]]
    principal_id: Optional[int]
    reason: Optional[str]
    details: dict[str, Any]
    created_at: datetime


class SupplierLedgerPage(BaseModel):
    items: list[SupplierLedgerEntryResponse]
    has_more: bool
    next_before_id: Optional[int]
    limit: int


class SupplierMeasurementResponse(BaseModel):
    actor_id: int
    quota_recorded: bool
    reason: Optional[str]
    next_step: Optional[RefusalNextStep] = None
    # Kept for older clients. A report never creates an account.
    account_created: bool
    account: Optional[SupplierAccountResponse]
    session_limited_until: Optional[datetime]


class SupplierResolution(BaseModel):
    """Which account an actor or a catalog model draws on: set, none, or ambiguous."""

    status: Literal["set", "none", "ambiguous"]
    reason: Optional[str]
    actor_id: Optional[int] = None
    catalog_key: Optional[str] = None
    account_id: Optional[int]
    account_key: Optional[str]
    candidates: list[dict[str, Any]] = Field(default_factory=list)
    session_limited_until: Optional[datetime] = None


class SupplierRunAttribution(BaseModel):
    """Supervisor activity across two weekly observations. No session identifiers or prompts."""

    model_config = ConfigDict(extra="forbid")
    before_entry_id: int = Field(gt=0)
    after_entry_id: int = Field(gt=0)
    actor_id: int = Field(gt=0)
    observed_model: str | None = Field(max_length=255)
    coverage: Literal["complete", "partial", "unknown"]
    worker_sessions: int = Field(ge=0, le=100000)
    planner_sessions: int = Field(ge=0, le=100000)
    reviewer_sessions: int = Field(ge=0, le=100000)
    other_sessions: int = Field(ge=0, le=100000)
    active_seconds: Amount
    waiting_seconds: Amount
    resolution_percent: Percent = Field(gt=0, default=Decimal("1"))


class SupplierTrainingReceipt(BaseModel):
    run_id: int
    eligible: bool
    reason: str | None
    active_hours: Decimal
    delta: Decimal
    resolution_percent: Decimal


class SubscriptionLearning(BaseModel):
    confidence: Literal["insufficient", "coarse", "variable", "sufficient"]
    active_hours: Decimal
    censored_count: int
    lower_per_hour: Decimal | None
    upper_per_hour: Decimal | None


class SupplierRunMeasurement(BaseModel):
    ledger_entry_id: int
    observed_at: datetime
    used_percent: Optional[Decimal]


class SupplierWeightSampleResponse(BaseModel):
    window_key: str
    used_before: Decimal
    used_after: Decimal
    run_hours: Decimal
    # Percent of the weekly window per hour of the run.
    sample: Decimal


class SupplierRunChargeResponse(BaseModel):
    """What one run charged to its account: open while its estimate counts, provisional or settled after."""

    id: int
    account_id: int
    run_id: Optional[int]
    run_identity: str
    actor_id: Optional[int]
    catalog_key: Optional[str]
    configured_model_alias: str | None = None
    effort: str | None = None
    run_started_at: datetime
    run_ended_at: Optional[datetime]
    state: Literal["open", "provisional", "settled"]
    basis: Optional[Literal["measured", "reported_cost", "card_estimate", "pricing_basis", "provisional", "simulated"]]
    flag: Literal["none", "unmeasured", "unreported", "partial", "unconvertible"]
    estimate: bool
    estimate_open: bool
    expected_amount: Decimal
    booked_total: Decimal
    last_sequence: Optional[int]
    window_state_id: Optional[int]
    measured_before: Optional[SupplierRunMeasurement]
    measured_after: Optional[SupplierRunMeasurement]
    weight_sample: Optional[SupplierWeightSampleResponse]
    details: dict[str, Any]
    revision: int
    created_at: datetime
    updated_at: datetime


class SupplierRunPage(BaseModel):
    items: list[SupplierRunChargeResponse]
    has_more: bool
    next_before_id: Optional[int]
    limit: int


class SupplierModelSettingUpdate(BaseModel):
    """Set or clear a model's person weight and target; a field left out keeps its value, null clears it."""

    model_config = ConfigDict(extra="forbid")
    expected_revision: Optional[int] = Field(default=None, ge=1)
    person_weight: Optional[PositiveAmount] = None
    default_target_utilization_percent: Optional[Percent] = None
    reason: Optional[Reason] = None

    @model_validator(mode="after")
    def require_change(self) -> "SupplierModelSettingUpdate":
        if not self.model_fields_set.intersection({"person_weight", "default_target_utilization_percent"}):
            raise ValueError("Set person_weight or default_target_utilization_percent (null clears it).")
        return self


class SupplierCapacityWindow(BaseModel):
    """A window that applies to the model, with what is left of its current instance."""

    key: str
    applies_to: list[str]
    limit: Optional[Decimal]
    used: Optional[Decimal]
    estimated: Optional[Decimal]
    reserved: Optional[Decimal]
    remaining: Optional[Decimal]
    remaining_percent: Optional[Decimal]
    resets_at: Optional[datetime]
    source: Optional[str]
    observed_at: Optional[datetime]
    stale: bool
    reset_pending: bool


class SupplierCapacityWeight(BaseModel):
    """Quota units per hour of planned work: the weight in use, the person's entry and the measured suggestion."""

    weight_per_hour: Optional[Decimal]
    source: Optional[Literal["measured", "person"]]
    person_weight: Optional[Decimal]
    suggested_weight_per_hour: Optional[Decimal]
    sample_count: int
    samples_required: int
    revision: Optional[int]
    subscription_learning: SubscriptionLearning | None = None


class SupplierCapacity(BaseModel):
    """What a model, or an agent bound to it, can still take from its supplier account, with every input used.

    ``status`` is ``available`` when both the remaining quota and a weight are
    known, ``learning`` while the model has no weight yet, and ``unknown`` when
    there is no account or no measured quota; a missing input never reads as zero.
    """

    status: Literal["available", "learning", "unknown"]
    reason: Optional[str]
    account_id: Optional[int] = None
    account_key: Optional[str] = None
    account_kind: Optional[Literal["subscription", "api"]] = None
    quota_unit: Optional[Literal["percent", "cost"]] = None
    currency: Optional[str] = None
    account_revision: Optional[int] = None
    catalog_entry_id: Optional[int] = None
    catalog_key: Optional[str] = None
    configured_model_alias: str | None = None
    effort: str | None = None
    actor_id: Optional[int] = None
    # Subscription agents share the account pool; API agents draw on their allocation.
    share: Optional[Literal["pool", "allocation"]] = None
    windows: list[SupplierCapacityWindow] = Field(default_factory=list)
    binding_window: Optional[str] = None
    account_remaining_units: Optional[Decimal] = None
    allocation_remaining: Optional[Decimal] = None
    available_units: Optional[Decimal] = None
    # Worker reads only: "account" when the account's remainder, not the own allocation, is the tighter limit.
    limited_by: Optional[Literal["account"]] = None
    weight: Optional[SupplierCapacityWeight] = None
    available_hours: Optional[Decimal] = None
    target_utilization_percent: Optional[Decimal] = None
    observation: Optional[QuotaObservation] = None


class SupplierCapacityRead(BaseModel):
    computed_at: datetime
    models: list[SupplierCapacity]
    agents: list[SupplierCapacity]


class QuotaUtilization(BaseModel):
    """One supplier model's planned utilization in an iteration whose agent rows plan by quota.

    ``target_percent`` is the iteration's share of the account's projected quota for the model (100 when no
    target is set); ``utilization_percent`` is how much of that share the scheduler fills. Available hours are
    projected units × target × utilization ÷ weight. Planning readers see hours and percentages only: units of
    API (money) accounts and the weight are null for them.
    """

    account_id: int
    account_key: str
    account_name: str
    account_kind: Literal["subscription", "api"]
    quota_unit: Literal["percent", "cost"]
    currency: Optional[str] = None
    catalog_entry_id: int
    catalog_key: str
    configured_model_alias: str | None = None
    effort: str | None = None
    team_member_ids: list[int]
    status: Literal["available", "unknown"]
    reason: Optional[str] = None
    target_percent: Decimal
    target_source: Literal["iteration", "default"]
    target_revision: Optional[int] = None
    utilization_percent: Decimal
    weight_per_hour: Optional[Decimal] = None
    binding_window: Optional[str] = None
    projected_units: Optional[Decimal] = None
    allotment_units: Optional[Decimal] = None
    capacity_hours: Optional[Decimal] = None
    available_units: Optional[Decimal] = None
    available_hours: Optional[Decimal] = None
    planned_hours: Decimal
    planned_units: Optional[Decimal] = None
    # Planned units as a percentage of the model's share (allotment) of the projected quota.
    planned_percent: Optional[Decimal] = None
    unknown_effort_task_count: int = 0
    # What the rows can lay out at their pace over the rest of the iteration.
    pace_hours: Decimal
    # ``quota`` when the quota allows less than the rows' pace, ``pace`` otherwise; null while unknown.
    limited_by: Optional[Literal["quota", "pace"]] = None
    # The recorded reading the projection starts from.
    observation: Optional[QuotaObservation] = None


class SupplierQuotaIssueIteration(BaseModel):
    """An open iteration sharing the over-committed window instance (named only when the reader may read it)."""

    iteration_id: int
    name: str
    start_date: str
    end_date: str
    is_current: bool
    planned_units: Optional[float] = None


class SupplierQuotaTaskAtRisk(BaseModel):
    """Work dated before the window resets that the window's remainder no longer covers."""

    task_id: int
    title: str
    catalog_key: str
    configured_model_alias: str | None = None
    effort: str | None = None
    start_date: str
    planned_units: Optional[float] = None


class SupplierQuotaIssue(BaseModel):
    """A supplier quota planning finding.

    ``message`` is worded in the reader's (workspace) language; ``message_key`` and ``params`` carry the same
    finding for a client that words it itself (raw numbers, ISO 8601 times). ``percent_base`` names what 100% of
    ``planned_units`` and ``available_units`` stands for: ``weekly_window`` (one weekly window of a subscription
    account), or null when the amounts are money (API accounts). ``planned_percent`` is the planned amount as a
    percentage of ``available_units``; ``target_percent`` is the model's share of the supplier's projected quota
    and ``utilization_percent`` how much of that share the scheduler fills. Money is null for planning readers.
    """

    profile_id: Optional[int] = None
    code: Literal["supplier_quota_overcommitted", "supplier_quota_shared_overcommit", "supplier_quota_drift",
                  "supplier_quota_unknown"]
    message_key: Literal["supplier_quota_overcommitted", "supplier_quota_overcommitted_account",
                         "supplier_quota_shared_overcommit", "supplier_quota_drift", "supplier_quota_unknown"]
    params: dict[str, Any] = Field(default_factory=dict)
    message: str
    account_id: int
    account_key: str
    account_name: str
    # Null for findings about the account as a whole.
    catalog_key: Optional[str] = None
    quota_unit: Literal["percent", "cost"]
    percent_base: Optional[Literal["weekly_window"]] = None
    currency: Optional[str] = None
    team_member_ids: list[int] = Field(default_factory=list)
    planned_hours: Optional[float] = None
    available_hours: Optional[float] = None
    planned_units: Optional[float] = None
    available_units: Optional[float] = None
    planned_percent: Optional[float] = None
    target_percent: Optional[float] = None
    utilization_percent: Optional[float] = None
    reason: Optional[str] = None
    window_key: Optional[str] = None
    instance_starts_at: Optional[str] = None
    instance_resets_at: Optional[str] = None
    current_instance: Optional[bool] = None
    iterations: list[SupplierQuotaIssueIteration] = Field(default_factory=list)
    hidden_iteration_count: int = 0
    tasks_at_risk: list[SupplierQuotaTaskAtRisk] = Field(default_factory=list)
    observed_at: datetime | None = None
    observation_revision: int | None = None
    observation_stale: bool = True
    observation: Optional[QuotaObservation] = None


class IterationModelTargetUpdate(BaseModel):
    """Set the iteration's target for one model (its share of the account's projected quota); null clears it."""

    model_config = ConfigDict(extra="forbid")
    target_utilization_percent: Optional[Annotated[Decimal, Field(
        gt=0, le=100, max_digits=9, decimal_places=6, allow_inf_nan=False)]]
    # Needed only when more than one supplier account serves the model.
    account_id: Optional[int] = Field(default=None, ge=1)
    expected_revision: Optional[int] = Field(default=None, ge=1)


class IterationModelTarget(BaseModel):
    iteration_id: int
    account_id: int
    account_key: str
    catalog_entry_id: int
    catalog_key: str
    # The stored target; null when the iteration uses the default share (100%).
    target_utilization_percent: Optional[Decimal] = None
    revision: Optional[int] = None
    updated_at: Optional[datetime] = None
    # Whether a quota row of the iteration plans with this model now, and its utilization when it does.
    in_use: bool
    utilization: Optional[QuotaUtilization] = None


class IterationModelTargetList(BaseModel):
    iteration_id: int
    iteration_revision: int
    targets: list[IterationModelTarget]


SupplierAccountResponse.model_rebuild()
SupplierMeasurementResponse.model_rebuild()
