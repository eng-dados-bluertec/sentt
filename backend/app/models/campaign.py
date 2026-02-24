"""Campaign model - company-scoped, audience rule and template."""
import enum
from datetime import datetime
from sqlalchemy import String, ForeignKey, Enum, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base import Base


class CampaignStatus(str, enum.Enum):
    """Values must match PostgreSQL enum campaignstatus."""
    DRAFT = "DRAFT"
    SCHEDULED = "SCHEDULED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[CampaignStatus] = mapped_column(Enum(CampaignStatus), default=CampaignStatus.DRAFT, nullable=False)
    template_name: Mapped[str] = mapped_column(String(255), nullable=False)
    template_variables: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # {"1": "customer_name", "2": "static"}
    media_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    # Audience: "all" or specific segmentation string to filter customers
    audience_segmentation: Mapped[str | None] = mapped_column(String(255), nullable=True)  # null = all, else "vip", "newsletter", etc.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)

    company = relationship("Company", back_populates="campaigns")
    logs = relationship("CampaignLog", back_populates="campaign")
