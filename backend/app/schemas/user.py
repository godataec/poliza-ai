from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    open_user_id: str
    email: str
    name: str
    last_name: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime

    def model_post_init(self, __context):
        # Convert UUID to str if needed
        if hasattr(self.id, 'hex'):
            object.__setattr__(self, 'id', str(self.id))


class UserListResponse(BaseModel):
    users: List[UserResponse]
    total: int
    page: int
    page_size: int
