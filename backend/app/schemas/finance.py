from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal

class WithdrawalCreate(BaseModel):
    network: str = Field(pattern="^(TRC20|TON)$")
    wallet_address: str = Field(min_length=10, max_length=255)
    amount_rub: Decimal = Field(gt=0)

class WithdrawalResponse(BaseModel):
    id: str
    network: str
    wallet_address: str
    amount_rub: Decimal
    amount_usdt: Decimal
    fee_rub: Decimal
    status: str
    created_at: Optional[str] = None

class TransactionResponse(BaseModel):
    id: str
    type: str
    amount_rub: Decimal
    amount_usdt: Optional[Decimal] = None
    description: Optional[str] = None
    created_at: Optional[str] = None
