import uuid
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Numeric, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

def gen_uuid():
    return str(uuid.uuid4())

class TaskProvider(Base):
    __tablename__ = "task_providers"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    name = Column(String(128), nullable=False, unique=True)
    slug = Column(String(64), nullable=False, unique=True, index=True)
    api_key = Column(String(255), nullable=True)
    secret_key = Column(String(255), nullable=True)
    bearer_token = Column(String(512), nullable=True)
    postback_url = Column(String(512), nullable=True)
    is_active = Column(Boolean, default=True)
    config = Column(Text, nullable=True)  # JSON string
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    tasks = relationship("Task", back_populates="provider")

class Task(Base):
    __tablename__ = "tasks"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    provider_id = Column(String(36), ForeignKey("task_providers.id"), nullable=True, index=True)
    provider_offer_id = Column(String(128), nullable=True, index=True)
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(64), nullable=False, index=True)  # video, survey, app_install, registration, game, website_visit, microtask
    reward_usd = Column(Numeric(18, 8), nullable=True)
    reward_rub = Column(Numeric(18, 8), nullable=True)
    reward_usdt = Column(Numeric(18, 8), nullable=True)
    estimated_seconds = Column(Integer, nullable=True)
    url = Column(String(1024), nullable=True)
    is_active = Column(Boolean, default=True)
    popularity = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    provider = relationship("TaskProvider", back_populates="tasks")

class TaskCompletion(Base):
    __tablename__ = "task_completions"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=True, index=True)
    provider_id = Column(String(36), ForeignKey("task_providers.id"), nullable=True, index=True)
    provider_trans_id = Column(String(255), nullable=True, index=True)
    status = Column(String(32), default="started")  # available, started, pending, confirmed, rejected, credited
    reward_usd = Column(Numeric(18, 8), nullable=True)
    reward_rub = Column(Numeric(18, 8), nullable=True)
    reward_usdt = Column(Numeric(18, 8), nullable=True)
    user_reward_rub = Column(Numeric(18, 8), nullable=True)
    platform_reward_rub = Column(Numeric(18, 8), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ProviderPostback(Base):
    __tablename__ = "provider_postbacks"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    provider_id = Column(String(36), ForeignKey("task_providers.id"), nullable=True, index=True)
    trans_id = Column(String(255), unique=True, nullable=True, index=True)
    sub_id = Column(String(255), nullable=True, index=True)
    raw_params = Column(Text, nullable=True)  # JSON
    signature_valid = Column(Boolean, default=False)
    processed = Column(Boolean, default=False)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(512), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
