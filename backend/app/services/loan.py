from typing import Optional, List, Any
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.models.loan import Loan
from app.services.base import BaseService

class LoanService(BaseService[Loan, dict, dict]):
    def __init__(self, db: AsyncSession):
        super().__init__(Loan, db)
    
    @staticmethod
    def _to_uuid(value: Any) -> uuid.UUID:
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))
    
    async def create_loan(self, loan_data: dict) -> Loan:
        """Create a new loan"""
        # Normalize user_id to UUID
        if 'user_id' in loan_data and loan_data['user_id'] is not None:
            loan_data['user_id'] = self._to_uuid(loan_data['user_id'])
        db_obj = Loan(**loan_data)
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj
    
    async def get_user_loans(
        self, 
        user_id: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Loan]:
        """Get user loans"""
        user_uuid = self._to_uuid(user_id)
        query = select(Loan).where(Loan.user_id == user_uuid)
        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_loans_since(self, user_id: str, since: Optional[Any]) -> List[Loan]:
        user_uuid = self._to_uuid(user_id)
        query = select(Loan).where(Loan.user_id == user_uuid)
        if isinstance(since, str):
            try:
                since = datetime.fromisoformat(since)
            except Exception:
                since = None
        if since:
            query = query.where(Loan.last_updated >= since)
        query = query.order_by(Loan.last_updated.asc())
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_user_loan(self, loan_id: str, user_id: str) -> Optional[Loan]:
        """Get a specific user loan"""
        user_uuid = self._to_uuid(user_id)
        query = select(Loan).where(
            Loan.id == loan_id,
            Loan.user_id == user_uuid
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def update_user_loan(self, loan_id: str, user_id: str, update_data: dict) -> Optional[Loan]:
        """Update a user loan"""
        loan = await self.get_user_loan(loan_id, user_id)
        if not loan:
            return None
            
        for field, value in update_data.items():
            if value is not None:
                setattr(loan, field, value)
                
        await self.db.commit()
        await self.db.refresh(loan)
        return loan
    
    async def delete_user_loan(self, loan_id: str, user_id: str) -> bool:
        """Delete a user loan"""
        loan = await self.get_user_loan(loan_id, user_id)
        if not loan:
            return False
            
        await self.db.delete(loan)
        await self.db.commit()
        return True