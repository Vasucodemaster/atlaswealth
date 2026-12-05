from dataclasses import dataclass
from decimal import Decimal
import math

import numpy as np

from atlaswealth.accounts import ASSET_PRICES


ASSET_SYMBOLS = (
    "GOV_BOND",
    "CORP_BOND",
    "EQUITY",
    "GOLD",
)

# Illustrative expected monthly returns.
EXPECTED_RETURNS = np.array([
    0.0030,  # Government bonds
    0.0040,  # Corporate bonds
    0.0080,  # Equities
    0.0035,  # Gold
])

# Illustrative monthly volatility.
VOLATILITIES = np.array([
    0.010,
    0.018,
    0.050,
    0.030,
])

# Correlations between the four asset classes.
CORRELATION = np.array([
    [1.00, 0.45, 0.05, 0.10],
    [0.45, 1.00, 0.25, 0.10],
    [0.05, 0.25, 1.00, 0.05],
    [0.10, 0.10, 0.05, 1.00],
])

COVARIANCE = np.outer(VOLATILITIES, VOLATILITIES) * CORRELATION


@dataclass(frozen=True)
class MarketObservation:
    month: int
    returns: dict[str, float]
    prices: dict[str, Decimal]


class MarketSimulator:

    def __init__(self, seed: int = 42):
        self.rng = np.random.default_rng(seed)
        self.month = 0
        self.prices = dict(ASSET_PRICES)

    def step(
        self,
        shock: dict[str, float] | None = None,
    ) -> MarketObservation:

        # Generate correlated monthly asset returns.
        generated = self.rng.multivariate_normal(
            EXPECTED_RETURNS,
            COVARIANCE,
        )

        returns = {
            symbol: float(value)
            for symbol, value in zip(ASSET_SYMBOLS, generated)
        }

        # Optional deterministic shocks for stress testing.
        if shock is not None:
            unknown_assets = set(shock) - set(ASSET_SYMBOLS)

            if unknown_assets:
                raise ValueError(
                    f"Unknown shock assets: {sorted(unknown_assets)}"
                )

            for symbol, value in shock.items():
                if not math.isfinite(value) or value <= -1:
                    raise ValueError(
                        f"Invalid return shock for {symbol}"
                    )

                returns[symbol] = value

        # Update prices using the generated returns.
        for symbol, monthly_return in returns.items():
            multiplier = Decimal(str(1 + monthly_return))

            self.prices[symbol] *= multiplier

        self.month += 1

        return MarketObservation(
            month=self.month,
            returns=returns.copy(),
            prices=self.prices.copy(),
        )
