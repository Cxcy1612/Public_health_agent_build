# task1_dashboard/tests/test_summaries.py
import pandas as pd
import pytest

from src.summaries import summary_by_country, trend_by_date, summary_overall


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "date": pd.to_datetime(["2024-01-01", "2024-01-01", "2024-01-02"]),
        "country": ["UK", "UK", "FR"],
        "new_cases": [10, 20, 5],
        "new_deaths": [1, 0, 0],
    })


def test_summary_overall_basic_stats(sample_df):
    stats = summary_overall(sample_df)
    assert "new_cases" in stats
    assert stats["new_cases"]["max"] == 20
    assert stats["new_cases"]["count"] == 3


def test_summary_by_country_sums(sample_df):
    grouped = summary_by_country(sample_df)
    uk_row = grouped[grouped["country"] == "UK"].iloc[0]
    assert uk_row["new_cases"] == 30
    assert uk_row["new_deaths"] == 1


def test_summary_by_country_empty_df_returns_empty():
    df = pd.DataFrame()
    out = summary_by_country(df)
    assert out.empty


def test_trend_by_date_sorted(sample_df):
    trend = trend_by_date(sample_df)
    assert list(trend["date"]) == sorted(trend["date"])


def test_trend_by_date_aggregates_cases(sample_df):
    trend = trend_by_date(sample_df)
    row = trend[trend["date"] == pd.Timestamp("2024-01-01")].iloc[0]
    assert row["new_cases"] == 30
