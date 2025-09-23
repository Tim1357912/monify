from typing import Optional, List, Dict, Any
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta

from app.models.transaction import Transaction, TransactionType
from app.models.budget import Budget
from app.models.goal import Goal
from app.models.loan import Loan, LoanType, LoanStatus

class ReportService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    @staticmethod
    def _to_uuid(value: Any) -> uuid.UUID:
        """Coerce various user_id representations into a uuid.UUID.
        Raises ValueError if conversion is not possible.
        """
        if isinstance(value, uuid.UUID):
            return value
        try:
            return uuid.UUID(str(value))
        except Exception as e:
            raise ValueError(f"Invalid UUID value: {value}") from e
    
    async def get_financial_summary(self, user_id: Any, period: str = "month") -> Dict[str, Any]:
        """Get financial summary for a user"""
        # Normalize user_id to UUID (strict)
        user_uuid = self._to_uuid(user_id)
        # Calculate date range
        end_date = datetime.now()
        if period == "week":
            start_date = end_date - timedelta(days=7)
        elif period == "month":
            start_date = end_date - timedelta(days=30)
        elif period == "year":
            start_date = end_date - timedelta(days=365)
        else:
            start_date = end_date - timedelta(days=30)
        
        # Get income transactions
        income_query = select(func.sum(Transaction.amount)).where(
            Transaction.user_id == user_uuid,
            Transaction.type == TransactionType.INCOME,
            Transaction.date >= start_date,
            Transaction.date <= end_date
        )
        income_result = await self.db.execute(income_query)
        total_income = income_result.scalar() or 0.0
        
        # Get expense transactions
        expense_query = select(func.sum(Transaction.amount)).where(
            Transaction.user_id == user_uuid,
            Transaction.type == TransactionType.EXPENSE,
            Transaction.date >= start_date,
            Transaction.date <= end_date
        )
        expense_result = await self.db.execute(expense_query)
        total_expense = expense_result.scalar() or 0.0
        
        # Calculate balance
        balance = total_income - total_expense
        
        # Get top expense categories
        category_query = select(
            Transaction.category,
            func.sum(Transaction.amount).label('total')
        ).where(
            Transaction.user_id == user_uuid,
            Transaction.type == TransactionType.EXPENSE,
            Transaction.date >= start_date,
            Transaction.date <= end_date
        ).group_by(Transaction.category).order_by(func.sum(Transaction.amount).desc()).limit(5)
        
        category_result = await self.db.execute(category_query)
        top_categories = [{"category": row[0], "amount": float(row[1])} for row in category_result.all()]
        
        return {
            "period": period,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "total_income": float(total_income),
            "total_expense": float(total_expense),
            "balance": float(balance),
            "top_categories": top_categories
        }
    
    async def get_budget_progress(self, user_id: Any) -> List[Dict[str, Any]]:
        """Get budget progress for current month"""
        user_uuid = self._to_uuid(user_id)
        # Get current month
        current_month = datetime.now().strftime("%Y-%m")
        
        # Get budgets for current month
        budget_query = select(Budget).where(
            Budget.user_id == user_uuid,
            func.strftime('%Y-%m', Budget.month) == current_month
        )
        budget_result = await self.db.execute(budget_query)
        budgets = budget_result.scalars().all()
        
        # Get expenses for each budget category
        budget_progress = []
        for budget in budgets:
            expense_query = select(func.sum(Transaction.amount)).where(
                Transaction.user_id == user_uuid,
                Transaction.category == budget.category,
                Transaction.type == TransactionType.EXPENSE,
                func.strftime('%Y-%m', Transaction.date) == current_month
            )
            expense_result = await self.db.execute(expense_query)
            spent = expense_result.scalar() or 0.0
            
            progress = (spent / budget.amount * 100) if budget.amount > 0 else 0
            
            budget_progress.append({
                "category": budget.category,
                "budget_amount": float(budget.amount),
                "spent": float(spent),
                "remaining": float(budget.amount - spent),
                "progress": float(progress)
            })
        
        return budget_progress
    
    async def get_goals_progress(self, user_id: Any) -> List[Dict[str, Any]]:
        """Get goals progress"""
        user_uuid = self._to_uuid(user_id)
        goal_query = select(Goal).where(Goal.user_id == user_uuid)
        goal_result = await self.db.execute(goal_query)
        goals = goal_result.scalars().all()
        
        goals_progress = []
        for goal in goals:
            progress = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
            
            goals_progress.append({
                "id": str(goal.id),
                "goal_name": goal.goal_name,
                "target_amount": float(goal.target_amount),
                "current_amount": float(goal.current_amount),
                "remaining_amount": float(goal.target_amount - goal.current_amount),
                "progress": float(progress),
                "deadline": goal.deadline.isoformat() if goal.deadline else None
            })
        
        return goals_progress
    
    async def get_loans_summary(self, user_id: Any) -> Dict[str, Any]:
        """Get loans summary"""
        user_uuid = self._to_uuid(user_id)
        # Get total debts
        debt_query = select(func.sum(Loan.amount)).where(
            Loan.user_id == user_uuid,
            Loan.type == LoanType.DEBT
        )
        debt_result = await self.db.execute(debt_query)
        total_debt = debt_result.scalar() or 0.0
        
        # Get total receivables
        receivable_query = select(func.sum(Loan.amount)).where(
            Loan.user_id == user_uuid,
            Loan.type == LoanType.RECEIVABLE
        )
        receivable_result = await self.db.execute(receivable_query)
        total_receivable = receivable_result.scalar() or 0.0
        
        # Get overdue loans
        overdue_query = select(func.count()).where(
            Loan.user_id == user_uuid,
            Loan.status == LoanStatus.OVERDUE
        )
        overdue_result = await self.db.execute(overdue_query)
        overdue_count = overdue_result.scalar() or 0
        
        return {
            "total_debt": float(total_debt),
            "total_receivable": float(total_receivable),
            "net_position": float(total_receivable - total_debt),
            "overdue_count": overdue_count
        }