
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class MealDrink(Base):
    __tablename__ = "meal_drinks"

    __table_args__ = (
        UniqueConstraint(
            "meal_id",
            name="uq_meal_drinks_meal_id",
        ),
        CheckConstraint(
            "percentage BETWEEN 1 AND 100",
            name="ck_meal_drinks_percentage",
        ),
        Index(
            "ix_meal_drinks_drink_id",
            "drink_id",
        ),
    )

    meal_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "meals.meal_id",
            ondelete="CASCADE",
            name="fk_meal_drinks_meal_id",
        ),
        primary_key=True,
    )

    drink_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "drinks.drink_id",
            ondelete="RESTRICT",
            name="fk_meal_drinks_drink_id",
        ),
        primary_key=True,
    )

    percentage: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )
