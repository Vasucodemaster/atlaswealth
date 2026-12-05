from decimal import Decimal

import pytest

from atlaswealth.domain import (
    ClientAccount,
    Mandate,
    RiskProfile,
    TradeSide,
)


@pytest.fixture
def mandate():
    return Mandate(
        eligible_assets=("BOND", "EQUITY"),
        max_asset_weight=0.60,
        min_cash_weight=0.10,
        max_turnover=0.30,
    )


@pytest.fixture
def account(mandate):
    return ClientAccount(
        account_id="CLIENT-001",
        risk_profile=RiskProfile.CONSERVATIVE,
        mandate=mandate,
        cash=Decimal("500000"),
        positions={
            "BOND": Decimal("100"),
            "EQUITY": Decimal("50"),
        },
    )


def test_valid_account_creation(account):
    assert account.account_id == "CLIENT-001"
    assert account.risk_profile == RiskProfile.CONSERVATIVE


def test_portfolio_market_value(account):
    prices = {
        "BOND": Decimal("1000"),
        "EQUITY": Decimal("2000"),
    }

    assert account.market_value(prices) == Decimal("700000")


def test_negative_cash_rejected(mandate):
    with pytest.raises(ValueError):
        ClientAccount(
            account_id="CLIENT-002",
            risk_profile=RiskProfile.MODERATE,
            mandate=mandate,
            cash=Decimal("-100"),
        )


def test_empty_eligible_assets_rejected():
    with pytest.raises(ValueError):
        Mandate(
            eligible_assets=(),
            max_asset_weight=0.60,
            min_cash_weight=0.10,
            max_turnover=0.30,
        )


def test_missing_market_price_rejected(account):
    with pytest.raises(ValueError):
        account.market_value({})


def test_trade_side_values():
    assert TradeSide.BUY.value == "buy"
    assert TradeSide.SELL.value == "sell"
