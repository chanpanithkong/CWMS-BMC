import os
import tempfile
import pytest  # noqa: F401  (used by the test files)
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["ALLOW_DEMO_LOGINS"] = "true"
# TEST_DATABASE_URL: an EMPTY test database, e.g. on PostgreSQL. Every table in it is deleted first.
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL") or f"sqlite+aiosqlite:///{_tmp_db.name}"

from app.api.v1.auth import _login_attempts  # noqa: E402
from app.core.database import AsyncSessionLocal, Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.services.seed import seed_initial_data  # noqa: E402


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as db:
        await seed_initial_data(db)
    yield
    await engine.dispose()
    try:
        os.unlink(_tmp_db.name)
    except OSError:
        pass


@pytest_asyncio.fixture
async def client():
    _login_attempts.clear()  # the tests sign in more often than people do
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


async def login_as(client: AsyncClient, username: str, password: str) -> str:
    resp = await client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]["access_token"]


_days = iter(range(1, 400))


@pytest_asyncio.fixture
async def desk(client, monkeypatch):
    """People at work on a day of their own, so that no test finds the bays or tags of another one."""
    from datetime import date, timedelta

    from sqlalchemy import update

    from app.core import context
    from app.models.auth import SystemSetting
    from app.models.operations import Stage
    from app.services.sample_day import Desk

    monkeypatch.setattr(context, "clock", context.clock)  # the real clock comes back afterwards
    async with AsyncSessionLocal() as db:
        await db.execute(update(SystemSetting).values(exchange_rate_khr=4000))
        await db.execute(update(Stage).where(Stage.status.in_(("active", "paused"))).values(status="cancelled"))  # the bays are empty in the morning
        await db.commit()
    yield Desk(client, date(2026, 12, 14) + timedelta(days=next(_days)))


async def refuse(code, waiting):
    """The request has to be refused with this code; the answer is returned."""
    from app.services.sample_day import Refused

    with pytest.raises(Refused) as caught:
        await waiting
    assert caught.value.code == code, caught.value
    return caught.value


@pytest_asyncio.fixture
async def admin(desk):
    """The system administrator with two-step sign-in switched on, for one test."""
    from sqlalchemy import update

    from app.models.auth import User

    await desk.token("sysadmin")

    async def second_factor(on):
        async with AsyncSessionLocal() as db:
            await db.execute(update(User).where(User.username == "sysadmin").values(mfa_enabled=on))
            await db.commit()

    await second_factor(True)
    yield desk
    await second_factor(False)
