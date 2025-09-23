from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal

class BudgetBase(BaseModel):
    category: str
    amount: Decimal
    month: datetime

class BudgetCreate(BudgetBase):
    pass

class BudgetUpdate(BaseModel):
    category: Optional[str] = None
    amount: Optional[Decimal] = None
    month: Optional[datetime] = None

class BudgetInDB(BudgetBase):
    id: str
    user_id: str
    created_at: datetime
    last_updated: datetime
    synced: bool
    
    class Config:
        from_attributes = True

class Budget(BudgetInDB):
    pass