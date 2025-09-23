import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.database import engine, AsyncSessionLocal, Base
from app.models.user import User, UserRole
from app.models.transaction import Transaction, TransactionType
from app.models.budget import Budget
from app.models.goal import Goal, GoalStatus
from app.models.loan import Loan, LoanType, LoanStatus
from datetime import datetime
import uuid

async def test_models():
    """Test creating and querying models"""
    print("Testing models...")
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create a test session
    async with AsyncSessionLocal() as session:
        # Create a test user with unique email
        user_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
        user = User(
            name="Test User",
            email=user_email,
            hashed_password="hashed_password",
            role=UserRole.ADMIN
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        print(f"Created user: {user.name} with email {user.email}")
        
        # Create a test budget
        budget = Budget(
            user_id=user.id,
            category="Groceries",
            amount=300.00,
            month=datetime.now()
        )
        session.add(budget)
        await session.commit()
        await session.refresh(budget)
        print(f"Created budget: {budget.category} - ${budget.amount}")
        
        # Create a test goal
        goal = Goal(
            user_id=user.id,
            goal_name="Vacation Fund",
            target_amount=2000.00,
            current_amount=500.00,
            deadline=datetime.now(),
            status=GoalStatus.ACTIVE
        )
        session.add(goal)
        await session.commit()
        await session.refresh(goal)
        print(f"Created goal: {goal.goal_name} - ${goal.current_amount}/${goal.target_amount}")

        # Create a test transaction linked to the goal
        transaction = Transaction(
            user_id=user.id,
            goal_id=goal.id,
            type=TransactionType.INCOME,
            category="Salary",
            amount=5000.00,
            description="Monthly salary",
            date=datetime.now()
        )
        session.add(transaction)
        await session.commit()
        await session.refresh(transaction)
        print(f"Created transaction: {transaction.category} - ${transaction.amount} (goal_id={transaction.goal_id})")
        
        # Create a test loan
        loan = Loan(
            user_id=user.id,
            counterpart_name="Bank",
            amount=10000.00,
            type=LoanType.DEBT,
            due_date=datetime.now(),
            status=LoanStatus.PENDING,
            description="Car loan"
        )
        session.add(loan)
        await session.commit()
        await session.refresh(loan)
        print(f"Created loan: {loan.counterpart_name} - ${loan.amount}")
        
        # Query the data
        users = await session.execute(text("SELECT * FROM users"))
        print(f"Users in database: {len(users.fetchall())}")
        
        transactions = await session.execute(text("SELECT * FROM transactions"))
        print(f"Transactions in database: {len(transactions.fetchall())}")
        
        print("All tests passed!")

if __name__ == "__main__":
    asyncio.run(test_models())