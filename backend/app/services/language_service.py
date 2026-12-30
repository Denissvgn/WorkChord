"""Language resolution helpers for UI and AI output."""
from __future__ import annotations

import re
import logging
from dataclasses import dataclass
from datetime import date, datetime
from html import escape
from typing import Any, Literal

LanguageCode = Literal["en", "ru"]
AILanguageMode = Literal["auto", "en", "ru"]

LANGUAGE_NAMES: dict[LanguageCode, str] = {
    "en": "English",
    "ru": "Russian",
}

_CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
_LATIN_RE = re.compile(r"[A-Za-z]")
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LanguageResolution:
    """Resolved language selection and the reason it was chosen."""

    language: LanguageCode
    mode: AILanguageMode
    source: Literal["forced", "detected", "fallback"]


def normalize_language(value: Any, default: LanguageCode = "en") -> LanguageCode:
    """Return a supported UI/output language."""
    normalized = str(value or "").strip().lower()
    if normalized in {"en", "ru"}:
        return normalized  # type: ignore[return-value]
    return default


def normalize_ai_language_mode(value: Any, default: AILanguageMode = "auto") -> AILanguageMode:
    """Return a supported AI language mode."""
    normalized = str(value or "").strip().lower()
    if normalized in {"auto", "en", "ru"}:
        return normalized  # type: ignore[return-value]
    return default


def flatten_language_context(value: Any) -> str:
    """Flatten nested context data into text for language detection."""
    parts: list[str] = []

    def collect(candidate: Any) -> None:
        if candidate is None:
            return
        if isinstance(candidate, dict):
            for nested in candidate.values():
                collect(nested)
        elif isinstance(candidate, (list, tuple, set)):
            for nested in candidate:
                collect(nested)
        else:
            text = str(candidate).strip()
            if text:
                parts.append(text)

    collect(value)
    return "\n".join(parts)


def detect_language_from_text(text: str) -> LanguageCode | None:
    """Detect English/Russian from dominant script in source context."""
    if not text.strip():
        return None
    cyrillic = len(_CYRILLIC_RE.findall(text))
    latin = len(_LATIN_RE.findall(text))
    meaningful = cyrillic + latin
    if meaningful < 8:
        return None
    if cyrillic >= 8 and cyrillic >= latin * 0.35:
        return "ru"
    if latin >= 8 and latin > cyrillic:
        return "en"
    return None


def resolve_ai_language(
    context: Any,
    default_language: LanguageCode = "en",
    mode: AILanguageMode = "auto",
) -> LanguageResolution:
    """Resolve the AI output language from mode, context, and fallback language."""
    default_language = normalize_language(default_language)
    mode = normalize_ai_language_mode(mode)
    if mode == "en" or mode == "ru":
        language: LanguageCode = mode
        return LanguageResolution(language=language, mode=mode, source="forced")

    detected = detect_language_from_text(flatten_language_context(context))
    if detected:
        return LanguageResolution(language=detected, mode=mode, source="detected")
    return LanguageResolution(language=default_language, mode=mode, source="fallback")


def language_instruction(language: LanguageCode) -> str:
    """Return a prompt instruction that localizes prose while preserving technical tokens."""
    language = normalize_language(language)
    return (
        f"Write all human-readable prose in {LANGUAGE_NAMES[language]}. "
        "Keep JSON keys in English. Do not translate code identifiers, API paths, "
        "database table names, enum values, label slugs, statuses, IDs, URLs, or quoted source text."
    )


def localized(language: LanguageCode, en: str, ru: str) -> str:
    """Return a localized string for deterministic fallback text."""
    return ru if normalize_language(language) == "ru" else en


_RESOURCE_LABELS: dict[str, tuple[str, str, str]] = {
    "calendar": ("Calendar", "Календарь", "не найден"),
    "classification_suggestion": ("Classification suggestion", "Предложение классификации", "не найдено"),
    "dependency": ("Dependency", "Зависимость", "не найдена"),
    "dependency_task": ("Dependency task", "Задача-зависимость", "не найдена"),
    "external_link": ("External link", "Внешняя ссылка", "не найдена"),
    "github_status_automation_rule": ("GitHub status automation rule", "Правило GitHub status automation", "не найдено"),
    "initiative": ("Initiative", "Инициатива", "не найдена"),
    "iteration": ("Iteration", "Итерация", "не найдена"),
    "label": ("Label", "Метка", "не найдена"),
    "label_group": ("Label group", "Группа меток", "не найдена"),
    "milestone": ("Milestone", "Веха", "не найдена"),
    "outbound_webhook_delivery": ("Outbound webhook delivery", "Доставка outbound webhook", "не найдена"),
    "outbound_webhook_target": ("Outbound webhook target", "Цель outbound webhook", "не найдена"),
    "parent_task": ("Parent task", "Родительская задача", "не найдена"),
    "project": ("Project", "Проект", "не найден"),
    "release": ("Release", "Релиз", "не найден"),
    "request_source": ("Request source", "Источник запроса", "не найден"),
    "request_source_link": ("Request source link", "Связь источника запроса", "не найдена"),
    "run": ("Run", "Запуск", "не найден"),
    "saved_view": ("Saved view", "Сохраненное представление", "не найдено"),
    "task": ("Task", "Задача", "не найдена"),
    "team_member": ("Team member", "Участник команды", "не найден"),
    "team_member_profile": ("Team member profile", "Профиль участника команды", "не найден"),
    "team_member_profile_skill": ("Team member profile skill", "Навык профиля участника команды", "не найден"),
    "template": ("Template", "Шаблон", "не найден"),
    "triage_item": ("Triage item", "Элемент Triage", "не найден"),
    "vacation": ("Vacation", "Отпуск", "не найден"),
}

_DELETED_LABELS: dict[str, tuple[str, str, str]] = {
    "github_status_automation_rule": ("GitHub status automation rule", "Правило GitHub status automation", "удалено"),
    "initiative": ("Initiative", "Инициатива", "удалена"),
    "outbound_webhook_target": ("Outbound webhook target", "Цель outbound webhook", "удалена"),
    "project": ("Project", "Проект", "удален"),
    "project_milestone": ("Project milestone", "Веха проекта", "удалена"),
    "saved_view": ("Saved view", "Сохраненное представление", "удалено"),
}

_EXACT_BACKEND_MESSAGES: dict[str, str] = {
    "A GitHub rule cannot close work, because closing records acceptance and needs a review. Change this rule's target status, and accept the work with POST /api/tasks/{task_id}/review.":
        "Правило GitHub не может закрыть работу, потому что закрытие записывает приемку и требует проверки. Измените целевой статус этого правила и примите работу через POST /api/tasks/{task_id}/review.",
    "Closing records acceptance and needs review evidence. Accept the work with POST /api/tasks/{task_id}/review, giving the brief revision, artifact revision, reason and evidence.":
        "Закрытие записывает приемку, и для него нужны доказательства проверки. Примите работу через POST /api/tasks/{task_id}/review, указав ревизию брифа, ревизию артефакта, причину и доказательства.",
    "A triage item cannot be a duplicate of itself.": "Элемент Triage не может быть дубликатом самого себя.",
    "This deployment is already recorded with different facts; a distinct deployment needs its own environment, revision or time.": "Это развертывание уже записано с другими данными; для другого развертывания укажите свою среду, ревизию или время.",
    "Automation already processed for this delivery": "Автоматизация уже обработана для этой доставки",
    "Cannot duplicate an invalid saved view": "Нельзя дублировать недействительное сохраненное представление",
    "Cannot retry delivery because its target was deleted": "Нельзя повторить доставку, потому что ее цель была удалена",
    "Could not add dependency. Check that both tasks exist and are different.": "Не удалось добавить зависимость. Проверьте, что обе задачи существуют и различаются.",
    "Could not merge tasks. Ensure all tasks exist, belong to this iteration, and have no children.": "Не удалось объединить задачи. Убедитесь, что все задачи существуют, относятся к этой итерации и не имеют дочерних задач.",
    "GitHub response was not a JSON object": "Ответ GitHub не является JSON-объектом",
    "GitHub payload is missing pull_request": "В payload GitHub отсутствует pull_request",
    "GitHub pull request payload is missing number": "В payload GitHub pull request отсутствует number",
    "GitHub pull request payload is missing repository": "В payload GitHub pull request отсутствует repository",
    "GitHub pull request payload is missing repository full_name": "В payload GitHub pull request отсутствует repository full_name",
    "GitHub webhook payload must be a JSON object": "Payload GitHub webhook должен быть JSON-объектом",
    "GitHub webhook payload must be valid JSON": "Payload GitHub webhook должен быть валидным JSON",
    "GitHub webhook secret is not configured": "Секрет GitHub webhook не настроен",
    "Header names must be non-empty": "Имена заголовков не должны быть пустыми",
    "Invalid GitHub webhook signature": "Недействительная подпись GitHub webhook",
    "Missing X-Agent-API-Key header": "Отсутствует заголовок X-Agent-API-Key",
    "Missing X-GitHub-Event header": "Отсутствует заголовок X-GitHub-Event",
    "Missing GitHub webhook signature": "Отсутствует подпись GitHub webhook",
    "Missing iteration data in export file": "В файле экспорта отсутствуют данные итерации",
    "Only the creating session can delete this saved view": "Только создавшая сессия может удалить это сохраненное представление",
    "Only the creating session can update this saved view": "Только создавшая сессия может изменить это сохраненное представление",
    "Personal saved views require created_by_session_id": "Для личных сохраненных представлений требуется created_by_session_id",
    "Project has linked tasks. Use detach_tasks=true to delete and detach tasks.": "У проекта есть связанные задачи. Используйте detach_tasks=true, чтобы удалить проект и отвязать задачи.",
    "Classification suggestion belongs to another triage item": "Предложение классификации относится к другому элементу Triage",
    "Existing task project must match the scoped iteration project.": "Проект существующей задачи должен совпадать с проектом scoped iteration.",
    "Moved subtask project must match parent task project.": "Проект перемещаемой подзадачи должен совпадать с проектом родительской задачи.",
    "Moved task project must match the target iteration project.": "Проект перемещаемой задачи должен совпадать с проектом целевой итерации.",
    "Parent task must belong to the same iteration.": "Родительская задача должна относиться к той же итерации.",
    "Parent task must belong to the target iteration.": "Родительская задача должна относиться к целевой итерации.",
    "Parent task project must match the scoped iteration project.": "Проект родительской задачи должен совпадать с проектом scoped iteration.",
    "Subtask project must match parent task project.": "Проект подзадачи должен совпадать с проектом родительской задачи.",
    "System saved views are read-only": "Системные сохраненные представления доступны только для чтения",
    "Task cannot be moved under itself or its descendants.": "Задачу нельзя переместить внутрь самой себя или ее дочерних задач.",
    "Task dependencies must belong to the same iteration.": "Зависимости задачи должны относиться к той же итерации.",
    "Task dependencies must belong to the selected iteration": "Зависимости задачи должны относиться к выбранной итерации",
    "Task has no children to unmerge": "У задачи нет дочерних задач для разъединения",
    "Task is already at target status": "Задача уже находится в целевом статусе",
    "Task milestone requires a project.": "Веха задачи требует project.",
    "Task milestone must belong to the scoped iteration project.": "Веха задачи должна относиться к проекту scoped iteration.",
    "Task milestone must belong to the target iteration project.": "Веха задачи должна относиться к проекту целевой итерации.",
    "Task milestone must belong to the task project.": "Веха задачи должна относиться к проекту задачи.",
    "Task move would leave dependencies crossing iterations.": "Перемещение задачи оставит зависимости между разными итерациями.",
    "Task project must match the scoped iteration project.": "Проект задачи должен совпадать с проектом scoped iteration.",
    "Task status does not match rule from_status": "Статус задачи не совпадает с from_status правила",
    "Tasks in a scoped iteration must match the iteration project.": "Задачи в scoped iteration должны совпадать с проектом итерации.",
    "Template must be an active task template": "Шаблон должен быть активным шаблоном задачи",
    "Triage conversion into an unscoped iteration requires an explicit project_id or null project_id.": "Конвертация Triage в unscoped iteration требует явный project_id или null project_id.",
    "Triage item has already been converted": "Элемент Triage уже был конвертирован",
    "Use the task status transition endpoint to change status.": "Используйте endpoint перехода статуса задачи для изменения status.",
    "entity_type is required": "entity_type обязателен",
    "event_type must use dot notation": "event_type должен использовать dot notation",
    "label slug already exists": "slug метки уже существует",
    "label group key already exists": "key группы меток уже существует",
    "labels must be a list": "labels должен быть списком",
    "labels must contain at least one non-empty label": "labels должен содержать хотя бы одну непустую метку",
    "priority must be between 1 and 10": "priority должен быть от 1 до 10",
    "set_flags requires is_optional or is_deferred": "set_flags требует is_optional или is_deferred",
    "snoozed_until must be in the future": "snoozed_until должен быть в будущем",
    "status is required": "status обязателен",
    "task_ids must not contain duplicates": "task_ids не должен содержать дубликаты",
    "view_type must be one of tasks, projects, or triage": "view_type должен быть одним из tasks, projects или triage",
}


def entity_not_found_message(entity: str, entity_id: Any, language: LanguageCode = "en") -> str:
    """Return the existing `<entity> with id <id> not found` shape localized."""
    en_label, ru_label, ru_suffix = _RESOURCE_LABELS.get(entity, (entity, entity, "не найдено"))
    return localized(
        language,
        f"{en_label} with id {entity_id} not found",
        f"{ru_label} с id {entity_id} {ru_suffix}",
    )


def scoped_entity_not_found_message(
    entity: str,
    entity_id: Any,
    scope: str,
    scope_id: Any,
    language: LanguageCode = "en",
) -> str:
    """Return a localized `not found for <scope>` detail while preserving IDs."""
    en_label, ru_label, ru_suffix = _RESOURCE_LABELS.get(entity, (entity, entity, "не найдено"))
    scope_en, scope_ru, _ = _RESOURCE_LABELS.get(scope, (scope, scope, ""))
    return localized(
        language,
        f"{en_label} with id {entity_id} not found for {scope_en.lower()} {scope_id}",
        f"{ru_label} с id {entity_id} {ru_suffix} для {scope_ru.lower()} {scope_id}",
    )


def entity_deleted_message(entity: str, entity_id: Any, language: LanguageCode = "en") -> str:
    """Return a localized deletion success message without changing response shape."""
    en_label, ru_label, ru_suffix = _DELETED_LABELS.get(entity, (entity, entity, "удален"))
    return localized(
        language,
        f"{en_label} {entity_id} deleted",
        f"{ru_label} {entity_id} {ru_suffix}",
    )


def backend_error_message(message: str, language: LanguageCode = "en") -> str:
    """Localize common backend-generated detail strings while preserving tokens and IDs."""
    if normalize_language(language) != "ru":
        return message

    if message in _EXACT_BACKEND_MESSAGES:
        return _EXACT_BACKEND_MESSAGES[message]

    lowered = message.lower()
    if lowered in _EXACT_BACKEND_MESSAGES:
        return _EXACT_BACKEND_MESSAGES[lowered]

    match = re.fullmatch(r"(.+) with id ([^ ]+) not found", message)
    if match:
        label, entity_id = match.groups()
        entity = label.strip().lower().replace(" ", "_")
        return entity_not_found_message(entity, entity_id, language)

    match = re.fullmatch(r"(.+) with id ([^ ]+) not found for (.+) ([^ ]+)", message)
    if match:
        label, entity_id, scope_label, scope_id = match.groups()
        entity = label.strip().lower().replace(" ", "_")
        scope = scope_label.strip().lower().replace(" ", "_")
        return scoped_entity_not_found_message(entity, entity_id, scope, scope_id, language)

    match = re.fullmatch(r"(.+) ([^ ]+) deleted", message)
    if match:
        label, entity_id = match.groups()
        entity = label.strip().lower().replace(" ", "_")
        return entity_deleted_message(entity, entity_id, language)

    match = re.fullmatch(r"Unsupported webhook event domain: (.+)", message)
    if match:
        return f"Неподдерживаемый домен webhook event: {match.group(1)}"

    match = re.fullmatch(r"Unsupported webhook event: (.+)", message)
    if match:
        return f"Неподдерживаемый webhook event: {match.group(1)}"

    match = re.fullmatch(r"Unsupported delivery status: (.+)", message)
    if match:
        return f"Неподдерживаемый статус доставки: {match.group(1)}"

    match = re.fullmatch(r"Unsupported bulk action: (.+)", message)
    if match:
        return f"Неподдерживаемое bulk action: {match.group(1)}"

    match = re.fullmatch(r"Header (.+) is managed by the webhook service", message)
    if match:
        return f"Заголовок {match.group(1)} управляется сервисом webhook"

    match = re.fullmatch(r"Duplicate task IDs are not allowed: (.+)", message)
    if match:
        return f"Дублирующиеся task IDs не разрешены: {match.group(1)}"

    match = re.fullmatch(r"Task IDs not found: (.+)", message)
    if match:
        return f"Task IDs не найдены: {match.group(1)}"

    match = re.fullmatch(r"Task IDs must belong to project ([^:]+): (.+)", message)
    if match:
        return f"Task IDs должны относиться к проекту {match.group(1)}: {match.group(2)}"

    match = re.fullmatch(r"Task dependency not found: (.+)", message)
    if match:
        return f"Зависимость задачи не найдена: {match.group(1)}"

    match = re.fullmatch(r"Dependency not found: Task (.+) -> Task (.+)", message)
    if match:
        return f"Зависимость не найдена: Task {match.group(1)} -> Task {match.group(2)}"

    match = re.fullmatch(r"status must be one of (.+)", message)
    if match:
        return f"status должен быть одним из {match.group(1)}"

    match = re.fullmatch(r"statuses must contain only (.+)", message)
    if match:
        return f"statuses должен содержать только {match.group(1)}"

    match = re.fullmatch(r"Team member with id ([^ ]+) is linked to profile ([^,]+), not (.+)", message)
    if match:
        return f"Участник команды с id {match.group(1)} связан с профилем {match.group(2)}, а не {match.group(3)}"

    match = re.fullmatch(r"Use triage action endpoints to update: (.+)", message)
    if match:
        return f"Используйте endpoints действий Triage для изменения: {match.group(1)}"

    match = re.fullmatch(r"(.+) must be a JSON object", message)
    if match:
        return f"{match.group(1)} должен быть JSON-объектом"

    match = re.fullmatch(r"(.+) must be an integer or null", message)
    if match:
        return f"{match.group(1)} должен быть целым числом или null"

    match = re.fullmatch(r"(.+) must be an integer", message)
    if match:
        return f"{match.group(1)} должен быть целым числом"

    match = re.fullmatch(r"(.+) must be at least (.+)", message)
    if match:
        return f"{match.group(1)} должен быть не меньше {match.group(2)}"

    match = re.fullmatch(r"(.+) must be at most (.+)", message)
    if match:
        return f"{match.group(1)} должен быть не больше {match.group(2)}"

    match = re.fullmatch(r"(.+) must be a boolean or null", message)
    if match:
        return f"{match.group(1)} должен быть boolean или null"

    match = re.fullmatch(r"(.+) must be a boolean", message)
    if match:
        return f"{match.group(1)} должен быть boolean"

    match = re.fullmatch(r"(.+) must be a string", message)
    if match:
        return f"{match.group(1)} должен быть строкой"

    match = re.fullmatch(r"(.+) must be one of (.+), or empty", message)
    if match:
        return f"{match.group(1)} должен быть одним из {match.group(2)} или пустым"

    match = re.fullmatch(r"(.+) must be one of (.+)", message)
    if match:
        return f"{match.group(1)} должен быть одним из {match.group(2)}"

    match = re.fullmatch(r"(.+) must be a YYYY-MM-DD string or empty", message)
    if match:
        return f"{match.group(1)} должен быть строкой YYYY-MM-DD или пустым"

    match = re.fullmatch(r"(.+) must be a list of strings", message)
    if match:
        return f"{match.group(1)} должен быть списком строк"

    match = re.fullmatch(r"(.+) is required", message)
    if match:
        return f"{match.group(1)} обязателен"

    return message


async def resolve_runtime_ui_language(db: Any = None, default: LanguageCode | None = None) -> LanguageCode:
    """Resolve the runtime UI language from DB-backed settings, then environment/default."""
    fallback = normalize_language(default)
    if db is not None:
        try:
            from app.services.system_settings_service import RuntimeSettingsService

            settings = await RuntimeSettingsService(db).get_app_settings()
            return normalize_language(getattr(settings, "app_ui_language", None), default=fallback)
        except Exception:
            # Runtime settings are optional; environment/default language remains safe.
            logger.warning(
                "Unable to resolve DB-backed runtime UI language; using fallback",
                exc_info=True,
            )
    try:
        from app.config import get_settings

        return normalize_language(getattr(get_settings(), "app_ui_language", None), default=fallback)
    except Exception:
        # Configuration access is a process boundary; the explicit fallback is safe.
        logger.warning(
            "Unable to resolve environment-backed UI language; using fallback",
            exc_info=True,
        )
        return fallback


_TASK_STATUS_LABELS: dict[LanguageCode, dict[str, str]] = {
    "en": {
        "planned": "Planned",
        "active": "Active",
        "resolved": "Resolved",
        "closed": "Closed",
        "postponed": "Postponed",
    },
    "ru": {
        "planned": "Запланировано",
        "active": "Активно",
        "resolved": "Решено",
        "closed": "Закрыто",
        "postponed": "Отложено",
    },
}


def task_status_label(status: str, language: LanguageCode = "en") -> str:
    """Return a user-facing label for a task status while preserving unknown enum values."""
    language = normalize_language(language)
    return _TASK_STATUS_LABELS[language].get(str(status), str(status))


def invalid_status_transition_message(old_status: str, new_status: str, language: LanguageCode = "en") -> str:
    """Return the existing status-transition validation detail shape in the UI language."""
    return localized(
        language,
        f"Invalid status transition from '{old_status}' to '{new_status}'",
        f"Недопустимый переход статуса с '{old_status}' на '{new_status}'",
    )


def closed_iteration_schedule_message(language: LanguageCode = "en") -> str:
    """The refusal of a start in a closed iteration, where nothing can be scheduled any more."""
    reason_en = _schedule_blocker_text({"code": "iteration_closed"}, "en")
    reason_ru = _schedule_blocker_text({"code": "iteration_closed"}, "ru")
    return localized(
        language,
        f"Task cannot be transitioned until execution dates are scheduled. Auto-Schedule is currently refused: {reason_en}",
        f"Задача не может быть переведена пока не спланированы сроки исполнения. Auto-Schedule сейчас отклоняется: {reason_ru}",
    )


def closed_iteration_next_step(language: LanguageCode = "en") -> str:
    """What to do about an unscheduled prerequisite that sits in a closed iteration."""
    return localized(
        language,
        "Its iteration is closed. Schedule this work in an open iteration, or remove the dependency on this task.",
        "Её итерация закрыта. Запланируйте эту работу в открытой итерации или уберите зависимость от этой задачи.",
    )


def backlog_schedule_message(language: LanguageCode = "en", *, refused: bool, may_edit: bool) -> str:
    """What to do about work that is in no iteration; ``refused`` leads with why the start did not happen."""
    if may_edit:
        step = localized(
            language,
            "Add it to an iteration, then have that iteration's schedule calculated and applied (Plan, Schedule).",
            "Добавьте её в итерацию; затем нужно рассчитать и применить расписание этой итерации "
            "(страница «План», раздел «Расписание»).",
        )
    else:
        step = localized(
            language,
            "Ask someone who can edit the task's project to add it to an iteration, then have that iteration's "
            "schedule calculated and applied.",
            "Попросите того, кто может редактировать проект задачи, добавить её в итерацию; затем нужно рассчитать "
            "и применить расписание этой итерации.",
        )
    if not refused:
        return step
    lead = localized(
        language,
        "Not started: this task is in no iteration, so no schedule includes it.",
        "Задача не начата: она не входит ни в одну итерацию, поэтому расписание её не учитывает.",
    )
    return f"{lead} {step}"


def schedule_next_step_message(
    language: LanguageCode = "en", *, refused: bool, may_edit: bool, may_schedule: bool,
    missing_estimate: bool = False, missing_assignee: bool = False, blockers: list[dict] | None = None,
    rebaseline: bool = False,
) -> str:
    """What to do about a task in an open iteration that lacks a scheduled date.

    ``refused`` leads with why the start did not happen. ``may_edit`` is the right to complete the task's
    estimate and assignee, ``may_schedule`` the right to calculate and apply its iteration's schedule.
    ``blockers`` are the findings that keep Plan from applying the schedule now. ``rebaseline`` adds when
    Plan asks for a rebaseline reason; the caller sets it only where that can happen.
    """
    ru = normalize_language(language) == "ru"
    sentences = []
    if refused:
        sentences.append("Задача не начата: у неё нет запланированной даты начала или окончания." if ru
                         else "Not started: this task lacks a scheduled start or end date.")
    if blockers:
        reasons = "; ".join(_schedule_blocker_text(item, "ru" if ru else "en") for item in blockers)
        sentences.append(f"Применить расписание на странице «План» сейчас нельзя: {reasons}" if ru
                         else f"Applying the schedule on Plan is refused now: {reasons}")
        if may_schedule:
            sentences.append("Сначала устраните это." if ru else "Resolve this first.")
    if may_edit and (missing_estimate or missing_assignee):
        after_resolving = bool(blockers) and may_schedule
        opening = ("Также" if after_resolving else "Сначала") if ru else ("Also" if after_resolving else "First")
        if missing_estimate and missing_assignee:
            sentences.append(
                f"{opening} укажите положительную оценку трудозатрат и назначьте исполнителя из строк мощности этой "
                "итерации: без этого расписание не назначит дат." if ru else
                f"{opening} give it a positive effort estimate and assign it to a capacity row in its iteration; "
                "without both the schedule sets no dates.")
        elif missing_estimate:
            sentences.append(
                f"{opening} укажите положительную оценку трудозатрат: без неё расписание не назначит дат." if ru else
                f"{opening} give it a positive effort estimate; without one the schedule sets no dates.")
        else:
            sentences.append(
                f"{opening} назначьте исполнителя из строк мощности этой итерации: без него расписание не назначит дат."
                if ru else
                f"{opening} assign it to a capacity row in its iteration; without that the schedule sets no dates.")
    if may_schedule:
        sentences.append(
            "Рассчитайте расписание итерации этой задачи, проверьте показанные даты или причины их отсутствия и "
            "примените его (страница «План», раздел «Расписание»)." if ru else
            "Calculate the schedule of the task's iteration, check the dates or reasons it shows, then apply it "
            "(Plan, Schedule).")
    else:
        steps = []
        if not may_edit and missing_estimate:
            steps.append("указать положительную оценку трудозатрат" if ru else "add a positive effort estimate")
        if not may_edit and missing_assignee:
            steps.append("назначить исполнителя из строк мощности этой итерации" if ru
                         else "assign it to a capacity row in that iteration")
        if blockers:
            steps.append("устранить это" if ru else "resolve this")
        if steps:
            joined = steps[-1] if len(steps) == 1 else \
                f"{', '.join(steps[:-1])} {'и' if ru else 'and'} {steps[-1]}"
            sentences.append(
                "Попросите того, кто может редактировать все проекты в итерации этой задачи, "
                f"{joined}, а затем рассчитать и применить расписание итерации." if ru else
                "Ask someone who can edit every project in the task's iteration to "
                f"{joined}, then calculate and apply the iteration's schedule.")
        else:
            sentences.append(
                "Попросите того, кто может редактировать все проекты в итерации этой задачи, рассчитать и применить "
                "расписание итерации." if ru else
                "Ask someone who can edit every project in the task's iteration to calculate and apply the "
                "iteration's schedule.")
    if rebaseline:
        sentences.append(
            "Если новые даты добавят на какой-то день обязательства сверх мощности исполнителя, «План» попросит "
            "причину пересмотра базового плана. С ней зафиксированные задачи этой итерации получат новые даты. "
            "Мощности она не добавляет, поэтому применение всё равно могут отклонить." if ru else
            "If the new dates add commitments beyond someone's capacity on a day, Plan asks for a rebaseline reason. "
            "It lets this iteration's committed tasks take their new dates. It adds no capacity, so applying can "
            "still be refused.")
    return " ".join(sentences)


_SCHEDULE_BLOCKER_TEXT = {
    "iteration_closed": ("the iteration is closed.", "итерация закрыта."),
    "calendar_outside_year": ("an annual calendar is missing for a year of the iteration.",
                              "для года итерации не выбран годовой календарь."),
    "calendar_reconciliation_required": ("a person calendar covering the plan is missing.",
                                         "не выбран календарь человека, покрывающий план."),
    "capacity_profile_required": ("an allocation is not linked to a durable profile.",
                                  "распределение не связано с постоянным профилем."),
    "commitment_calendar_coverage_missing": ("a saved commitment has an unknown distribution.",
                                             "у сохранённого обязательства неизвестно распределение."),
}


# What 100% stands for in a supplier quota issue's amounts. Subscription quota is measured as a percentage of
# one weekly window (a multi-week figure such as 250% is two and a half weekly windows); API quota is money.
QUOTA_PERCENT_BASE_WEEKLY_WINDOW = "weekly_window"


def supplier_quota_issue_params(issue: dict) -> tuple[str, dict]:
    """The message key of a supplier quota finding and the values its text is built from.

    The values are raw (numbers unformatted, times in ISO 8601) so that each reader formats them in its own
    language. ``percent_base`` names what 100% of ``planned_units`` and ``available_units`` stands for;
    ``planned_percent`` is the planned amount as a percentage of ``available_units``.
    """
    code = issue.get("code")
    params: dict[str, Any] = {
        "supplier": issue.get("account_name") or issue.get("account_key") or "",
        "quota_unit": issue.get("quota_unit"),
        "percent_base": issue.get("percent_base"),
    }
    if issue.get("currency"):
        params["currency"] = issue["currency"]
    if code == "supplier_quota_overcommitted" and issue.get("catalog_key") is not None:
        params.update(model=issue["catalog_key"], planned_hours=issue.get("planned_hours"),
                      available_hours=issue.get("available_hours"), planned_units=issue.get("planned_units"),
                      available_units=issue.get("available_units"),
                      target_percent=issue.get("target_percent"),
                      utilization_percent=issue.get("utilization_percent"))
        return "supplier_quota_overcommitted", params
    if code in ("supplier_quota_overcommitted", "supplier_quota_shared_overcommit", "supplier_quota_drift"):
        params.update(window=issue.get("window_key"), resets_at=issue.get("instance_resets_at"),
                      planned_units=issue.get("planned_units"), available_units=issue.get("available_units"))
        if code == "supplier_quota_drift":
            params["task_ids"] = [row["task_id"] for row in issue.get("tasks_at_risk") or []]
            return code, params
        params["planned_percent"] = issue.get("planned_percent")
        if code == "supplier_quota_overcommitted":
            return "supplier_quota_overcommitted_account", params
        params.update(iterations=[row["name"] for row in issue.get("iterations") or []],
                      hidden_iteration_count=issue.get("hidden_iteration_count") or 0)
        return code, params
    if code == "supplier_quota_unknown":
        params.update(model=issue.get("catalog_key"), reason=issue.get("reason"))
        return code, params
    return str(code or ""), params


def _quota_number(value) -> str:
    """A quantity to two decimals at most, without trailing zeros."""
    return f"{float(value):.2f}".rstrip("0").rstrip(".")


def _quota_amount(value, params: dict, ru: bool) -> str | None:
    """An amount of quota with its base: a percentage of a weekly window, or money."""
    if value is None:
        return None
    if params.get("quota_unit") == "percent":
        if params.get("percent_base") == QUOTA_PERCENT_BASE_WEEKLY_WINDOW:
            return f"{_quota_number(value)}% недельного окна" if ru else f"{_quota_number(value)}% of a weekly window"
        return f"{_quota_number(value)}%"
    currency = params.get("currency")
    return f"{_quota_number(value)} {currency}" if currency else _quota_number(value)


def _quota_quantities(params: dict, ru: bool) -> str:
    """Planned against available, each with its base; a percentage of what is available when money is hidden."""
    planned = _quota_amount(params.get("planned_units"), params, ru)
    available = _quota_amount(params.get("available_units"), params, ru)
    if planned is not None and available is not None:
        return f"запланировано {planned}, доступно {available}" if ru else f"{planned} planned, {available} available"
    percent = params.get("planned_percent")
    if percent is not None:
        return (f"запланировано {_quota_number(percent)}% доступного в окне" if ru
                else f"{_quota_number(percent)}% of what the window has is planned")
    return ""


def _quota_time(value) -> str:
    """An account time (UTC) for reading: ``2026-12-10 18:00 UTC``."""
    if not value:
        return ""
    try:
        return datetime.fromisoformat(str(value)).strftime("%Y-%m-%d %H:%M UTC")
    except ValueError:
        return str(value)


_QUOTA_UNKNOWN_REASONS = {
    "window_not_applicable": ("no quota window covers this model", "ни одно окно квоты не относится к этой модели"),
    "quota_not_measured": ("the supplier quota has not been measured yet", "квота поставщика ещё не измерена"),
}


_QUOTA_WINDOW_WORDS = {"month": ("month", "месячном"), "weekly": ("weekly", "недельном")}


def _quota_window_label(window: object, ru: bool) -> str:
    """Name a quota window in the sentence's language; a key this table does not know is shown as the key itself."""
    words = _QUOTA_WINDOW_WORDS.get(window) if isinstance(window, str) else None
    if not ru:
        return words[0] if words else str(window)
    # The Russian label is the whole phrase: an adjective for a known window, the quoted key for an unknown one.
    return f"в {words[1]} окне" if words else f"в окне «{window}»"


def supplier_quota_issue_text(issue: dict, language: LanguageCode = "en") -> str:
    """Describe a supplier quota planning finding, naming the supplier, the model and the quantities with their base."""
    ru = normalize_language(language) == "ru"
    key, params = (issue["message_key"], issue["params"]) if "params" in issue and "message_key" in issue \
        else supplier_quota_issue_params(issue)
    account, model = params.get("supplier") or "", params.get("model")
    quantities = _quota_quantities(params, ru)
    if key == "supplier_quota_overcommitted":
        planned_hours = _quota_number(params.get("planned_hours") or 0)
        available_hours = _quota_number(params.get("available_hours") or 0)

        def units(value):
            amount = _quota_amount(value, params, ru)
            return f" ({amount})" if amount else ""

        planned_units, available_units = units(params.get("planned_units")), units(params.get("available_units"))
        if ru:
            return (f"Запланировано больше квоты поставщика {account} для модели {model}: запланировано "
                    f"{planned_hours} ч{planned_units}, доступно {available_hours} ч{available_units} при целевой "
                    "загрузке. Уменьшите работу модели или поднимите цель.")
        return (f"More is planned than supplier {account} allows for model {model}: {planned_hours} h planned"
                f"{planned_units}, {available_hours} h available{available_units} at the target utilization. "
                "Reduce the model's work or raise its target.")
    window, resets = _quota_window_label(params.get("window"), ru), _quota_time(params.get("resets_at"))
    if key == "supplier_quota_overcommitted_account":
        if ru:
            return (f"Модели итерации вместе планируют больше квоты поставщика {account} {window} "
                    f"до {resets}" + (f": {quantities}." if quantities else "."))
        return (f"The iteration's models together plan more than supplier {account} has in its {window} window "
                f"until {resets}" + (f": {quantities}." if quantities else "."))
    if key == "supplier_quota_shared_overcommit":
        names = ", ".join(params.get("iterations") or [])
        hidden = params.get("hidden_iteration_count") or 0
        if ru:
            more = f" и ещё {hidden}" if hidden else ""
            return (f"Открытые итерации ({names}{more}) вместе планируют больше квоты поставщика {account} "
                    f"{window} до {resets}" + (f": {quantities}." if quantities else "."))
        more = f" and {hidden} more" if hidden else ""
        return (f"Open iterations ({names}{more}) together plan more than supplier {account} has in its {window} "
                f"window until {resets}" + (f": {quantities}." if quantities else "."))
    if key == "supplier_quota_drift":
        tasks = ", ".join(f"#{task_id}" for task_id in params.get("task_ids") or [])
        if ru:
            return (f"У поставщика {account} {window} осталось меньше, чем запланировано до сброса {resets}"
                    + (f" ({quantities})" if quantities else "") + f". Под риском задачи: {tasks}.")
        return (f"Supplier {account} has less left in its {window} window than the work planned before it resets "
                f"on {resets}" + (f" ({quantities})" if quantities else "") + f". Tasks at risk: {tasks}.")
    if key == "supplier_quota_unknown":
        reason = _QUOTA_UNKNOWN_REASONS.get(params.get("reason"), (params.get("reason"),) * 2)[1 if ru else 0]
        if ru:
            return (f"Квота поставщика {account} для модели {model} неизвестна ({reason}); "
                    "запланированную работу нельзя сравнить с квотой.")
        return (f"The quota of supplier {account} for model {model} is unknown ({reason}); "
                "planned work cannot be compared with it.")
    return str(issue.get("message") or issue.get("code") or "")


SUPPLIER_QUOTA_ISSUE_CODES = frozenset({
    "supplier_quota_overcommitted", "supplier_quota_shared_overcommit", "supplier_quota_drift",
    "supplier_quota_unknown",
})


def _schedule_blocker_text(issue: dict, language: LanguageCode) -> str:
    """Describe one reason Auto-Schedule is refused in the UI language."""
    ru = language == "ru"
    code = issue.get("code")
    if code in SUPPLIER_QUOTA_ISSUE_CODES:
        return supplier_quota_issue_text(issue, language)
    if code == "shared_capacity_overallocated":
        profile = issue.get("profile_name") or (f"профиль {issue.get('profile_id')}" if ru else f"profile {issue.get('profile_id')}")

        def span(row):
            if row["start_date"] == row["end_date"]:
                return row["start_date"]
            return f"с {row['start_date']} по {row['end_date']}" if ru else f"{row['start_date']} to {row['end_date']}"

        ranges = ", ".join(span(row) for row in issue.get("date_ranges") or [])
        names = ", ".join(row["name"] for row in issue.get("iterations") or [])
        closable = [row["name"] for row in issue.get("iterations") or [] if row.get("closable")]
        finished = ", ".join(closable)
        if ru:
            text = (f"{profile} занят(а) более чем доступно ({ranges}); итерации с общей занятостью: {names}."
                    if names else f"{profile} занят(а) более чем доступно ({ranges}).")
            return f"{text} Вся работа завершена в итерациях: {finished}; закройте их, чтобы освободить ёмкость." if finished else text
        text = (f"{profile} is allocated beyond available capacity on {ranges}; shared by iterations {names}."
                if names else f"{profile} is allocated beyond available capacity on {ranges}.")
        return f"{text} All work is finished in {finished}: close {'it' if len(closable) == 1 else 'them'} to release the capacity." if finished else text
    if code in _SCHEDULE_BLOCKER_TEXT:
        return _SCHEDULE_BLOCKER_TEXT[code][1 if ru else 0]
    return str(issue.get("message") or code or "")


def incomplete_dependency_message(
    dependency_title: str,
    dependency_status: str,
    language: LanguageCode = "en",
) -> str:
    """Return the transition error shown when a dependency blocks activation."""
    return localized(
        language,
        (
            "Cannot change status: dependency "
            f"'{dependency_title}' is not complete (current status: {dependency_status})"
        ),
        (
            "Невозможно сменить статус: зависимость "
            f"'{dependency_title}' не завершена (текущий статус: {dependency_status})"
        ),
    )


def automatic_child_status_reason(language: LanguageCode = "en") -> str:
    """Return the audit reason for automatic parent status updates."""
    return localized(
        language,
        "Automatic transition based on child task statuses",
        "Автоматический переход по статусам дочерних задач",
    )


def notification_status_change_subject(
    task_id: int,
    old_status: str,
    new_status: str,
    language: LanguageCode = "en",
) -> str:
    """Return a localized status-change email subject."""
    old_label = task_status_label(old_status, language)
    new_label = task_status_label(new_status, language)
    return localized(
        language,
        f"[PM] Task #{task_id}: {old_label} → {new_label}",
        f"[PM] Задача #{task_id}: {old_label} → {new_label}",
    )


def notification_status_change_body_html(
    task_title: str,
    task_id: int,
    old_status: str,
    new_status: str,
    cascade_updates: list[dict],
    reason: str | None,
    language: LanguageCode = "en",
) -> str:
    """Return a localized status-change email body."""
    old_label = task_status_label(old_status, language)
    new_label = task_status_label(new_status, language)
    title = escape(task_title)
    escaped_reason = escape(reason) if reason else ""
    if normalize_language(language) == "ru":
        heading = "Изменение статуса задачи"
        task_label = "Задача"
        status_label = "Статус"
        reason_label = "Причина"
        cascade_heading = "⚠️ Каскадное обновление зависимых задач:"
        headers = ("Задача", "Старые даты", "Новые даты")
    else:
        heading = "Task status changed"
        task_label = "Task"
        status_label = "Status"
        reason_label = "Reason"
        cascade_heading = "⚠️ Dependent tasks were updated:"
        headers = ("Task", "Old dates", "New dates")

    body_html = f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>{heading}</h2>
            <p><strong>{task_label}:</strong> {title} (#{task_id})</p>
            <p><strong>{status_label}:</strong> {old_label} → <strong>{new_label}</strong></p>
            {f"<p><strong>{reason_label}:</strong> {escaped_reason}</p>" if escaped_reason else ""}
        """

    if cascade_updates:
        body_html += f"""
            <h3>{cascade_heading}</h3>
            <table border="1" cellpadding="5" style="border-collapse: collapse;">
                <tr>
                    <th>{headers[0]}</th>
                    <th>{headers[1]}</th>
                    <th>{headers[2]}</th>
                </tr>
            """
        for update in cascade_updates:
            body_html += f"""
                <tr>
                    <td>{escape(str(update.get('task_title', 'N/A')))}</td>
                    <td>{escape(str(update.get('old_start_date', '-')))} → {escape(str(update.get('old_end_date', '-')))}</td>
                    <td>{escape(str(update.get('new_start_date', '-')))} → {escape(str(update.get('new_end_date', '-')))}</td>
                </tr>
                """
        body_html += "</table>"

    body_html += """
        </body>
        </html>
        """
    return body_html


def notification_overdue_subject(task_id: int, days_overdue: int, language: LanguageCode = "en") -> str:
    """Return a localized overdue-start email subject."""
    return localized(
        language,
        f"[PM] ⚠️ Task #{task_id} did not start on time ({days_overdue} day(s))",
        f"[PM] ⚠️ Задача #{task_id} не начата вовремя ({days_overdue} дн.)",
    )


def notification_overdue_body_html(
    task_title: str,
    task_id: int,
    planned_start: date,
    days_overdue: int,
    language: LanguageCode = "en",
) -> str:
    """Return a localized overdue-start email body."""
    title = escape(task_title)
    if normalize_language(language) == "ru":
        heading = "⚠️ Задержка старта задачи"
        task_label = "Задача"
        planned_label = "Запланированный старт"
        overdue_label = "Задержка"
        guidance = "Пожалуйста, переведите задачу в статус <strong>Активно</strong> или скорректируйте план."
        day_text = f"{days_overdue} дней"
    else:
        heading = "⚠️ Task start is delayed"
        task_label = "Task"
        planned_label = "Planned start"
        overdue_label = "Delay"
        guidance = "Please move the task to <strong>Active</strong> or adjust the plan."
        day_text = f"{days_overdue} day(s)"

    return f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: #7c3aed;">{heading}</h2>
            <p><strong>{task_label}:</strong> {title} (#{task_id})</p>
            <p><strong>{planned_label}:</strong> {planned_start}</p>
            <p><strong>{overdue_label}:</strong> {day_text}</p>
            <p style="color: #7c3aed;">{guidance}</p>
        </body>
        </html>
        """
