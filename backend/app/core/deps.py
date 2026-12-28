from datetime import datetime, timezone
from typing import Callable, Dict, Optional
import uuid
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import AppException, forbidden, unauthorized
from app.core.rbac import NETWORK_MODULES
from app.core.security import decode_token
from app.models.auth import RefreshToken, Role, User
from app.models.platform import Grant

bearer_scheme = HTTPBearer(auto_error=False)
PERMISSION_FLAGS = tuple(f"can_{x}" for x in ("view", "create", "update", "delete", "approve", "reject", "process", "reverse", "cancel", "export", "manage"))


Permissions = Dict[str, Dict[str, bool]]


class CurrentUser:
    """Who is asking. `permissions` is everything this person may do somewhere; `branches` says where."""

    def __init__(self, user: User, role_code: str, permissions: Permissions, session_id: str = "", branches: Optional[Dict[uuid.UUID, Permissions]] = None,
                 roles: Optional[Dict[uuid.UUID, set[str]]] = None):
        self.user = user
        self.session_id = session_id
        self.id: uuid.UUID = user.id
        self.username: str = user.username
        self.role_code: str = role_code
        self.branch_id = user.branch_id
        self.permissions = permissions
        self.branches = branches or {}
        self.roles = roles or {}

    @property
    def is_super(self) -> bool:
        return self.role_code == "SUPER_ADMIN"

    def has_permission(self, module: str, action: str) -> bool:
        """Each letter of the SRS matrix stands for itself: "manage" does not include "create"."""
        return self.is_super or bool(self.permissions.get(module, {}).get(f"can_{action.lower()}", False))

    def allowed_at(self, branch_id: uuid.UUID, module: str, action: str) -> bool:
        return self.is_super or bool(self.branches.get(branch_id, {}).get(module, {}).get(f"can_{action.lower()}", False))

    def has_role(self, branch_id: uuid.UUID, *codes: str) -> bool:
        return self.is_super or bool(self.roles.get(branch_id, set()) & set(codes))


def flags_of(role: Role) -> Permissions:
    return {p.module: {name: getattr(p, name) for name in PERMISSION_FLAGS} for p in role.permissions}


def _add(into: Permissions, more: Permissions) -> None:
    for module, flags in more.items():
        have = into.setdefault(module, dict.fromkeys(PERMISSION_FLAGS, False))
        for name, on in flags.items():
            have[name] = have[name] or on


async def load_access(db: AsyncSession, user: User) -> tuple[Permissions, Dict[uuid.UUID, Permissions], Dict[uuid.UUID, set[str]]]:
    """FR-005/006, SEC-02: read on every request, so a grant that ended a second ago is gone."""
    now = datetime.now(timezone.utc)
    everywhere: Permissions = {}
    _add(everywhere, {m: f for m, f in flags_of(user.role).items() if m in NETWORK_MODULES})
    stmt = (select(Grant, Role).join(Role, Role.code == Grant.role_code).options(selectinload(Role.permissions))
            .where(Grant.user_id == user.id, Grant.status == "active", Grant.starts_at <= now, or_(Grant.ends_at.is_(None), Grant.ends_at > now)))
    branches: Dict[uuid.UUID, Permissions] = {}
    roles: Dict[uuid.UUID, set[str]] = {}
    for grant, role in (await db.execute(stmt)).all():
        flags = flags_of(role)
        _add(branches.setdefault(grant.branch_id, {}), flags)
        _add(everywhere, flags)
        roles.setdefault(grant.branch_id, set()).add(role.code)
    return everywhere, branches, roles


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> CurrentUser:
    if credentials is None or not credentials.credentials:
        raise unauthorized("ERR_TOKEN_EXPIRED", "Missing Bearer access token")

    try:
        payload = decode_token(credentials.credentials)
    except Exception:
        raise unauthorized("ERR_TOKEN_EXPIRED", "Invalid or expired access token")

    if payload.get("type") != "access" or not payload.get("sub"):
        raise unauthorized("ERR_TOKEN_EXPIRED", "Invalid token type")

    try:
        user_id = uuid.UUID(payload["sub"])
    except ValueError:
        raise unauthorized("ERR_TOKEN_EXPIRED", "Malformed subject claim")

    # Signing out, a new password or a closed account ends the session at once, not only when the token runs out
    session_id = str(payload.get("sid") or "")
    alive = await db.scalar(select(RefreshToken.id).where(RefreshToken.family_id == session_id, RefreshToken.revoked.is_(False)).limit(1))
    if alive is None:
        raise unauthorized("ERR_TOKEN_EXPIRED", "This session has ended")

    stmt = (
        select(User)
        .options(selectinload(User.role).selectinload(Role.permissions))
        .where(User.id == user_id)
    )
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user or not user.is_active:
        raise unauthorized("ERR_TOKEN_EXPIRED", "User account inactive or missing")

    perms, branches, roles = await load_access(db, user)
    return CurrentUser(user=user, role_code=user.role.code, permissions=perms, session_id=session_id, branches=branches, roles=roles)


def assert_second_factor(current_user: "CurrentUser") -> None:
    """FR-004: a password alone cannot change branch permissions."""
    if get_settings().PRIVILEGED_MFA_REQUIRED and not current_user.user.mfa_enabled:
        raise AppException(403, "MFA_REQUIRED", "Switch on two-step sign-in in My Account first. A password alone cannot change permissions.",
                           "សូមបើកការចូលពីរជំហានក្នុង គណនីរបស់ខ្ញុំ ជាមុនសិន។ ពាក្យសម្ងាត់តែមួយមិនអាចប្តូរសិទ្ធិបានទេ។")


def require_permission(module: str, action: str) -> Callable[..., CurrentUser]:
    async def _checker(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not current_user.has_permission(module, action):
            raise forbidden(f"Missing permission '{module}.{action}' for role {current_user.role_code}")
        return current_user

    return _checker


def resolve_branch_id(request: Request, explicit_branch_id: Optional[uuid.UUID] = None) -> Optional[uuid.UUID]:
    """Resolve optional branch scope from query parameter or X-Branch-Id header."""
    if explicit_branch_id is not None:
        return explicit_branch_id
    raw = (request.headers.get("X-Branch-Id") or "").strip()
    if not raw:
        return None
    try:
        return uuid.UUID(raw)
    except ValueError:
        return None


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"
