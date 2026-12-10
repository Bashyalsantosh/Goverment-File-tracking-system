from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    String,
    Text,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[object] = mapped_column(
        Uuid(as_uuid=True), primary_key=True,
        server_default=text("gen_random_uuid()")
    )
    username: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )
    full_name: Mapped[str] = mapped_column(
        String(200), nullable=False
    )
    email: Mapped[str | None] = mapped_column(
        String(255), unique=True, nullable=True
    )
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    account_status: Mapped[str] = mapped_column(
        String(30), nullable=False
    )
    last_login_at: Mapped[object | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), nullable=False,
        server_default=func.now(), onupdate=func.now()
    )

    user_roles: Mapped[list["UserRole"]] = relationship(
        back_populates="user", foreign_keys="UserRole.user_id"
    )


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[object] = mapped_column(
        Uuid(as_uuid=True), primary_key=True,
        server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("TRUE")
    )

    user_roles: Mapped[list["UserRole"]] = relationship(
        back_populates="role"
    )
    role_permissions: Mapped[list["RolePermission"]] = relationship(
        back_populates="role"
    )


class Permission(Base):
    __tablename__ = "permissions"

    id: Mapped[object] = mapped_column(
        Uuid(as_uuid=True), primary_key=True,
        server_default=text("gen_random_uuid()")
    )
    code: Mapped[str] = mapped_column(
        String(150), unique=True, nullable=False
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    role_permissions: Mapped[list["RolePermission"]] = relationship(
        back_populates="permission"
    )


class UserRole(Base):
    __tablename__ = "user_roles"

    user_id: Mapped[object] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id"), primary_key=True
    )
    role_id: Mapped[object] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("roles.id"), primary_key=True
    )
    assigned_by: Mapped[object | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    assigned_at: Mapped[object] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped["User"] = relationship(
        back_populates="user_roles", foreign_keys=[user_id]
    )
    role: Mapped["Role"] = relationship(back_populates="user_roles")


class RolePermission(Base):
    __tablename__ = "role_permissions"

    role_id: Mapped[object] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("roles.id"), primary_key=True
    )
    permission_id: Mapped[object] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("permissions.id"), primary_key=True
    )

    role: Mapped["Role"] = relationship(
        back_populates="role_permissions"
    )
    permission: Mapped["Permission"] = relationship(
        back_populates="role_permissions"
    )
