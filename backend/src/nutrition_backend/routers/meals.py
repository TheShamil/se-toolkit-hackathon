"""Router for meal endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession

from nutrition_backend.database import get_session
from nutrition_backend.db.meals import create_meal, delete_meals_by_user, get_meals_by_user
from nutrition_backend.models.meal import MealLogCreate, MealLogResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/", response_model=MealLogResponse, status_code=201)
async def log_meal(body: MealLogCreate, session: AsyncSession = Depends(get_session)):
    """Log a new meal for a user."""
    try:
        meal = await create_meal(session, body)
        assert meal.id is not None
        return MealLogResponse(
            id=meal.id,
            user_id=meal.user_id,
            description=meal.description,
            logged_at=meal.logged_at,
        )
    except Exception as exc:
        logger.error(
            "meal_log_failed",
            extra={"event": "meal_log_failed", "error": str(exc)},
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to log meal: {str(exc)}",
        ) from exc


@router.get("/{user_id}", response_model=list[MealLogResponse])
async def get_meals(
    user_id: str,
    limit: int = 20,
    session: AsyncSession = Depends(get_session),
):
    """Get recent meal logs for a user."""
    try:
        meals = await get_meals_by_user(session, user_id, limit=limit)
        return [
            MealLogResponse(
                id=m.id or 0,
                user_id=m.user_id,
                description=m.description,
                logged_at=m.logged_at,
            )
            for m in meals
        ]
    except Exception as exc:
        logger.error(
            "meals_list_failed",
            extra={"event": "meals_list_failed", "error": str(exc)},
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve meals: {str(exc)}",
        ) from exc


@router.delete("/{user_id}", status_code=204)
async def reset_user(
    user_id: str,
    session: AsyncSession = Depends(get_session),
):
    """Delete all meal logs for a user (fresh restart)."""
    try:
        await delete_meals_by_user(session, user_id)
    except Exception as exc:
        logger.error(
            "meals_reset_failed",
            extra={"event": "meals_reset_failed", "error": str(exc)},
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reset user data: {str(exc)}",
        ) from exc
