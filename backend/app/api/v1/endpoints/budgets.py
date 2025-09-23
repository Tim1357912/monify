from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User, UserRole
from app.services.budget import BudgetService
from app.models.budget import Budget
from datetime import datetime
from app.services.accounting import get_user_total_balance, get_user_month_budgets_total

class BudgetCreate(BaseModel):
    category: str
    amount: float
    month: str  # Format: YYYY-MM

class BudgetUpdate(BaseModel):
    category: Optional[str] = None
    amount: Optional[float] = None
    month: Optional[str] = None

router = APIRouter()


def _serialize_month(dt: datetime) -> str:
    """Serialize a month datetime to 'YYYY-MM' string for client compatibility."""
    try:
        return dt.strftime('%Y-%m')
    except Exception:
        # Fallback: best-effort string
        return str(dt)


def _serialize_budget(budget: Budget) -> dict:
    return {
        "id": str(budget.id),
        "user_id": str(budget.user_id),
        "category": budget.category,
        "amount": float(budget.amount),
        # Always return 'YYYY-MM' to match mobile local schema expectations
        "month": _serialize_month(budget.month),
        "created_at": budget.created_at,
        "last_updated": budget.last_updated,
        "synced": budget.synced,
    }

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
    
    return [_serialize_budget(b) for b in budgets]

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
    return [_serialize_budget(b) for b in results]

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

    # Validate non-negative amount
    if budget_dict["amount"] < 0:
        raise HTTPException(status_code=400, detail="Budget amount must be non-negative")

    # Ensure budget total for month does not exceed user's total balance
    total_balance = await get_user_total_balance(db, current_user.id)
    month_total = await get_user_month_budgets_total(db, current_user.id, budget_dict["month"])
    if month_total + budget_dict["amount"] > max(total_balance, 0.0):
        raise HTTPException(status_code=400, detail="Budget exceeds available balance")
    
    budget = await budget_service.create_budget(budget_dict)
    
    return _serialize_budget(budget)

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
    
    return _serialize_budget(budget)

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

    # Fetch existing for validation context
    existing = await budget_service.get_user_budget(budget_id, str(current_user.id))
    if not existing:
        raise HTTPException(status_code=404, detail="Budget not found")

    # Determine effective month and amount after update
    eff_month = update_dict.get("month") or _serialize_month(existing.month)
    eff_amount = float(update_dict.get("amount", existing.amount))
    if eff_amount < 0:
        raise HTTPException(status_code=400, detail="Budget amount must be non-negative")

    total_balance = await get_user_total_balance(db, current_user.id)
    # Exclude this budget when summing existing totals for the month
    month_total_excl = await get_user_month_budgets_total(
        db, current_user.id, eff_month, exclude_budget_id=budget_id
    )
    if month_total_excl + eff_amount > max(total_balance, 0.0):
        raise HTTPException(status_code=400, detail="Budget exceeds available balance")
    
    budget = await budget_service.update_user_budget(budget_id, str(current_user.id), update_dict)
    
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    # Use common serializer to ensure 'month' is returned as 'YYYY-MM'
    return _serialize_budget(budget)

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