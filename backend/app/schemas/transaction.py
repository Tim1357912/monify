from pydantic import BaseModel, ConfigDict, field_validator
import uuid
from datetime import datetime
from typing import Optional

from app.models.transaction import TransactionType

class TransactionBase(BaseModel):
    type: TransactionType
    category: str
    amount: float
    description: Optional[str] = None
    date: datetime
    goal_id: Optional[uuid.UUID] = None

    # Accept case-insensitive strings for type ("income"/"INCOME")
    @field_validator("type", mode="before")
    @classmethod
    def normalize_type(cls, v):
        if isinstance(v, TransactionType):
            return v
        if isinstance(v, str):
            s = v.strip()
            # try value then name
            try:
                return TransactionType(s)
            except Exception:
                try:
                    return TransactionType[s.upper()]
                except Exception:
                    return v
        return v

    # Parse ISO string dates
    @field_validator("date", mode="before")
    @classmethod
    def normalize_date(cls, v):
        if isinstance(v, datetime):
            return v
        if isinstance(v, str):
            try:
                return datetime.fromisoformat(v)
            except Exception:
                return v
        return v

    # Treat empty string goal_id as None, otherwise coerce to UUID
    @field_validator("goal_id", mode="before")
    @classmethod
    def normalize_goal_id(cls, v):
        if v in (None, "", "null", "None"):
            return None
        if isinstance(v, uuid.UUID):
            return v
        try:
            return uuid.UUID(str(v))
        except Exception:
            return None

    # Accept case-insensitive enum values/name for type ("income"/"expense" or "INCOME"/"EXPENSE")
    @field_validator("type", mode="before")
    @classmethod
    def normalize_type(cls, v):
        if isinstance(v, TransactionType):
            return v
        if isinstance(v, str):
            s = v.strip()
            # Try by enum value first
            try:
                return TransactionType(s)
            except Exception:
                pass
            # Try by enum name
            try:
                return TransactionType[s.upper()]
            except Exception:
                pass
        return v

    # Treat empty string as None for goal_id to avoid validation errors from clients sending ""
    @field_validator("goal_id", mode="before")
    @classmethod
    def empty_goal_to_none(cls, v):
        if v == "":
            return None
        return v

class TransactionCreate(TransactionBase):
    pass

class TransactionUpdate(BaseModel):
    type: Optional[TransactionType] = None
    category: Optional[str] = None
    amount: Optional[float] = None
    description: Optional[str] = None
    date: Optional[datetime] = None
    goal_id: Optional[uuid.UUID] = None

    @field_validator("type", mode="before")
    @classmethod
    def normalize_type(cls, v):
        if v is None:
            return v
        if isinstance(v, TransactionType):
            return v
        if isinstance(v, str):
            s = v.strip()
            try:
                return TransactionType(s)
            except Exception:
                try:
                    return TransactionType[s.upper()]
                except Exception:
                    return v
        return v

    @field_validator("date", mode="before")
    @classmethod
    def normalize_date(cls, v):
        if v is None:
            return v
        if isinstance(v, datetime):
            return v
        if isinstance(v, str):
            try:
                return datetime.fromisoformat(v)
            except Exception:
                return v
        return v

    @field_validator("goal_id", mode="before")
    @classmethod
    def normalize_goal_id(cls, v):
        if v in (None, "", "null", "None"):
            return None
        if isinstance(v, uuid.UUID):
            return v
        try:
            return uuid.UUID(str(v))
        except Exception:
            return None

    @field_validator("type", mode="before")
    @classmethod
    def normalize_type(cls, v):
        if isinstance(v, TransactionType) or v is None:
            return v
        if isinstance(v, str):
            s = v.strip()
            try:
                return TransactionType(s)
            except Exception:
                pass
            try:
                return TransactionType[s.upper()]
            except Exception:
                pass
        return v

    @field_validator("goal_id", mode="before")
    @classmethod
    def empty_goal_to_none(cls, v):
        if v == "":
            return None
        return v

class TransactionInDB(TransactionBase):
    model_config = ConfigDict(from_attributes=True, use_enum_values=True)
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    last_updated: datetime
    synced: bool

class Transaction(TransactionInDB):
    pass