from datetime import date, datetime
from decimal import Decimal

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    func,
    text,
    true,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True)

    trials: Mapped[list["Trial"]] = relationship(back_populates="user")


class Service(db.Model):
    """Categories"""

    __tablename__ = "services"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(60), unique=True)
    active: Mapped[bool] = mapped_column(default=True, server_default=true())

    trials: Mapped[list["Trial"]] = relationship(back_populates="service")


class Trial(db.Model):
    __tablename__ = "trials"

    id: Mapped[int] = mapped_column(primary_key=True)
    app_name: Mapped[str] = mapped_column(String(80))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    payment_method: Mapped[str] = mapped_column(
        String(10), default="other", server_default="other"
    )
    end_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(
        String(20), default="active", server_default="active"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    service_id: Mapped[int] = mapped_column(
        ForeignKey("services.id", ondelete="RESTRICT")
    )

    user: Mapped["User"] = relationship(back_populates="trials")
    service: Mapped["Service"] = relationship(back_populates="trials")

    __table_args__ = (
        CheckConstraint("price > 0", name="ck_trials_price"),
        CheckConstraint(
            "payment_method IN ('gcash', 'maya', 'card', 'other')",
            name="ck_trials_payment_method",
        ),
        CheckConstraint(
            "status IN ('active', 'warned', 'canceled', 'charged')",
            name="ck_trials_status",
        ),
        UniqueConstraint(
            "user_id", "app_name", "end_date", name="uq_trials_user_app_end"
        ),
        Index(
            "ix_trials_active_end",
            "service_id",
            "end_date",
            "id",
            postgresql_where=text("status = 'active'"),
        ),
        Index("ix_trials_created_at", "created_at"),
    )