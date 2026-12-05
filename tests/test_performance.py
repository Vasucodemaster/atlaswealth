import pytest

from atlaswealth.performance import calculate_performance


def test_positive_cumulative_return():
    result = calculate_performance(
        1000,
        [1050, 1100],
    )

    assert result["cumulative_return"] == pytest.approx(0.10)


def test_negative_cumulative_return():
    result = calculate_performance(
        1000,
        [950, 900],
    )

    assert result["cumulative_return"] == pytest.approx(-0.10)


def test_annualized_return():
    result = calculate_performance(
        1000,
        [1100],
    )

    assert result["annualized_return"] == pytest.approx(
        (1.10 ** 12) - 1
    )


def test_volatility_is_nonnegative():
    result = calculate_performance(
        1000,
        [1050, 1020, 1080, 1100],
    )

    assert result["annualized_volatility"] >= 0


def test_drawdown_is_detected():
    result = calculate_performance(
        1000,
        [1100, 900, 950],
    )

    assert result["maximum_drawdown"] == pytest.approx(
        -200 / 1100
    )


def test_invalid_initial_value():
    with pytest.raises(ValueError):
        calculate_performance(0, [100, 110])


def test_empty_history():
    with pytest.raises(ValueError):
        calculate_performance(1000, [])


def test_nonpositive_monthly_value():
    with pytest.raises(ValueError):
        calculate_performance(1000, [1100, 0])
