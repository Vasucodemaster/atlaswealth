import pytest

from atlaswealth.accounts import generate_accounts
from atlaswealth.domain import RiskProfile


def test_generates_50_accounts():
    accounts = generate_accounts(count=50)

    assert len(accounts) == 50


def test_account_ids_are_unique():
    accounts = generate_accounts(count=50)

    ids = [account.account_id for account in accounts]

    assert len(ids) == len(set(ids))


def test_all_risk_profiles_are_present():
    accounts = generate_accounts(count=50)

    profiles = {account.risk_profile for account in accounts}

    assert profiles == set(RiskProfile)


def test_all_positions_are_mandate_eligible():
    accounts = generate_accounts(count=50)

    for account in accounts:
        for symbol in account.positions:
            assert symbol in account.mandate.eligible_assets


def test_generation_is_reproducible():
    first = generate_accounts(count=50, seed=42)
    second = generate_accounts(count=50, seed=42)

    for a, b in zip(first, second):
        assert a.account_id == b.account_id
        assert a.cash == b.cash
        assert a.positions == b.positions


def test_invalid_account_count():
    with pytest.raises(ValueError):
        generate_accounts(count=0)
