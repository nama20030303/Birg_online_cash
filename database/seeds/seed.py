"""Seed default settings and provider. Run: python database/seeds/seed.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../backend"))
os.environ.setdefault("DATABASE_URL", "postgresql+psycopg2://playearn:playearn@localhost:5432/playearn")
from app.database import SessionLocal
from app.models.social import SystemSetting
from app.models.task import TaskProvider

def seed():
    db = SessionLocal()
    defaults = {
        "platform_share_percent": "35",
        "referral_percent": "10",
        "min_withdrawal_rub": "100",
        "withdrawal_fee_percent": "2",
        "news_welcome": "Добро пожаловать в PlayEarn!",
    }
    for k, v in defaults.items():
        if not db.query(SystemSetting).filter(SystemSetting.key == k).first():
            db.add(SystemSetting(key=k, value=v))
    if not db.query(TaskProvider).filter(TaskProvider.slug == "offerwallapi").first():
        db.add(TaskProvider(name="OfferwallAPI", slug="offerwallapi", is_active=True))
    db.commit()
    print("Seed done")

if __name__ == "__main__":
    seed()
