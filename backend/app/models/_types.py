"""Short names for the column types of SRS section 10.2, so the models read like the data dictionary."""
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
import uuid

from sqlalchemy import Boolean, Date, ForeignKey, Integer, Numeric, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import JSONType, UTCDateTime, utc_now

Money = Numeric(18, 4)
Rate = Numeric(18, 8)
Quantity = Numeric(18, 6)


def ref(table: str, null: bool = False, ondelete: str = "RESTRICT"):
    return mapped_column(Uuid(as_uuid=True), ForeignKey(f"{table}.id", ondelete=ondelete), nullable=null, index=True)


def text(length: int | None = None, null: bool = False, **kw: Any):
    return mapped_column(String(length) if length else Text, nullable=null, **kw)


def instant(null: bool = False, **kw: Any):
    return mapped_column(UTCDateTime, nullable=null, index=True, **kw)


def money(null: bool = False, default: Any = Decimal("0")):
    return mapped_column(Money, nullable=null, default=None if null else default)


def json_(default: Any = dict):
    return mapped_column(JSONType, nullable=False, default=default)


def flag(default: bool = False):
    return mapped_column(Boolean, nullable=False, default=default)


def number(default: int | None = None, null: bool = False):
    return mapped_column(Integer, nullable=null, default=default)


__all__ = ["Any", "Boolean", "Date", "Decimal", "Mapped", "Money", "Optional", "Quantity", "Rate", "date", "datetime", "flag", "instant", "json_",
           "mapped_column", "money", "number", "ref", "text", "utc_now", "uuid"]
