import uuid
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Numeric, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

def gen_uuid():
    return str(uuid.uuid4())

class Wallet(Base):
    __tablename__ = "wallets"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    available_rub = Column(Numeric(18, 8), default=0)
    frozen_rub = Column(Numeric(18, 8), default=0)
    pending_rub = Column(Numeric(18, 8), default=0)
    total_earned_rub = Column(Numeric(18, 8), default=0)
    available_usdt = Column(Numeric(18, 8), default=0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    user = relationship("User", back_populates="wallet")

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(32), nullable=False, index=True)  # task_reward, referral, withdrawal, adjustment, chargeback
    amount_rub = Column(Numeric(18, 8), nullable=False)
    amount_usdt = Column(Numeric(18, 8), nullable=True)
    currency = Column(String(8), default="RUB")
    balance_after_rub = Column(Numeric(18, 8), nullable=True)
    description = Column(Text, nullable=True)
    reference_id = Column(String(255), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Withdrawal(Base):
    __tablename__ = "withdrawals"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    network = Column(String(32), nullable=False)  # TRC20, TON
    wallet_address = Column(String(255), nullable=False)
    amount_rub = Column(Numeric(18, 8), nullable=False)
    amount_usdt = Column(Numeric(18, 8), nullable=False)
    fee_rub = Column(Numeric(18, 8), default=0)
    rate_rub_per_usdt = Column(Numeric(18, 8), nullable=False)
    status = Column(String(32), default="created")  # created, checking, approved, sent, completed, rejected
    admin_note = Column(Text, nullable=True)
    tx_hash = Column(String(255), nullable=True)
    provider_ref = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class ExchangeRate(Base):
    __tablename__ = "exchange_rates"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    pair = Column(String(16), default="USDT/RUB", index=True)
    rate = Column(Numeric(18, 8), nullable=False)
    source = Column(String(64), default="admin")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
