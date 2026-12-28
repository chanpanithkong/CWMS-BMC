"""SRS Appendix I: one visit from the booking to the collection."""
from sqlalchemy import func, select

from app.core.database import AsyncSessionLocal
from app.models.finance import Invoice
from app.services.sample_day import write_day


async def test_sample_day(desk):
    async with AsyncSessionLocal() as db:
        before = set((await db.execute(select(Invoice.id))).scalars())
    await write_day(desk)
    async with AsyncSessionLocal() as db:
        inv = (await db.execute(select(Invoice).where(Invoice.id.not_in(before)))).scalars().one()
        assert (inv.subtotal, inv.discount, inv.total, inv.balance, inv.status) == (30, 3, 27, 0, "settled")
        assert (await db.execute(select(func.count(Invoice.id)))).scalar() == len(before) + 1
