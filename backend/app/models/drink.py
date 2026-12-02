
from sqlalchemy import (
    CheckConstraint,
    Identity,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.catalog_mixin import (
    CatalogMixin,
    catalog_constraints,
)


class Drink(CatalogMixin, Base):
    __tablename__ = "drinks"

    __table_args__ = (
        *catalog_constraints("drinks"),
        CheckConstraint(
            """
            density > 0
            OR (name = 'No drink' AND density = 0)
            """,
            name="ck_drinks_density",
        ),
        CheckConstraint(
            "color IS NOT NULL OR name = 'No drink'",
            name="ck_drinks_color_required",
        ),
    )

    drink_id: Mapped[int] = mapped_column(
        Integer,
        Identity(),
        primary_key=True,
    )

    color: Mapped[str | None] = mapped_column(
        String(7),
        nullable=True,
    )
