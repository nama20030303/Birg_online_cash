from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from decimal import Decimal
from app.database import get_db
from app.security.deps import get_current_user
from app.models.user import User
from app.models.social import Referral, ReferralReward
from app.models.task import TaskCompletion
from app.config import get_settings

router = APIRouter(prefix="/referrals", tags=["referrals"])

@router.get("/me")
def my_referrals(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    refs = db.query(Referral).filter(Referral.referrer_id == user.id).all()
    rewards = db.query(ReferralReward).filter(ReferralReward.referrer_id == user.id).all()
    total = sum((Decimal(r.amount_rub) for r in rewards), Decimal(0))
    return {"referral_code": user.referral_code, "referral_link": f"{get_settings().frontend_url}/register?ref={user.referral_code}", "invited": len(refs), "active": db.query(TaskCompletion.user_id).filter(TaskCompletion.user_id.in_([r.referred_id for r in refs]), TaskCompletion.status == "credited").distinct().count(), "total_earned_rub": total, "rewards": [{"id": r.id, "amount_rub": Decimal(r.amount_rub), "created_at": str(r.created_at)} for r in rewards]}
