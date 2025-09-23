from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import verify_password, get_password_hash
from app.services.base import BaseService

class UserService(BaseService[User, UserCreate, UserUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(User, db)
    
    async def get_by_id(self, id: str) -> Optional[User]:
        """Get user by ID, accepting string UUIDs"""
        import uuid
        try:
            uuid_obj = uuid.UUID(str(id))
        except Exception:
            uuid_obj = id  # let DB handle if not UUID
        return await super().get(uuid_obj)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        query = select(User).where(User.email == email)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def authenticate(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        user = await self.get_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
    
    async def create(self, obj_in: UserCreate) -> User:
        """Create a new user"""
        try:
            # Hash the password
            hashed_password = get_password_hash(obj_in.password)
            
            db_obj = User(
                name=obj_in.name,
                email=obj_in.email,
                role=obj_in.role,
                hashed_password=hashed_password,
                is_active=True,
                is_verified=False
            )
            self.db.add(db_obj)
            await self.db.commit()
            await self.db.refresh(db_obj)
            return db_obj
        except IntegrityError:
            await self.db.rollback()
            raise ValueError("Email already exists")
    
    async def update(self, db_obj: User, obj_in: UserUpdate) -> User:
        """Update user"""
        update_data = obj_in.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj
    
    async def get_active_users(self) -> List[User]:
        """Get all active users"""
        query = select(User).where(User.is_active == True)
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_admins(self) -> List[User]:
        """Get all admin users"""
        query = select(User).where(User.role == UserRole.ADMIN, User.is_active == True)
        result = await self.db.execute(query)
        return list(result.scalars().all())