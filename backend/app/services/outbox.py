"""Messages to customers. Each event gives one message per channel, however often it is asked for (FR-125, NFR-29)."""
from datetime import datetime, timedelta
import hashlib
import hmac
import json
from typing import Optional
import uuid

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.crm import Consent, Customer
from app.models.operations import Booking, Reminder
from app.models.people import Message

MAX_ATTEMPTS = 6


async def allowed(db: AsyncSession, customer_id: uuid.UUID, purpose: str) -> bool:
    """Marketing needs a yes. Messages about the own visit are sent until the customer says no."""
    last = (await db.execute(select(Consent.decision).where(Consent.customer_id == customer_id, Consent.purpose == purpose)
                             .order_by(Consent.at_time.desc(), Consent.created_at.desc()).limit(1))).scalar()
    return last == "granted" if purpose == "marketing" else last not in ("declined", "withdrawn")


async def queue_message(db: AsyncSession, *, branch_id: uuid.UUID, customer: Customer, event_ref: str, payload_ref: str, en: str, km: str, now: datetime,
                        purpose: str = "service_updates", channel: str = "sms") -> Message:
    have = (await db.execute(select(Message).where(Message.channel == channel, Message.event_ref == event_ref))).scalar_one_or_none()
    if have:
        return have
    reason = "No phone number" if not customer.phone else None if await allowed(db, customer.id, purpose) else "The customer does not want these messages"
    row = Message(branch_id=branch_id, customer_id=customer.id, channel=channel, purpose=purpose, event_ref=event_ref, payload_ref=payload_ref,
                  body=km if customer.preferred_language == "km" else en, next_at=None if reason else now, status="suppressed" if reason else "queued", last_error=reason)
    db.add(row)
    await db.flush()
    return row


async def deliver(db: AsyncSession, row: Message, now: datetime) -> None:
    """One attempt. What fails is tried again later: 1, 2, 4, 8 … minutes."""
    settings = get_settings()
    customer = await db.get(Customer, row.customer_id) if row.customer_id else None
    row.attempts += 1
    if customer is None or not customer.phone or not await allowed(db, customer.id, row.purpose):
        row.status, row.next_at, row.last_error = "suppressed", None, "The customer does not want these messages or has no phone number"
        return
    error: Optional[str] = None
    if not settings.CUSTOMER_MESSAGE_URL:
        error = "No message provider is connected"
    else:
        body = json.dumps({"event_ref": row.event_ref, "channel": row.channel, "to": customer.phone, "text": row.body}, ensure_ascii=False).encode()
        signature = hmac.new(settings.CUSTOMER_MESSAGE_SECRET.encode(), body, hashlib.sha256).hexdigest()
        try:
            async with httpx.AsyncClient(timeout=10) as http:
                answer = await http.post(settings.CUSTOMER_MESSAGE_URL, content=body,
                                         headers={"Content-Type": "application/json", "X-Signature": signature, "Idempotency-Key": f"{row.channel}:{row.event_ref}"})
            error = None if answer.is_success else f"The provider answered {answer.status_code}"
        except httpx.HTTPError as e:
            error = f"The provider was not reached ({type(e).__name__})"
    if error is None:
        row.status, row.acknowledged_at, row.next_at, row.last_error = "sent", now, None, None
    else:
        row.status, row.last_error = "failed", error
        row.next_at = now + timedelta(minutes=2 ** (row.attempts - 1)) if row.attempts < MAX_ATTEMPTS else None


async def reminder_is_current(db: AsyncSession, row: Reminder) -> Optional[Booking]:
    """FR-040/041: only the latest confirmed schedule of a booking may be announced."""
    booking = (await db.execute(select(Booking).where(Booking.id == row.booking_id).execution_options(populate_existing=True))).scalar_one()
    return booking if booking.status == "confirmed" and booking.revision == row.revision else None


async def send_reminder(db: AsyncSession, row: Reminder, booking: Booking, when: str, branch_name: str, now: datetime) -> Message:
    customer = await db.get(Customer, booking.customer_id)
    message = await queue_message(db, branch_id=booking.branch_id, customer=customer, event_ref=f"reminder:{booking.id}:{row.revision}", payload_ref=f"bookings/{booking.id}",
                                  channel=row.channel, now=now, en=f"Reminder: your vehicle care appointment at {branch_name} is on {when}. Reference {booking.doc_no}.",
                                  km=f"រំលឹក៖ ការណាត់ថែទាំរថយន្តរបស់អ្នកនៅ {branch_name} គឺនៅ {when}។ លេខយោង {booking.doc_no}។")
    row.status, row.delivery_ref = "suppressed" if message.status == "suppressed" else "sent", str(message.id)
    row.row_version += 1
    return message
