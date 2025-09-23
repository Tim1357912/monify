from __future__ import annotations

from typing import Any, Optional
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.transaction import Transaction, TransactionType
from app.models.budget import Budget


def _to_uuid(value: Any) -> uuid.UUID:
    if isinstance(value, uuid.UUID):
        return value
    return uuid.UUID(str(value))


async def get_user_total_balance(db: AsyncSession, user_id: Any) -> float:
    """Return the user's total balance = sum(income) - sum(expense) across all time.

    This is used for server-side validations to avoid negative balances.
    """
    uid = _to_uuid(user_id)

    income_q = select(func.coalesce(func.sum(Transaction.amount), 0.0)).where(
        Transaction.user_id == uid,
        Transaction.type == TransactionType.INCOME,
    )
    expense_q = select(func.coalesce(func.sum(Transaction.amount), 0.0)).where(
        Transaction.user_id == uid,
        Transaction.type == TransactionType.EXPENSE,
    )
    income_res = await db.execute(income_q)
    expense_res = await db.execute(expense_q)
    total_income = float(income_res.scalar() or 0.0)
    total_expense = float(expense_res.scalar() or 0.0)
    balance = total_income - total_expense
    return balance


async def get_user_month_budgets_total(
    db: AsyncSession,
    user_id: Any,
    month: str,
    *,
    exclude_budget_id: Optional[Any] = None,
) -> float:
    """Return the total of budgets for the given user and month (YYYY-MM).

    Optionally exclude one budget ID (useful for updates).
    """
    uid = _to_uuid(user_id)
    # Portable month filtering: use SQLite strftime or PostgreSQL to_char
    try:
        dialect = db.bind.dialect.name  # type: ignore[attr-defined]
    except Exception:
        dialect = ""
    if dialect.startswith("sqlite"):
        month_expr = func.strftime('%Y-%m', Budget.month)
    else:
        month_expr = func.to_char(Budget.month, 'YYYY-MM')

    query = select(func.coalesce(func.sum(Budget.amount), 0.0)).where(
        Budget.user_id == uid,
        month_expr == month,
    )
    if exclude_budget_id is not None:
        try:
            ex_uuid = _to_uuid(exclude_budget_id)
        except Exception:
            ex_uuid = exclude_budget_id
        query = query.where(Budget.id != ex_uuid)

    res = await db.execute(query)
    return float(res.scalar() or 0.0)
