"""Experimental API design. Disabled by the global safety guard."""
from decimal import Decimal
from typing import Literal
from datetime import datetime, timedelta, timezone
from collections import defaultdict, deque
from threading import Lock
from time import monotonic
from jose import jwt
from uuid import UUID
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.security.deps import get_current_admin, get_current_user
from app.models.user import User, AdminUser
from app.config import get_settings
from app.security.sandbox import sandbox_enabled
from app.security.passwords import verify_password
from app.models.sbp import ManualSbpWithdrawal
from app.services.manual_sbp import create_request, transition, Conflict, SbpError

router = APIRouter(prefix='/manual-sbp', tags=['experimental-manual-sbp'])

class AdminLogin(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=72)

# Only used in the isolated single-process sandbox. Not a production rate limiter.
_attempts = defaultdict(deque)
_attempt_lock = Lock()

@router.get('/status')
def status():
    return {'sandbox': sandbox_enabled(get_settings()), 'real_payouts': False}

@router.post('/admin/login')
def sandbox_login(body: AdminLogin, request: Request, db: Session = Depends(get_db)):
    now = monotonic()
    key = request.client.host if request.client else 'unknown'
    with _attempt_lock:
        attempts = _attempts[key]
        while attempts and now - attempts[0] > 60: attempts.popleft()
        if len(attempts) >= 5: raise HTTPException(429, 'Слишком много попыток, попробуйте позже')
        attempts.append(now)
    admin = db.query(AdminUser).filter(AdminUser.email == body.email.lower(), AdminUser.is_active == True).first()
    if not admin or not verify_password(body.password, admin.password_hash):
        raise HTTPException(401, 'Неверный логин или пароль')
    settings = get_settings()
    token = jwt.encode({'sub': admin.id, 'type':'admin', 'exp':datetime.now(timezone.utc) + timedelta(minutes=15)}, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return {'access_token': token, 'token_type': 'bearer'}

class RequestBody(BaseModel):
    request_key: UUID
    phone: str = Field(min_length=12, max_length=12)
    bank_name: str = Field(min_length=2, max_length=120)
    amount_rub: Decimal = Field(gt=0, max_digits=18, decimal_places=2, allow_inf_nan=False)

class ActionBody(BaseModel):
    action: Literal['review', 'approve', 'claim', 'uncertain', 'reject', 'complete']
    note: str = Field(default='', max_length=500)
    bank_reference: str = Field(default='', max_length=128)

def serialize(row):
    return {'id': row.id, 'phone': row.phone, 'bank_name': row.bank_name,
            'amount_rub': str(row.amount_rub), 'status': row.status,
            'bank_reference': row.bank_reference, 'created_at': str(row.created_at)}

def handle_error(e):
    if isinstance(e, IntegrityError):
        raise HTTPException(409, 'Конфликт заявки или номера операции; обновите страницу') from e
    raise HTTPException(409 if isinstance(e, Conflict) else 400, str(e)) from e

@router.post('/requests')
def submit(body: RequestBody, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        row = create_request(db, user_id=user.id, request_key=str(body.request_key), phone=body.phone,
                             bank_name=body.bank_name, amount_rub=body.amount_rub, minimum=Decimal('100.00'))
        db.commit()
        return serialize(row)
    except (SbpError, IntegrityError) as e:
        db.rollback(); handle_error(e)

@router.get('/requests')
def mine(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(ManualSbpWithdrawal).filter_by(user_id=user.id).order_by(ManualSbpWithdrawal.created_at.desc()).limit(100).all()
    return [serialize(row) for row in rows]

@router.get('/admin/requests')
def all_requests(admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    rows = db.query(ManualSbpWithdrawal).order_by(ManualSbpWithdrawal.created_at.desc()).limit(100).all()
    return [{**serialize(row), 'user_id': row.user_id} for row in rows]

@router.post('/admin/requests/{withdrawal_id}/action')
def act(withdrawal_id: str, body: ActionBody, admin=Depends(get_current_admin), db: Session = Depends(get_db)):
    try:
        row = transition(db, withdrawal_id=withdrawal_id, admin_id=admin['sub'], action=body.action, note=body.note, bank_reference=body.bank_reference)
        db.commit()
        return serialize(row)
    except (SbpError, IntegrityError) as e:
        db.rollback(); handle_error(e)
