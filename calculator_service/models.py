from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Calculation(Base):
    __tablename__ = "calculation"

    id: Mapped[int] = mapped_column(primary_key=True)
    a: Mapped[float]
    b: Mapped[float]
    operation: Mapped[str]
    result: Mapped[float]


class CalculationInput(BaseModel):
    a: float = Field(allow_inf_nan=False)
    b: float = Field(allow_inf_nan=False)
    operation: Literal["add", "subtract", "multiply", "divide"]


class CalculationOutput(CalculationInput):
    model_config = ConfigDict(from_attributes=True)

    id: int
    result: float
