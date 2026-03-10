import uuid
from datetime import datetime

from sqlalchemy import Column, Boolean, DateTime, String
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class BaseModel(Base):
    __abstract__ = True

    id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    is_deleted = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UNIQUEIDENTIFIER, nullable=True)
    updated_by = Column(UNIQUEIDENTIFIER, nullable=True)
