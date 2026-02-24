"""User model - belongs to one Company."""
import enum
from sqlalchemy import String, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base import Base


class UserRole(str, enum.Enum):
    """Values must match PostgreSQL enum userrole (ADMIN, EDITOR)."""
    ADMIN = "ADMIN"
    EDITOR = "EDITOR"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.EDITOR, nullable=False)
    phone_number: Mapped[str | None] = mapped_column(String(32), nullable=True)  # optional, for send-test

    company = relationship("Company", back_populates="users")
