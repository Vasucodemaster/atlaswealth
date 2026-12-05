import pytest

from atlaswealth.accounts import (
    generate_accounts,
    ASSET_PRICES,
)
from atlaswealth.optimizer import optimize_portfolio


def test_optimizer_returns_valid_weights():
    accounts = generate_accounts(50)

    for account in accounts:
        result = optimize_portfolio(
            account,
            ASSET_PRICES,
        )

        assert sum(result.values()) == pytest.approx(1.0, abs=1e-5)


def test_optimizer_respects_cash_requirement():
    accounts = generate_accounts(50)

    for account in accounts:
        result = optimize_portfolio(account, ASSET_PRICES)

        assert result["CASH"] >= (
            account.mandate.min_cash_weight - 1e-5
        )


def test_optimizer_respects_asset_limits():
    accounts = generate_accounts(50)

    for account in accounts:
        result = optimize_portfolio(account, ASSET_PRICES)

        for symbol, weight in result.items():
            if symbol != "CASH":
                assert weight <= (
                    account.mandate.max_asset_weight + 1e-5
                )
                assert weight >= -1e-5


def test_optimizer_respects_turnover_limit():
    accounts = generate_accounts(50)

    for account in accounts:
        result = optimize_portfolio(account, ASSET_PRICES)

        turnover = 0.5 * sum(
            abs(
                result.get(symbol, 0.0)
                - float(
                    account.positions.get(symbol, 0)
                    * ASSET_PRICES[symbol]
                    / account.market_value(ASSET_PRICES)
                )
            )
            for symbol in result
            if symbol != "CASH"
        )

        assert turnover <= account.mandate.max_turnover + 1e-5


def test_invalid_risk_aversion_rejected():
    account = generate_accounts(1)[0]

    with pytest.raises(ValueError):
        optimize_portfolio(
            account,
            ASSET_PRICES,
            risk_aversion=0,
        )


def test_optimizer_rejects_ineligible_holdings():
    account = generate_accounts(1)[0]
    account.positions["CRYPTO"] = 10

    with pytest.raises(ValueError):
        optimize_portfolio(account, ASSET_PRICES)
