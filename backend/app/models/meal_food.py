
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class MealFood(Base):
    __tablename__ = "meal_food"

    __table_args__ = (
        CheckConstraint(
            "percentage BETWEEN 1 AND 100",
            name="ck_meal_food_percentage",
        ),
        Index(
            "ix_meal_food_product_id",
            "product_id",
        ),
    )

    meal_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "meals.meal_id",
            ondelete="CASCADE",
            name="fk_meal_food_meal_id",
        ),
        primary_key=True,
    )

    product_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "products.product_id",
            ondelete="RESTRICT",
            name="fk_meal_food_product_id",
        ),
        primary_key=True,
    )

    percentage: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )
