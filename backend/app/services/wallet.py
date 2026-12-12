from decimal import Decimal
from sqlalchemy.orm import Session
from app.models.finance import Wallet, Transaction
from app.models.user import User

def get_or_create_wallet(db: Session, user_id: str) -> Wallet:
    w = db.query(Wallet).filter(Wallet.user_id == user_id).first()
    if not w:
        w = Wallet(user_id=user_id, available_rub=Decimal("0"), frozen_rub=Decimal("0"), pending_rub=Decimal("0"), total_earned_rub=Decimal("0"), available_usdt=Decimal("0"))
        db.add(w)
        db.commit()
        db.refresh(w)
    return w

def credit_wallet(db: Session, user_id: str, amount_rub: Decimal, amount_usdt: Decimal | None, tx_type: str, description: str, reference_id: str | None = None) -> Wallet:
    """Credit available balance. All amounts Decimal. Never allow negative via this path."""
    if amount_rub < 0:
        raise ValueError("Credit amount must be non-negative")
    wallet = get_or_create_wallet(db, user_id)
    wallet.available_rub = Decimal(wallet.available_rub) + amount_rub
    wallet.total_earned_rub = Decimal(wallet.total_earned_rub) + amount_rub
    if amount_usdt is not None:
        wallet.available_usdt = Decimal(wallet.available_usdt) + amount_usdt
    tx = Transaction(user_id=user_id, type=tx_type, amount_rub=amount_rub, amount_usdt=amount_usdt, currency="RUB", balance_after_rub=wallet.available_rub, description=description, reference_id=reference_id)
    db.add(tx)
    db.commit()
    db.refresh(wallet)
    return wallet

def debit_wallet(db: Session, user_id: str, amount_rub: Decimal, tx_type: str, description: str, reference_id: str | None = None) -> Wallet:
    if amount_rub < 0:
        raise ValueError("Debit amount must be non-negative")
    wallet = get_or_create_wallet(db, user_id)
    if Decimal(wallet.available_rub) < amount_rub:
        raise ValueError("Недостаточно средств")
    wallet.available_rub = Decimal(wallet.available_rub) - amount_rub
    tx = Transaction(user_id=user_id, type=tx_type, amount_rub=-amount_rub, currency="RUB", balance_after_rub=wallet.available_rub, description=description, reference_id=reference_id)
    db.add(tx)
    db.commit()
    db.refresh(wallet)
    return wallet

def freeze_for_withdrawal(db: Session, user_id: str, amount_rub: Decimal) -> Wallet:
    wallet = get_or_create_wallet(db, user_id)
    if Decimal(wallet.available_rub) < amount_rub:
        raise ValueError("Недостаточно средств")
    wallet.available_rub = Decimal(wallet.available_rub) - amount_rub
    wallet.frozen_rub = Decimal(wallet.frozen_rub) + amount_rub
    db.commit()
    db.refresh(wallet)
    return wallet

def unfreeze(db: Session, user_id: str, amount_rub: Decimal) -> Wallet:
    wallet = get_or_create_wallet(db, user_id)
    wallet.frozen_rub = Decimal(wallet.frozen_rub) - amount_rub
    wallet.available_rub = Decimal(wallet.available_rub) + amount_rub
    db.commit()
    db.refresh(wallet)
    return wallet
