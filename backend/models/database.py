# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — SQLAlchemy Database Models
"""
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, Text,
    ForeignKey, JSON, Enum as SAEnum, Index
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY, INET
from sqlalchemy.orm import relationship, DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
import enum

from backend.config import get_settings

settings = get_settings()


# ── Base ─────────────────────────────────────────────────
class Base(DeclarativeBase):
    pass


# ── Enums ────────────────────────────────────────────────
class ScanStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScanType(str, enum.Enum):
    QUICK = "quick"       # Top 100 ports
    STANDARD = "standard" # Top 1000 ports
    DEEP = "deep"         # All 65535 ports
    CUSTOM = "custom"     # User-specified ports


# ── User Model ───────────────────────────────────────────
class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(64), unique=True, nullable=False, index=True)
    email = Column(String(256), unique=True, nullable=False, index=True)
    hashed_password = Column(String(256), nullable=False)
    api_key = Column(String(64), unique=True, default=lambda: uuid.uuid4().hex)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    scans = relationship("Scan", back_populates="user", cascade="all, delete-orphan")


# ── Scan Job Model ───────────────────────────────────────
class Scan(Base):
    __tablename__ = "scans"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name = Column(String(256), nullable=True)
    targets = Column(Text, nullable=False)  # CIDR ranges, comma-separated
    ports = Column(Text, nullable=True)     # Port ranges or "top100", "top1000"
    scan_type = Column(SAEnum(ScanType), default=ScanType.STANDARD)
    status = Column(SAEnum(ScanStatus), default=ScanStatus.PENDING, index=True)
    
    # Progress tracking
    total_hosts = Column(Integer, default=0)
    scanned_hosts = Column(Integer, default=0)
    open_ports_found = Column(Integer, default=0)
    devices_found = Column(Integer, default=0)
    
    # Timing
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Config & results
    config = Column(JSON, default=dict)  # Extra scan configuration
    error_message = Column(Text, nullable=True)
    celery_task_id = Column(String(256), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="scans")
    
    __table_args__ = (
        Index("ix_scans_user_created", "user_id", "created_at"),
    )


# ── Database Engine Setup ────────────────────────────────
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=20,
    max_overflow=10,
)

async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncSession:
    """Dependency for FastAPI routes."""
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Create all tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
