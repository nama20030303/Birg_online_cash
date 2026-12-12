from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.security.deps import get_current_user
from app.models.user import User
from app.models.social import SupportTicket, SupportMessage

router = APIRouter(prefix="/support", tags=["support"])

class TicketCreate(BaseModel):
    subject: str
    category: str = "general"
    message: str

@router.post("/tickets", status_code=201)
def create_ticket(body: TicketCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = SupportTicket(user_id=user.id, subject=body.subject, category=body.category)
    db.add(t)
    db.commit()
    db.refresh(t)
    m = SupportMessage(ticket_id=t.id, sender_id=user.id, is_admin=False, body=body.message)
    db.add(m)
    db.commit()
    return {"id": t.id, "status": t.status}

@router.get("/tickets")
def list_tickets(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(SupportTicket).filter(SupportTicket.user_id == user.id).order_by(SupportTicket.created_at.desc()).all()
    out = []
    for t in rows:
        msgs = db.query(SupportMessage).filter(SupportMessage.ticket_id == t.id).order_by(SupportMessage.created_at).all()
        out.append({"id": t.id, "subject": t.subject, "category": t.category, "status": t.status, "messages": [{"id": m.id, "body": m.body, "is_admin": m.is_admin, "created_at": str(m.created_at)} for m in msgs]})
    return out

@router.post("/tickets/{tid}/reply")
def reply(tid: str, body: TicketCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = db.query(SupportTicket).filter(SupportTicket.id == tid, SupportTicket.user_id == user.id).first()
    if not t:
        raise HTTPException(404, "Обращение не найдено")
    m = SupportMessage(ticket_id=t.id, sender_id=user.id, is_admin=False, body=body.message)
    db.add(m)
    db.commit()
    return {"message": "ok"}
