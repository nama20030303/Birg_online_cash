from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from decimal import Decimal
from typing import Optional
from app.database import get_db
from app.security.deps import get_current_user
from app.models.user import User
from app.models.task import Task, TaskCompletion, TaskProvider
from app.schemas.task import TaskResponse, CompletionResponse
from app.providers.offerwallapi import OfferwallAPIAdapter

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.get("", response_model=list[TaskResponse])
def list_tasks(category: Optional[str] = None, min_reward: Optional[float] = None, max_seconds: Optional[int] = None, source: Optional[str] = None, sort: str = "popular", db: Session = Depends(get_db)):
    q = db.query(Task).filter(Task.is_active == True)
    if category: q = q.filter(Task.category == category)
    if min_reward is not None: q = q.filter(Task.reward_rub >= Decimal(str(min_reward)))
    if max_seconds is not None: q = q.filter(Task.estimated_seconds <= max_seconds)
    if source:
        prov = db.query(TaskProvider).filter(TaskProvider.slug == source).first()
        if prov: q = q.filter(Task.provider_id == prov.id)
    if sort == "reward": q = q.order_by(Task.reward_rub.desc())
    elif sort == "time": q = q.order_by(Task.estimated_seconds.asc())
    else: q = q.order_by(Task.popularity.desc())
    tasks = q.limit(100).all()
    return [TaskResponse(id=t.id, provider_offer_id=t.provider_offer_id, title=t.title, description=t.description, category=t.category, reward_rub=t.reward_rub, reward_usdt=t.reward_usdt, estimated_seconds=t.estimated_seconds, url=t.url, provider_name=t.provider.name if t.provider else None, popularity=t.popularity or 0) for t in tasks]

@router.get("/offerwall-url")
def offerwall_url(user: User = Depends(get_current_user)):
    adapter = OfferwallAPIAdapter()
    url = adapter.build_offerwall_url(user.id)
    if not url:
        raise HTTPException(503, "Offerwall не подключён: отсутствуют API-ключи. Обратитесь к администратору.")
    return {"url": url}

@router.get("/sync")
def sync_tasks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Sync tasks from OfferwallAPI feed into DB (admin-configured keys)."""
    adapter = OfferwallAPIAdapter()
    items = adapter.fetch_tasks(user.id)
    prov = db.query(TaskProvider).filter(TaskProvider.slug == "offerwallapi").first()
    if not prov:
        prov = TaskProvider(name="OfferwallAPI", slug="offerwallapi", is_active=True)
        db.add(prov)
        db.commit()
        db.refresh(prov)
    count = 0
    for it in items:
        existing = db.query(Task).filter(Task.provider_id == prov.id, Task.provider_offer_id == it["provider_offer_id"]).first()
        if existing:
            continue
        t = Task(provider_id=prov.id, provider_offer_id=it["provider_offer_id"], title=it["title"], description=it["description"], category=it["category"], reward_usd=Decimal(str(it["reward_usd"])) if it.get("reward_usd") is not None else None, url=it.get("url"), estimated_seconds=it.get("estimated_seconds"), is_active=True)
        db.add(t)
        count += 1
    db.commit()
    return {"synced": count, "total_fetched": len(items)}

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: str, db: Session = Depends(get_db)):
    t = db.query(Task).filter(Task.id == task_id).first()
    if not t:
        raise HTTPException(404, "Задание не найдено")
    return TaskResponse(id=t.id, provider_offer_id=t.provider_offer_id, title=t.title, description=t.description, category=t.category, reward_rub=t.reward_rub, reward_usdt=t.reward_usdt, estimated_seconds=t.estimated_seconds, url=t.url, provider_name=t.provider.name if t.provider else None, popularity=t.popularity or 0)

@router.post("/{task_id}/start", response_model=CompletionResponse)
def start_task(task_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = db.query(Task).filter(Task.id == task_id, Task.is_active == True).first()
    if not t:
        raise HTTPException(404, "Задание недоступно")
    c = TaskCompletion(user_id=user.id, task_id=t.id, provider_id=t.provider_id, provider_offer_id=t.provider_offer_id, status="started")
    db.add(c)
    db.commit()
    db.refresh(c)
    return CompletionResponse(id=c.id, task_id=c.task_id, status=c.status, reward_rub=c.reward_rub, user_reward_rub=c.user_reward_rub, created_at=str(c.created_at))

@router.get("/my/completions", response_model=list[CompletionResponse])
def my_completions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(TaskCompletion).filter(TaskCompletion.user_id == user.id).order_by(TaskCompletion.created_at.desc()).limit(100).all()
    return [CompletionResponse(id=r.id, task_id=r.task_id, status=r.status, reward_rub=r.reward_rub, user_reward_rub=r.user_reward_rub, created_at=str(r.created_at)) for r in rows]
