import pytest

from providers.bloomberg_provider import normalize_bloomberg_history


@pytest.fixture
def raw_bloomberg_sample():
    return {
        "canonical_ticker": "AAPL",
        "provider_identifier": "AAPL US Equity",
        "observations": [
            {
                "observation_date": "2026-09-01",
                "open_value": 249.2,
                "high_value": 251.5,
                "low_value": 248,
                "close_value": 250,
                "volume_value": 38000000,
            }
        ],
    }


def test_normalize_bloomberg_history_keeps_canonical_ticker(raw_bloomberg_sample):
    rows = normalize_bloomberg_history(raw_bloomberg_sample, "AAPL")

    assert rows == [
        {
            "date": "2026-09-01",
            "ticker": "AAPL",
            "open": 249.2,
            "high": 251.5,
            "low": 248.0,
            "close": 250.0,
            "volume": 38000000,
        }
    ]
    assert isinstance(rows[0]["close"], float)
    assert isinstance(rows[0]["volume"], int)


def test_normalize_bloomberg_history_raises_on_ticker_mismatch(raw_bloomberg_sample):
    with pytest.raises(ValueError, match="Ticker mismatch"):
        normalize_bloomberg_history(raw_bloomberg_sample, "SP500")
