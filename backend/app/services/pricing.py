"""Prices are computed here and nowhere else: never in the browser, never typed by hand (FR-021 to 024, FR-049, FR-088)."""
from datetime import datetime
from decimal import Decimal
from typing import Any, Optional
import uuid

from pydantic import Field, model_validator
from sqlalchemy import select

from app.core.context import Ctx, in_window
from app.core.exceptions import conflict, not_found, unprocessable
from app.models.auth import Branch
from app.models.catalogue import Package, PriceRate, Promotion, Service
from app.services.policy import cents, split
from app.services.resource import Body


class Item(Body):
    package_id: Optional[uuid.UUID] = None
    service_id: Optional[uuid.UUID] = None

    @model_validator(mode="after")
    def _one(self):
        if (self.package_id is None) == (self.service_id is None):
            raise ValueError("Choose a package or a service")
        return self


Items = Field(..., min_length=1, max_length=20)


def service_copy(s: Service) -> dict[str, Any]:
    """What a booking or an estimate remembers of a service, so that a later change leaves it alone (FR-017)."""
    return {"service_id": str(s.id), "code": s.code, "name_en": s.name_en, "name_km": s.name_km, "revision": s.revision, "duration_min": s.duration_min,
            "bay_type": s.bay_type, "cleanup_min": s.cleanup_min, "wait_min": s.wait_min, "equipment_kind": s.equipment_kind,
            "premium_review": s.premium_review, "checklist": s.checklist}


async def make_scope(ctx: Ctx, items: list[Item], class_code: str) -> dict[str, Any]:
    """Turn the chosen packages and services into billable items and an ordered list of stages."""
    now, chosen, stages = ctx.now, [], []
    included: set[str] = set()
    for item in sorted(items, key=lambda i: i.package_id is None):  # packages first, they decide what is included
        if item.package_id:
            p = await ctx.db.get(Package, item.package_id)
            if p is None:
                raise not_found("Package")
            if p.status != "published" or p.valid_from > now or (p.valid_to and p.valid_to <= now):
                raise conflict("NOT_FOR_SALE", f"{p.title} is not offered now", f"{p.title} មិនមានលក់នៅពេលនេះទេ")
            if any(c["kind"] == "package" for c in chosen):
                raise unprocessable("ONE_PACKAGE", "Choose one package and add single services to it")
            chosen.append({"kind": "package", "id": str(p.id), "code": p.code, "name_en": p.title, "name_km": p.title_km or p.title, "revision": p.revision})
            for part in p.contents:
                s = await ctx.db.get(Service, uuid.UUID(part["service_id"]))
                stages.append(service_copy(s))
                included.add(part["service_id"])
        else:
            s = await ctx.db.get(Service, item.service_id)
            if s is None:
                raise not_found("Service")
            if s.status != "published":  # FR-018
                raise conflict("NOT_FOR_SALE", f"{s.name_en} is not offered now", f"{s.name_km} មិនមានលក់នៅពេលនេះទេ")
            if str(s.id) in included:  # FR-020: it is part of the package already
                continue
            included.add(str(s.id))
            chosen.append({"kind": "service", "id": str(s.id), "code": s.code, "name_en": s.name_en, "name_km": s.name_km, "revision": s.revision})
            stages.append(service_copy(s))
    return {"class_code": class_code, "items": chosen, "stages": stages}


async def find_rate(ctx: Ctx, branch: Branch, class_code: str, kind: str, item_id: str, at: datetime) -> PriceRate:
    """BR-CAT-03: exactly one price for the vehicle class, the branch and the moment."""
    subject = PriceRate.package_id if kind == "package" else PriceRate.service_id
    rates = await ctx.all(select(PriceRate).where(PriceRate.branch_id == branch.id, PriceRate.class_code == class_code, PriceRate.status == "published",
                                                  subject == uuid.UUID(item_id), in_window(PriceRate.starts_at, PriceRate.ends_at, at)))
    if len(rates) != 1:
        raise unprocessable("NO_PRICE" if not rates else "RATE_OVERLAP", f"There is no single price for this service, vehicle class {class_code} and branch {branch.code}",
                            f"មិនមានតម្លៃតែមួយសម្រាប់សេវានេះ ប្រភេទរថយន្ត {class_code} និងសាខា {branch.code} ទេ")
    return rates[0]


async def price_scope(ctx: Ctx, branch: Branch, scope: dict[str, Any], promotion_codes: list[str], at: datetime) -> dict[str, Any]:
    lines, currency = [], None
    for n, item in enumerate(scope["items"], start=1):
        rate = await find_rate(ctx, branch, scope["class_code"], item["kind"], item["id"], at)
        if currency not in (None, rate.currency):
            raise unprocessable("MIXED_CURRENCY", "The prices of these services are in different currencies")
        currency = rate.currency
        lines.append({"line_id": f"{n}-{item['kind']}-{item['id']}", **item, "gross": cents(rate.price, currency), "discount": Decimal("0"), "tax_rate": rate.tax_rate,
                      "rate_id": str(rate.id)})
    used = await _discount(ctx, lines, promotion_codes, currency or branch.currency, at)
    return totals(lines, currency or branch.currency) | {"promotions": used}


async def _discount(ctx: Ctx, lines: list[dict[str, Any]], codes: list[str], currency: str, at: datetime) -> list[str]:
    wanted = list(dict.fromkeys(c.strip().upper() for c in codes if c.strip()))
    if not wanted:
        return []
    offers = {p.code: p for p in await ctx.all(select(Promotion).where(Promotion.code.in_(wanted)))}
    taken: dict[str, list[Promotion]] = {}
    for code in wanted:
        p = offers.get(code)
        if p is None or p.status != "active" or not p.starts_at <= at < p.ends_at:
            raise unprocessable("PROMOTION_INVALID", f"The promotion {code} is not active", f"ការផ្តល់ជូន {code} មិនសកម្មទេ")
        services, packages = p.eligible.get("service_ids") or [], p.eligible.get("package_ids") or []
        eligible = [x for x in lines if not (services or packages) or x["id"] in (packages if x["kind"] == "package" else services)]
        for x in eligible:
            earlier = taken.setdefault(x["line_id"], [])
            if earlier and (not p.stackable or any(not e.stackable for e in earlier)):  # FR-024
                raise unprocessable("PROMOTION_CONFLICT", f"{earlier[0].code} and {code} cannot be used together", f"{earlier[0].code} និង {code} មិនអាចប្រើរួមគ្នាបានទេ")
            earlier.append(p)
        rest = [x["gross"] - x["discount"] for x in eligible]
        amount = cents(sum(rest, Decimal("0")) * p.percent / 100, currency)
        if p.maximum > 0:
            amount = min(amount, cents(p.maximum, currency))
        for x, part in zip(eligible, split(amount, rest, currency)):
            x["discount"] += part
    return wanted


def totals(lines: list[dict[str, Any]], currency: str) -> dict[str, Any]:
    """Net, tax and total per line, then their sums, so the lines always add up to the document (FR-091)."""
    for x in lines:
        x["net"] = Decimal(str(x["gross"])) - Decimal(str(x["discount"]))
        x["tax"] = cents(x["net"] * Decimal(str(x["tax_rate"])) / 100, currency)
        x["total"] = x["net"] + x["tax"]
    add = lambda k: sum((Decimal(str(x[k])) for x in lines), Decimal("0"))  # noqa: E731
    return {"currency": currency, "lines": lines, "gross": add("gross"), "discount": add("discount"), "tax": add("tax"), "total": add("total")}


def stored(lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Money inside JSON is text: a float would lose cents."""
    return [{k: str(v) if isinstance(v, Decimal) else v for k, v in x.items()} for x in lines]


def loaded(lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{k: Decimal(v) if k in ("gross", "discount", "tax", "net", "total", "tax_rate") else v for k, v in x.items()} for x in lines]
