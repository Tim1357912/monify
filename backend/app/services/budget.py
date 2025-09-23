from typing import Optional, List, Any
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.engine import Engine
from datetime import datetime
from typing import Any

from app.models.budget import Budget
from app.services.base import BaseService

class BudgetService(BaseService[Budget, dict, dict]):
    def __init__(self, db: AsyncSession):
        super().__init__(Budget, db)
    
    @staticmethod
    def _to_uuid(value: Any) -> uuid.UUID:
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))
    
    async def create_budget(self, budget_data: dict) -> Budget:
        """Create a new budget"""
        # Normalize user_id to UUID
        if 'user_id' in budget_data and budget_data['user_id'] is not None:
            budget_data['user_id'] = self._to_uuid(budget_data['user_id'])
        # Coerce month to datetime (first day of month) if provided as 'YYYY-MM'
        if 'month' in budget_data and isinstance(budget_data['month'], str):
            try:
                ym = datetime.strptime(budget_data['month'], "%Y-%m")
                budget_data['month'] = ym.replace(day=1)
            except Exception:
                # Try ISO parse; else leave as-is and let DB fail for clarity
                try:
                    budget_data['month'] = datetime.fromisoformat(budget_data['month'])
                except Exception:
                    pass
        db_obj = Budget(**budget_data)
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj
    
    async def get_user_budgets(
        self, 
        user_id: str, 
        skip: int = 0, 
        limit: int = 100,
        month: Optional[str] = None
    ) -> List[Budget]:
        """Get user budgets with filters"""
        user_uuid = self._to_uuid(user_id)
        query = select(Budget).where(Budget.user_id == user_uuid)
        
        if month:
            # Portable month filtering: use SQLite strftime or PostgreSQL to_char
            try:
                # Access dialect name via session bind
                dialect = self.db.bind.dialect.name  # type: ignore[attr-defined]
            except Exception:
                dialect = ""
            if dialect.startswith('sqlite'):
                query = query.where(func.strftime('%Y-%m', Budget.month) == month)
            else:
                # PostgreSQL & others supporting to_char
                query = query.where(func.to_char(Budget.month, 'YYYY-MM') == month)
            
        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_budgets_since(self, user_id: str, since: Optional[Any]) -> List[Budget]:
        user_uuid = self._to_uuid(user_id)
        query = select(Budget).where(Budget.user_id == user_uuid)
        if isinstance(since, str):
            try:
                since = datetime.fromisoformat(since)
            except Exception:
                since = None
        if since:
            query = query.where(Budget.last_updated >= since)
        query = query.order_by(Budget.last_updated.asc())
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_user_budget(self, budget_id: str, user_id: str) -> Optional[Budget]:
        """Get a specific user budget"""
        user_uuid = self._to_uuid(user_id)
        query = select(Budget).where(
            Budget.id == budget_id,
            Budget.user_id == user_uuid
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def update_user_budget(self, budget_id: str, user_id: str, update_data: dict) -> Optional[Budget]:
        """Update a user budget"""
        budget = await self.get_user_budget(budget_id, user_id)
        if not budget:
            return None
        
        # Normalize incoming fields similar to create()
        # Allow 'month' as 'YYYY-MM' string
        if 'month' in update_data and isinstance(update_data['month'], str):
            try:
                ym = datetime.strptime(update_data['month'], "%Y-%m")
                update_data['month'] = ym.replace(day=1)
            except Exception:
                try:
                    update_data['month'] = datetime.fromisoformat(update_data['month'])
                except Exception:
                    # leave as-is; DB may reject invalid type
                    pass

        for field, value in update_data.items():
            if value is not None:
                setattr(budget, field, value)
                
        await self.db.commit()
        await self.db.refresh(budget)
        return budget
    
    async def delete_user_budget(self, budget_id: str, user_id: str) -> bool:
        """Delete a user budget"""
        budget = await self.get_user_budget(budget_id, user_id)
        if not budget:
            return False
            
        await self.db.delete(budget)
        await self.db.commit()
        return True