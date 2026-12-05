import pytest

from atlaswealth.portfolio_simulation import (
    run_portfolio_simulation,
)


def test_simulates_50_accounts_for_24_months():
    result = run_portfolio_simulation(
        account_count=50,
        months=24,
        seed=42,
    )

    assert result["account_count"] == 50
    assert result["simulation_months"] == 24
    assert len(result["monthly_values"]) == 24


def test_every_month_tracks_all_accounts():
    result = run_portfolio_simulation(50, 24, 42)

    for month in result["monthly_values"]:
        assert len(month["portfolio_values"]) == 50


def test_final_values_exist_for_all_accounts():
    result = run_portfolio_simulation(50, 24, 42)

    assert len(result["final_values"]) == 50
    assert len(result["cumulative_returns"]) == 50


def test_simulation_is_reproducible():
    first = run_portfolio_simulation(50, 24, 42)
    second = run_portfolio_simulation(50, 24, 42)

    assert first["final_values"] == second["final_values"]
    assert first["monthly_values"] == second["monthly_values"]


def test_invalid_month_count():
    with pytest.raises(ValueError):
        run_portfolio_simulation(50, 0, 42)


def test_invalid_account_count():
    with pytest.raises(ValueError):
        run_portfolio_simulation(0, 24, 42)
