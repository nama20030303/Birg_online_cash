from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.security.deps import get_current_user
from app.models.user import User
from app.models.social import Notification

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.get("")
def list_notifications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Notification).filter(Notification.user_id == user.id).order_by(Notification.created_at.desc()).limit(50).all()
    return [{"id": r.id, "title": r.title, "body": r.body, "type": r.type, "is_read": r.is_read, "created_at": str(r.created_at)} for r in rows]

@router.post("/{nid}/read")
def mark_read(nid: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    n = db.query(Notification).filter(Notification.id == nid, Notification.user_id == user.id).first()
    if n:
        n.is_read = True
        db.commit()
    return {"message": "ok"}
