from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional
from decimal import Decimal

class BudgetBase(BaseModel):
    category: str
    amount: Decimal
    month: datetime

    @field_validator('month', mode='before')
    @classmethod
    def parse_month(cls, v):
        if isinstance(v, datetime):
            return v
        if isinstance(v, str):
            # Accept 'YYYY-MM' and ISO strings
            try:
                return datetime.strptime(v, '%Y-%m')
            except Exception:
                try:
                    return datetime.fromisoformat(v)
                except Exception:
                    return v
        return v

class BudgetCreate(BudgetBase):
    pass

class BudgetUpdate(BaseModel):
    category: Optional[str] = None
    amount: Optional[Decimal] = None
    month: Optional[datetime] = None

    @field_validator('month', mode='before')
    @classmethod
    def parse_month(cls, v):
        if v is None:
            return v
        if isinstance(v, datetime):
            return v
        if isinstance(v, str):
            try:
                return datetime.strptime(v, '%Y-%m')
            except Exception:
                try:
                    return datetime.fromisoformat(v)
                except Exception:
                    return v
        return v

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