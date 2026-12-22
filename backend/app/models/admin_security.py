from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, BigInteger, UniqueConstraint
from sqlalchemy.sql import func
from app.database import Base
from app.models.user import gen_uuid

class AdminSecurity(Base):
    __tablename__ = 'admin_security'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    admin_id = Column(String(36), ForeignKey('admin_users.id'), nullable=False, unique=True)
    totp_secret_ciphertext = Column(String(512), nullable=False)
    last_totp_counter = Column(BigInteger, nullable=False, default=-1)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

class AdminSession(Base):
    __tablename__ = 'admin_sessions'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    admin_id = Column(String(36), ForeignKey('admin_users.id'), nullable=False, index=True)
    token_hash = Column(String(64), nullable=False, unique=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
