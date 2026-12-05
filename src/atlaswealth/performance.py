import math
import numpy as np


def calculate_performance(
    initial_value,
    monthly_values,
    annual_risk_free_rate=0.0,
):
    if initial_value <= 0:
        raise ValueError("Initial portfolio value must be positive")

    if not monthly_values:
        raise ValueError("Monthly portfolio values cannot be empty")

    if annual_risk_free_rate <= -1:
        raise ValueError("Annual risk-free rate must be greater than -1")

    values = [float(initial_value)] + [
        float(value) for value in monthly_values
    ]

    if any(not math.isfinite(value) or value <= 0 for value in values):
        raise ValueError("Portfolio values must be finite and positive")

    monthly_returns = [
        (values[i] / values[i - 1]) - 1
        for i in range(1, len(values))
    ]

    months = len(monthly_returns)

    cumulative_return = (values[-1] / values[0]) - 1

    annualized_return = (
        (values[-1] / values[0]) ** (12 / months)
    ) - 1

    monthly_volatility = (
        float(np.std(monthly_returns, ddof=1))
        if months > 1
        else 0.0
    )

    annualized_volatility = monthly_volatility * math.sqrt(12)

    peak = values[0]
    maximum_drawdown = 0.0

    for value in values[1:]:
        peak = max(peak, value)
        drawdown = (value / peak) - 1
        maximum_drawdown = min(maximum_drawdown, drawdown)

    monthly_risk_free_rate = (
        (1 + annual_risk_free_rate) ** (1 / 12)
    ) - 1

    excess_returns = [
        monthly_return - monthly_risk_free_rate
        for monthly_return in monthly_returns
    ]

    sharpe_ratio = (
        (float(np.mean(excess_returns)) / monthly_volatility)
        * math.sqrt(12)
        if monthly_volatility > 0
        else 0.0
    )

    return {
        "cumulative_return": cumulative_return,
        "annualized_return": annualized_return,
        "annualized_volatility": annualized_volatility,
        "maximum_drawdown": maximum_drawdown,
        "sharpe_ratio": sharpe_ratio,
    }
