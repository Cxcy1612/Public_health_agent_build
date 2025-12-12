# task1_dashboard/tests/test_filtering.py
import pandas as pd
from datetime import datetime
from src.filtering import filter_by_country, filter_by_date_range

def _sample_df():
    return pd.DataFrame({
        "date": pd.to_datetime(["2024-01-01", "2024-01-02"]),
        "country": ["UK", "FR"],
        "new_cases": [10, 20],
    })

def test_filter_by_country():
    df = _sample_df()
    uk = filter_by_country(df, "UK")
    assert len(uk) == 1
    assert uk.iloc[0]["country"] == "UK"

def test_filter_by_date_range():
    df = _sample_df()
    start = datetime(2024, 1, 2)
    end = datetime(2024, 1, 2)
    out = filter_by_date_range(df, start, end)
    assert len(out) == 1
    assert out.iloc[0]["country"] == "FR"
