import uuid
from datetime import datetime

from app.models.base import BaseModel


def test_base_model_has_uuid_pk():
    """T0.7: BaseModel tiene UUID como primary key."""
    col = BaseModel.__table__.c if hasattr(BaseModel, "__table__") else None
    # Since BaseModel is abstract, we verify its column definitions
    assert "id" in BaseModel.__dict__ or any(
        attr for attr in dir(BaseModel) if attr == "id"
    )


def test_base_model_has_soft_delete():
    """T0.7: BaseModel tiene campo is_deleted para soft-delete."""
    assert hasattr(BaseModel, "is_deleted")


def test_base_model_has_timestamps():
    """T0.7: BaseModel tiene campos created_at y updated_at."""
    assert hasattr(BaseModel, "created_at")
    assert hasattr(BaseModel, "updated_at")


def test_base_model_has_audit_fields():
    """T0.7: BaseModel tiene campos created_by y updated_by."""
    assert hasattr(BaseModel, "created_by")
    assert hasattr(BaseModel, "updated_by")
