"""Rows that nobody may change afterwards: the audit log and the ledgers (NFR-27, SEC-19)."""
from sqlalchemy import DDL, event

from app.models.auth import AuditLog
from app.models.custody import KeyEvent
from app.models.memberships import Point
from app.models.operations import StageEvent
from app.models.stock import Movement


def _refuse(mapper, connection, target) -> None:
    raise RuntimeError(f"{target.__tablename__} is a ledger: add a correction instead")


for _model in (AuditLog, KeyEvent, StageEvent, Movement, Point):
    event.listen(_model, "before_update", _refuse)
    event.listen(_model, "before_delete", _refuse)
    _name = _model.__tablename__
    # PostgreSQL refuses it as well, whoever asks
    event.listen(_model.__table__, "after_create", DDL("CREATE OR REPLACE FUNCTION refuse_ledger_change() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'ledger rows are never changed'; END $$").execute_if(dialect="postgresql"))
    event.listen(_model.__table__, "after_create", DDL(f"CREATE TRIGGER {_name}_ledger BEFORE UPDATE OR DELETE ON {_name} FOR EACH ROW EXECUTE FUNCTION refuse_ledger_change()").execute_if(dialect="postgresql"))
