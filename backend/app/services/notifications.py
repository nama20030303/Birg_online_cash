from sqlalchemy.orm import Session
from app.models.social import Notification

def notify(db: Session, user_id: str, title: str, body: str = "", type: str = "info"):
    n = Notification(user_id=user_id, title=title, body=body, type=type)
    db.add(n)
    db.commit()
    db.refresh(n)
    return n
