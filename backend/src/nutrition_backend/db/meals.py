"""Database operations for meals."""

from sqlmodel import delete, select
from sqlmodel.ext.asyncio.session import AsyncSession

from nutrition_backend.models.meal import MealLog, MealLogCreate


async def create_meal(session: AsyncSession, data: MealLogCreate) -> MealLog:
    """Create a new meal log entry."""
    meal = MealLog.model_validate(data)
    session.add(meal)
    await session.commit()
    await session.refresh(meal)
    return meal


async def get_meals_by_user(
    session: AsyncSession, user_id: str, limit: int = 20
) -> list[MealLog]:
    """Get recent meal logs for a user."""
    stmt = (
        select(MealLog)
        .where(MealLog.user_id == user_id)
        .order_by(MealLog.logged_at.desc())  # type: ignore[arg-type]
        .limit(limit)
    )
    result = await session.exec(stmt)
    return list(result.all())


async def count_meals(session: AsyncSession, user_id: str) -> int:
    """Count total meal logs for a user."""
    stmt = select(MealLog).where(MealLog.user_id == user_id)
    result = await session.exec(stmt)
    return len(list(result.all()))


async def delete_meals_by_user(session: AsyncSession, user_id: str) -> int:
    """Delete all meal logs for a user. Returns count of deleted rows."""
    stmt = delete(MealLog).where(MealLog.user_id == user_id)
    result = await session.exec(stmt)
    await session.commit()
    return result.rowcount  # type: ignore[return-value]
