from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_active_user, get_current_admin_user
from app.models.user import User, UserRole
from app.services.user import UserService
from app.schemas.user import UserUpdate

class UserUpdateRequest(BaseModel):
    name: str | None = None
    email: str | None = None
    profile_image: str | None = None

router = APIRouter()

@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """Get current user information"""
    return {
        "id": str(current_user.id),
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role,
        "profile_image": current_user.profile_image,
        "created_at": current_user.created_at,
        "last_updated": current_user.last_updated
    }

@router.put("/me")
async def update_current_user(
    user_update: UserUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update current user information"""
    user_service = UserService(db)
    
    # Convert to UserUpdate schema
    update_data = UserUpdate(
        name=user_update.name,
        email=user_update.email,
        profile_image=user_update.profile_image
    )
    
    updated_user = await user_service.update(current_user, update_data)
    
    return {
        "id": str(updated_user.id),
        "name": updated_user.name,
        "email": updated_user.email,
        "role": updated_user.role,
        "profile_image": updated_user.profile_image,
        "created_at": updated_user.created_at,
        "last_updated": updated_user.last_updated
    }

@router.get("/")
async def get_family_members(
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Get family members (admin only)"""
    user_service = UserService(db)
    users = await user_service.get_active_users()
    
    return [{
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "profile_image": user.profile_image,
        "created_at": user.created_at
    } for user in users]

@router.get("/{user_id}")
async def get_user_by_id(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Retrieve user data (admin can get anyone; user can get self)"""
    if str(current_user.id) != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "profile_image": user.profile_image,
        "created_at": user.created_at,
        "last_updated": user.last_updated
    }

@router.put("/{user_id}")
async def update_user_by_id(
    user_id: str,
    update: UserUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user (admin can update anyone; user can update self)"""
    if str(current_user.id) != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    update_data = UserUpdate(
        name=update.name,
        email=update.email,
        profile_image=update.profile_image
    )
    updated = await user_service.update(user, update_data)
    return {
        "id": str(updated.id),
        "name": updated.name,
        "email": updated.email,
        "role": updated.role,
        "profile_image": updated.profile_image,
        "created_at": updated.created_at,
        "last_updated": updated.last_updated
    }

@router.delete("/{user_id}")
async def delete_user_by_id(
    user_id: str,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete user (admin only)"""
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # Use base remove via service
    await user_service.remove(id=user_id)
    return {"message": "User deleted"}