"""Jobs that run by themselves. Each one can run twice without doing anything twice."""
from datetime import datetime, timedelta
import logging
from pathlib import Path
from typing import Any, Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.api.v1.notifications import notify
from app.core.config import get_settings
from app.core.context import clock
from app.models.auth import Branch, Notification
from app.models.custody import Incident, Photo
from app.models.operations import Allocation, Booking, Job, Reminder
from app.models.people import Message
from app.services.common import record_audit_log
from app.services.outbox import deliver, reminder_is_current, send_reminder
from app.services.policy import local

logger = logging.getLogger("app.worker")


async def expire_holds(db: AsyncSession, now: datetime) -> int:
    rows = (await db.execute(select(Booking).where(Booking.status == "held", Booking.hold_until <= now).with_for_update(skip_locked=True))).scalars().all()
    for b in rows:
        b.status = "expired"
        b.row_version += 1
    await db.execute(update(Allocation).where(Allocation.status == "held", Allocation.hold_until <= now).values(status="expired").execution_options(synchronize_session=False))
    return len(rows)


async def due_reminders(db: AsyncSession, now: datetime) -> int:
    """FR-040: only for the schedule that is valid at this moment."""
    rows = (await db.execute(select(Reminder).where(Reminder.status == "scheduled", Reminder.scheduled_at <= now).order_by(Reminder.scheduled_at).limit(200).with_for_update(skip_locked=True))).scalars().all()
    for r in rows:
        booking = await reminder_is_current(db, r)
        if booking is None or booking.requested_at <= now:
            r.status = "suppressed"
            r.row_version += 1
            continue
        branch = await db.get(Branch, booking.branch_id)
        await send_reminder(db, r, booking, local(branch, booking.requested_at).strftime("%d/%m/%Y %H:%M"), branch.name_en, now)
    return len(rows)


async def outgoing(db: AsyncSession, now: datetime) -> int:
    if not get_settings().CUSTOMER_MESSAGE_URL:
        return 0  # nothing to send with: the messages stay queued and report RPT-19 shows them
    rows = (await db.execute(select(Message).where(Message.status.in_(("queued", "failed")), Message.next_at <= now).order_by(Message.next_at).limit(50).with_for_update(skip_locked=True))).scalars().all()
    for m in rows:
        await deliver(db, m, now)
        m.row_version += 1
    return len(rows)


async def late_jobs(db: AsyncSession, now: datetime) -> int:
    """Tell the lead once when a promise is broken."""
    rows = (await db.execute(select(Job).where(Job.status.in_(("open", "active", "checking", "rework")), Job.promised_at < now, Job.promised_at > now - timedelta(days=2)))).scalars().all()
    count = 0
    for j in rows:
        if (await db.execute(select(Notification.id).where(Notification.entity_type == "LateJob", Notification.entity_id == str(j.id)).limit(1))).scalar() is None:
            await notify(db, title=f"{j.doc_no} is later than promised", message="Call the customer and update the promise.", severity="WARNING", href="/job/workspace", user_id=j.lead_id, entity_type="LateJob", entity_id=str(j.id),
                         category="operations")
            count += 1
    return count


async def old_photos(db: AsyncSession, now: datetime) -> int:
    """FR-068: photos end after their retention time, but never while an incident of the visit is on hold."""
    held = select(Job.inspection_id).join(Incident, Incident.job_id == Job.id).where(Incident.hold.is_(True))
    rows = (await db.execute(select(Photo).where(Photo.status.in_(("stored", "redacted")), Photo.expires_at <= now, Photo.inspection_id.not_in(held)).limit(500))).scalars().all()
    for p in rows:
        p.status = "deleted"
        p.row_version += 1
        if p.storage == "LOCAL":
            (Path(get_settings().UPLOAD_DIR) / p.object_ref).unlink(missing_ok=True)
        await record_audit_log(db, user_id=None, role_code="SYSTEM", client_ip=None, endpoint="housekeeping", action="RETENTION", entity_type="Photo", entity_id=str(p.id))
    return len(rows)


async def run_housekeeping(sessions: async_sessionmaker[AsyncSession], now: Optional[datetime] = None) -> dict[str, int]:
    done: dict[str, Any] = {}
    for job in (expire_holds, due_reminders, outgoing, late_jobs, old_photos):
        try:
            async with sessions() as db:
                done[job.__name__] = await job(db, now or clock())
                await db.commit()
        except Exception as exc:  # one failing job does not stop the others
            logger.warning("%s failed: %s", job.__name__, type(exc).__name__)
            done[job.__name__] = -1
    return done
