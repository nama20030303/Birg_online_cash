from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from decimal import Decimal
from app.database import get_db
from app.security.deps import get_current_user
from app.models.user import User
from app.models.finance import Withdrawal, Transaction
from app.schemas.finance import WithdrawalCreate, WithdrawalResponse, TransactionResponse
from app.services.wallet import get_or_create_wallet, freeze_for_withdrawal, unfreeze
from app.services.settings import get_setting
from app.payments.manual import ManualPayoutProvider
from app.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/finance", tags=["finance"])

@router.get("/wallet")
def wallet(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    w = get_or_create_wallet(db, user.id)
    rate = Decimal(get_setting(db, "usdt_rub_rate", str(settings.usdt_rub_rate)))
    return {"available_rub": Decimal(w.available_rub), "frozen_rub": Decimal(w.frozen_rub), "pending_rub": Decimal(w.pending_rub), "total_earned_rub": Decimal(w.total_earned_rub), "available_usdt": Decimal(w.available_usdt), "usdt_rub_rate": rate, "available_usdt_equiv": Decimal(w.available_rub) / rate if rate > 0 else None}

@router.get("/transactions", response_model=list[TransactionResponse])
def transactions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Transaction).filter(Transaction.user_id == user.id).order_by(Transaction.created_at.desc()).limit(100).all()
    return [TransactionResponse(id=r.id, type=r.type, amount_rub=Decimal(r.amount_rub), amount_usdt=r.amount_usdt, description=r.description, created_at=str(r.created_at)) for r in rows]

@router.post("/withdrawals", response_model=WithdrawalResponse, status_code=201)
def create_withdrawal(body: WithdrawalCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    provider = ManualPayoutProvider()
    if not provider.validate_address(body.network, body.wallet_address):
        raise HTTPException(400, "Некорректный адрес кошелька")
    min_w = Decimal(get_setting(db, "min_withdrawal_rub", str(settings.min_withdrawal_rub)))
    fee_pct = Decimal(get_setting(db, "withdrawal_fee_percent", str(settings.withdrawal_fee_percent)))
    if body.amount_rub < min_w:
        raise HTTPException(400, f"Минимальная сумма вывода — {min_w} ₽")
    fee = (body.amount_rub * fee_pct) / Decimal("100")
    net_rub = body.amount_rub - fee
    rate = Decimal(get_setting(db, "usdt_rub_rate", str(settings.usdt_rub_rate)))
    amount_usdt = net_rub / rate if rate else Decimal(0)
    try:
        freeze_for_withdrawal(db, user.id, body.amount_rub)
    except ValueError as e:
        raise HTTPException(400, str(e))
    w = Withdrawal(user_id=user.id, network=body.network, wallet_address=body.wallet_address, amount_rub=body.amount_rub, amount_usdt=amount_usdt, fee_rub=fee, rate_rub_per_usdt=rate, status="created")
    db.add(w)
    db.commit()
    db.refresh(w)
    return WithdrawalResponse(id=w.id, network=w.network, wallet_address=w.wallet_address, amount_rub=Decimal(w.amount_rub), amount_usdt=Decimal(w.amount_usdt), fee_rub=Decimal(w.fee_rub), status=w.status, created_at=str(w.created_at))

@router.get("/withdrawals", response_model=list[WithdrawalResponse])
def list_withdrawals(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Withdrawal).filter(Withdrawal.user_id == user.id).order_by(Withdrawal.created_at.desc()).limit(100).all()
    return [WithdrawalResponse(id=r.id, network=r.network, wallet_address=r.wallet_address, amount_rub=Decimal(r.amount_rub), amount_usdt=Decimal(r.amount_usdt), fee_rub=Decimal(r.fee_rub), status=r.status, created_at=str(r.created_at)) for r in rows]
