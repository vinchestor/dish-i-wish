
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Participant(Base):
    __tablename__ = "participants"

    __table_args__ = (
        CheckConstraint(
            "participant_id ~ '^[0-9]+$'",
            name="ck_participants_id_digits",
        ),
        CheckConstraint(
            "gender IN ('male', 'female')",
            name="ck_participants_gender",
        ),
    )

    participant_id: Mapped[str] = mapped_column(
        Text,
        primary_key=True,
    )

    gender: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
