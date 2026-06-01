from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StockBase(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=32)
    name: str = Field(..., min_length=1, max_length=255)
    market: str = Field(..., min_length=1, max_length=16)
    exchange: str | None = Field(default=None, max_length=64)
    currency: str | None = Field(default=None, max_length=16)

    @field_validator("symbol", "market", mode="before")
    @classmethod
    def uppercase_code(cls, value: str) -> str:
        return value.strip().upper() if isinstance(value, str) else value

    @field_validator("name", "exchange", "currency", mode="before")
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        return value.strip() if isinstance(value, str) else value


class StockCreate(StockBase):
    pass


class StockUpdate(StockBase):
    pass


class StockRead(StockBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
