from typing import Optional, List, Any
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from app.models.transaction import TransactionType

from app.models.transaction import Transaction
from app.services.base import BaseService
from app.models.goal import Goal

class TransactionService(BaseService[Transaction, dict, dict]):
    def __init__(self, db: AsyncSession):
        super().__init__(Transaction, db)
    
    @staticmethod
    def _to_uuid(value: Any) -> uuid.UUID:
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))
    
    async def create_transaction(self, transaction_data: dict) -> Transaction:
        """Create a new transaction"""
        # Normalize user_id to UUID
        if 'user_id' in transaction_data and transaction_data['user_id'] is not None:
            transaction_data['user_id'] = self._to_uuid(transaction_data['user_id'])
        # Normalize goal_id to UUID if present
        if 'goal_id' in transaction_data and transaction_data['goal_id'] is not None:
            try:
                transaction_data['goal_id'] = self._to_uuid(transaction_data['goal_id'])
            except Exception:
                transaction_data['goal_id'] = None
        # Coerce type to enum
        if 'type' in transaction_data and transaction_data['type'] is not None:
            tval = transaction_data['type']
            if isinstance(tval, str):
                try:
                    transaction_data['type'] = TransactionType(tval)
                except Exception:
                    # Try by enum name (INCOME/EXPENSE)
                    try:
                        transaction_data['type'] = TransactionType[tval.upper()]
                    except Exception:
                        pass
        # Coerce amount to float if provided as Decimal/str
        if 'amount' in transaction_data and transaction_data['amount'] is not None:
            try:
                transaction_data['amount'] = float(transaction_data['amount'])
            except Exception:
                pass
        # Coerce date to datetime if provided as string
        if 'date' in transaction_data and isinstance(transaction_data['date'], str):
            try:
                transaction_data['date'] = datetime.fromisoformat(transaction_data['date'])
            except Exception:
                pass
        db_obj = Transaction(**transaction_data)
        self.db.add(db_obj)

        # Auto-adjust goal progress for goal-linked transactions
        # Convention: INCOME increases goal progress; EXPENSE decreases it
        try:
            if getattr(db_obj, 'goal_id', None):
                amt = float(db_obj.amount or 0.0)
                signed = amt if db_obj.type == TransactionType.INCOME else -amt
                await self._apply_goal_delta(goal_id=db_obj.goal_id, user_id=db_obj.user_id, delta=signed)
        except Exception:
            # Be resilient: don't fail transaction creation due to progress side-effect
            pass

        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj
    
    async def get_user_transactions(
        self, 
        user_id: str, 
        skip: int = 0, 
        limit: int = 100,
        category: Optional[str] = None,
    transaction_type: Optional[TransactionType] = None,
        start_date: Optional[Any] = None,
        end_date: Optional[Any] = None
    ) -> List[Transaction]:
        """Get user transactions with filters"""
        user_uuid = self._to_uuid(user_id)
        query = select(Transaction).where(Transaction.user_id == user_uuid)
        
        if category:
            query = query.where(Transaction.category == category)
        if transaction_type:
            # Ensure enum object
            if isinstance(transaction_type, str):
                try:
                    transaction_type = TransactionType(transaction_type)
                except Exception:
                    transaction_type = None
            if transaction_type:
                query = query.where(Transaction.type == transaction_type)
        # Coerce date filters if provided as strings
        if isinstance(start_date, str):
            try:
                start_date = datetime.fromisoformat(start_date)
            except Exception:
                start_date = None
        if isinstance(end_date, str):
            try:
                end_date = datetime.fromisoformat(end_date)
            except Exception:
                end_date = None
        if start_date:
            query = query.where(Transaction.date >= start_date)
        if end_date:
            query = query.where(Transaction.date <= end_date)
            
        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_transactions_since(self, user_id: str, since: Optional[Any]) -> List[Transaction]:
        """Get transactions updated since a timestamp for a user"""
        user_uuid = self._to_uuid(user_id)
        query = select(Transaction).where(Transaction.user_id == user_uuid)
        if isinstance(since, str):
            try:
                since = datetime.fromisoformat(since)
            except Exception:
                since = None
        if since:
            query = query.where(Transaction.last_updated >= since)
        query = query.order_by(Transaction.last_updated.asc())
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_user_transaction(self, transaction_id: str, user_id: str) -> Optional[Transaction]:
        """Get a specific user transaction"""
        user_uuid = self._to_uuid(user_id)
        query = select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == user_uuid
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def update_user_transaction(self, transaction_id: str, user_id: str, update_data: dict) -> Optional[Transaction]:
        """Update a user transaction"""
        transaction = await self.get_user_transaction(transaction_id, user_id)
        if not transaction:
            return None
        
        # If update_data is a pydantic model, extract dict
        if hasattr(update_data, 'model_dump'):
            update_data = update_data.model_dump(exclude_unset=True)
        elif hasattr(update_data, 'dict'):
            update_data = update_data.dict(exclude_unset=True)

        # Normalize special fields
        if 'type' in update_data and update_data['type'] is not None:
            tval = update_data['type']
            if isinstance(tval, str):
                try:
                    update_data['type'] = TransactionType(tval)
                except Exception:
                    try:
                        update_data['type'] = TransactionType[tval.upper()]
                    except Exception:
                        update_data['type'] = None
        if 'amount' in update_data and update_data['amount'] is not None:
            try:
                update_data['amount'] = float(update_data['amount'])
            except Exception:
                pass
        if 'date' in update_data and isinstance(update_data['date'], str):
            try:
                update_data['date'] = datetime.fromisoformat(update_data['date'])
            except Exception:
                pass
        if 'goal_id' in update_data and update_data['goal_id'] is not None:
            try:
                update_data['goal_id'] = self._to_uuid(update_data['goal_id'])
            except Exception:
                update_data['goal_id'] = None

        # Capture old state for goal progress adjustment
        old_type = transaction.type
        old_goal_id = transaction.goal_id
        old_amount = float(transaction.amount or 0.0)

        for field, value in update_data.items():
            if value is not None:
                setattr(transaction, field, value)

        # Compute new state
        new_type = transaction.type
        new_goal_id = transaction.goal_id
        new_amount = float(transaction.amount or 0.0)

        # Adjust goal progress deltas before commit
        try:
            user_uuid = self._to_uuid(user_id)
            # Helper to compute signed contribution (INCOME +, EXPENSE -)
            def contrib(t_type, amount):
                if t_type == TransactionType.INCOME:
                    return abs(amount)
                if t_type == TransactionType.EXPENSE:
                    return -abs(amount)
                return 0.0

            # Same goal id case
            if old_goal_id == new_goal_id:
                if new_goal_id is not None:
                    old_contrib = contrib(old_type, old_amount)
                    new_contrib = contrib(new_type, new_amount)
                    delta = new_contrib - old_contrib
                    if abs(delta) > 0:
                        await self._apply_goal_delta(goal_id=new_goal_id, user_id=user_uuid, delta=delta)
            else:
                # Different goal or clearing goal
                if old_goal_id is not None:
                    # Reverse old contribution
                    await self._apply_goal_delta(goal_id=old_goal_id, user_id=user_uuid, delta=-contrib(old_type, old_amount))
                if new_goal_id is not None:
                    # Apply new contribution
                    await self._apply_goal_delta(goal_id=new_goal_id, user_id=user_uuid, delta=contrib(new_type, new_amount))
        except Exception:
            # Do not fail the update due to side-effect
            pass

        await self.db.commit()
        await self.db.refresh(transaction)
        return transaction
    
    async def delete_user_transaction(self, transaction_id: str, user_id: str) -> bool:
        """Delete a user transaction"""
        transaction = await self.get_user_transaction(transaction_id, user_id)
        if not transaction:
            return False

        # Reverse goal contribution before deletion
        try:
            if getattr(transaction, 'goal_id', None):
                amt = float(transaction.amount or 0.0)
                # Contribution was: INCOME +amt, EXPENSE -amt; reverse it here
                delta = -amt if transaction.type == TransactionType.INCOME else +amt
                await self._apply_goal_delta(goal_id=transaction.goal_id, user_id=self._to_uuid(user_id), delta=delta)
        except Exception:
            pass

        await self.db.delete(transaction)
        await self.db.commit()
        return True

    async def _apply_goal_delta(self, goal_id: uuid.UUID, user_id: uuid.UUID, delta: float) -> bool:
        """Apply a delta to a user's goal current_amount, clamped to [0, target_amount]."""
        try:
            # Ensure UUID types
            gid = self._to_uuid(goal_id)
            uid = self._to_uuid(user_id)
        except Exception:
            return False

        query = select(Goal).where(Goal.id == gid, Goal.user_id == uid)
        result = await self.db.execute(query)
        goal = result.scalar_one_or_none()
        if not goal:
            return False

        current = float(goal.current_amount or 0.0)
        target = float(getattr(goal, 'target_amount', 0.0) or 0.0)
        new_val = current + float(delta)
        if new_val < 0.0:
            new_val = 0.0
        if target > 0.0 and new_val > target:
            new_val = target
        goal.current_amount = new_val
        # goal will be persisted on outer commit
        return True