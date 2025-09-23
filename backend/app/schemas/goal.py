from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal

class GoalBase(BaseModel):
    goal_name: str
    target_amount: Decimal
    current_amount: Decimal
    deadline: datetime

class GoalCreate(GoalBase):
    pass

class GoalUpdate(BaseModel):
    goal_name: Optional[str] = None
    target_amount: Optional[Decimal] = None
    current_amount: Optional[Decimal] = None
    deadline: Optional[datetime] = None

class GoalInDB(GoalBase):
    id: str
    user_id: str
    created_at: datetime
    last_updated: datetime
    synced: bool
    
    class Config:
        from_attributes = True

class Goal(GoalInDB):
    pass