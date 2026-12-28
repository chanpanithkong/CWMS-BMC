"""What every business endpoint works with: the database, the person, the branch rules and the clock."""
from collections.abc import Awaitable, Callable
from datetime import datetime, timezone
import hashlib
from typing import Any, Optional
import uuid

from fastapi import Depends, Request
from sqlalchemy import Select, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import CurrentUser, get_client_ip, get_current_user
from app.core.exceptions import AppException, conflict, forbidden, not_found
from app.models.auth import Branch
from app.models.platform import OperationKey, ReviewTask, Terminal
from app.services.common import record_audit_log


def clock() -> datetime:
    """The server clock. Tests replace it to look at a quarter past nine."""
    return datetime.now(timezone.utc)


def scope_denied() -> AppException:
    return AppException(403, "SCOPE_DENIED", "This record belongs to a branch you are not assigned to", "កំណត់ត្រានេះជារបស់សាខាដែលអ្នកមិនត្រូវបានចាត់តាំង")


class Ctx:
    def __init__(self, db: AsyncSession, user: CurrentUser, request: Request, module: str, action: str, terminal: Optional[Terminal] = None):
        self.db, self.user, self.request, self.module, self.action, self.terminal = db, user, request, module, action, terminal
        self.operation: Optional[OperationKey] = None
        self.branch: Optional[Branch] = None  # set by scope()
        self.shown_once: dict[str, Any] = {}  # goes into the answer but is not stored with the operation key

    @property
    def now(self) -> datetime:
        return clock()

    @property
    def writing(self) -> bool:
        return self.request.method != "GET"

    @property
    def floor_only(self) -> bool:
        """NFR-17: people who only wash and detail see their own work, without customers, phones and money."""
        held = {code for codes in self.user.roles.values() for code in codes}
        return bool(held) and held <= {"WASH_AND_DETAILING_TECHNICIAN"}

    # ------------------------------------------------------------------ branches
    async def deny(self, target: str) -> None:
        """TS-086: a refused look at another branch is written down before it is answered."""
        branch_id, self.branch = self.branch.id if self.branch else None, None  # the rollback empties what was loaded
        await self.db.rollback()
        await self.audit("SCOPE_DENIED", "Access", target, outcome="denied", branch_id=branch_id)
        await self.db.commit()
        raise scope_denied()

    def branch_ids(self) -> Optional[list[uuid.UUID]]:
        """Branches this person may see here. None = all."""
        if self.user.is_super:
            return None
        return [b for b in self.user.branches if self.user.allowed_at(b, self.module, self.action)]

    async def active_branch(self) -> Optional[uuid.UUID]:
        """The branch chosen at the top of the screen."""
        raw = (self.request.headers.get("X-Branch-Id") or "").strip()
        try:
            branch_id = uuid.UUID(raw) if raw else None
        except ValueError:
            return None
        if branch_id and not self.user.allowed_at(branch_id, self.module, self.action):
            await self.deny(str(branch_id))
        return branch_id

    async def scoped(self, stmt: Select, column: Any) -> Select:
        chosen = await self.active_branch()
        if chosen:
            return stmt.where(column == chosen)
        ids = self.branch_ids()
        return stmt if ids is None else stmt.where(column.in_(ids))

    async def scope(self, branch_id: uuid.UUID, target: str = "") -> Branch:
        """Check the branch of a record against the grants, the terminal and the state of the branch."""
        if not self.user.allowed_at(branch_id, self.module, self.action):
            await self.deny(target or str(branch_id))
        if self.writing and self.terminal is not None and self.terminal.branch_id != branch_id:
            await self.deny(target or str(branch_id))  # FR-007: a terminal of PP01 does no work for SR01
        branch = await self.db.get(Branch, branch_id)
        if branch is None:
            raise not_found("Branch")
        if self.writing and not branch.is_active:
            raise conflict("BRANCH_CLOSED", f"{branch.code} is closed. Its records can only be read.", f"សាខា {branch.code} បានបិទ។ កំណត់ត្រាអាចមើលបានតែប៉ុណ្ណោះ។")
        if self.operation is not None:
            self.operation.branch_id = branch_id
        self.branch = branch
        return branch

    async def pick_branch(self, wanted: Optional[uuid.UUID] = None) -> Branch:
        """For new records: the branch in the form, the one at the top of the screen, or the only possible one."""
        branch_id = wanted or await self.active_branch()
        if branch_id is None:
            ids = self.branch_ids() or []
            home = self.user.branch_id
            branch_id = home if home and self.user.allowed_at(home, self.module, self.action) else (ids[0] if len(ids) == 1 else None)
        if branch_id is None:
            raise AppException(422, "BRANCH_REQUIRED", "Choose a branch first", "សូមជ្រើសរើសសាខាជាមុនសិន")
        return await self.scope(branch_id)

    # ------------------------------------------------------------------ records
    async def get(self, model: type, record_id: Optional[uuid.UUID], name: str, lock: bool = False, scoped: bool = True) -> Any:
        """Load one record, check its branch, and lock it for a change."""
        stmt = select(model).where(model.id == record_id)
        if lock:
            stmt = stmt.with_for_update().execution_options(populate_existing=True)
        row = (await self.db.execute(stmt)).scalar_one_or_none() if record_id else None
        if row is None:
            raise not_found(name)
        if scoped and getattr(row, "branch_id", None):
            await self.scope(row.branch_id, f"{model.__tablename__}/{row.id}")
        return row

    async def one(self, stmt: Select) -> Any:
        return (await self.db.execute(stmt.limit(1))).scalars().first()

    async def all(self, stmt: Select) -> list[Any]:
        return list((await self.db.execute(stmt)).scalars().all())

    async def add(self, row: Any) -> Any:
        if hasattr(row, "created_by") and row.created_by is None:
            row.created_by = self.user.id
        self.db.add(row)
        await self.db.flush()
        return row

    def check_version(self, row: Any, version: Optional[int]) -> None:
        if version is not None and version != row.row_version:
            raise conflict("STALE_VERSION", "Somebody else changed this record. Reload it and try again.",
                           "មានអ្នកផ្សេងបានកែប្រែកំណត់ត្រានេះ។ សូមផ្ទុកឡើងវិញ ហើយព្យាយាមម្តងទៀត។")

    def touch(self, row: Any) -> None:
        row.row_version += 1
        row.updated_by = self.user.id

    # ------------------------------------------------------------------ evidence
    async def audit(self, action: str, entity: str, entity_id: Any, *, old: Any = None, new: Any = None, reason: Optional[str] = None,
                    branch_id: Optional[uuid.UUID] = None, outcome: str = "done") -> None:
        await record_audit_log(self.db, user_id=self.user.id, role_code=self.user.role_code, client_ip=get_client_ip(self.request),
                                       endpoint=str(self.request.url.path)[:200], action=action, entity_type=entity, entity_id=str(entity_id)[:64],
                                       old_values=old, new_values=new, reason=reason, outcome=outcome, branch_id=branch_id or (self.branch.id if self.branch else None))

    async def review(self, kind: str, title: str, ref_type: str, ref_id: Any, branch_id: uuid.UUID, href: Optional[str] = None) -> ReviewTask:
        """Put something on the list of a manager, once."""
        have = await self.one(select(ReviewTask).where(ReviewTask.kind == kind, ReviewTask.ref_id == str(ref_id), ReviewTask.status == "open"))
        return have or await self.add(ReviewTask(kind=kind, title=title[:300], ref_type=ref_type, ref_id=str(ref_id), branch_id=branch_id, href=href))

    async def refuse_and_keep(self, error: AppException) -> None:
        """Refuse the request but keep what was written until now, such as a hold that turned out to be expired."""
        if self.operation is not None:
            await self.db.delete(self.operation)
        await self.db.commit()
        raise error


async def _terminal(request: Request, db: AsyncSession) -> Optional[Terminal]:
    token = request.headers.get("X-Terminal-Token")
    if not token:
        return None
    row = (await db.execute(select(Terminal).where(Terminal.token_hash == hashlib.sha256(token.encode()).hexdigest()))).scalar_one_or_none()
    if (row is None or row.status != "paired") and request.method != "GET":  # FR-008, SEC-09
        raise AppException(403, "TERMINAL_REVOKED", "This device is no longer paired. Ask an administrator to pair it again.",
                           "ឧបករណ៍នេះលែងបានភ្ជាប់ទៀតហើយ។ សូមឱ្យអ្នកគ្រប់គ្រងភ្ជាប់ម្តងទៀត។")
    return row


def need(module: str, action: str) -> Callable[..., Awaitable[Ctx]]:
    async def _context(request: Request, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> Ctx:
        if not user.has_permission(module, action):
            raise forbidden(f"Your role does not include this action ({module}: {action})")
        return Ctx(db, user, request, module, action, await _terminal(request, db))

    return _context


def in_window(starts: Any, ends: Any, at: datetime) -> Any:
    return (starts <= at) & or_(ends.is_(None), ends > at)
