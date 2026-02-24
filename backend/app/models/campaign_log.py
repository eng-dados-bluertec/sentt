"""CampaignLog model - one per campaign x customer send."""
import enum
from sqlalchemy import String, ForeignKey, Enum, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base import Base


class LogStatus(str, enum.Enum):
    """Values must match PostgreSQL enum logstatus."""
    SENT = "SENT"
    DELIVERED = "DELIVERED"
    READ = "READ"
    FAILED = "FAILED"


class CampaignLog(Base):
    __tablename__ = "campaign_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False, index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    message_id: Mapped[str | None] = mapped_column(String(255), nullable=True)  # from Meta
    status: Mapped[LogStatus] = mapped_column(Enum(LogStatus), nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    campaign = relationship("Campaign", back_populates="logs")
    customer = relationship("Customer", back_populates="campaign_logs")
