from decimal import Decimal
from sqlalchemy.orm import Session
from app.models.social import Referral, ReferralReward
from app.services.wallet import credit_wallet
from app.services.notifications import notify
from app.config import get_settings

settings = get_settings()

def create_referral(db: Session, referrer_id: str, referred_id: str):
    if referrer_id == referred_id:
        return None  # no self-referral
    existing = db.query(Referral).filter(Referral.referred_id == referred_id).first()
    if existing:
        return existing
    r = Referral(referrer_id=referrer_id, referred_id=referred_id)
    db.add(r)
    db.commit()
    db.refresh(r)
    return r

def reward_referrer(db: Session, referrer_id: str, referred_id: str, base_reward_rub: Decimal, completion_id: str | None = None):
    if referrer_id == referred_id:
        return None
    reward = (base_reward_rub * Decimal(str(settings.referral_percent))) / Decimal("100")
    if reward <= 0:
        return None
    rr = ReferralReward(referrer_id=referrer_id, referred_id=referred_id, amount_rub=reward, source_completion_id=completion_id)
    db.add(rr)
    db.commit()
    credit_wallet(db, referrer_id, reward, None, "referral", f"Реферальное вознаграждение", completion_id)
    notify(db, referrer_id, "Реферальное вознаграждение", f"Вы получили {reward} ₽ за активность реферала.", "referral")
    return rr
