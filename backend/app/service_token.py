"""A key for a program that sends us payment events (role "Service worker"). It is shown once.

    docker compose exec backend python -m app.service_token gateway --days 180
    docker compose exec backend python -m app.service_token gateway --revoke
"""
import argparse
import asyncio
from datetime import datetime, timedelta, timezone
import uuid

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import AsyncSessionLocal
from app.core.rbac import SERVICE_ROLE
from app.core.security import create_access_token
import app.models  # noqa: F401
from app.models.auth import RefreshToken, User
from app.services.accounts import end_sessions
from app.services.common import record_audit_log


async def issue(db, username: str, days: int, revoke: bool = False) -> str | None:
    user = (await db.execute(select(User).options(selectinload(User.role)).where(User.username == username))).scalar_one_or_none()
    if user is None or user.role.code != SERVICE_ROLE or not user.is_active:
        raise SystemExit(f"'{username}' is not an active account with the role Service worker.")
    await end_sessions(db, user.id)  # only the newest key works
    token = None
    if not revoke:
        session, life = str(uuid.uuid4()), timedelta(days=days)
        db.add(RefreshToken(user_id=user.id, jti=str(uuid.uuid4()), family_id=session, expires_at=datetime.now(timezone.utc) + life))
        token = create_access_token(str(user.id), SERVICE_ROLE, {}, session_id=session, expires_delta=life)
    await record_audit_log(db, user_id=None, role_code=None, client_ip=None, endpoint="server console", action="SERVICE_TOKEN_REVOKED" if revoke else "SERVICE_TOKEN_ISSUED", entity_type="User", entity_id=str(user.id),
                           new_values={"username": username, "days": 0 if revoke else days})
    await db.commit()
    return token


async def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("username")
    p.add_argument("--days", type=int, default=180, choices=range(1, 367), metavar="1-366")
    p.add_argument("--revoke", action="store_true")
    a = p.parse_args()
    async with AsyncSessionLocal() as db:
        token = await issue(db, a.username, a.days, a.revoke)
    print(token or "The key does not work any more.")


if __name__ == "__main__":
    asyncio.run(main())
