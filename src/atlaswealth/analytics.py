from decimal import Decimal

from atlaswealth.domain import ClientAccount


def portfolio_weights(
    account: ClientAccount,
    prices: dict[str, Decimal],
) -> dict[str, Decimal]:

    total_value = account.market_value(prices)

    if total_value <= 0:
        raise ValueError("Portfolio value must be positive")

    weights = {
        "CASH": account.cash / total_value
    }

    for symbol, quantity in account.positions.items():
        asset_value = quantity * prices[symbol]
        weights[symbol] = asset_value / total_value

    return weights

def validate_mandate(
    account: ClientAccount,
    prices: dict[str, Decimal],
) -> list[str]:

    violations = []

    # First: check investment eligibility.
    for symbol in account.positions:
        if symbol not in account.mandate.eligible_assets:
            violations.append(f"Ineligible asset: {symbol}")

    # Second: check that every holding has a valid market price.
    missing_prices = [
        symbol
        for symbol in account.positions
        if symbol not in prices
    ]

    for symbol in missing_prices:
        violations.append(f"Missing market price: {symbol}")

    # Do not calculate weights using incomplete valuation data.
    if missing_prices:
        return violations

    # Third: calculate portfolio exposures.
    weights = portfolio_weights(account, prices)

    max_weight = Decimal(str(account.mandate.max_asset_weight))
    min_cash = Decimal(str(account.mandate.min_cash_weight))

    if weights["CASH"] < min_cash:
        violations.append("Minimum cash requirement violated")

    for symbol, weight in weights.items():

        if symbol == "CASH":
            continue

        if weight > max_weight:
            violations.append(
                f"Asset concentration exceeded: {symbol}"
            )

    return violations
