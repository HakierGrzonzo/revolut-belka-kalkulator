from decimal import Decimal
from .loader import SummaryStatement
from sys import argv
from .currency import CurrencyConverter

statement = SummaryStatement(argv[-1])

currency_converter = CurrencyConverter("./nbp-kursy-2025.csv")

statement.parse_savings_accounts()

eur_transactions = statement.transactions["EUR"]

amount_earned_in_pln = Decimal(0)

for transaction in eur_transactions:
    if transaction.description != "Interest earned":
        continue

    intrest_earned = transaction.money_in
    assert intrest_earned is not None

    intrest_earned_in_pln = currency_converter.convert_to_pln(
        from_currency="EUR", amount=intrest_earned, date=transaction.date
    )

    amount_earned_in_pln += intrest_earned_in_pln

amount_earned_in_pln += statement.summaries["PLN"][
    "łączna kwota zarobionych odsetek"
]

print("Zarobiono", amount_earned_in_pln, "PLN")
print("Należy zapłacić", amount_earned_in_pln * Decimal("0.19"))
