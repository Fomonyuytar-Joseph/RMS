from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
    text,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(30))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30), unique=True)


class UserRole(Base):
    __tablename__ = "user_roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"))
    scope_type: Mapped[str] = mapped_column(String(20))
    scope_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    __table_args__ = (
        CheckConstraint("scope_type IN ('DEPARTMENT', 'FACULTY')", name="ck_user_roles_scope_type"),
        CheckConstraint(
            "(scope_type = 'DEPARTMENT' AND scope_id IS NOT NULL) "
            "OR (scope_type = 'FACULTY' AND scope_id IS NULL)",
            name="ck_user_roles_scope_matches_type",
        ),
        Index(
            "uq_user_roles_department",
            "user_id",
            "role_id",
            "scope_id",
            unique=True,
            postgresql_where=text("scope_id IS NOT NULL"),
        ),
        Index(
            "uq_user_roles_faculty",
            "user_id",
            "role_id",
            unique=True,
            postgresql_where=text("scope_id IS NULL"),
        ),
    )
