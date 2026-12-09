"""Cross-dialect SQL expressions for the supported SQLite/PostgreSQL window."""

from __future__ import annotations

import unicodedata
from typing import Any

from sqlalchemy import JSON, Boolean, func
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.sql.expression import Cast, FunctionElement


def normalize_text(value: str) -> str:
    """Normalize user search input without database-collation assumptions."""

    return unicodedata.normalize("NFKC", value).strip()


def _escaped_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def portable_contains(column: Any, value: str) -> Any:
    """Return the frozen portable substring contract.

    ASCII input is case-insensitive. Non-ASCII input is NFKC-normalized and
    exact-case/code-point matched. This deliberately avoids pretending that
    SQLite's built-in LOWER and a PostgreSQL locale have equivalent Unicode
    case-folding behavior.
    """

    normalized = normalize_text(value)
    if normalized.isascii():
        return func.lower(column).like(
            f"%{_escaped_like(normalized.lower())}%",
            escape="\\",
        )
    return column.like(f"%{_escaped_like(normalized)}%", escape="\\")


def portable_case_insensitive_equal(column: Any, value: str) -> Any:
    """Match ASCII identifiers case-insensitively and Unicode identifiers exactly."""

    normalized = normalize_text(value)
    if normalized.isascii():
        return func.lower(column) == normalized.lower()
    return column == normalized


class _JSONDocument(Cast):
    """PostgreSQL JSON operators require a cast for text-backed event payloads."""
    inherit_cache = True


@compiles(_JSONDocument, "sqlite")
def _sqlite_json_document(element, compiler, **kwargs):
    # SQLite JSON_EXTRACT reads the text directly; CAST AS JSON is numeric affinity.
    return compiler.process(element.clause, **kwargs)


def json_text_field(column, *path, integer=False):
    """Extract a scalar from an event with the database's native JSON operators."""
    value = _JSONDocument(column, JSON)
    for key in path:
        value = value[key]
    return value.as_integer() if integer else value.as_string()


class json_array_has_text(FunctionElement):
    """True when a JSON array column holds at least one element that is not blank.

    Blank means empty after trimming spaces, tabs and line breaks. A value that is not an array
    counts as holding nothing.
    """
    type = Boolean()
    name = "json_array_has_text"
    inherit_cache = True


_BLANK_CHARS = "' ' || {fn}(9) || {fn}(10) || {fn}(11) || {fn}(12) || {fn}(13)"


@compiles(json_array_has_text, "sqlite")
def _sqlite_json_array_has_text(element, compiler, **kwargs):
    column = compiler.process(element.clauses, **kwargs)
    return (
        "EXISTS (SELECT 1 FROM json_each(CASE WHEN json_type({column}) = 'array' THEN {column} ELSE '[]' END)"
        " AS json_element WHERE trim(CAST(json_element.value AS TEXT), {blank}) <> '')"
    ).format(column=column, blank=_BLANK_CHARS.format(fn="char"))


@compiles(json_array_has_text, "postgresql")
def _postgresql_json_array_has_text(element, compiler, **kwargs):
    column = "CAST({} AS JSONB)".format(compiler.process(element.clauses, **kwargs))
    return (
        "EXISTS (SELECT 1 FROM jsonb_array_elements_text(CASE WHEN jsonb_typeof({column}) = 'array'"
        " THEN {column} ELSE CAST('[]' AS JSONB) END) AS json_element(value)"
        " WHERE btrim(json_element.value, {blank}) <> '')"
    ).format(column=column, blank=_BLANK_CHARS.format(fn="chr"))


class json_array_contains_text(FunctionElement):
    """True when a JSON array column holds an element equal to the given text, compared exactly.

    A value that is not an array holds nothing. Usage: ``json_array_contains_text(column, "defect")``.
    """
    type = Boolean()
    name = "json_array_contains_text"
    inherit_cache = True


def _array_and_text(element, compiler, **kwargs):
    column, text = list(element.clauses)
    return compiler.process(column, **kwargs), compiler.process(text, **kwargs)


@compiles(json_array_contains_text, "sqlite")
def _sqlite_json_array_contains_text(element, compiler, **kwargs):
    column, text = _array_and_text(element, compiler, **kwargs)
    return (
        "EXISTS (SELECT 1 FROM json_each(CASE WHEN json_type({column}) = 'array' THEN {column} ELSE '[]' END)"
        " AS json_element WHERE json_element.type = 'text' AND json_element.value = {text})"
    ).format(column=column, text=text)


@compiles(json_array_contains_text, "postgresql")
def _postgresql_json_array_contains_text(element, compiler, **kwargs):
    column, text = _array_and_text(element, compiler, **kwargs)
    column = "CAST({} AS JSONB)".format(column)
    return (
        "(jsonb_typeof({column}) = 'array' AND {column} @> jsonb_build_array(CAST({text} AS TEXT)))"
    ).format(column=column, text=text)
