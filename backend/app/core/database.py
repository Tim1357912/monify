from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Create async engine
# Create async engine with graceful fallback if driver is missing (e.g., psycopg2)
_database_url = settings.DATABASE_URL
try:
    engine = create_async_engine(
        _database_url,
        echo=True if settings.ENVIRONMENT == "development" else False,
        future=True,
        pool_pre_ping=True,
    )
except ModuleNotFoundError as e:
    logger.warning(
        "DB driver missing for %s (%s). Falling back to SQLite aiosqlite.",
        _database_url,
        e,
    )
    _database_url = "sqlite+aiosqlite:///./family_finance.db"
    engine = create_async_engine(
        _database_url,
        echo=True if settings.ENVIRONMENT == "development" else False,
        future=True,
        pool_pre_ping=True,
    )

# Create async session maker
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Create declarative base
class Base(DeclarativeBase):
    pass

# Dependency to get database session
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()