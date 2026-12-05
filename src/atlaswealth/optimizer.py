import cvxpy as cp
import numpy as np

from atlaswealth.market import (
    ASSET_SYMBOLS,
    EXPECTED_RETURNS,
    COVARIANCE,
)


def optimize_portfolio(
    account,
    prices,
    risk_aversion=2.0,
    transaction_cost=0.001,
):
    if risk_aversion <= 0:
        raise ValueError("Risk aversion must be positive")

    if transaction_cost < 0:
        raise ValueError("Transaction cost cannot be negative")

    total_value = float(account.market_value(prices))

    if total_value <= 0:
        raise ValueError("Portfolio value must be positive")

    # Only assets permitted by this client's mandate.
    assets = [
        symbol for symbol in ASSET_SYMBOLS
        if symbol in account.mandate.eligible_assets
    ]

    if not assets:
        raise ValueError("No eligible assets available")

    # Existing ineligible holdings must be handled separately.
    ineligible_holdings = (
        set(account.positions) - set(assets)
    )

    if ineligible_holdings:
        raise ValueError(
            f"Existing ineligible holdings: {sorted(ineligible_holdings)}"
        )

    indices = [
        ASSET_SYMBOLS.index(symbol)
        for symbol in assets
    ]

    expected_returns = EXPECTED_RETURNS[indices]
    covariance = COVARIANCE[np.ix_(indices, indices)]

    # Current portfolio weights.
    current_weights = np.array([
        float(
            account.positions.get(symbol, 0)
            * prices[symbol]
        ) / total_value
        for symbol in assets
    ])

    # Decision variables.
    weights = cp.Variable(len(assets))

    # Mean-variance objective with a turnover penalty.
    objective = cp.Maximize(
        expected_returns @ weights
        - risk_aversion * cp.quad_form(
            weights,
            cp.psd_wrap(covariance),
        )
        - transaction_cost * cp.norm1(
            weights - current_weights
        )
    )

    maximum_weight = account.mandate.max_asset_weight
    minimum_cash = account.mandate.min_cash_weight
    maximum_turnover = account.mandate.max_turnover

    # Portfolio constraints.
    constraints = [
        weights >= 0,
        weights <= maximum_weight,
        cp.sum(weights) <= 1 - minimum_cash,

        # One-way turnover = half the absolute weight changes.
        0.5 * cp.norm1(weights - current_weights)
        <= maximum_turnover,
    ]

    problem = cp.Problem(objective, constraints)

    problem.solve()

    if problem.status != cp.OPTIMAL:
        raise RuntimeError(
            f"Optimization failed: {problem.status}"
        )

    if weights.value is None:
        raise RuntimeError("Optimizer returned no allocation")

    result = {
        symbol: float(weight)
        for symbol, weight in zip(assets, weights.value)
    }

    result["CASH"] = float(1 - np.sum(weights.value))

    return result
