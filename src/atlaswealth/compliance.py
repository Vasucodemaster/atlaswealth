from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping, Sequence

from atlaswealth.domain import (
    ClientAccount,
    TradeProposal,
    TradeSide,
)


ZERO = Decimal("0")


@dataclass(frozen=True)
class ComplianceResult:
    approved: bool
    reasons: tuple[str, ...]
    trade_ids: tuple[str, ...]
    turnover: Decimal = ZERO
    projected_cash_weight: Decimal = ZERO


class ComplianceEngine:
    """
    Independent deterministic pre-trade compliance gate.

    A batch is approved only when every proposed trade passes
    every applicable compliance check.
    """

    def __init__(self):
        # In-memory duplicate prevention.
        # Production implementation will use durable storage.
        self.executed_trade_ids: set[str] = set()

    def evaluate_batch(
        self,
        account: ClientAccount,
        proposals: Sequence[TradeProposal],
        market_prices: Mapping[str, Decimal],
    ) -> ComplianceResult:

        reasons: list[str] = []
        trade_ids = tuple(p.trade_id for p in proposals)

        if not proposals:
            return ComplianceResult(
                False,
                ("Empty trade batch",),
                trade_ids,
            )

        # 1. Duplicate trade IDs within this batch.
        if len(trade_ids) != len(set(trade_ids)):
            reasons.append("Duplicate trade ID inside batch")

        # 2. Previously executed trade IDs.
        for trade_id in trade_ids:
            if trade_id in self.executed_trade_ids:
                reasons.append(
                    f"Trade already executed: {trade_id}"
                )

        # Work on temporary values. Never modify the real account
        # during compliance evaluation.
        projected_positions = dict(account.positions)
        projected_cash = account.cash

        try:
            initial_value = account.market_value(dict(market_prices))
        except (ValueError, KeyError) as exc:
            return ComplianceResult(
                False,
                (f"Cannot calculate portfolio value: {exc}",),
                trade_ids,
            )

        if initial_value <= ZERO:
            reasons.append("Portfolio value must be positive")

        gross_traded_value = ZERO

        # 3. Validate every proposed trade.
        for trade in proposals:

            if trade.account_id != account.account_id:
                reasons.append(
                    f"Account isolation violation: {trade.trade_id}"
                )
                continue

            if not trade.symbol or not trade.symbol.strip():
                reasons.append(
                    f"Invalid asset symbol: {trade.trade_id}"
                )
                continue

            if trade.symbol not in account.mandate.eligible_assets:
                reasons.append(
                    f"Ineligible asset: {trade.symbol}"
                )

            if trade.quantity <= ZERO:
                reasons.append(
                    f"Trade quantity must be positive: {trade.trade_id}"
                )
                continue

            if trade.price <= ZERO:
                reasons.append(
                    f"Trade price must be positive: {trade.trade_id}"
                )
                continue

            if trade.symbol not in market_prices:
                reasons.append(
                    f"Missing market price: {trade.symbol}"
                )
                continue

            reference_price = Decimal(
                str(market_prices[trade.symbol])
            )

            # Strict price consistency for this initial simulator.
            if trade.price != reference_price:
                reasons.append(
                    f"Trade price does not match reference price: "
                    f"{trade.symbol}"
                )
                continue

            notional = trade.quantity * trade.price
            gross_traded_value += notional

            current_quantity = projected_positions.get(
                trade.symbol, ZERO
            )

            if trade.side == TradeSide.BUY:
                projected_cash -= notional
                projected_positions[trade.symbol] = (
                    current_quantity + trade.quantity
                )

            elif trade.side == TradeSide.SELL:
                if trade.quantity > current_quantity:
                    reasons.append(
                        f"Insufficient holdings to sell: {trade.symbol}"
                    )
                    continue

                projected_cash += notional
                projected_positions[trade.symbol] = (
                    current_quantity - trade.quantity
                )

            else:
                reasons.append(
                    f"Unsupported trade side: {trade.trade_id}"
                )

        # 4. Cash must never become negative.
        if projected_cash < ZERO:
            reasons.append("Insufficient cash for proposed trades")

        # 5. Calculate turnover.
        turnover = (
            gross_traded_value / initial_value
            if initial_value > ZERO
            else ZERO
        )

        if turnover > Decimal(
            str(account.mandate.max_turnover)
        ):
            reasons.append(
                f"Maximum turnover exceeded: {turnover:.4f}"
            )

        # 6. Calculate projected portfolio weights.
        projected_value = projected_cash

        for symbol, quantity in projected_positions.items():
            if symbol not in market_prices:
                reasons.append(
                    f"Missing market price for held asset: {symbol}"
                )
                continue

            price = Decimal(str(market_prices[symbol]))

            if price < ZERO:
                reasons.append(
                    f"Invalid market price: {symbol}"
                )
                continue

            projected_value += quantity * price

        cash_weight = ZERO

        if projected_value > ZERO:
            cash_weight = projected_cash / projected_value

            # 7. Minimum cash reserve.
            minimum_cash = Decimal(
                str(account.mandate.min_cash_weight)
            )

            if cash_weight < minimum_cash:
                reasons.append(
                    f"Minimum cash reserve violated: {cash_weight:.4f}"
                )

            # 8. Maximum individual asset concentration.
            maximum_weight = Decimal(
                str(account.mandate.max_asset_weight)
            )

            for symbol, quantity in projected_positions.items():
                asset_value = (
                    quantity * Decimal(str(market_prices[symbol]))
                    if symbol in market_prices
                    else ZERO
                )

                asset_weight = asset_value / projected_value

                if asset_weight > maximum_weight:
                    reasons.append(
                        f"Asset concentration limit exceeded: "
                        f"{symbol} ({asset_weight:.4f})"
                    )

        else:
            reasons.append("Projected portfolio value must be positive")

        # 9. Approve or reject the entire batch.
        approved = len(reasons) == 0

        return ComplianceResult(
            approved=approved,
            reasons=tuple(reasons),
            trade_ids=trade_ids,
            turnover=turnover,
            projected_cash_weight=cash_weight,
        )

    def record_execution(self, result: ComplianceResult) -> None:
        """
        Record IDs only after an approved batch is actually executed.
        """
        if not result.approved:
            raise ValueError(
                "Cannot record execution for rejected trades"
            )

        self.executed_trade_ids.update(result.trade_ids)
