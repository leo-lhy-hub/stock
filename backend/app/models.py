from datetime import UTC, datetime

from sqlalchemy import Column, DateTime, Integer, String

from .database import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(32), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    market = Column(String(16), index=True, nullable=False)
    exchange = Column(String(64), nullable=True)
    currency = Column(String(16), nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(
        DateTime,
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )
