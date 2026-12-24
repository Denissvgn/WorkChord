"""Model cards: reads for planning readers, audited writes for catalog authors.

A card is reference material for choosing a model. It is stored apart from the
routing catalog, names the catalog entries it describes by key, and never feeds
a routing decision.
"""

from __future__ import annotations

import json
from decimal import Decimal
from typing import Any

from pydantic import ValidationError
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.authority import CATALOG_WRITE_SCOPE, attributed_command
from app.commands import command_transaction
from app.models.agent import AgentActor, AgentModelCatalogEntry, TaskEvent
from app.models.model_card import ModelCard, ModelCardCatalogLink
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.agent_routing import AgentModelMutationReceipt
from app.schemas.model_card import (
    ModelCardCreate,
    ModelCardFieldError,
    ModelCardImportItem,
    ModelCardImportReport,
    ModelCardImportRefusal,
    ModelCardImportRequest,
    ModelCardResponse,
    ModelCardRetire,
    ModelCardUpdate,
)
from app.services.agent_model_catalog_service import (
    AgentModelCatalogService,
    AgentModelConflictError,
    _MutationResult,
)
from app.services.agent_service import (
    AgentPermissionError,
    actor_has_scope,
)
from app.utils.time import utc_now

TARGET_TYPE = "model_card"
CARD_READ_SCOPES = ("planning:read", "team:read", "tasks:read", CATALOG_WRITE_SCOPE)
CARD_WRITE_SCOPE = CATALOG_WRITE_SCOPE
_LISTS_OF_MODELS = ("benchmarks", "domain_strengths", "sources")
_PLAIN_COLUMNS = (
    "name",
    "provider",
    "tier_label",
    "api_model_ids",
    "weights",
    "license",
    "context_window",
    "max_output_tokens",
    "knowledge_cutoff",
    "modalities",
    "highlights",
    "verdict",
    "verified_on",
)


class ModelCardRefusedError(Exception):
    """A request whose body is well formed but names something that does not exist."""

    def __init__(self, field: str, message: str, *, more: list[tuple[str, str]] | None = None):
        self.field = field
        self.message = message
        self.more = more or []
        super().__init__(message)

    def detail(self) -> list[dict[str, Any]]:
        return [
            {"type": "value_error", "loc": ["body", field], "msg": message}
            for field, message in [(self.field, self.message), *self.more]
        ]


class ModelCardService:
    """Read cards and run the audited card commands."""

    def __init__(self, db: AsyncSession):
        self.db = db
        # The catalog's command path gives replay-safe receipts and rollback on refusal.
        self._commands = AgentModelCatalogService(db)

    # -- authority -------------------------------------------------------

    @staticmethod
    def _require_read(actor: AgentActor) -> None:
        if not any(actor_has_scope(actor, scope) for scope in CARD_READ_SCOPES):
            raise AgentPermissionError("Missing required scope: planning:read")

    @staticmethod
    def _require_write(actor: AgentActor) -> None:
        if not actor_has_scope(actor, CARD_WRITE_SCOPE):
            raise AgentPermissionError(f"Missing required scope: {CARD_WRITE_SCOPE}")

    # -- projection ------------------------------------------------------

    @staticmethod
    def _content(row: ModelCard) -> dict[str, Any]:
        """The card's described content, in the shape a create body takes."""

        pricing = None
        if row.price_input_per_million is not None and row.price_output_per_million is not None:
            pricing = {
                "currency": row.price_currency or "USD",
                "input_per_million": row.price_input_per_million,
                "output_per_million": row.price_output_per_million,
                "cached_input_per_million": row.price_cached_input_per_million,
                "effective_date": row.price_effective_date,
                "effective_until": row.price_effective_until,
                "cliffs": row.price_cliffs or [],
            }
        speed = None
        if row.output_tokens_per_second is not None or row.typical_task_seconds is not None:
            speed = {
                "output_tokens_per_second": row.output_tokens_per_second,
                "typical_task_seconds": row.typical_task_seconds,
            }
        return {
            "key": row.key,
            **{name: getattr(row, name) for name in _PLAIN_COLUMNS},
            "pricing": pricing,
            "speed": speed,
            **{name: getattr(row, name) or [] for name in _LISTS_OF_MODELS},
            "catalog_keys": sorted(link.catalog_entry.key for link in row.catalog_links),
        }

    def _response(self, row: ModelCard) -> ModelCardResponse:
        return ModelCardResponse(
            id=row.id,
            **self._content(row),
            state=row.state,
            revision=row.revision,
            created_at=row.created_at,
            updated_at=row.updated_at,
            retired_at=row.retired_at,
        )

    def _comparable(self, row: ModelCard) -> dict[str, Any]:
        """The card as a create body would state it, validated against the card rules.

        A change that breaks a rule spanning several fields is refused here, naming
        the field, without echoing the card.
        """

        try:
            return ModelCardCreate.model_validate(self._content(row)).model_dump()
        except ValidationError as exc:
            errors: list[tuple[str, str]] = []
            for error in exc.errors():
                field = ".".join(str(part) for part in error["loc"])
                if not field:
                    first = str(error["msg"]).removeprefix("Value error, ").split(" ", 1)[0]
                    field = first if first in ModelCardCreate.model_fields else "body"
                errors.append((field, str(error["msg"]).removeprefix("Value error, ")))
            first_field, first_message = errors[0]
            raise ModelCardRefusedError(first_field, first_message, more=errors[1:]) from None

    # -- lookups ---------------------------------------------------------

    def _query(self):
        return select(ModelCard).options(
            selectinload(ModelCard.catalog_links).selectinload(ModelCardCatalogLink.catalog_entry)
        )

    async def _card(self, key: str, *, for_update: bool = False) -> ModelCard | None:
        name = key.strip().lower()
        query = self._query().where(ModelCard.key == name)
        if for_update:
            if self.db.get_bind().dialect.name == "sqlite":
                # SQLite has no row locks; a no-op write makes a concurrent writer wait.
                # The timestamp is named so that taking the lock does not move it.
                await self.db.execute(
                    update(ModelCard)
                    .where(ModelCard.key == name)
                    .values(id=ModelCard.id, updated_at=ModelCard.updated_at)
                    .execution_options(synchronize_session=False)
                )
            else:
                query = query.with_for_update(of=ModelCard)
        # Refresh a row already in the session so its links are the stored ones.
        query = query.execution_options(populate_existing=True)
        return (await self.db.execute(query)).scalar_one_or_none()

    async def _entries(
        self,
        keys: list[str],
        *,
        own_card_id: int | None = None,
        held_by: dict[str, str | None] | None = None,
        card_key: str | None = None,
    ) -> dict[str, AgentModelCatalogEntry]:
        """Resolve catalog keys, refusing unknown ones and ones another active card holds."""

        if not keys:
            return {}
        rows = await self.db.execute(
            select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key.in_(keys))
        )
        found = {entry.key: entry for entry in rows.scalars()}
        missing = sorted(set(keys) - set(found))
        if missing:
            raise ModelCardRefusedError(
                "catalog_keys", "Unknown routing catalog key: " + ", ".join(missing)
            )
        taken = (
            await self.db.execute(
                select(AgentModelCatalogEntry.key, ModelCard.key)
                .join(ModelCardCatalogLink, ModelCardCatalogLink.catalog_entry_id == AgentModelCatalogEntry.id)
                .join(ModelCard, ModelCard.id == ModelCardCatalogLink.card_id)
                .where(
                    AgentModelCatalogEntry.key.in_(keys),
                    ModelCardCatalogLink.active.is_(True),
                    ModelCard.id != (own_card_id or 0),
                )
            )
        ).all()
        holders = {entry_key: holder for entry_key, holder in taken}
        # Earlier cards of the same batch have claimed or released keys that are not yet stored;
        # a dry run and a real import must see the same thing, so the batch's own view wins.
        for entry_key, holder in (held_by or {}).items():
            if entry_key not in keys:
                continue
            if holder is None or holder == card_key:
                holders.pop(entry_key, None)
            else:
                holders[entry_key] = holder
        if holders:
            raise AgentModelConflictError(
                "model_card_catalog_key_in_use",
                "Another active model card already describes catalog key: "
                + ", ".join(f"{key} ({holder})" for key, holder in sorted(holders.items())),
                field="catalog_keys",
                catalog_keys=sorted(holders),
            )
        return found

    # -- reads -----------------------------------------------------------

    async def list_cards(
        self,
        actor: AgentActor,
        *,
        provider: str | None = None,
        domain: str | None = None,
        modality: str | None = None,
        max_input_price: Decimal | None = None,
        max_output_price: Decimal | None = None,
        catalog_key: str | None = None,
        include_retired: bool = False,
    ) -> list[ModelCardResponse]:
        """List cards by key. Every filter given must match."""

        self._require_read(actor)
        query = self._query().order_by(ModelCard.key)
        if not include_retired:
            query = query.where(ModelCard.state == "active")
        if provider:
            query = query.where(ModelCard.provider.ilike(provider.strip()))
        if max_input_price is not None:
            query = query.where(ModelCard.price_input_per_million <= max_input_price)
        if max_output_price is not None:
            query = query.where(ModelCard.price_output_per_million <= max_output_price)
        if catalog_key:
            query = query.where(
                ModelCard.id.in_(
                    select(ModelCardCatalogLink.card_id)
                    .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == ModelCardCatalogLink.catalog_entry_id)
                    .where(AgentModelCatalogEntry.key == catalog_key.strip().lower())
                )
            )
        rows = list((await self.db.execute(query.limit(MAX_BOUNDED_LIST_ITEMS + 1))).scalars())
        if len(rows) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError("model cards", MAX_BOUNDED_LIST_ITEMS)
        wanted_domain = domain.strip().lower() if domain else None
        wanted_modality = modality.strip().lower() if modality else None
        # Domains and modalities live in JSON columns, so the decoded values decide.
        return [
            self._response(row)
            for row in rows
            if (wanted_modality is None or wanted_modality in (row.modalities or []))
            and (
                wanted_domain is None
                or any(item.get("domain") == wanted_domain for item in row.domain_strengths or [])
            )
        ]

    async def get_card(self, actor: AgentActor, key: str) -> ModelCardResponse:
        self._require_read(actor)
        row = await self._card(key)
        if row is None:
            raise LookupError("Model card not found")
        return self._response(row)

    # -- writes ----------------------------------------------------------

    def _audit(
        self,
        principal: AgentActor,
        command: AgentPlanningCommandContext,
        *,
        operation: str,
        payload: dict[str, Any],
    ) -> TaskEvent:
        event = TaskEvent(
            task_id=None,
            **self._commands._audit_actor(principal),
            event_type="agent.model_card_changed",
            payload=json.dumps(
                {"operation": operation, "target_type": TARGET_TYPE, **payload, "rationale": command.rationale},
                sort_keys=True,
                separators=(",", ":"),
                default=str,
            ),
            correlation_id=command.correlation_id,
            idempotency_key=command.idempotency_key,
        )
        self.db.add(event)
        return event

    @staticmethod
    def _apply_fields(row: ModelCard, values: dict[str, Any]) -> None:
        """Set the named fields; ``values`` holds validated schema objects."""

        for name, value in values.items():
            if name == "pricing":
                row.price_currency = value.currency if value else None
                row.price_input_per_million = value.input_per_million if value else None
                row.price_output_per_million = value.output_per_million if value else None
                row.price_cached_input_per_million = value.cached_input_per_million if value else None
                row.price_effective_date = value.effective_date if value else None
                row.price_effective_until = value.effective_until if value else None
                row.price_cliffs = [c.model_dump(mode="json") for c in value.cliffs] if value else []
            elif name == "speed":
                row.output_tokens_per_second = value.output_tokens_per_second if value else None
                row.typical_task_seconds = value.typical_task_seconds if value else None
            elif name in _LISTS_OF_MODELS:
                setattr(row, name, [item.model_dump(mode="json") for item in value])
            elif name == "catalog_keys":
                continue
            else:
                setattr(row, name, value)

    def _apply_links(self, row: ModelCard, entries: dict[str, AgentModelCatalogEntry], keys: list[str]) -> None:
        wanted = set(keys)
        for link in list(row.catalog_links):
            if link.catalog_entry.key not in wanted:
                row.catalog_links.remove(link)
        held = {link.catalog_entry.key for link in row.catalog_links}
        for key in sorted(wanted - held):
            row.catalog_links.append(ModelCardCatalogLink(catalog_entry=entries[key], active=True))

    async def _result(self, row: ModelCard, event: TaskEvent) -> _MutationResult:
        await self.db.flush()
        row = await self._card(row.key)
        assert row is not None
        return _MutationResult(
            target_type=TARGET_TYPE,
            target_id=row.id,
            authoritative_revision=row.revision,
            result=self._response(row).model_dump(mode="json"),
            audit_event_ids=(event.id,),
        )

    @staticmethod
    def _stale(row: ModelCard, expected: int) -> AgentModelConflictError:
        return AgentModelConflictError(
            "model_card_revision_conflict",
            "Model card revision is stale",
            key=row.key,
            expected_revision=expected,
            current_revision=row.revision,
        )

    @staticmethod
    def _retired(row: ModelCard, message: str) -> AgentModelConflictError:
        return AgentModelConflictError("model_card_retired", message, key=row.key, current_revision=row.revision)

    async def create(
        self,
        actor: AgentActor,
        data: ModelCardCreate,
        *,
        command: AgentPlanningCommandContext,
    ) -> AgentModelMutationReceipt:
        self._require_write(actor)
        operation = "model_card.create"

        async def mutate() -> _MutationResult:
            if await self._card(data.key) is not None:
                raise AgentModelConflictError(
                    "model_card_exists", "A model card with this key already exists", key=data.key
                )
            entries = await self._entries(data.catalog_keys)
            row = ModelCard(key=data.key, state="active", revision=1)
            self._apply_fields(row, self._typed(data))
            self.db.add(row)
            self._apply_links(row, entries, data.catalog_keys)
            await self.db.flush()
            event = self._audit(
                actor,
                command,
                operation=operation,
                payload={"key": row.key, "action": "create", "authoritative_revision": 1},
            )
            return await self._result(row, event)

        return await self._commands._execute(
            actor=actor,
            operation=operation,
            target_type=TARGET_TYPE,
            idempotency_target_id=0,
            command=command,
            request_payload=self._commands._audited_request(data, command),
            mutate=mutate,
            required_scope=CARD_WRITE_SCOPE,
            integrity_conflict=lambda: AgentModelConflictError(
                "model_card_exists", "A model card with this key was created concurrently", key=data.key
            ),
        )

    @staticmethod
    def _typed(data: Any, names: set[str] | None = None) -> dict[str, Any]:
        """The schema objects of a body, keeping nested models instead of dumping them."""

        fields = names if names is not None else set(type(data).model_fields)
        return {name: getattr(data, name) for name in fields if name not in {"create_only", "expected_revision", "key"}}

    async def _target_id(self, key: str) -> int:
        row = await self._card(key)
        if row is None:
            raise LookupError("Model card not found")
        return row.id

    async def update(
        self,
        key: str,
        actor: AgentActor,
        data: ModelCardUpdate,
        *,
        command: AgentPlanningCommandContext,
    ) -> AgentModelMutationReceipt:
        self._require_write(actor)
        operation = "model_card.update"
        target_id = await self._target_id(key)

        async def mutate() -> _MutationResult:
            row = await self._card(key, for_update=True)
            if row is None:
                raise LookupError("Model card not found")
            if row.revision != data.expected_revision:
                raise self._stale(row, data.expected_revision)
            if row.state != "active":
                raise self._retired(row, "A retired model card cannot be updated")
            stated = data.model_fields_set - {"expected_revision"}
            values = self._typed(data, stated)
            before = self._comparable(row)
            entries = (
                await self._entries(data.catalog_keys or [], own_card_id=row.id)
                if "catalog_keys" in stated
                else {}
            )
            self._apply_fields(row, values)
            if "catalog_keys" in stated:
                self._apply_links(row, entries, data.catalog_keys or [])
            if self._comparable(row) == before:
                raise AgentModelConflictError(
                    "model_card_no_change", "The update does not change the card", key=row.key
                )
            row.revision += 1
            await self.db.flush()
            event = self._audit(
                actor,
                command,
                operation=operation,
                payload={
                    "key": row.key,
                    "action": "update",
                    "authoritative_revision": row.revision,
                    "fields": sorted(stated),
                },
            )
            return await self._result(row, event)

        return await self._commands._execute(
            actor=actor,
            operation=operation,
            target_type=TARGET_TYPE,
            idempotency_target_id=target_id,
            command=command,
            request_payload=self._commands._audited_request(data, command),
            mutate=mutate,
            required_scope=CARD_WRITE_SCOPE,
            integrity_conflict=lambda: AgentModelConflictError(
                "model_card_revision_conflict", "Model card was changed by a concurrent command", key=key
            ),
        )

    async def retire(
        self,
        key: str,
        actor: AgentActor,
        data: ModelCardRetire,
        *,
        command: AgentPlanningCommandContext,
    ) -> AgentModelMutationReceipt:
        self._require_write(actor)
        operation = "model_card.retire"
        target_id = await self._target_id(key)

        async def mutate() -> _MutationResult:
            row = await self._card(key, for_update=True)
            if row is None:
                raise LookupError("Model card not found")
            if row.revision != data.expected_revision:
                raise self._stale(row, data.expected_revision)
            if row.state != "active":
                raise self._retired(row, "The model card is already retired")
            row.state = "retired"
            row.retired_at = utc_now()
            for link in row.catalog_links:
                link.active = False
            row.revision += 1
            await self.db.flush()
            event = self._audit(
                actor,
                command,
                operation=operation,
                payload={"key": row.key, "action": "retire", "authoritative_revision": row.revision},
            )
            return await self._result(row, event)

        return await self._commands._execute(
            actor=actor,
            operation=operation,
            target_type=TARGET_TYPE,
            idempotency_target_id=target_id,
            command=command,
            request_payload=self._commands._audited_request(data, command),
            mutate=mutate,
            required_scope=CARD_WRITE_SCOPE,
            integrity_conflict=lambda: AgentModelConflictError(
                "model_card_revision_conflict", "Model card was changed by a concurrent command", key=key
            ),
        )

    # -- batch import ----------------------------------------------------

    @staticmethod
    def _field_errors(exc: ValidationError) -> list[ModelCardFieldError]:
        return [
            ModelCardFieldError(field=".".join(str(part) for part in error["loc"]) or "body", message=error["msg"])
            for error in exc.errors()
        ]

    async def import_cards(
        self,
        actor: AgentActor,
        request: ModelCardImportRequest,
        *,
        command: AgentPlanningCommandContext,
    ) -> ModelCardImportReport:
        """Create new cards and replace existing ones from a batch.

        Each card is checked on its own: one that is refused does not stop the
        others. A dry run reports the same outcome and writes nothing. A card
        whose content already matches is reported as unchanged and keeps its
        revision, so repeating a batch is safe.
        """

        self._require_write(actor)
        # A dry run writes nothing, so it needs no transaction of its own.
        if request.dry_run:
            return await self._import_cards(actor, request, command)
        async with command_transaction(self.db):
            async with attributed_command(
                self.db, reason=command.rationale, correlation_id=command.correlation_id,
            ):
                report = await self._import_cards(actor, request, command)
                await self.db.flush()
        return report

    async def _import_cards(
        self,
        actor: AgentActor,
        request: ModelCardImportRequest,
        command: AgentPlanningCommandContext,
    ) -> ModelCardImportReport:
        dry = request.dry_run
        report = ModelCardImportReport(dry_run=dry)
        seen: set[str] = set()
        changed: list[str] = []
        held_by: dict[str, str | None] = {}
        try:
            for index, raw in enumerate(request.cards):
                key_hint = raw.get("key") if isinstance(raw, dict) else raw.key
                try:
                    item = ModelCardImportItem.model_validate(raw)
                except ValidationError as exc:
                    report.refused.append(
                        ModelCardImportRefusal(
                            index=index,
                            key=key_hint if isinstance(key_hint, str) else None,
                            code="model_card_invalid",
                            message="The card is not valid",
                            errors=self._field_errors(exc),
                        )
                    )
                    continue

                def refuse(code: str, message: str, *, field: str | None = None) -> None:
                    report.refused.append(
                        ModelCardImportRefusal(
                            index=index,
                            key=item.key,
                            code=code,
                            message=message,
                            errors=[ModelCardFieldError(field=field, message=message)] if field else [],
                        )
                    )

                if item.key in seen:
                    refuse("model_card_duplicate_in_batch", "The batch names this key more than once", field="key")
                    continue
                seen.add(item.key)
                row = await self._card(item.key, for_update=not dry)
                if item.create_only and row is not None:
                    refuse("model_card_exists", "A model card with this key already exists", field="key")
                    continue
                try:
                    entries = await self._entries(
                        item.catalog_keys,
                        own_card_id=row.id if row is not None else None,
                        held_by=held_by,
                        card_key=item.key,
                    )
                except ModelCardRefusedError as exc:
                    refuse("model_card_unknown_catalog_key", exc.message, field=exc.field)
                    continue
                except AgentModelConflictError as exc:
                    refuse(exc.code, exc.message, field="catalog_keys")
                    continue
                if row is None:
                    if item.expected_revision is not None:
                        refuse(
                            "model_card_not_found",
                            "expected_revision was given but no card has this key",
                            field="expected_revision",
                        )
                        continue
                    if not dry:
                        row = ModelCard(key=item.key, state="active", revision=1)
                        self._apply_fields(row, self._typed(item))
                        self._apply_links(row, entries, item.catalog_keys)
                        if item.create_only:
                            # A PostgreSQL row lock cannot lock a key that has no row yet.
                            # Isolate the insert so a competing create only refuses this item.
                            try:
                                async with self.db.begin_nested():
                                    self.db.add(row)
                                    await self.db.flush()
                            except IntegrityError:
                                if await self._card(item.key, for_update=True) is None:
                                    raise
                                refuse("model_card_exists", "A model card with this key already exists", field="key")
                                continue
                        else:
                            self.db.add(row)
                        changed.append(item.key)
                    report.created.append(item.key)
                    held_by.update({key: item.key for key in item.catalog_keys})
                    continue
                if row.state != "active":
                    refuse("model_card_retired", "A retired model card cannot be replaced", field="key")
                    continue
                if item.expected_revision is not None and item.expected_revision != row.revision:
                    refuse(
                        "model_card_revision_conflict",
                        f"expected_revision {item.expected_revision} is stale; current revision is {row.revision}",
                        field="expected_revision",
                    )
                    continue
                incoming = item.model_dump(exclude={"create_only", "expected_revision"})
                if incoming == self._comparable(row):
                    report.unchanged.append(item.key)
                    continue
                held_before = {link.catalog_entry.key for link in row.catalog_links}
                report.updated.append(item.key)
                held_by.update({key: None for key in held_before - set(item.catalog_keys)})
                held_by.update({key: item.key for key in item.catalog_keys})
                if not dry:
                    self._apply_fields(row, self._typed(item))
                    self._apply_links(row, entries, item.catalog_keys)
                    row.revision += 1
                    changed.append(item.key)
            if not dry and changed:
                await self.db.flush()
                event = self._audit(
                    actor,
                    command,
                    operation="model_card.import",
                    payload={"keys": sorted(changed), "created": sorted(report.created), "updated": sorted(report.updated)},
                )
                await self.db.flush()
                report.audit_event_ids = [event.id]
        except Exception:
            await self.db.rollback()
            raise
        return report
