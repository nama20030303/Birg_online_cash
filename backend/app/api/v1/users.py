from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from decimal import Decimal
from app.database import get_db
from app.security.deps import get_current_user
from app.models.user import User
from app.schemas.user import ProfileUpdate, UserResponse, WalletResponse
from app.services.wallet import get_or_create_wallet
from app.services.settings import get_setting
from app.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    w = get_or_create_wallet(db, user.id)
    rate = Decimal(get_setting(db, "usdt_rub_rate", str(settings.usdt_rub_rate)))
    return UserResponse(id=user.id, email=user.email, is_active=user.is_active, email_verified=user.email_verified, referral_code=user.referral_code, display_name=user.profile.display_name if user.profile else None, wallet=WalletResponse(available_rub=Decimal(w.available_rub), frozen_rub=Decimal(w.frozen_rub), pending_rub=Decimal(w.pending_rub), total_earned_rub=Decimal(w.total_earned_rub), available_usdt=Decimal(w.available_usdt), usdt_rub_rate=rate))

@router.patch("/me/profile")
def update_profile(body: ProfileUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile:
        if body.display_name is not None: user.profile.display_name = body.display_name
        if body.phone is not None: user.profile.phone = body.phone
        if body.country is not None: user.profile.country = body.country
        if body.language is not None: user.profile.language = body.language
        db.commit()
    return {"message": "Профиль обновлён"}
