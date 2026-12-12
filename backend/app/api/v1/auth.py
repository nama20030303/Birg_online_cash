import secrets
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserProfile, UserSession
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, RefreshRequest, VerifyEmailRequest, ForgotPasswordRequest, ResetPasswordRequest, ChangePasswordRequest
from app.security.passwords import hash_password, verify_password
from app.security.tokens import create_access_token, generate_verification_token
from app.services.wallet import get_or_create_wallet
from app.services.referrals import create_referral
from app.security.deps import get_current_user
import hashlib

router = APIRouter(prefix="/auth", tags=["auth"])

def _hash_token(t: str) -> str:
    return hashlib.sha256(t.encode()).hexdigest()

@router.post("/register", status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email.lower()).first():
        raise HTTPException(400, "Пользователь с таким email уже существует")
    ref_code = secrets.token_urlsafe(6).replace("-", "").replace("_", "")[:8].upper()
    while db.query(User).filter(User.referral_code == ref_code).first():
        ref_code = secrets.token_urlsafe(6).replace("-", "").replace("_", "")[:8].upper()
    referred_by = None
    if body.referral_code:
        ref = db.query(User).filter(User.referral_code == body.referral_code.upper()).first()
        if ref:
            referred_by = ref.id
    user = User(email=body.email.lower(), password_hash=hash_password(body.password), referral_code=ref_code, referred_by=referred_by, email_verification_token=generate_verification_token())
    db.add(user)
    db.commit()
    db.refresh(user)
    profile = UserProfile(user_id=user.id, display_name=body.display_name)
    db.add(profile)
    get_or_create_wallet(db, user.id)
    if referred_by:
        create_referral(db, referred_by, user.id)
    db.commit()
    # TODO: send verification email via SMTP if configured
    return {"id": user.id, "email": user.email, "message": "Регистрация создана. Отправка писем подтверждения пока не реализована."}

@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower()).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Неверный email или пароль")
    if user.is_blocked:
        raise HTTPException(403, "Аккаунт заблокирован")
    user.last_login_at = datetime.now(timezone.utc)
    access = create_access_token(user.id)
    refresh_raw = secrets.token_urlsafe(48)
    session = UserSession(user_id=user.id, refresh_token_hash=_hash_token(refresh_raw), user_agent=request.headers.get("user-agent"), ip_address=request.client.host if request.client else None, expires_at=datetime.now(timezone.utc) + timedelta(days=30))
    db.add(session)
    db.commit()
    return TokenResponse(access_token=access, refresh_token=refresh_raw)

@router.post("/refresh", response_model=TokenResponse)
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    h = _hash_token(body.refresh_token)
    sess = db.query(UserSession).filter(UserSession.refresh_token_hash == h, UserSession.revoked == False).first()
    if not sess or sess.expires_at < datetime.now(timezone.utc):
        raise HTTPException(401, "Недействительная сессия")
    access = create_access_token(sess.user_id)
    return TokenResponse(access_token=access, refresh_token=body.refresh_token)

@router.post("/verify-email")
def verify_email(body: VerifyEmailRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email_verification_token == body.token).first()
    if not user:
        raise HTTPException(400, "Недействительный токен")
    user.email_verified = True
    user.email_verification_token = None
    db.commit()
    return {"message": "Email подтверждён"}

@router.post("/forgot-password")
def forgot_password(body: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.lower()).first()
    if user:
        user.password_reset_token = generate_verification_token()
        db.commit()
        # TODO: send email
    return {"message": "Восстановление пароля по email пока не реализовано"}

@router.post("/reset-password")
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.password_reset_token == body.token).first()
    if not user:
        raise HTTPException(400, "Недействительный токен")
    user.password_hash = hash_password(body.new_password)
    user.password_reset_token = None
    db.commit()
    return {"message": "Пароль изменён"}

@router.post("/change-password")
def change_password(body: ChangePasswordRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(400, "Текущий пароль неверен")
    user.password_hash = hash_password(body.new_password)
    db.commit()
    return {"message": "Пароль изменён"}

@router.post("/logout-all")
def logout_all(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(UserSession).filter(UserSession.user_id == user.id).update({"revoked": True})
    db.commit()
    return {"message": "Выход из всех устройств выполнен"}
