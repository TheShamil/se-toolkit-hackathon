"""Meal log model."""

from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class MealLog(SQLModel, table=True):
    """A row in the meal_logs table."""

    __tablename__ = "meal_logs"

    id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    description: str
    logged_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )


class MealLogCreate(SQLModel):
    """Schema for creating a meal log."""

    user_id: str
    description: str


class MealLogResponse(SQLModel):
    """Schema for returning a meal log."""

    id: int
    user_id: str
    description: str
    logged_at: datetime
