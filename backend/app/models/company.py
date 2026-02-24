"""Company model - tenant root."""
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base import Base


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    whatsapp_business_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    api_token: Mapped[str | None] = mapped_column(String(512), nullable=True)
    phone_number_id: Mapped[str | None] = mapped_column(String(255), nullable=True)

    users = relationship("User", back_populates="company")
    customers = relationship("Customer", back_populates="company")
    campaigns = relationship("Campaign", back_populates="company")
