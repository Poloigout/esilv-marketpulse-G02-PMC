import pytest

from analytics import (
    align_series,
    calculate_base_100,
    calculate_max_drawdown,
    calculate_period_return,
    calculate_relative_performance,
)


def make_rows(ticker, closes, dates):
    return [{"date": d, "ticker": ticker, "close": c} for d, c in zip(dates, closes, strict=True)]


def test_align_series_keeps_only_common_dates():
    instrument = make_rows("AAPL", [1, 2, 3], ["01", "02", "03"])
    benchmark = make_rows("SP500", [4, 5, 6], ["02", "03", "04"])

    aligned_instrument, aligned_benchmark = align_series(instrument, benchmark)

    assert [r["date"] for r in aligned_instrument] == ["02", "03"]
    assert [r["date"] for r in aligned_benchmark] == ["02", "03"]


def test_align_series_empty_when_no_common_dates():
    instrument = make_rows("AAPL", [1, 2], ["01", "02"])
    benchmark = make_rows("SP500", [4, 5], ["03", "04"])

    aligned_instrument, aligned_benchmark = align_series(instrument, benchmark)

    assert aligned_instrument == []
    assert aligned_benchmark == []


def test_calculate_period_return_known_value():
    prices = make_rows("AAPL", [100, 105, 110], ["01", "02", "03"])

    assert calculate_period_return(prices) == pytest.approx(10.0)


def test_calculate_period_return_single_observation_is_zero():
    prices = make_rows("AAPL", [100], ["01"])

    assert calculate_period_return(prices) == pytest.approx(0.0)


def test_calculate_period_return_raises_on_empty_prices():
    with pytest.raises(ValueError, match="prices must not be empty"):
        calculate_period_return([])


def test_calculate_base_100_starts_at_100():
    prices = make_rows("AAPL", [50, 55, 60], ["01", "02", "03"])

    result = calculate_base_100(prices)

    assert [r["value"] for r in result] == pytest.approx([100, 110, 120])
    assert result[0]["ticker"] == "AAPL"


@pytest.mark.parametrize(
    ("instrument_return", "benchmark_return", "expected"),
    [
        (10.0, 4.0, 6.0),
        (-2.5, 1.5, -4.0),
        (5.0, 5.0, 0.0),
    ],
)
def test_calculate_relative_performance(instrument_return, benchmark_return, expected):
    assert calculate_relative_performance(instrument_return, benchmark_return) == pytest.approx(
        expected
    )


def test_calculate_max_drawdown_known_value():
    prices = make_rows("AAPL", [100, 120, 90, 110], ["01", "02", "03", "04"])

    assert calculate_max_drawdown(prices, as_percentage=True) == pytest.approx(-25.0)
    assert calculate_max_drawdown(prices, as_percentage=False) == pytest.approx(-0.25)
