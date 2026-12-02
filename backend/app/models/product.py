
from sqlalchemy import (
    Boolean,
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


class Product(CatalogMixin, Base):
    __tablename__ = "products"

    __table_args__ = (
        *catalog_constraints("products"),
        CheckConstraint(
            "density > 0",
            name="ck_products_density",
        ),
    )

    product_id: Mapped[int] = mapped_column(
        Integer,
        Identity(),
        primary_key=True,
    )

    color: Mapped[str] = mapped_column(
        String(7),
        nullable=False,
    )

    lunch_dessert: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    dinner_dessert: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )
