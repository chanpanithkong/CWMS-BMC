"""Allowed transitions, copied from SRS Appendix H. Anything else answers 409 INVALID_STATE."""
from app.core.exceptions import conflict

TRANSITIONS: dict[str, dict[str, list[str]]] = {
    "allocations": {"held": ["confirmed", "expired", "released"], "confirmed": ["released"], "released": [], "expired": []},
    "bookings": {"held": ["confirmed", "expired"], "confirmed": ["arrived", "cancelled", "missed"], "arrived": [], "cancelled": [], "expired": [], "missed": []},
    "tickets": {"waiting": ["called", "withdrawn"], "called": ["admitted"], "admitted": [], "withdrawn": []},
    "estimates": {"draft": ["submitted"], "submitted": ["accepted", "declined", "expired"], "accepted": [], "declined": [], "expired": []},
    "jobs": {"open": ["active", "cancelled"], "active": ["checking", "cancelled"], "checking": ["ready", "rework"], "rework": ["checking"],
             "ready": ["collected"], "collected": [], "cancelled": []},
    "stages": {"planned": ["active", "cancelled"], "active": ["completed", "paused"], "paused": ["active"], "completed": [], "cancelled": []},
    "changes": {"draft": ["submitted"], "submitted": ["approved", "declined"], "approved": [], "declined": []},
    "reworks": {"open": ["closed"], "closed": []},
    "handovers": {"draft": ["verified"], "verified": ["released"], "released": []},
    "incidents": {"open": ["resolved"], "resolved": []},
    "receipts": {"draft": ["posted"], "posted": ["reversed"], "reversed": []},
    "memberships": {"pending": ["active"], "active": ["suspended", "expired"], "suspended": ["active"], "expired": []},
    "redemptions": {"reserved": ["committed", "released"], "committed": [], "released": []},
    "invoices": {"draft": ["issued"], "issued": ["settled", "voided"], "settled": [], "voided": []},
    "credits": {"draft": ["approved"], "approved": ["posted"], "posted": []},
    "payments": {"draft": ["submitted"], "submitted": ["verified", "uncertain", "failed"], "uncertain": ["verified", "failed"], "verified": ["applied"],
                 "applied": [], "failed": []},
    "refunds": {"draft": ["approved"], "approved": ["submitted"], "submitted": ["paid", "uncertain"], "uncertain": ["paid", "failed"], "paid": [], "failed": []},
    "shifts": {"open": ["closed"], "closed": []},
    "statements": {"draft": ["issued"], "issued": ["partial", "settled"], "partial": ["partial", "settled"], "settled": []},
    "incentives": {"draft": ["approved"], "approved": ["reversed"], "reversed": []},
}


def invalid_state(entity: str, current: str, wanted: str) -> Exception:
    return conflict("INVALID_STATE", f"{entity} is {current}: {wanted} is not possible now",
                    f"មិនអាចធ្វើសកម្មភាពនេះបានទេ ព្រោះស្ថានភាពបច្ចុប្បន្នគឺ {current}", {"current": current, "wanted": wanted})


def move(row, target: str) -> str:
    """Change the status of a document, or refuse. Returns the status it had."""
    table, current = row.__tablename__, row.status
    if target not in TRANSITIONS[table].get(current, []):
        raise invalid_state(table[:-1].capitalize(), current, target)
    row.status = target
    return current
