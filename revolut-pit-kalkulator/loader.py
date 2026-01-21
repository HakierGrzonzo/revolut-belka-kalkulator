from typing import Generator
from decimal import Decimal
from openpyxl import load_workbook
from datetime import date, datetime
from openpyxl.cell import Cell
from string import ascii_uppercase
from .schemas import Transaction
import locale

locale.setlocale(locale.LC_TIME, "pl_PL.UTF-8")


def clean_number(num: Cell) -> Decimal:
    if isinstance(num.value, (int, float)):
        return Decimal(num.value)
    assert isinstance(num.value, str)
    clean_value = num.value.rstrip(ascii_uppercase + "€")
    if "," in clean_value:
        clean_value = clean_value.replace(",", ".")
    clean_value = clean_value.replace("\xa0", "")
    return Decimal(clean_value)


class SummaryStatement:
    def __init__(self, path: str) -> None:
        self.workbook = load_workbook(
            path,
            data_only=True,
            read_only=True,
        )
        self.summaries = dict[str, dict[str, Decimal]]()

        self.transactions = dict[str, list[Transaction]]()

    def _consume_summary(
        self, name: str, generator: Generator[tuple[Cell, ...], None, None]
    ):
        # Header row
        description, amount = next(generator)
        assert description.value == "Description"
        assert amount.value == "Amount"

        summary = dict()
        while True:
            vals = next(generator)
            if len(vals) == 0:
                break
            key, value = vals
            assert isinstance(key.value, str)
            summary[key.value.lower()] = clean_number(value)
        self.summaries[name] = summary

    def _consume_transactions(
        self, name: str, generator: Generator[tuple[Cell, ...], None, None]
    ):
        date_raw, description, money_out, money_in, balance = next(generator)
        assert date_raw.value == "Date"
        assert description.value == "Description"
        assert money_out.value == "Money out"
        assert money_in.value == "Money in"
        assert balance.value == "Balance"

        transactions = list[Transaction]()
        while True:
            try:
                vals = next(generator)
            except StopIteration:
                break
            if len(vals) == 0:
                break

            date_raw, description, money_out, money_in, balance = vals

            if isinstance(date_raw.value, str):
                date_actual = date.strptime(date_raw.value, "%d %b %Y")
            else:
                assert isinstance(date_raw.value, datetime)
                date_actual = date_raw.value.date()
            assert isinstance(description.value, str)

            row = Transaction(
                date=date_actual,
                description=description.value,
                money_out=clean_number(money_out)
                if money_out.value is not None
                else None,
                money_in=clean_number(money_in)
                if money_in.value is not None
                else None,
                balance=clean_number(balance),
            )
            transactions.append(row)

        self.transactions[name] = transactions

    def parse_savings_accounts(self):
        sheet = self.workbook["Sheet1"]

        rows = sheet.iter_rows()

        while True:
            try:
                field, *_ = next(rows)
            except StopIteration:
                break
            assert isinstance(field.value, str)

            if field.value.startswith("Summary"):
                value = field.value

                currency = value.removeprefix("Summary for Savings Accounts - ")
                self._consume_summary(currency, rows)
                continue

            if field.value.startswith("Transactions"):
                value = field.value

                currency = value.removeprefix(
                    "Transactions for Savings Accounts - "
                )
                self._consume_transactions(currency, rows)
                continue

            break
