from collections import defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from .schemas import CurrencyRate


class CurrencyConverter:
    def __init__(self, path: str) -> None:
        self.currencies = defaultdict(dict)
        with open(path, "r") as file:
            csv_reader = csv.DictReader(file, delimiter=";")
            for row in csv_reader:
                date_raw = row.pop("data")
                date_actual = date.strptime(date_raw, "%Y%m%d")
                row.pop("nr tabeli")
                row.pop("pełny numer tabeli")
                for currency_key_with_multiplier, value_raw in row.items():
                    if value_raw == "":
                        continue
                    value = Decimal(value_raw.replace(",", "."))
                    number_of_units = int(currency_key_with_multiplier[:-3])
                    currency_key = currency_key_with_multiplier[-3:]

                    rate = CurrencyRate(
                        currency=currency_key,
                        rate=number_of_units * value,
                        date=date_actual,
                    )

                    self.currencies[currency_key][date_actual] = rate

    def get_rate(self, currency: str, date: date):
        rate = self.currencies[currency].get(date)
        if rate is None:
            return self.get_rate(currency, date - timedelta(days=1))

        return rate

    def convert_to_pln(self, from_currency: str, amount: Decimal, date: date):
        rate = self.get_rate(from_currency, date)

        return rate.rate * amount
