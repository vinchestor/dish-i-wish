
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    Identity,
    Integer,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Configuration(Base):
    __tablename__ = "configurations"

    __table_args__ = (
        CheckConstraint(
            "version > 0",
            name="ck_configurations_version",
        ),
        UniqueConstraint(
            "name",
            "version",
            name="uq_configurations_name_version",
        ),
    )

    config_id: Mapped[int] = mapped_column(
        Integer,
        Identity(),
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    survey_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    config_data: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )
