"""Experimental API design. Disabled by the global safety guard."""
from decimal import Decimal
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from redis import Redis
from app.database import get_db
from app.security.deps import oauth2_scheme, get_current_user
from app.models.user import User, AdminLog
from app.config import get_settings
from app.security.sandbox import sandbox_enabled
from app.security.sandbox_mfa import get_key
from app.security.admin_mfa import (login, authenticate, revoke, RedisLoginLimiter,
                                     AuthenticationFailed, AuthenticationUnavailable, TooManyAttempts)
from app.models.sbp import ManualSbpWithdrawal
from app.services.manual_sbp import create_request, transition, Conflict, SbpError

router = APIRouter(prefix='/manual-sbp', tags=['experimental-manual-sbp'])

class AdminLogin(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=72)
    otp: str = Field(pattern=r'^[0-9]{6}$')

def get_mfa_key():
    try:
        return get_key()
    except (OSError, ValueError, RuntimeError) as e:
        raise HTTPException(503, 'Тестовая MFA недоступна') from e

def get_admin_limiter():
    redis = Redis.from_url(get_settings().redis_url, socket_connect_timeout=1, socket_timeout=1)
    return RedisLoginLimiter(redis)

def get_sbp_admin(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    if not token:
        raise HTTPException(401, 'Требуется вход администратора')
    try:
        return authenticate(db, token)
    except AuthenticationFailed as e:
        raise HTTPException(403, 'Сессия администратора недействительна') from e

@router.get('/status')
def status(response: Response):
    response.headers['Cache-Control'] = 'no-store'
    return {'sandbox': sandbox_enabled(get_settings()), 'real_payouts': False}

@router.post('/admin/login')
def sandbox_login(body: AdminLogin, request: Request, response: Response, db: Session = Depends(get_db),
                  key: bytes = Depends(get_mfa_key), limiter = Depends(get_admin_limiter)):
    response.headers['Cache-Control'] = 'no-store'
    try:
        token = login(db, email=body.email.strip(), password=body.password, otp=body.otp,
                      source=request.client.host if request.client else 'unknown', key=key, limiter=limiter)
        admin = authenticate(db, token)
        db.add(AdminLog(admin_id=admin.id, action='sandbox_mfa_login', target_type='admin', target_id=admin.id))
        db.commit()
    except AuthenticationFailed as e:
        db.rollback(); raise HTTPException(401, 'Неверный логин, пароль или код') from e
    except TooManyAttempts as e:
        db.rollback(); raise HTTPException(429, 'Слишком много попыток, попробуйте позже') from e
    except AuthenticationUnavailable as e:
        db.rollback(); raise HTTPException(503, 'Защита входа недоступна') from e
    return {'access_token': token, 'token_type': 'bearer'}

@router.post('/admin/logout')
def sandbox_logout(admin = Depends(get_sbp_admin), token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    revoke(db, token)
    db.add(AdminLog(admin_id=admin.id, action='sandbox_mfa_logout', target_type='admin', target_id=admin.id))
    db.commit()
    return {'message': 'Сессия завершена'}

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
def all_requests(admin=Depends(get_sbp_admin), db: Session = Depends(get_db)):
    rows = db.query(ManualSbpWithdrawal).order_by(ManualSbpWithdrawal.created_at.desc()).limit(100).all()
    return [{**serialize(row), 'user_id': row.user_id} for row in rows]

@router.post('/admin/requests/{withdrawal_id}/action')
def act(withdrawal_id: str, body: ActionBody, admin=Depends(get_sbp_admin), db: Session = Depends(get_db)):
    try:
        row = transition(db, withdrawal_id=withdrawal_id, admin_id=admin.id, action=body.action, note=body.note, bank_reference=body.bank_reference)
        db.commit()
        return serialize(row)
    except (SbpError, IntegrityError) as e:
        db.rollback(); handle_error(e)
