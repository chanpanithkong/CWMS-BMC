"""Working rules of a branch. Every value is a proposal of the SRS (Appendix J and M) that the branch can change on its page."""
from datetime import date, datetime, time, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.auth import Branch
from app.services.common import next_document_number

DEFAULTS: dict[str, Any] = {
    "hold_minutes": 15,             # how long a chosen time stays reserved without confirmation
    "grace_minutes": 20,            # after this a customer who did not come may be marked as missed
    "promise_margin_minutes": 15,   # between the last stage and the promised collection
    "estimate_valid_minutes": 1440,
    "reminder_minutes": 120,        # before the appointment
    "forfeit_deposit": None,        # None = not decided: deposits of missed visits go to a manager (FR-042)
    "incentive_percent": 10,
    "report_valid_hours": 24,
    "photo_retention_days": 180,
}
DEFAULT_HOURS = {"open": "07:30", "close": "18:00", "days": [0, 1, 2, 3, 4, 5, 6]}
CENTS = {"USD": Decimal("0.01"), "KHR": Decimal("1")}


def rule(branch: Branch, name: str) -> Any:
    return (branch.policy or {}).get(name, DEFAULTS[name])


def zone_of(branch: Branch) -> ZoneInfo:
    return ZoneInfo(branch.zone or "Asia/Phnom_Penh")


def local(branch: Branch, at: datetime) -> datetime:
    return at.astimezone(zone_of(branch))


def business_date(branch: Branch, at: datetime) -> date:
    return local(branch, at).date()


def opening(branch: Branch, day: date) -> tuple[datetime, datetime] | None:
    """Opening and closing of one day in UTC, or None when the branch is closed."""
    hours = {**DEFAULT_HOURS, **(branch.hours or {})}
    if day.weekday() not in hours["days"]:
        return None
    zone = zone_of(branch)
    start, end = (datetime.combine(day, time.fromisoformat(hours[k]), zone).astimezone(timezone.utc) for k in ("open", "close"))
    return start, end


def day_range(branch: Branch, first: date, last: date) -> tuple[datetime, datetime]:
    """Local days first..last as a UTC interval with an exclusive end."""
    zone = zone_of(branch)
    return (datetime.combine(first, time.min, zone).astimezone(timezone.utc), datetime.combine(last + timedelta(days=1), time.min, zone).astimezone(timezone.utc))


def cents(value: Any, currency: str = "USD") -> Decimal:
    """USD to cents and KHR to whole riel, half up (SRS 8.2)."""
    return Decimal(str(value)).quantize(CENTS.get(currency, Decimal("0.01")), rounding=ROUND_HALF_UP)


def split(total: Decimal, weights: list[Decimal], currency: str = "USD") -> list[Decimal]:
    """Share an amount in proportion. Left-over cents go to the largest remainders; the order of the lines breaks ties (FR-090)."""
    unit = CENTS.get(currency, Decimal("0.01"))
    whole = sum(weights, Decimal("0"))
    if whole <= 0:
        return [Decimal("0")] * len(weights)
    exact = [total * w / whole for w in weights]
    parts = [(e // unit) * unit for e in exact]
    left = int(((total - sum(parts, Decimal("0"))) / unit).to_integral_value(rounding=ROUND_HALF_UP))
    for i in sorted(range(len(weights)), key=lambda n: (-(exact[n] - parts[n]), n))[:left]:
        parts[i] += unit
    return parts


async def branch_number(db: AsyncSession, branch: Branch, kind: str, at: datetime) -> str:
    """Appendix G: an own sequence per branch and year, PP01-INV-2026-000017."""
    year = local(branch, at).year
    raw = await next_document_number(db, f"{branch.code}-{kind}-{year}", with_year=False, pad=6)
    return raw
