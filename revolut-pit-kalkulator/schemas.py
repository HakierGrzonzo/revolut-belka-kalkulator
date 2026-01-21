from decimal import Decimal
from typing import Literal
from pydantic import BaseModel
from datetime import date


class Transaction(BaseModel):
    date: date
    description: Literal[
        "Depositing savings", "Interest earned", "Withdrawing savings"
    ]
    money_in: Decimal | None
    money_out: Decimal | None
    balance: Decimal


class CurrencyRate(BaseModel):
    date: date
    rate: Decimal
    currency: str
