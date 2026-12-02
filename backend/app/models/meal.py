
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Meal(Base):
    __tablename__ = "meals"

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "stage_number",
            name="uq_meals_session_stage",
        ),
        CheckConstraint(
            "stage_number > 0",
            name="ck_meals_stage_number",
        ),
        CheckConstraint(
            "food_status IN ('pending', 'selected', 'empty')",
            name="ck_meals_food_status",
        ),
        CheckConstraint(
            "drink_status IN ('pending', 'selected', 'empty')",
            name="ck_meals_drink_status",
        ),
        CheckConstraint(
            "submitted_at >= shown_at",
            name="ck_meals_timestamps",
        ),
    )

    meal_id: Mapped[int] = mapped_column(
        Integer,
        Identity(),
        primary_key=True,
    )

    session_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "sessions.session_id",
            ondelete="RESTRICT",
            name="fk_meals_session_id",
        ),
        nullable=False,
    )

    stage_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    meal_type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    actor: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    food_status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    drink_status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    shown_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )