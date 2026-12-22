from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from decimal import Decimal
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.security.deps import get_current_admin
from app.models.user import User, AdminLog
from app.models.task import Task, TaskProvider, TaskCompletion
from app.models.finance import Withdrawal, Transaction
from app.models.social import SystemSetting
from app.services.settings import set_setting, get_setting
from app.services.wallet import credit_wallet, debit_wallet, get_or_create_wallet

router = APIRouter(prefix="/admin", tags=["admin"])

class SettingUpdate(BaseModel):
    key: str
    value: str

class BalanceAdjust(BaseModel):
    user_id: str
    amount_rub: Decimal
    reason: str

class WithdrawalAction(BaseModel):
    action: str  # approve, reject, complete
    tx_hash: Optional[str] = None
    note: Optional[str] = None

def _log(db: Session, admin_id: str, action: str, target_type: str = "", target_id: str = "", details: str = ""):
    db.add(AdminLog(admin_id=admin_id, action=action, target_type=target_type, target_id=target_id, details=details))
    db.commit()

@router.get("/stats")
def stats(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_tasks = db.query(func.count(TaskCompletion.id)).scalar() or 0
    total_paid = db.query(func.coalesce(func.sum(Transaction.amount_rub), 0)).filter(Transaction.amount_rub > 0).scalar() or 0
    pending_w = db.query(func.count(Withdrawal.id)).filter(Withdrawal.status.in_(["created", "checking", "approved"])).scalar() or 0
    return {"users": total_users, "completions": total_tasks, "paid_rub": float(total_paid), "pending_withdrawals": pending_w}

@router.get("/users")
def list_users(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    rows = db.query(User).order_by(User.created_at.desc()).limit(100).all()
    return [{"id": u.id, "email": u.email, "is_active": u.is_active, "is_blocked": u.is_blocked, "referral_code": u.referral_code, "created_at": str(u.created_at)} for u in rows]

@router.post("/users/{uid}/block")
def block_user(uid: str, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == uid).first()
    if not u: raise HTTPException(404, "User not found")
    u.is_blocked = True
    db.commit()
    _log(db, admin.get("sub", ""), "block_user", "user", uid)
    return {"message": "blocked"}

@router.post("/users/{uid}/unblock")
def unblock_user(uid: str, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == uid).first()
    if not u: raise HTTPException(404, "User not found")
    u.is_blocked = False
    db.commit()
    _log(db, admin.get("sub", ""), "unblock_user", "user", uid)
    return {"message": "unblocked"}

@router.post("/balance/adjust")
def adjust_balance(body: BalanceAdjust, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == body.user_id).first()
    if not u: raise HTTPException(404, "User not found")
    if body.amount_rub > 0:
        credit_wallet(db, u.id, body.amount_rub, None, "adjustment", body.reason)
    else:
        debit_wallet(db, u.id, abs(body.amount_rub), "adjustment", body.reason)
    _log(db, admin.get("sub", ""), "balance_adjust", "user", u.id, f"{body.amount_rub} RUB: {body.reason}")
    return {"message": "adjusted"}

@router.get("/withdrawals")
def list_withdrawals(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    rows = db.query(Withdrawal).order_by(Withdrawal.created_at.desc()).limit(100).all()
    return [{"id": w.id, "user_id": w.user_id, "network": w.network, "wallet_address": w.wallet_address, "amount_rub": float(w.amount_rub), "amount_usdt": float(w.amount_usdt), "status": w.status, "tx_hash": w.tx_hash} for w in rows]

@router.post("/withdrawals/{wid}/action")
def withdrawal_action(wid: str, body: WithdrawalAction, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    w = db.query(Withdrawal).filter(Withdrawal.id == wid).first()
    if not w: raise HTTPException(404, "Withdrawal not found")
    if body.action == "approve":
        w.status = "approved"
    elif body.action == "reject":
        w.status = "rejected"
        # unfreeze
        wallet = get_or_create_wallet(db, w.user_id)
        wallet.frozen_rub = Decimal(wallet.frozen_rub) - Decimal(w.amount_rub)
        wallet.available_rub = Decimal(wallet.available_rub) + Decimal(w.amount_rub)
    elif body.action == "complete":
        if not body.tx_hash:
            raise HTTPException(400, "tx_hash required to complete")
        w.status = "completed"
        w.tx_hash = body.tx_hash
        wallet = get_or_create_wallet(db, w.user_id)
        wallet.frozen_rub = Decimal(wallet.frozen_rub) - Decimal(w.amount_rub)
    else:
        raise HTTPException(400, "Unknown action")
    if body.note: w.admin_note = body.note
    db.commit()
    _log(db, admin.get("sub", ""), f"withdrawal_{body.action}", "withdrawal", wid)
    return {"message": "ok", "status": w.status}

@router.get("/providers")
def list_providers(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    rows = db.query(TaskProvider).all()
    return [{"id": p.id, "name": p.name, "slug": p.slug, "is_active": p.is_active} for p in rows]

@router.post("/settings")
def update_setting(body: SettingUpdate, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    set_setting(db, body.key, body.value)
    _log(db, admin.get("sub", ""), "update_setting", "setting", body.key, body.value)
    return {"message": "ok"}

@router.get("/settings")
def get_settings_list(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    rows = db.query(SystemSetting).all()
    return [{"key": s.key, "value": s.value} for s in rows]
