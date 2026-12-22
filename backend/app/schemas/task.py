from pydantic import BaseModel
from typing import Optional, List
from decimal import Decimal

class TaskResponse(BaseModel):
    id: str
    provider_offer_id: Optional[str] = None
    title: str
    description: Optional[str] = None
    category: str
    reward_rub: Optional[Decimal] = None
    reward_usdt: Optional[Decimal] = None
    estimated_seconds: Optional[int] = None
    url: Optional[str] = None
    provider_name: Optional[str] = None
    popularity: int = 0

class CompletionResponse(BaseModel):
    id: str
    task_id: Optional[str] = None
    status: str
    reward_rub: Optional[Decimal] = None
    user_reward_rub: Optional[Decimal] = None
    created_at: Optional[str] = None
