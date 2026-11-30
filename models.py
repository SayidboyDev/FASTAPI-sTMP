from sqlmodel import SQLModel, Field, create_engine
from datetime import datetime
from enum import Enum
from typing import Optional


engine = create_engine('postgresql://posgres:bb2XMbxPQt9rQKr1ZbDLfUnrSSRCW7LD@dpg-dc6l6ul6e07s73eautr0-a/todo_api_db_02g2')

# type classes
class Important(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class FilterTypes(str, Enum):
    new = 'new'
    old = 'old'
    important = 'important'
    done = 'done'
    undone = 'undone'


# Database Models
class User(SQLModel, table=True):
    id: int = Field(primary_key=True)
    name: Optional[str] = Field(max_length=100, nullable=True)
    username: str = Field(max_length=120)
    password: str
    role: str = Field(default='user')
    active: bool = Field(default=False)



class TaskModel(SQLModel, table=True):
    id: int = Field(primary_key=True)
    name: str = None
    important: Important = None
    is_done: bool = None
    deadline: datetime = None
    created_time: datetime 


SQLModel.metadata.create_all(engine)
