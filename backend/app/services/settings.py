from sqlalchemy.orm import Session
from app.models.social import SystemSetting

def get_setting(db: Session, key: str, default: str | None = None) -> str | None:
    s = db.query(SystemSetting).filter(SystemSetting.key == key).first()
    return s.value if s else default

def set_setting(db: Session, key: str, value: str):
    s = db.query(SystemSetting).filter(SystemSetting.key == key).first()
    if s:
        s.value = value
    else:
        s = SystemSetting(key=key, value=value)
        db.add(s)
    db.commit()
    db.refresh(s)
    return s
