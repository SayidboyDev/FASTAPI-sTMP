from pydantic import BaseModel, Field
from models import Important
from datetime import datetime
from typing import Optional


class TaskRecieve(BaseModel):
    name: str = Field(min_length=3, max_length=200)
    important: Important = Important.medium
    deadline: datetime = None


class Task(TaskRecieve):
    id: int
    is_done: bool = False
    created_time: datetime


class TaskPatch(BaseModel):
    name: Optional[str] = Field(min_length=3, max_length=200)
    important: Optional[Important] = None
    is_done: Optional[bool] = None
    deadline: Optional[datetime] = None

