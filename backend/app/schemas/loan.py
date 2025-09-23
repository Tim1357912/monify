from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal

from app.models.loan import LoanType, LoanStatus

class LoanBase(BaseModel):
    counterpart_name: str
    amount: Decimal
    type: LoanType
    due_date: Optional[datetime] = None
    status: LoanStatus = LoanStatus.PENDING
    description: Optional[str] = None

class LoanCreate(LoanBase):
    pass

class LoanUpdate(BaseModel):
    counterpart_name: Optional[str] = None
    amount: Optional[Decimal] = None
    type: Optional[LoanType] = None
    due_date: Optional[datetime] = None
    status: Optional[LoanStatus] = None
    description: Optional[str] = None

class LoanInDB(LoanBase):
    id: str
    user_id: str
    created_at: datetime
    last_updated: datetime
    synced: bool
    
    class Config:
        from_attributes = True

class Loan(LoanInDB):
    pass