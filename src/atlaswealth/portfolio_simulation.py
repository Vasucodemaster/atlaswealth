from decimal import Decimal

from atlaswealth.accounts import generate_accounts
from atlaswealth.market import MarketSimulator


def run_portfolio_simulation(
    account_count: int = 50,
    months: int = 24,
    seed: int = 42,
) -> dict:

    if account_count <= 0:
        raise ValueError("Account count must be positive")

    if months <= 0:
        raise ValueError("Months must be positive")

    # Generate independent client accounts.
    accounts = generate_accounts(
        count=account_count,
        seed=seed,
    )

    # Initialize the market.
    market = MarketSimulator(seed=seed)

    # Record starting portfolio values.
    initial_values = {
        account.account_id: account.market_value(market.prices)
        for account in accounts
    }

    monthly_values = []

    # Simulate market movements.
    for month in range(1, months + 1):

        observation = market.step()

        account_values = {}

        for account in accounts:

            value = account.market_value(observation.prices)

            account_values[account.account_id] = value

        monthly_values.append({
            "month": month,
            "portfolio_values": account_values,
        })

    final_values = monthly_values[-1]["portfolio_values"]

    cumulative_returns = {}

    for account_id, final_value in final_values.items():

        initial_value = initial_values[account_id]

        cumulative_returns[account_id] = (
            final_value / initial_value
        ) - Decimal("1")

    return {
        "account_count": account_count,
        "simulation_months": months,
        "initial_values": initial_values,
        "monthly_values": monthly_values,
        "final_values": final_values,
        "cumulative_returns": cumulative_returns,
    }
