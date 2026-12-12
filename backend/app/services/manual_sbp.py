"""Experimental manual SBP accounting primitives; no external payment is sent.

The API safety gate must remain enabled until the complete platform is hardened,
independently audited and tested on PostgreSQL. Caller owns commit/rollback.
"""
from decimal import Decimal, InvalidOperation
from uuid import UUID
import re
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.finance import Wallet
from app.models.sbp import ManualSbpWithdrawal, ManualSbpEvent, SbpLedgerEntry

class SbpError(ValueError):
    pass

class Conflict(SbpError):
    pass

def record_event(db, withdrawal, actor_id, action):
    """Record event and balanced movements within the caller's transaction."""
    event = ManualSbpEvent(withdrawal_id=withdrawal.id, actor_id=actor_id, action=action, amount_rub=withdrawal.amount_rub)
    db.add(event)
    db.flush()
    accounts = {'reserve': ('available', 'frozen'), 'reject': ('frozen', 'available'), 'complete': ('frozen', 'settled')}
    if action in accounts:
        debit, credit = accounts[action]
        db.add_all([
            SbpLedgerEntry(event_id=event.id, user_id=withdrawal.user_id, account=debit, amount_rub=-withdrawal.amount_rub),
            SbpLedgerEntry(event_id=event.id, user_id=withdrawal.user_id, account=credit, amount_rub=withdrawal.amount_rub),
        ])
    db.flush()

def create_request(db: Session, *, user_id: str, request_key: str, phone: str, bank_name: str, amount_rub: Decimal, minimum: Decimal) -> ManualSbpWithdrawal:
    try:
        request_key = str(UUID(request_key))
    except (ValueError, TypeError, AttributeError):
        raise SbpError('Недействительный идентификатор запроса')
    if not isinstance(phone, str) or not re.fullmatch(r'\+7[0-9]{10}', phone):
        raise SbpError('Телефон должен быть в формате +7 и 10 цифр')
    if not isinstance(bank_name, str) or not 2 <= len(bank_name.strip()) <= 120:
        raise SbpError('Укажите банк получателя')
    bank_name = bank_name.strip()
    try:
        amount_rub = Decimal(amount_rub)
        minimum = Decimal(minimum)
        if not amount_rub.is_finite() or not minimum.is_finite() or amount_rub < minimum or amount_rub <= 0 or amount_rub >= Decimal('10000000000000000') or amount_rub != amount_rub.quantize(Decimal('0.01')):
            raise SbpError('Недопустимая сумма: укажите сумму в рублях с точностью до копейки')
    except (InvalidOperation, TypeError, ValueError) as e:
        if isinstance(e, SbpError): raise
        raise SbpError('Недопустимая сумма') from e
    wallet = db.query(Wallet).filter(Wallet.user_id == user_id).with_for_update().one_or_none()
    if wallet is None:
        raise SbpError('Кошелёк не найден')
    existing = db.query(ManualSbpWithdrawal).filter_by(user_id=user_id, request_key=request_key).one_or_none()
    if existing:
        if existing.phone != phone or existing.bank_name != bank_name or existing.amount_rub != amount_rub:
            raise Conflict('Идентификатор запроса уже использован с другими данными')
        return existing
    if wallet.available_rub is None or wallet.frozen_rub is None or wallet.available_rub < amount_rub or wallet.frozen_rub < 0:
        raise SbpError('Недостаточно доступных средств')
    withdrawal = ManualSbpWithdrawal(user_id=user_id, request_key=request_key, phone=phone, bank_name=bank_name, amount_rub=amount_rub, status='created')
    wallet.available_rub -= amount_rub
    wallet.frozen_rub += amount_rub
    db.add(withdrawal)
    db.flush()
    record_event(db, withdrawal, user_id, 'reserve')
    return withdrawal

def transition(db: Session, *, withdrawal_id: str, admin_id: str, action: str, note: str = '', bank_reference: str = '') -> ManualSbpWithdrawal:
    withdrawal = db.query(ManualSbpWithdrawal).filter_by(id=withdrawal_id).with_for_update().one_or_none()
    if withdrawal is None:
        raise SbpError('Заявка не найдена')
    rules = {'review': ('created',), 'approve': ('review',), 'claim': ('approved',), 'uncertain': ('processing',), 'reject': ('created','review','approved'), 'complete': ('processing','uncertain')}
    if action not in rules or withdrawal.status not in rules[action]:
        raise Conflict('Недопустимый переход статуса; обновите страницу')
    note = (note or '').strip()
    bank_reference = (bank_reference or '').strip()
    if len(note) > 500 or len(bank_reference) > 128:
        raise SbpError('Слишком длинная заметка или номер операции')
    if action == 'uncertain' and not note:
        raise SbpError('Укажите причину неопределённого статуса')
    if action == 'reject' and not note:
        raise SbpError('Укажите причину отказа')
    if action == 'complete':
        if len(bank_reference) < 4:
            raise SbpError('Укажите номер фактически подтверждённой банковской операции')
        if db.query(ManualSbpWithdrawal.id).filter_by(bank_reference=bank_reference).first():
            raise Conflict('Этот номер банковской операции уже используется')
    if action in ('reject', 'complete'):
        wallet = db.query(Wallet).filter_by(user_id=withdrawal.user_id).with_for_update().one_or_none()
        if wallet is None or wallet.frozen_rub is None or wallet.frozen_rub < withdrawal.amount_rub:
            raise Conflict('Заблокированная сумма не совпадает; требуется сверка')
        wallet.frozen_rub -= withdrawal.amount_rub
        if action == 'reject': wallet.available_rub += withdrawal.amount_rub
    if action == 'claim':
        withdrawal.processing_admin_id = admin_id
        withdrawal.processing_started_at = datetime.now(timezone.utc)
    withdrawal.status = {'review':'review', 'approve':'approved', 'claim':'processing', 'uncertain':'uncertain', 'reject':'rejected', 'complete':'completed'}[action]
    withdrawal.decision_note = note or None
    if action == 'complete': withdrawal.bank_reference = bank_reference
    record_event(db, withdrawal, admin_id, action)
    return withdrawal
