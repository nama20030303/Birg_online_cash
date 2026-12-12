from pydantic import BaseModel
from typing import Optional
from decimal import Decimal

class ProfileUpdate(BaseModel):
    display_name: Optional[str] = None
    phone: Optional[str] = None
    country: Optional[str] = None
    language: Optional[str] = None

class WalletResponse(BaseModel):
    available_rub: Decimal
    frozen_rub: Decimal
    pending_rub: Decimal
    total_earned_rub: Decimal
    available_usdt: Decimal
    usdt_rub_rate: Decimal

class UserResponse(BaseModel):
    id: str
    email: str
    is_active: bool
    email_verified: bool
    referral_code: str
    display_name: Optional[str] = None
    wallet: Optional[WalletResponse] = None
