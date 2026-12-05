import random
from decimal import Decimal, ROUND_DOWN

from atlaswealth.domain import ClientAccount, Mandate, RiskProfile


ASSET_PRICES = {
    "GOV_BOND": Decimal("100"),
    "CORP_BOND": Decimal("95"),
    "EQUITY": Decimal("200"),
    "GOLD": Decimal("150"),
}


PROFILE_CONFIG = {
    RiskProfile.CONSERVATIVE: {
        "weights": {
            "GOV_BOND": Decimal("0.45"),
            "CORP_BOND": Decimal("0.25"),
            "GOLD": Decimal("0.10"),
        },
        "max_asset_weight": 0.60,
        "min_cash_weight": 0.10,
        "max_turnover": 0.25,
    },
    RiskProfile.MODERATE: {
        "weights": {
            "GOV_BOND": Decimal("0.25"),
            "CORP_BOND": Decimal("0.25"),
            "EQUITY": Decimal("0.30"),
            "GOLD": Decimal("0.10"),
        },
        "max_asset_weight": 0.50,
        "min_cash_weight": 0.08,
        "max_turnover": 0.30,
    },
    RiskProfile.AGGRESSIVE: {
        "weights": {
            "GOV_BOND": Decimal("0.10"),
            "CORP_BOND": Decimal("0.15"),
            "EQUITY": Decimal("0.50"),
            "GOLD": Decimal("0.15"),
        },
        "max_asset_weight": 0.60,
        "min_cash_weight": 0.05,
        "max_turnover": 0.40,
    },
}


def generate_accounts(
    count: int = 50,
    seed: int = 42,
) -> list[ClientAccount]:

    if count <= 0:
        raise ValueError("Account count must be positive")

    rng = random.Random(seed)

    profiles = list(RiskProfile)
    accounts = []

    for index in range(count):
        profile = profiles[index % len(profiles)]
        config = PROFILE_CONFIG[profile]

        capital = Decimal(rng.randint(500_000, 5_000_000))

        mandate = Mandate(
            eligible_assets=tuple(config["weights"].keys()),
            max_asset_weight=config["max_asset_weight"],
            min_cash_weight=config["min_cash_weight"],
            max_turnover=config["max_turnover"],
        )

        positions = {}
        invested_value = Decimal("0")

        for symbol, weight in config["weights"].items():
            allocation = capital * weight
            quantity = (
                allocation / ASSET_PRICES[symbol]
            ).quantize(
                Decimal("0.000001"),
                rounding=ROUND_DOWN,
            )

            positions[symbol] = quantity
            invested_value += quantity * ASSET_PRICES[symbol]

        cash = capital - invested_value

        account = ClientAccount(
            account_id=f"CLIENT-{index + 1:03d}",
            risk_profile=profile,
            mandate=mandate,
            cash=cash,
            positions=positions,
        )

        accounts.append(account)

    return accounts
