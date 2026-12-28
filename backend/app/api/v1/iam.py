"""M01 Branch administration: branches, grants, terminals. Users are in users.py, sign-in in auth.py."""
from datetime import datetime, time
import hashlib
import secrets
from typing import Any, Optional
import uuid

from fastapi import Depends
from pydantic import Field, field_validator
from sqlalchemy import select

from app.core.context import Ctx, need
from app.core.deps import assert_second_factor
from app.core.exceptions import conflict, forbidden, not_found, unprocessable
from app.core.rbac import ROLE_DEFINITIONS
from app.models.auth import Branch, User
from app.models.platform import Grant, Terminal
from app.services.policy import DEFAULT_HOURS, DEFAULTS
from app.services.resource import Body, Edit, Reason, Resource, edits, must_be

NUMBERS = {k for k, v in DEFAULTS.items() if isinstance(v, int) and not isinstance(v, bool)}


def _hours(value: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if value is None:
        return None
    full = {**DEFAULT_HOURS, **value}
    if set(full) != set(DEFAULT_HOURS) or time.fromisoformat(full["open"]) >= time.fromisoformat(full["close"]) or not set(full["days"]) <= set(range(7)) or not full["days"]:
        raise ValueError("Give an opening time before the closing time and at least one day")
    return full


def _policy(value: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    for k, v in (value or {}).items():
        if k not in DEFAULTS or (k in NUMBERS and (not isinstance(v, (int, float)) or isinstance(v, bool) or not 0 <= v <= 100000)) or (k == "forfeit_deposit" and v not in (None, True, False)):
            raise ValueError(f"The rule {k} has a value that is not possible")
    return value


class BranchIn(Body):
    code: str = Field(..., pattern=r"^[A-Z0-9]{2,10}$")
    name_en: str = Field(..., min_length=2, max_length=120)
    name_km: Optional[str] = Field(None, max_length=120)
    address: Optional[str] = Field(None, max_length=300)
    phone: Optional[str] = Field(None, max_length=30)
    zone: str = Field("Asia/Phnom_Penh", pattern=r"^[A-Za-z_]+/[A-Za-z_]+$")
    currency: str = Field("USD", pattern="^(USD|KHR)$")
    hours: dict[str, Any] = Field(default_factory=lambda: dict(DEFAULT_HOURS))
    policy: dict[str, Any] = Field(default_factory=dict)
    _h, _p = field_validator("hours")(_hours), field_validator("policy")(_policy)


class BranchEdit(Edit):
    name_en: Optional[str] = Field(None, min_length=2, max_length=120)
    name_km: Optional[str] = Field(None, max_length=120)
    address: Optional[str] = Field(None, max_length=300)
    phone: Optional[str] = Field(None, max_length=30)
    hours: Optional[dict[str, Any]] = None
    policy: Optional[dict[str, Any]] = None
    _h, _p = field_validator("hours")(_hours), field_validator("policy")(_policy)


async def _state(ctx: Ctx, rows, out):
    for r, o in zip(rows, out):
        o["status"] = "active" if r.is_active else "retired"


branches = Resource("branches", Branch, "Branch", "iam", search=("code", "name_en", "name_km"), order="code", extra=_state)
branches.reads("API-IAM-001/003/007")


@branches.create("API-IAM-002")
async def create_branch(ctx: Ctx, body: BranchIn):
    """Open a branch (FR-001: the code is unique)."""
    assert_second_factor(ctx.user)
    if await ctx.one(select(Branch).where(Branch.code == body.code)):
        raise conflict("DUPLICATE_BRANCH", f"The branch code {body.code} exists already", f"លេខកូដសាខា {body.code} មានរួចហើយ")
    row = await ctx.add(Branch(**body.model_dump()))
    await branches.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@branches.edit("API-IAM-004")
async def edit_branch(ctx: Ctx, row: Branch, body: BranchEdit):
    """Change names, hours and working rules."""
    assert_second_factor(ctx.user)
    return await branches.change(ctx, row, edits(body))


@branches.action("activate", "API-IAM-005")
async def activate_branch(ctx: Ctx, row: Branch):
    """Open a retired branch again."""
    assert_second_factor(ctx.user)
    return await branches.change(ctx, row, {"is_active": True}, "ACTIVATE")


@branches.action("retire", "API-IAM-006")
async def retire_branch(ctx: Ctx, row: Branch, body: Reason):
    """Close a branch. Everything it recorded stays readable (FR-002)."""
    assert_second_factor(ctx.user)
    return await branches.change(ctx, row, {"is_active": False}, "RETIRE", body.reason)


# ------------------------------------------------------------------------------------------------ grants
class GrantIn(Body):
    user_id: uuid.UUID
    branch_id: uuid.UUID
    role_code: str
    starts_at: datetime
    ends_at: Optional[datetime] = None


class GrantEdit(Edit):
    starts_at: Optional[datetime] = None
    ends_at: Optional[datetime] = None


grants = Resource("grants", Grant, "Grant", "iam", search=("role_code",), search_in={"user_id": (User, ("username", "full_name_en", "full_name_km")), "branch_id": (Branch, ("code",))})
grants.branch_column = None  # who may see grants is decided by the IAM permission, which is for the whole network
grants.reads("API-IAM-015/017/021")


async def _grant_rules(ctx: Ctx, user_id: uuid.UUID, role_code: str, starts_at: datetime, ends_at: Optional[datetime]) -> None:
    assert_second_factor(ctx.user)
    if user_id == ctx.user.id and not ctx.user.is_super:
        raise forbidden("Somebody else has to give you access")
    if role_code not in ROLE_DEFINITIONS or role_code == "SUPER_ADMIN":
        raise unprocessable("UNKNOWN_ROLE", "This role cannot be given for a branch")
    if ends_at and ends_at <= starts_at:
        raise unprocessable("INTERVAL_INVALID", "The end must be after the start", "ពេលបញ្ចប់ត្រូវនៅក្រោយពេលចាប់ផ្តើម")


@grants.create("API-IAM-016")
async def create_grant(ctx: Ctx, body: GrantIn):
    """Prepare access to a branch. It works only after it is assigned."""
    await _grant_rules(ctx, body.user_id, body.role_code, body.starts_at, body.ends_at)
    if not await ctx.db.get(User, body.user_id):
        raise not_found("User")
    if not await ctx.db.get(Branch, body.branch_id):
        raise not_found("Branch")
    row = await ctx.add(Grant(**body.model_dump()))
    await grants.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@grants.edit("API-IAM-018")
async def edit_grant(ctx: Ctx, row: Grant, body: GrantEdit):
    """Change the dates."""
    must_be(row, "draft", "active")
    values = edits(body)
    await _grant_rules(ctx, row.user_id, row.role_code, values.get("starts_at") or row.starts_at, values.get("ends_at", row.ends_at))
    return await grants.change(ctx, row, values)


@grants.action("assign", "API-IAM-019")
async def assign_grant(ctx: Ctx, row: Grant):
    """Switch the access on for its dates (FR-005)."""
    await _grant_rules(ctx, row.user_id, row.role_code, row.starts_at, row.ends_at)
    must_be(row, "draft")
    return await grants.change(ctx, row, {"status": "active"}, "ASSIGN")


@grants.action("revoke", "API-IAM-020")
async def revoke_grant(ctx: Ctx, row: Grant, body: Reason):
    """End the access now. The next request of this person already fails (SEC-02)."""
    assert_second_factor(ctx.user)
    must_be(row, "draft", "active")
    return await grants.change(ctx, row, {"status": "revoked", "ends_at": max(ctx.now, row.starts_at)}, "REVOKE", body.reason)


# ------------------------------------------------------------------------------------------------ terminals
class TerminalIn(Body):
    branch_id: uuid.UUID
    device_ref: str = Field(..., min_length=2, max_length=80)
    printer_profile: str = Field("80MM", pattern="^(80MM|A4|A5)$")


class TerminalEdit(Edit):
    printer_profile: Optional[str] = Field(None, pattern="^(80MM|A4|A5)$")


terminals = Resource("terminals", Terminal, "Terminal", "iam", search=("device_ref",), hide=("token_hash",), order="device_ref")
terminals.branch_column = None
terminals.reads("API-IAM-022/024/028")


@terminals.create("API-IAM-023")
async def create_terminal(ctx: Ctx, body: TerminalIn):
    """Register a device of a branch."""
    if await ctx.one(select(Terminal).where(Terminal.device_ref == body.device_ref)):
        raise conflict("DUPLICATE_TERMINAL", "A device with this name exists already", "ឧបករណ៍ដែលមានឈ្មោះនេះមានរួចហើយ")
    row = await ctx.add(Terminal(**body.model_dump()))
    await terminals.log(ctx, "CREATE", row, new=body.model_dump())
    return row


@terminals.edit("API-IAM-025")
async def edit_terminal(ctx: Ctx, row: Terminal, body: TerminalEdit):
    """Change the paper size."""
    return await terminals.change(ctx, row, edits(body))


@terminals.action("pair", "API-IAM-026")
async def pair_terminal(ctx: Ctx, row: Terminal):
    """Bind this device to its branch. The key of the device is shown once and stored only as a hash (FR-007)."""
    must_be(row, "unpaired", "paired")
    token = secrets.token_urlsafe(32)
    await terminals.change(ctx, row, {"status": "paired", "paired_at": ctx.now}, "PAIR")
    row.token_hash = hashlib.sha256(token.encode()).hexdigest()
    ctx.shown_once = {"terminal_token": token}
    return row


@terminals.action("revoke", "API-IAM-027")
async def revoke_terminal(ctx: Ctx, row: Terminal, body: Reason):
    """A lost or replaced device stops working at once (FR-008)."""
    must_be(row, "unpaired", "paired")
    return await terminals.change(ctx, row, {"status": "revoked"}, "REVOKE", body.reason)


@terminals.router.get("/options/{branch_id}", summary="Paired terminals of a branch, for opening a drawer")
async def terminal_options(branch_id: uuid.UUID, ctx: Ctx = Depends(need("pay", "view"))):
    await ctx.scope(branch_id)
    return {"success": True, "data": [{"id": str(t.id), "device_ref": t.device_ref} for t in
                                      await ctx.all(select(Terminal).where(Terminal.branch_id == branch_id, Terminal.status == "paired").order_by(Terminal.device_ref))]}


routers = [branches.router, grants.router, terminals.router]
