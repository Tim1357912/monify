from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_active_user
from app.models.user import User, UserRole
from app.schemas.transaction import Transaction, TransactionCreate, TransactionUpdate
from app.services.transaction import TransactionService
from app.models.transaction import TransactionType as TxType
from app.schemas.transaction import Transaction as TransactionSchema
from app.services.accounting import get_user_total_balance
from typing import Dict

router = APIRouter()

@router.options("")
@router.options("/")
async def options_transactions():
    """CORS preflight handler for transactions collection"""
    from fastapi import Response
    return Response(status_code=204)

@router.post("/", response_model=Transaction)
async def create_transaction(
    transaction_data: TransactionCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new transaction"""
    transaction_service = TransactionService(db)
    
    # Add user_id to transaction data
    transaction_dict = transaction_data.model_dump()
    transaction_dict['user_id'] = str(current_user.id)
    # Basic amount sanity
    try:
        amt = float(transaction_dict.get('amount') or 0.0)
    except Exception:
        amt = 0.0
    if amt < 0:
        raise HTTPException(status_code=400, detail="Amount must be non-negative")

    # Validate expense against available balance
    tx_type = transaction_dict.get('type')
    try:
        # If pydantic enum, keep as-is; if string, coerce by value/name
        if isinstance(tx_type, str):
            tx_type = TxType(tx_type) if tx_type in [e.value for e in TxType] else TxType[tx_type.upper()]
    except Exception:
        pass
    if tx_type == TxType.EXPENSE:
        current_balance = await get_user_total_balance(db, current_user.id)
        if current_balance <= 0 or amt > current_balance:
            raise HTTPException(status_code=400, detail="Insufficient balance for expense")
    
    try:
        transaction = await transaction_service.create_transaction(transaction_dict)
    except Exception as e:
        # Normalize unexpected errors to 400 for client mistakes (e.g., invalid enum/value)
        raise HTTPException(status_code=400, detail=f"Invalid transaction payload: {e}")
    return _serialize_transaction(transaction)

# Also expose POST without trailing slash to avoid 405 on clients posting to /transactions
router.add_api_route(
    path="",
    endpoint=create_transaction,
    methods=["POST"],
    response_model=Transaction
)

@router.get("/", response_model=List[Transaction])
async def get_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = Query(None),
    type: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    month: Optional[str] = Query(None, description="Filter by month in YYYY-MM format"),
    user_id: Optional[str] = Query(None, description="Admin-only: filter by specific user"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's transactions with filters"""
    transaction_service = TransactionService(db)

    # If month is provided (YYYY-MM) and explicit dates are not, derive month range
    if month and (start_date is None and end_date is None):
        try:
            month_dt = datetime.strptime(month, "%Y-%m")
            start_date = month_dt.replace(day=1)
            # next month first day minus 1 microsecond
            if month_dt.month == 12:
                next_month = month_dt.replace(year=month_dt.year + 1, month=1, day=1)
            else:
                next_month = month_dt.replace(month=month_dt.month + 1, day=1)
            end_date = next_month - timedelta(microseconds=1)
        except ValueError:
            # Ignore invalid month format and proceed without date filter
            pass
    
    # Coerce type string to enum if provided
    tx_type_enum = None
    if type is not None:
        try:
            # accept either enum value ("income"/"expense") or name ("INCOME"/"EXPENSE")
            tx_type_enum = TxType(type) if type in [e.value for e in TxType] else TxType[type.upper()]
        except Exception:
            # ignore invalid type filter
            tx_type_enum = None

    # Determine effective user scope (admin can override)
    effective_user_id = str(current_user.id)
    if user_id and current_user.role == UserRole.ADMIN:
        effective_user_id = user_id

    transactions = await transaction_service.get_user_transactions(
        user_id=effective_user_id,
        skip=skip,
        limit=limit,
        category=category,
        transaction_type=tx_type_enum.value if tx_type_enum else None,
        start_date=start_date,
        end_date=end_date
    )
    return [_serialize_transaction(t) for t in transactions]

@router.get("/sync", response_model=List[Transaction])
async def sync_transactions(
    since: Optional[datetime] = Query(None, description="Return transactions updated since this timestamp (ISO8601)"),
    user_id: Optional[str] = Query(None, description="Admin-only: filter by specific user"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Return transactions updated since a timestamp for offline sync"""
    transaction_service = TransactionService(db)
    effective_user_id = str(current_user.id)
    if user_id and current_user.role == UserRole.ADMIN:
        effective_user_id = user_id
    results = await transaction_service.get_transactions_since(effective_user_id, since)
    return [_serialize_transaction(t) for t in results]

# Also expose the same GET route without trailing slash to avoid browser redirect issues
router.add_api_route(
    path="",
    endpoint=get_transactions,
    methods=["GET"],
    response_model=List[Transaction]
)

@router.get("/{transaction_id}", response_model=Transaction)
async def get_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific transaction"""
    transaction_service = TransactionService(db)
    
    transaction = await transaction_service.get_user_transaction(
        transaction_id=transaction_id,
        user_id=str(current_user.id)
    )
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return _serialize_transaction(transaction)

@router.put("/{transaction_id}", response_model=Transaction)
async def update_transaction(
    transaction_id: str,
    transaction_data: TransactionUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a transaction"""
    transaction_service = TransactionService(db)

    # Pre-validate expense updates against available balance
    existing = await transaction_service.get_user_transaction(transaction_id, str(current_user.id))
    if not existing:
        raise HTTPException(status_code=404, detail="Transaction not found")

    update_dict = transaction_data.model_dump(exclude_unset=True)
    new_type = update_dict.get('type', existing.type)
    try:
        if isinstance(new_type, str):
            new_type = TxType(new_type) if new_type in [e.value for e in TxType] else TxType[new_type.upper()]
    except Exception:
        pass
    new_amount = update_dict.get('amount', existing.amount)
    try:
        new_amount = float(new_amount)
    except Exception:
        new_amount = float(existing.amount)
    if new_amount < 0:
        raise HTTPException(status_code=400, detail="Amount must be non-negative")

    if new_type == TxType.EXPENSE:
        current_balance = await get_user_total_balance(db, current_user.id)
        effective_available = current_balance
        try:
            if existing.type == TxType.EXPENSE:
                effective_available += float(existing.amount or 0.0)
        except Exception:
            pass
        if effective_available <= 0 or new_amount > effective_available:
            raise HTTPException(status_code=400, detail="Insufficient balance for expense update")

    transaction = await transaction_service.update_user_transaction(
        transaction_id=transaction_id,
        user_id=str(current_user.id),
        update_data=transaction_data
    )
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return _serialize_transaction(transaction)

@router.delete("/{transaction_id}")
async def delete_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a transaction"""
    transaction_service = TransactionService(db)
    
    success = await transaction_service.delete_user_transaction(
        transaction_id=transaction_id,
        user_id=str(current_user.id)
    )
    
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return {"message": "Transaction deleted successfully"}

def _serialize_transaction(t) -> Dict:
    return {
        "id": str(t.id),
        "user_id": str(t.user_id),
        "type": t.type.value if hasattr(t.type, 'value') else str(t.type),
        "category": t.category,
        "amount": float(t.amount) if t.amount is not None else 0.0,
        "description": t.description,
        "goal_id": str(t.goal_id) if getattr(t, 'goal_id', None) is not None else None,
        "date": t.date,
        "created_at": t.created_at,
        "last_updated": t.last_updated,
        "synced": bool(t.synced),
    }