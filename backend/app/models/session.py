
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Session(Base):
    __tablename__ = "sessions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('in_progress', 'completed', 'abandoned')",
            name="ck_sessions_status",
        ),
        CheckConstraint(
            "finished_at >= started_at",
            name="ck_sessions_timestamps",
        ),
        CheckConstraint(
            """
            (status = 'in_progress' AND finished_at IS NULL)
            OR
            (
                status IN ('completed', 'abandoned')
                AND finished_at IS NOT NULL
            )
            """,
            name="ck_sessions_status_finished_at",
        ),
        Index(
            "ix_sessions_participant_id",
            "participant_id",
        ),
        Index(
            "ix_sessions_config_id",
            "config_id",
        ),
    )

    session_id: Mapped[int] = mapped_column(
        Integer,
        Identity(),
        primary_key=True,
    )

    participant_id: Mapped[str] = mapped_column(
        Text,
        ForeignKey(
            "participants.participant_id",
            ondelete="RESTRICT",
            name="fk_sessions_participant_id",
        ),
        nullable=False,
    )

    config_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "configurations.config_id",
            ondelete="RESTRICT",
            name="fk_sessions_config_id",
        ),
        nullable=False,
    )

    is_hungry: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        server_default=text("'in_progress'"),
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
