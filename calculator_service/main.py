import asyncio
from collections.abc import AsyncGenerator, Sequence
from contextlib import asynccontextmanager
from math import isfinite
from operator import add, mul, sub, truediv
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import select, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from calculator_service.database import engine, get_session
from calculator_service.models import (
    Base,
    Calculation,
    CalculationInput,
    CalculationOutput,
)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    for attempt in range(30):
        try:
            Base.metadata.create_all(engine)
            break
        except OperationalError:
            if attempt == 29:
                raise
            await asyncio.sleep(2)

    yield
    engine.dispose()


app = FastAPI(title="Calculator Microservice", lifespan=lifespan)
SessionDep = Annotated[Session, Depends(get_session)]

OPERATORS = {
    "add": add,
    "subtract": sub,
    "multiply": mul,
    "divide": truediv,
}


@app.get("/health")
def health(session: SessionDep) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.post("/calculate", response_model=CalculationOutput, status_code=201)
def calculate(data: CalculationInput, session: SessionDep) -> Calculation:
    if data.operation == "divide" and data.b == 0:
        raise HTTPException(status_code=400, detail="Division by zero")

    result = OPERATORS[data.operation](data.a, data.b)
    if not isfinite(result):
        raise HTTPException(
            status_code=400,
            detail="Result is outside the supported range",
        )

    calculation = Calculation(
        a=data.a,
        b=data.b,
        operation=data.operation,
        result=result,
    )
    session.add(calculation)
    session.commit()
    session.refresh(calculation)
    return calculation


@app.get("/calculations", response_model=list[CalculationOutput])
def history(
    session: SessionDep, limit: int = Query(default=20, ge=1, le=100)
) -> Sequence[Calculation]:
    statement = select(Calculation).order_by(Calculation.id.desc()).limit(limit)
    return session.scalars(statement).all()
