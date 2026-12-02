
from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column


class CatalogMixin:
    name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    image: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    sweetness: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    calories: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False,
    )

    protein: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False,
    )

    fat: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False,
    )

    carbs: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False,
    )

    density: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False,
    )

    breakfast: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    lunch: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    dinner: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    nova1: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    nova2: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    nova3: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    nova4: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )


def catalog_constraints(
    table_name: str,
) -> tuple[CheckConstraint, ...]:
    return (
        CheckConstraint(
            "calories >= 0",
            name=f"ck_{table_name}_calories",
        ),
        CheckConstraint(
            "protein >= 0",
            name=f"ck_{table_name}_protein",
        ),
        CheckConstraint(
            "fat >= 0",
            name=f"ck_{table_name}_fat",
        ),
        CheckConstraint(
            "carbs >= 0",
            name=f"ck_{table_name}_carbs",
        ),
        CheckConstraint(
            "color ~ '^#[0-9A-Fa-f]{6}$'",
            name=f"ck_{table_name}_color",
        ),
    )
