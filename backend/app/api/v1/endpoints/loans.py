from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User, UserRole
from app.services.loan import LoanService
from app.models.loan import Loan

class LoanCreate(BaseModel):
    counterpart_name: str
    amount: float
    type: str  # "debt" or "receivable"
    due_date: Optional[datetime] = None
    description: Optional[str] = None

class LoanUpdate(BaseModel):
    counterpart_name: Optional[str] = None
    amount: Optional[float] = None
    type: Optional[str] = None
    due_date: Optional[datetime] = None
    description: Optional[str] = None
    status: Optional[str] = None

router = APIRouter()

@router.options("")
@router.options("/")
async def options_loans():
    from fastapi import Response
    return Response(status_code=204)

@router.get("/")
async def get_loans(
    skip: int = 0,
    limit: int = 100,
    user_id: str | None = Query(None, description="Admin-only: filter by specific user"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user loans"""
    loan_service = LoanService(db)
    effective_user_id = str(current_user.id)
    if user_id and current_user.role == UserRole.ADMIN:
        effective_user_id = user_id
    loans = await loan_service.get_user_loans(
        user_id=effective_user_id,
        skip=skip,
        limit=limit
    )
    
    return [{
        "id": str(loan.id),
        "counterpart_name": loan.counterpart_name,
        "amount": float(loan.amount),
        "type": loan.type,
        "due_date": loan.due_date,
        "status": loan.status,
        "description": loan.description,
        "created_at": loan.created_at,
        "last_updated": loan.last_updated,
        "synced": loan.synced
    } for loan in loans]

# Also expose GET without trailing slash
router.add_api_route(
    path="",
    endpoint=get_loans,
    methods=["GET"]
)

@router.get("/sync")
async def sync_loans(
    since: str | None = Query(None, description="Return loans updated since this timestamp (ISO8601)"),
    user_id: str | None = Query(None, description="Admin-only: filter by specific user"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    loan_service = LoanService(db)
    effective_user_id = str(current_user.id)
    if user_id and current_user.role == UserRole.ADMIN:
        effective_user_id = user_id
    results = await loan_service.get_loans_since(effective_user_id, since)
    return [{
        "id": str(l.id),
        "counterpart_name": l.counterpart_name,
        "amount": float(l.amount),
        "type": l.type,
        "due_date": l.due_date,
        "status": l.status,
        "description": l.description,
        "created_at": l.created_at,
        "last_updated": l.last_updated,
        "synced": l.synced
    } for l in results]

@router.post("/")
async def create_loan(
    loan_data: LoanCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new loan"""
    loan_service = LoanService(db)
    
    # Convert to dict for service
    loan_dict = {
        "user_id": str(current_user.id),
        "counterpart_name": loan_data.counterpart_name,
        "amount": loan_data.amount,
        "type": loan_data.type,
        "due_date": loan_data.due_date,
        "description": loan_data.description
    }
    
    loan = await loan_service.create_loan(loan_dict)
    
    return {
        "id": str(loan.id),
        "counterpart_name": loan.counterpart_name,
        "amount": float(loan.amount),
        "type": loan.type,
        "due_date": loan.due_date,
        "status": loan.status,
        "description": loan.description,
        "created_at": loan.created_at,
        "last_updated": loan.last_updated,
        "synced": loan.synced
    }

# Also expose POST without trailing slash to avoid 405 when clients post to /loans
router.add_api_route(
    path="",
    endpoint=create_loan,
    methods=["POST"]
)

@router.get("/{loan_id}")
async def get_loan(
    loan_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific loan"""
    loan_service = LoanService(db)
    loan = await loan_service.get_user_loan(loan_id, str(current_user.id))
    
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    return {
        "id": str(loan.id),
        "counterpart_name": loan.counterpart_name,
        "amount": float(loan.amount),
        "type": loan.type,
        "due_date": loan.due_date,
        "status": loan.status,
        "description": loan.description,
        "created_at": loan.created_at,
        "last_updated": loan.last_updated,
        "synced": loan.synced
    }

@router.put("/{loan_id}")
async def update_loan(
    loan_id: str,
    loan_data: LoanUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a specific loan"""
    loan_service = LoanService(db)
    
    # Convert to dict, excluding None values
    update_dict = {k: v for k, v in loan_data.dict().items() if v is not None}
    
    loan = await loan_service.update_user_loan(loan_id, str(current_user.id), update_dict)
    
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    return {
        "id": str(loan.id),
        "counterpart_name": loan.counterpart_name,
        "amount": float(loan.amount),
        "type": loan.type,
        "due_date": loan.due_date,
        "status": loan.status,
        "description": loan.description,
        "created_at": loan.created_at,
        "last_updated": loan.last_updated,
        "synced": loan.synced
    }

@router.delete("/{loan_id}")
async def delete_loan(
    loan_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a specific loan"""
    loan_service = LoanService(db)
    success = await loan_service.delete_user_loan(loan_id, str(current_user.id))
    
    if not success:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    return {"message": "Loan deleted successfully"}