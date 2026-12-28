"""One implementation of what all SRS resources have in common.

List (paged, filtered, sorted, limited to the branches of the person), detail, history, and commands that
  * check the permission and the branch,
  * need an Idempotency-Key and give the same answer when the request is repeated (SRS 15.1),
  * write audit records and commit once.
A router file then contains only the rules of its module.
"""
from collections.abc import Awaitable, Callable, Sequence
from datetime import date, datetime
from decimal import Decimal
import hashlib
import inspect
import json
from typing import Any, Optional
import uuid

from fastapi import APIRouter, Depends, Header, Query
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Select, or_, select
from sqlalchemy.exc import IntegrityError

from app.core.context import Ctx, need
from app.core.exceptions import AppException, conflict, unprocessable
from app.models.auth import AuditLog, Branch, User
from app.models.catalogue import Package, Service
from app.models.crm import Custodian, Customer, Vehicle
from app.models.custody import Check, Estimate, Inspection, KeyEvent
from app.models.finance import Credit, Invoice, InvoiceLine, Payment, Refund, Shift
from app.models.fleet import Authorization, FleetAccount, FleetUnit, Statement
from app.models.memberships import Membership, Plan, Point, Redemption
from app.models.operations import Bay, Booking, Equipment, Job, Stage, Ticket
from app.models.people import Assignment, Incentive, Roster
from app.models.platform import OperationKey, Terminal
from app.models.stock import Product, Receipt
from app.schemas.common import ok
from app.services.common import in_parts, paginate


class Body(BaseModel):
    """Base of all request bodies: unknown fields are refused, so a typing error is not silently ignored."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Version(Body):
    row_version: Optional[int] = None


class Reason(Version):
    reason: str = Field(..., min_length=3, max_length=300)


class Edit(Body):
    row_version: int


# ---------------------------------------------------------------------------- readable names for references
def vehicle_name(v: Vehicle) -> str:
    plate = v.plate or v.temporary_ref or ""
    return f"{plate} · {v.colour} {v.make}{f' {v.model}' if v.model else ''}"


NAMES: dict[str, tuple[type, Callable[[Any], str]]] = {
    "branches": (Branch, lambda b: b.code),
    "users": (User, lambda u: u.full_name_en),
    "customers": (Customer, lambda c: c.name),
    "vehicles": (Vehicle, vehicle_name),
    "custodians": (Custodian, lambda c: c.authority),
    "services": (Service, lambda s: s.name_en),
    "packages": (Package, lambda p: p.title),
    "bays": (Bay, lambda b: b.code),
    "equipment": (Equipment, lambda e: f"{e.asset_tag} · {e.kind}"),
    "products": (Product, lambda p: p.label),
    "terminals": (Terminal, lambda t: t.device_ref),
    "tickets": (Ticket, lambda t: t.token),
    "inspections": (Inspection, lambda i: i.doc_no),
    "stages": (Stage, lambda s: f"{s.snapshot.get('name_en', '')} · {s.doc_no}"),
    "checks": (Check, lambda c: c.checked_at.strftime("%Y-%m-%d %H:%M")),
    "lines": (InvoiceLine, lambda x: x.description),
    "rosters": (Roster, lambda r: r.starts_at.strftime("%Y-%m-%d")),
    "assignments": (Assignment, lambda a: f"{a.share.normalize():f}%"),
    "key_events": (KeyEvent, lambda k: k.tag),
    "receipts": (Receipt, lambda r: r.batch),
    "plans": (Plan, lambda p: f"{p.code} v{p.revision} · {p.name}"),
    "accounts": (FleetAccount, lambda a: a.name),
    "fleet_units": (FleetUnit, lambda u: u.cost_centre),
    "authorizations": (Authorization, lambda a: a.reference),
    "points": (Point, lambda p: f"{p.delta:+d} pts"),
    **{m.__tablename__: (m, lambda d: d.doc_no or "—") for m in (Booking, Job, Estimate, Invoice, Payment, Refund, Credit, Shift, Incentive, Membership, Redemption, Statement)},
}


def plain(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, uuid.UUID):
        return str(value)
    return value


def dump(row: Any, hide: Sequence[str] = ()) -> dict[str, Any]:
    return {c.key: plain(getattr(row, c.key)) for c in row.__mapper__.column_attrs if c.key not in hide}


async def name_references(ctx: Ctx, model: type, rows: list[dict[str, Any]]) -> None:
    """customer_id gets a customer_label beside it, with one query per table."""
    for column in model.__table__.columns:
        for fk in column.foreign_keys:
            table = fk.column.table.name
            ids = {r[column.key] for r in rows if r.get(column.key)}
            if table not in NAMES or not ids:
                continue
            target, label = NAMES[table]
            found: dict[str, Any] = {}
            for part in in_parts([uuid.UUID(i) for i in ids]):
                for x in await ctx.all(select(target).where(target.id.in_(part))):
                    found[str(x.id)] = x
            for r in rows:
                x = found.get(r.get(column.key) or "")
                r[column.key.removesuffix("_id") + "_label"] = label(x) if x else None
                if x is not None and table in ("services", "users", "products", "packages"):
                    r[column.key.removesuffix("_id") + "_label_km"] = next((getattr(x, k) for k in ("name_km", "full_name_km", "label_km", "title_km") if hasattr(x, k)), None)


FLOOR_HIDDEN = ("customer_id", "customer_label", "gross", "discount", "tax", "total", "lines", "delta_money", "cost", "unit_cost", "standard_cost", "phone", "evidence_ref",
                "accepted_by", "acknowledged_by", "eligible_customer", "collector_ref", "verification_ref")
CONFLICTS = {
    "ex_allocation_bay": ("RESOURCE_BUSY", "This bay was taken a moment ago. Choose another time."),
    "ex_allocation_equipment": ("RESOURCE_BUSY", "This equipment was taken a moment ago. Choose another time."),
    "uq_active_tag": ("KEY_CONFLICT", "This key tag is already in use"),
    "uq_active_key": ("KEY_CONFLICT", "This vehicle already has a key tag"),
    "uq_key_event_successor": ("KEY_CONFLICT", "The key was already passed on by this holder"),
}


def database_conflict(error: IntegrityError) -> AppException:
    text = str(error.orig)
    for name, (code, message) in CONFLICTS.items():
        if name in text:
            return conflict(code, message)
    return conflict("DUPLICATE_RECORD", "This record exists already, or another one still needs it", "កំណត់ត្រានេះមានរួចហើយ")


# ---------------------------------------------------------------------------- the resource
class Resource:
    def __init__(self, path: str, model: type, name: str, module: str, *, search: Sequence[str] = (), search_in: Optional[dict[str, tuple[type, Sequence[str]]]] = None,
                 order: str = "-created_at", hide: Sequence[str] = (), extra: Optional[Callable[[Ctx, list[Any], list[dict[str, Any]]], Awaitable[None]]] = None,
                 limit: Optional[Callable[[Ctx, Select], Awaitable[Select]]] = None, detail: Optional[Callable[[Ctx, Any, dict[str, Any]], Awaitable[None]]] = None,
                 dated: str = "created_at", router: Optional[APIRouter] = None):
        self.router = router or APIRouter(prefix=f"/{path}", tags=[path])
        self.path, self.model, self.name, self.module = path, model, name, module
        self.search, self.search_in, self.order, self.hide, self.dated = search, search_in or {}, order, hide, dated
        self.extra, self.limit, self.detail = extra, limit, detail
        self.branch_column = getattr(model, "branch_id", None)

    # -------------------------------------------------------------- reading
    async def present(self, ctx: Ctx, rows: list[Any]) -> list[dict[str, Any]]:
        out = [dump(r, self.hide) for r in rows]
        await name_references(ctx, self.model, out)
        if self.extra:
            await self.extra(ctx, rows, out)
        if ctx.floor_only:
            for o in out:
                for k in FLOOR_HIDDEN:
                    o.pop(k, None)
        return out

    async def show(self, ctx: Ctx, row: Any) -> dict[str, Any]:
        out = (await self.present(ctx, [row]))[0]
        if self.detail:
            await self.detail(ctx, row, out)
        return out

    def _matches(self, q: str) -> Any:
        like = f"%{q.strip()}%"
        parts = [getattr(self.model, c).ilike(like) for c in self.search]
        for column, (target, fields) in self.search_in.items():
            parts.append(getattr(self.model, column).in_(select(target.id).where(or_(*(getattr(target, f).ilike(like) for f in fields)))))
        return or_(*parts)

    async def query(self, ctx: Ctx, q: Optional[str], sort: Optional[str]) -> Select:
        stmt = select(self.model)
        if self.branch_column is not None:
            stmt = await ctx.scoped(stmt, self.branch_column)
        if self.limit:
            stmt = await self.limit(ctx, stmt)
        columns = {c.key: c for c in self.model.__mapper__.column_attrs}
        for key, raw in ctx.request.query_params.items():
            if key in ("q", "sort", "page", "page_size") or raw == "":
                continue
            column = getattr(self.model, key.removesuffix("_from").removesuffix("_to"), None) if key.endswith(("_from", "_to")) else None
            try:
                if key in ("date_from", "date_to"):
                    column = getattr(self.model, self.dated)
                    at = datetime.fromisoformat(raw)
                    stmt = stmt.where(column >= at if key == "date_from" else column < at)
                elif key in columns:
                    column = getattr(self.model, key)
                    kind = column.type.python_type
                    values = [uuid.UUID(v) if kind is uuid.UUID else (v.lower() in ("1", "true", "yes")) if kind is bool else kind(v) for v in raw.split(",")]
                    stmt = stmt.where(column.in_(values))
            except (ValueError, NotImplementedError):
                raise unprocessable("ERR_VALIDATION_FAILED", f"'{raw}' is not possible for the filter {key}")
        if q and (self.search or self.search_in):
            stmt = stmt.where(self._matches(q))
        key = (sort or self.order).strip()
        if key.lstrip("-") not in columns:
            key = self.order
        column = getattr(self.model, key.lstrip("-"))
        return stmt.order_by(column.desc() if key.startswith("-") else column.asc(), self.model.id)

    def reads(self, api: str) -> None:
        """GET list, GET one and GET history. `api` is the first number, e.g. "API-BKG-001"."""

        async def listing(ctx: Ctx = Depends(need(self.module, "view")), q: Optional[str] = Query(None, max_length=100), sort: Optional[str] = None,
                          page: int = Query(1, ge=1), page_size: int = Query(25, ge=1, le=100)):
            rows, total, page, page_size = await paginate(ctx.db, await self.query(ctx, q, sort), page, page_size)
            return ok(await self.present(ctx, rows), page=page, page_size=page_size, total=total)

        async def read(record_id: uuid.UUID, ctx: Ctx = Depends(need(self.module, "view"))):
            return ok(await self.show(ctx, await self.find(ctx, record_id)))

        async def history(record_id: uuid.UUID, ctx: Ctx = Depends(need(self.module, "view"))):
            row = await self.find(ctx, record_id)
            stmt = select(AuditLog, User.full_name_en).outerjoin(User, User.id == AuditLog.user_id).where(AuditLog.entity_id == str(row.id)).order_by(AuditLog.created_at.desc(), AuditLog.id)
            return ok([{"id": str(a.id), "at": a.created_at.isoformat(), "actor": who, "action": a.action, "reason": a.reason, "outcome": a.outcome,
                        "old": a.old_values, "new": a.new_values} for a, who in (await ctx.db.execute(stmt.limit(200))).all()])

        self.router.add_api_route("", listing, methods=["GET"], summary=f"{api} List {self.path}")
        self.router.add_api_route("/{record_id}", read, methods=["GET"], summary=f"{api} Get one of {self.path}")
        self.router.add_api_route("/{record_id}/history", history, methods=["GET"], summary=f"{api} History of {self.path}")

    async def find(self, ctx: Ctx, record_id: uuid.UUID, lock: bool = False) -> Any:
        row = await ctx.get(self.model, record_id, self.name, lock=lock)
        if self.limit and (await ctx.db.execute((await self.limit(ctx, select(self.model.id))).where(self.model.id == row.id))).scalar() is None:
            await ctx.deny(f"{self.path}/{row.id}")
        return row

    # -------------------------------------------------------------- writing
    async def _run(self, ctx: Ctx, key: Optional[str], body: Any, work: Callable[[], Awaitable[Any]], status: int, need_key: bool) -> JSONResponse:
        if not key and need_key:
            raise unprocessable("OPERATION_KEY_REQUIRED", "This action needs an Idempotency-Key header", "សកម្មភាពនេះត្រូវការ Idempotency-Key")
        try:
            if key:
                text = json.dumps(jsonable_encoder(body), sort_keys=True, ensure_ascii=False)
                digest = hashlib.sha256(f"{ctx.request.method} {ctx.request.url.path} {text}".encode()).hexdigest()
                done = await self._earlier(ctx, key, digest, status)
                if done is not None:
                    return done
                ctx.operation = OperationKey(user_id=ctx.user.id, key=key, digest=digest, created_by=ctx.user.id)
                ctx.db.add(ctx.operation)
                try:
                    await ctx.db.flush()
                except IntegrityError:  # the same request arrived twice at the same time and the other one was faster
                    await ctx.db.rollback()
                    ctx.operation = None
                    done = await self._earlier(ctx, key, digest, status)
                    if done is None:
                        raise conflict("OPERATION_RUNNING", "This action is already running")
                    return done
            result = await work()
            await ctx.db.flush()
            if not isinstance(result, dict):
                result = await self.show(ctx, result)
            answer = jsonable_encoder(ok(result))
            if ctx.operation is not None:
                ctx.operation.response = answer
            await ctx.db.commit()
        except IntegrityError as error:
            await ctx.db.rollback()
            raise database_conflict(error)
        if ctx.shown_once:
            answer = {**answer, "data": {**answer["data"], **ctx.shown_once}}
        return JSONResponse(answer, status_code=status)

    async def _earlier(self, ctx: Ctx, key: str, digest: str, status: int) -> Optional[JSONResponse]:
        have = await ctx.one(select(OperationKey).where(OperationKey.user_id == ctx.user.id, OperationKey.key == key).execution_options(populate_existing=True))
        if have is None:
            return None
        if have.digest != digest:  # SEC-12
            raise conflict("OPERATION_KEY_REUSED", "This operation key was used for something else", "លេខប្រតិបត្តិការនេះត្រូវបានប្រើរួចហើយ")
        if have.branch_id:
            await ctx.scope(have.branch_id)
        return JSONResponse(have.response, status_code=status)

    def _endpoint(self, method: str, path: str, handler: Callable[..., Awaitable[Any]], api: str, action: str, status: int, need_key: bool) -> None:
        schema = next((p.annotation for p in inspect.signature(handler).parameters.values() if inspect.isclass(p.annotation) and issubclass(p.annotation, BaseModel)), Version)
        has_body = any(p.annotation is schema for p in inspect.signature(handler).parameters.values())
        permission = need(self.module, action)

        if "{record_id}" in path:
            async def endpoint(record_id: uuid.UUID, body: schema = None, ctx: Ctx = Depends(permission), idempotency_key: Optional[str] = Header(None, max_length=100)):  # type: ignore[valid-type]
                body = body if body is not None else _empty(schema)

                async def work():
                    row = await self.find(ctx, record_id, lock=True)
                    ctx.check_version(row, getattr(body, "row_version", None))
                    return await (handler(ctx, row, body) if has_body else handler(ctx, row))
                return await self._run(ctx, idempotency_key, body, work, status, need_key)
        else:
            async def endpoint(body: schema, ctx: Ctx = Depends(permission), idempotency_key: Optional[str] = Header(None, max_length=100)):  # type: ignore[valid-type]
                return await self._run(ctx, idempotency_key, body, lambda: handler(ctx, body), status, need_key)

        self.router.add_api_route(path, endpoint, methods=[method], summary=f"{api} {(handler.__doc__ or handler.__name__).strip().splitlines()[0]}",
                                  status_code=status, name=f"{self.path}-{handler.__name__}")

    def create(self, api: str) -> Callable:
        return self._decorate("POST", "", api, "create", 201, True)

    def edit(self, api: str) -> Callable:
        return self._decorate("PATCH", "/{record_id}", api, "update", 200, False)

    def action(self, verb: str, api: str, action: str = "manage") -> Callable:
        """A command on one record. The handler gets the locked record."""
        return self._decorate("POST", f"/{{record_id}}/{verb}", api, action, 200, True)

    def command(self, verb: str, api: str, action: str = "manage") -> Callable:
        """A command that makes a record."""
        return self._decorate("POST", f"/{verb}", api, action, 200, True)

    def _decorate(self, method: str, path: str, api: str, action: str, status: int, need_key: bool) -> Callable:
        def wrap(handler: Callable[..., Awaitable[Any]]) -> Callable[..., Awaitable[Any]]:
            self._endpoint(method, path, handler, api, action, status, need_key)
            return handler
        return wrap

    # -------------------------------------------------------------- small helpers for the rules
    async def log(self, ctx: Ctx, action: str, row: Any, *, old: Any = None, new: Any = None, reason: Optional[str] = None) -> None:
        await ctx.audit(action, self.name, row.id, old=old, new=new, reason=reason, branch_id=getattr(row, "branch_id", None))

    async def change(self, ctx: Ctx, row: Any, values: dict[str, Any], action: str = "UPDATE", reason: Optional[str] = None) -> Any:
        """Set fields, raise the version and write down what was there before."""
        old = {k: plain(getattr(row, k)) for k in values if getattr(row, k) != values[k]}
        for k, v in values.items():
            setattr(row, k, v)
        ctx.touch(row)
        await ctx.db.flush()
        await self.log(ctx, action, row, old=old, new={k: plain(values[k]) for k in old}, reason=reason)
        return row


def _empty(schema: type) -> Any:
    try:
        return schema()
    except Exception:
        raise unprocessable("ERR_VALIDATION_FAILED", "The request has no body")


def edits(body: Edit) -> dict[str, Any]:
    return body.model_dump(exclude_unset=True, exclude={"row_version"})


def must_be(row: Any, *states: str) -> None:
    from app.core.states import invalid_state

    if row.status not in states:
        raise invalid_state(row.__class__.__name__, row.status, " / ".join(states))


def other_person(first: Optional[uuid.UUID], ctx: Ctx, what: str) -> None:
    """SEC-04: nobody approves the own request."""
    if first is not None and first == ctx.user.id:
        raise AppException(403, "SELF_APPROVAL", f"Somebody else has to approve {what}", "ត្រូវឱ្យអ្នកផ្សេងអនុម័ត")
