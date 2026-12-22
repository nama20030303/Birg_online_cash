"""Experimental manual SBP requests. Not connected to a bank."""
from sqlalchemy import Column, String, Numeric, DateTime, ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.sql import func
from app.database import Base
from app.models.user import gen_uuid

class ManualSbpWithdrawal(Base):
    __tablename__ = 'manual_sbp_withdrawals'
    __table_args__ = (
        UniqueConstraint('user_id', 'request_key', name='uq_sbp_user_request'),
        UniqueConstraint('bank_reference', name='uq_sbp_bank_reference'),
        CheckConstraint('amount_rub > 0', name='ck_sbp_amount_positive'),
        CheckConstraint("status IN ('created', 'review', 'approved', 'processing', 'uncertain', 'completed', 'rejected')", name='ck_sbp_status'),
    )
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False, index=True)
    request_key = Column(String(36), nullable=False)
    phone = Column(String(12), nullable=False)
    bank_name = Column(String(120), nullable=False)
    amount_rub = Column(Numeric(18, 2), nullable=False)
    status = Column(String(16), nullable=False, default='created')
    processing_admin_id = Column(String(36), ForeignKey('admin_users.id'), nullable=True)
    processing_started_at = Column(DateTime(timezone=True), nullable=True)
    bank_reference = Column(String(128), nullable=True)
    decision_note = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

class ManualSbpEvent(Base):
    __tablename__ = 'manual_sbp_events'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    withdrawal_id = Column(String(36), ForeignKey('manual_sbp_withdrawals.id'), nullable=False, index=True)
    actor_id = Column(String(36), nullable=False)
    action = Column(String(32), nullable=False)
    amount_rub = Column(Numeric(18, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class SbpLedgerEntry(Base):
    """Append-only paired movements for SBP reserves; not a platform-wide ledger."""
    __tablename__ = 'sbp_ledger_entries'
    __table_args__ = (
        UniqueConstraint('event_id', 'account', name='uq_sbp_ledger_event_account'),
        CheckConstraint("account IN ('available','frozen','settled')", name='ck_sbp_ledger_account'),
        CheckConstraint('amount_rub <> 0', name='ck_sbp_ledger_nonzero'),
    )
    id = Column(String(36), primary_key=True, default=gen_uuid)
    event_id = Column(String(36), ForeignKey('manual_sbp_events.id'), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False, index=True)
    account = Column(String(16), nullable=False)
    amount_rub = Column(Numeric(18, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
