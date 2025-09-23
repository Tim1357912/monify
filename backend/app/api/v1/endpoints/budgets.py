from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User, UserRole
from app.services.budget import BudgetService
from app.models.budget import Budget

class BudgetCreate(BaseModel):
    category: str
    amount: float
    month: str  # Format: YYYY-MM

class BudgetUpdate(BaseModel):
    category: Optional[str] = None
    amount: Optional[float] = None
    month: Optional[str] = None

router = APIRouter()

@router.options("")
@router.options("/")
async def options_budgets():
    from fastapi import Response
    return Response(status_code=204)

@router.get("/")
async def get_budgets(
    month: Optional[str] = None,
    user_id: Optional[str] = Query(None, description="Admin-only: filter by specific user"),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user budgets"""
    budget_service = BudgetService(db)
    effective_user_id = str(current_user.id)
    if user_id and current_user.role == UserRole.ADMIN:
        effective_user_id = user_id

    budgets = await budget_service.get_user_budgets(
        user_id=effective_user_id,
        skip=skip,
        limit=limit,
        month=month
    )
    
    return [{
        "id": str(budget.id),
        "category": budget.category,
        "amount": float(budget.amount),
        "month": budget.month,
        "created_at": budget.created_at,
        "last_updated": budget.last_updated,
        "synced": budget.synced
    } for budget in budgets]

# Also expose GET without trailing slash to avoid 405/redirect issues
router.add_api_route(
    path="",
    endpoint=get_budgets,
    methods=["GET"]
)

@router.get("/sync")
async def sync_budgets(
    since: Optional[str] = Query(None, description="Return budgets updated since this timestamp (ISO8601)"),
    user_id: Optional[str] = Query(None, description="Admin-only: filter by specific user"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    budget_service = BudgetService(db)
    effective_user_id = str(current_user.id)
    if user_id and current_user.role == UserRole.ADMIN:
        effective_user_id = user_id
    results = await budget_service.get_budgets_since(effective_user_id, since)
    return [{
        "id": str(b.id),
        "category": b.category,
        "amount": float(b.amount),
        "month": b.month,
        "created_at": b.created_at,
        "last_updated": b.last_updated,
        "synced": b.synced
    } for b in results]

@router.post("/")
async def create_budget(
    budget_data: BudgetCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new budget"""
    budget_service = BudgetService(db)
    
    # Convert to dict for service
    budget_dict = {
        "user_id": str(current_user.id),
        "category": budget_data.category,
        "amount": budget_data.amount,
        "month": budget_data.month
    }
    
    budget = await budget_service.create_budget(budget_dict)
    
    return {
        "id": str(budget.id),
        "category": budget.category,
        "amount": float(budget.amount),
        "month": budget.month,
        "created_at": budget.created_at,
        "last_updated": budget.last_updated,
        "synced": budget.synced
    }

# Also expose POST without trailing slash to avoid 405 when clients post to /budgets
router.add_api_route(
    path="",
    endpoint=create_budget,
    methods=["POST"]
)

@router.get("/{budget_id}")
async def get_budget(
    budget_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific budget"""
    budget_service = BudgetService(db)
    budget = await budget_service.get_user_budget(budget_id, str(current_user.id))
    
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    return {
        "id": str(budget.id),
        "category": budget.category,
        "amount": float(budget.amount),
        "month": budget.month,
        "created_at": budget.created_at,
        "last_updated": budget.last_updated,
        "synced": budget.synced
    }

@router.put("/{budget_id}")
async def update_budget(
    budget_id: str,
    budget_data: BudgetUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a specific budget"""
    budget_service = BudgetService(db)
    
    # Convert to dict, excluding None values
    update_dict = {k: v for k, v in budget_data.dict().items() if v is not None}
    
    budget = await budget_service.update_user_budget(budget_id, str(current_user.id), update_dict)
    
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    return {
        "id": str(budget.id),
        "category": budget.category,
        "amount": float(budget.amount),
        "month": budget.month,
        "created_at": budget.created_at,
        "last_updated": budget.last_updated,
        "synced": budget.synced
    }

@router.delete("/{budget_id}")
async def delete_budget(
    budget_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a specific budget"""
    budget_service = BudgetService(db)
    success = await budget_service.delete_user_budget(budget_id, str(current_user.id))
    
    if not success:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    return {"message": "Budget deleted successfully"}