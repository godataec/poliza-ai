import uuid

from sqlalchemy import Boolean, Column, String
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER

from app.models.base import BaseModel


class User(BaseModel):
    __tablename__ = "users"

    open_user_id = Column(String(255), unique=True, nullable=False, index=True)
    email = Column(String(500), nullable=False)          # stored AES-256 encrypted
    name = Column(String(500), nullable=False)            # stored AES-256 encrypted
    last_name = Column(String(500), nullable=True)        # stored AES-256 encrypted
    role = Column(String(50), nullable=False, default="VIEW_USER")
    is_active = Column(Boolean, nullable=False, default=True)
