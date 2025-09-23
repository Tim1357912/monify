from typing import Optional, List, Any
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.models.goal import Goal
from app.services.base import BaseService

class GoalService(BaseService[Goal, dict, dict]):
    def __init__(self, db: AsyncSession):
        super().__init__(Goal, db)
    
    @staticmethod
    def _to_uuid(value: Any) -> uuid.UUID:
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))
    
    async def create_goal(self, goal_data: dict) -> Goal:
        """Create a new goal"""
        # Normalize user_id to UUID
        if 'user_id' in goal_data and goal_data['user_id'] is not None:
            goal_data['user_id'] = self._to_uuid(goal_data['user_id'])
        db_obj = Goal(**goal_data)
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj
    
    async def get_user_goals(
        self, 
        user_id: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Goal]:
        """Get user goals"""
        user_uuid = self._to_uuid(user_id)
        query = select(Goal).where(Goal.user_id == user_uuid)
        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_goals_since(self, user_id: str, since: Optional[Any]) -> List[Goal]:
        user_uuid = self._to_uuid(user_id)
        query = select(Goal).where(Goal.user_id == user_uuid)
        if isinstance(since, str):
            try:
                since = datetime.fromisoformat(since)
            except Exception:
                since = None
        if since:
            query = query.where(Goal.last_updated >= since)
        query = query.order_by(Goal.last_updated.asc())
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_user_goal(self, goal_id: str, user_id: str) -> Optional[Goal]:
        """Get a specific user goal"""
        user_uuid = self._to_uuid(user_id)
        goal_uuid = self._to_uuid(goal_id)
        query = select(Goal).where(
            Goal.id == goal_uuid,
            Goal.user_id == user_uuid
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def update_user_goal(self, goal_id: str, user_id: str, update_data: dict) -> Optional[Goal]:
        """Update a user goal"""
        # Normalize update_data if pydantic model
        if hasattr(update_data, 'model_dump'):
            update_data = update_data.model_dump(exclude_unset=True)
        elif hasattr(update_data, 'dict'):
            update_data = update_data.dict(exclude_unset=True)

        # Coerce numeric fields
        for key in ("target_amount", "current_amount"):
            if key in update_data and update_data[key] is not None:
                try:
                    update_data[key] = float(update_data[key])
                except Exception:
                    pass

        goal = await self.get_user_goal(goal_id, user_id)
        if not goal:
            return None
            
        for field, value in update_data.items():
            if value is not None:
                setattr(goal, field, value)

        # Enforce logical bounds: 0 <= current_amount <= target_amount (if present)
        try:
            tgt = float(getattr(goal, 'target_amount', 0.0) or 0.0)
            cur = float(getattr(goal, 'current_amount', 0.0) or 0.0)
            if cur < 0.0:
                goal.current_amount = 0.0
            elif tgt > 0.0 and cur > tgt:
                goal.current_amount = tgt
        except Exception:
            pass
                
        await self.db.commit()
        await self.db.refresh(goal)
        return goal
    
    async def delete_user_goal(self, goal_id: str, user_id: str) -> bool:
        """Delete a user goal"""
        goal = await self.get_user_goal(goal_id, user_id)
        if not goal:
            return False
            
        await self.db.delete(goal)
        await self.db.commit()
        return True