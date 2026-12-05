from decimal import Decimal

from atlaswealth.accounts import generate_accounts, ASSET_PRICES
from atlaswealth.analytics import (
    portfolio_weights,
    validate_mandate,
)


def test_portfolio_weights_sum_to_one():
    accounts = generate_accounts(50)

    for account in accounts:
        weights = portfolio_weights(account, ASSET_PRICES)

        total = sum(weights.values())

        assert abs(total - Decimal("1")) < Decimal("0.000001")


def test_cash_weight_respects_mandate():
    accounts = generate_accounts(50)

    for account in accounts:
        weights = portfolio_weights(account, ASSET_PRICES)

        minimum = Decimal(str(account.mandate.min_cash_weight))

        assert weights["CASH"] >= minimum


def test_asset_weights_respect_maximum():
    accounts = generate_accounts(50)

    for account in accounts:
        weights = portfolio_weights(account, ASSET_PRICES)

        maximum = Decimal(str(account.mandate.max_asset_weight))

        for symbol, weight in weights.items():
            if symbol != "CASH":
                assert weight <= maximum


def test_generated_accounts_pass_mandates():
    accounts = generate_accounts(50)

    for account in accounts:
        violations = validate_mandate(account, ASSET_PRICES)

        assert violations == []


def test_ineligible_asset_is_detected():
    account = generate_accounts(1)[0]

    account.positions["CRYPTO"] = Decimal("10")

    violations = validate_mandate(account, ASSET_PRICES)

    assert "Ineligible asset: CRYPTO" in violations
