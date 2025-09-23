from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User, UserRole
from app.services.goal import GoalService
from app.models.goal import Goal
from app.services.accounting import get_user_total_balance

class GoalCreate(BaseModel):
    goal_name: str
    target_amount: float
    current_amount: float = 0.0
    deadline: Optional[datetime] = None

class GoalUpdate(BaseModel):
    goal_name: Optional[str] = None
    target_amount: Optional[float] = None
    current_amount: Optional[float] = None
    deadline: Optional[datetime] = None
    status: Optional[str] = None

router = APIRouter()

@router.options("")
@router.options("/")
async def options_goals():
    from fastapi import Response
    return Response(status_code=204)

@router.get("/")
async def get_goals(
    skip: int = 0,
    limit: int = 100,
    user_id: str | None = Query(None, description="Admin-only: filter by specific user"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user goals"""
    goal_service = GoalService(db)
    effective_user_id = str(current_user.id)
    if user_id and current_user.role == UserRole.ADMIN:
        effective_user_id = user_id
    goals = await goal_service.get_user_goals(
        user_id=effective_user_id,
        skip=skip,
        limit=limit
    )
    
    return [{
        "id": str(goal.id),
        "user_id": str(goal.user_id),
        "goal_name": goal.goal_name,
        "target_amount": float(goal.target_amount),
        "current_amount": float(goal.current_amount),
        "deadline": goal.deadline,
        "status": goal.status,
        "created_at": goal.created_at,
        "last_updated": goal.last_updated,
        "synced": goal.synced
    } for goal in goals]

# Also expose GET without trailing slash
router.add_api_route(
    path="",
    endpoint=get_goals,
    methods=["GET"]
)

@router.get("/sync")
async def sync_goals(
    since: str | None = Query(None, description="Return goals updated since this timestamp (ISO8601)"),
    user_id: str | None = Query(None, description="Admin-only: filter by specific user"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    goal_service = GoalService(db)
    effective_user_id = str(current_user.id)
    if user_id and current_user.role == UserRole.ADMIN:
        effective_user_id = user_id
    results = await goal_service.get_goals_since(effective_user_id, since)
    return [{
        "id": str(g.id),
        "user_id": str(g.user_id),
        "goal_name": g.goal_name,
        "target_amount": float(g.target_amount),
        "current_amount": float(g.current_amount),
        "deadline": g.deadline,
        "status": g.status,
        "created_at": g.created_at,
        "last_updated": g.last_updated,
        "synced": g.synced
    } for g in results]

@router.post("/")
async def create_goal(
    goal_data: GoalCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new goal"""
    goal_service = GoalService(db)
    
    # Convert to dict for service
    goal_dict = {
        "user_id": str(current_user.id),
        "goal_name": goal_data.goal_name,
        "target_amount": goal_data.target_amount,
        "current_amount": goal_data.current_amount,
        "deadline": goal_data.deadline
    }
    
    # Validate that initial saved/current_amount doesn't exceed total balance
    if goal_dict["current_amount"] < 0:
        raise HTTPException(status_code=400, detail="Current amount must be non-negative")
    total_balance = await get_user_total_balance(db, current_user.id)
    if goal_dict["current_amount"] > max(total_balance, 0.0):
        raise HTTPException(status_code=400, detail="Saved amount exceeds available balance")

    goal = await goal_service.create_goal(goal_dict)
    
    return {
        "id": str(goal.id),
        "user_id": str(goal.user_id),
        "goal_name": goal.goal_name,
        "target_amount": float(goal.target_amount),
        "current_amount": float(goal.current_amount),
        "deadline": goal.deadline,
        "status": goal.status,
        "created_at": goal.created_at,
        "last_updated": goal.last_updated,
        "synced": goal.synced
    }

# Also expose POST without trailing slash to avoid 405 when clients post to /goals
router.add_api_route(
    path="",
    endpoint=create_goal,
    methods=["POST"]
)

@router.get("/{goal_id}")
async def get_goal(
    goal_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific goal"""
    goal_service = GoalService(db)
    goal = await goal_service.get_user_goal(goal_id, str(current_user.id))
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    return {
        "id": str(goal.id),
        "user_id": str(goal.user_id),
        "goal_name": goal.goal_name,
        "target_amount": float(goal.target_amount),
        "current_amount": float(goal.current_amount),
        "deadline": goal.deadline,
        "status": goal.status,
        "created_at": goal.created_at,
        "last_updated": goal.last_updated,
        "synced": goal.synced
    }

@router.put("/{goal_id}")
async def update_goal(
    goal_id: str,
    goal_data: GoalUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a specific goal"""
    goal_service = GoalService(db)
    
    # Convert to dict, excluding None values
    update_dict = {k: v for k, v in goal_data.dict().items() if v is not None}
    
    # Fetch existing goal for validation context
    existing = await goal_service.get_user_goal(goal_id, str(current_user.id))
    if not existing:
        raise HTTPException(status_code=404, detail="Goal not found")

    # If updating current_amount (savings), ensure it doesn't exceed available balance
    if "current_amount" in update_dict and update_dict["current_amount"] is not None:
        new_val = float(update_dict["current_amount"])
        if new_val < 0:
            raise HTTPException(status_code=400, detail="Current amount must be non-negative")
        total_balance = await get_user_total_balance(db, current_user.id)
        # When increasing savings, ensure the increment is <= available balance
        delta = new_val - float(existing.current_amount or 0.0)
        if delta > 0 and delta > max(total_balance, 0.0):
            raise HTTPException(status_code=400, detail="Saved amount exceeds available balance")

    goal = await goal_service.update_user_goal(goal_id, str(current_user.id), update_dict)
    
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    return {
        "id": str(goal.id),
        "user_id": str(goal.user_id),
        "goal_name": goal.goal_name,
        "target_amount": float(goal.target_amount),
        "current_amount": float(goal.current_amount),
        "deadline": goal.deadline,
        "status": goal.status,
        "created_at": goal.created_at,
        "last_updated": goal.last_updated,
        "synced": goal.synced
    }

@router.delete("/{goal_id}")
async def delete_goal(
    goal_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a specific goal"""
    goal_service = GoalService(db)
    success = await goal_service.delete_user_goal(goal_id, str(current_user.id))
    
    if not success:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    return {"message": "Goal deleted successfully"}