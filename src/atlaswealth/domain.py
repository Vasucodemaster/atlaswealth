from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum


class RiskProfile(Enum):
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"


class TradeSide(Enum):
    BUY = "buy"
    SELL = "sell"


@dataclass
class Mandate:
    eligible_assets: tuple[str, ...]
    max_asset_weight: float
    min_cash_weight: float
    max_turnover: float

    def __post_init__(self):
        if not self.eligible_assets:
            raise ValueError("Eligible assets cannot be empty")

        if not 0 < self.max_asset_weight <= 1:
            raise ValueError("Invalid maximum asset weight")

        if not 0 <= self.min_cash_weight < 1:
            raise ValueError("Invalid minimum cash weight")

        if not 0 <= self.max_turnover <= 1:
            raise ValueError("Invalid maximum turnover")


@dataclass
class ClientAccount:
    account_id: str
    risk_profile: RiskProfile
    mandate: Mandate
    cash: Decimal
    positions: dict[str, Decimal] = field(default_factory=dict)

    def __post_init__(self):
        if not self.account_id.strip():
            raise ValueError("Account ID cannot be empty")

        if not self.cash.is_finite() or self.cash < 0:
            raise ValueError("Cash must be finite and non-negative")

        for symbol, quantity in self.positions.items():
            if not symbol.strip():
                raise ValueError("Asset symbol cannot be empty")

            if not quantity.is_finite() or quantity < 0:
                raise ValueError("Position quantity must be finite and non-negative")

    def market_value(self, prices: dict[str, Decimal]) -> Decimal:
        total = self.cash

        for symbol, quantity in self.positions.items():
            if symbol not in prices:
                raise ValueError(f"Missing market price for {symbol}")

            price = prices[symbol]

            if not price.is_finite() or price < 0:
                raise ValueError(f"Invalid market price for {symbol}")

            total += quantity * price

        return total


@dataclass(frozen=True)
class TradeProposal:
    trade_id: str
    account_id: str
    symbol: str
    side: TradeSide
    quantity: Decimal
    price: Decimal
