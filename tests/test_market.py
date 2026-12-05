import pytest
from decimal import Decimal
from atlaswealth.market import MarketSimulator, ASSET_SYMBOLS


def test_market_generates_all_asset_returns():
    market = MarketSimulator(seed=42)

    observation = market.step()

    assert set(observation.returns) == set(ASSET_SYMBOLS)


def test_market_updates_prices():
    market = MarketSimulator(seed=42)

    old_prices = market.prices.copy()
    observation = market.step()

    for symbol in ASSET_SYMBOLS:
        expected = old_prices[symbol] * Decimal(
            str(1 + observation.returns[symbol])
        )
        assert float(observation.prices[symbol]) == pytest.approx(
            float(expected)
        )


def test_market_is_reproducible():
    first = MarketSimulator(seed=42)
    second = MarketSimulator(seed=42)

    for _ in range(5):
        result_a = first.step()
        result_b = second.step()

        assert result_a.returns == result_b.returns
        assert result_a.prices == result_b.prices


def test_market_month_increments():
    market = MarketSimulator(seed=42)

    for month in range(1, 25):
        observation = market.step()
        assert observation.month == month


def test_market_shock_is_applied():
    market = MarketSimulator(seed=42)

    observation = market.step(
        shock={"EQUITY": -0.20}
    )

    assert observation.returns["EQUITY"] == -0.20


def test_invalid_shock_is_rejected():
    market = MarketSimulator(seed=42)

    with pytest.raises(ValueError):
        market.step(shock={"EQUITY": -1.5})


def test_unknown_asset_shock_is_rejected():
    market = MarketSimulator(seed=42)

    with pytest.raises(ValueError):
        market.step(shock={"CRYPTO": -0.10})
