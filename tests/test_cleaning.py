# task1_PublicHealth/tests/test_cleaning.py
import pandas as pd

from src.cleaning import handle_missing_values


def test_handle_missing_values_fills_nan_with_zero():
    """NaN in new_cases/new_deaths should be filled with 0."""
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-01", "2025-01-02"]),
            "country": ["UK", "FR"],
            "new_cases": [10, None],
            "new_deaths": [None, 2],
        }
    )

    out = handle_missing_values(df)

    assert out.loc[0, "new_deaths"] == 0
    assert out.loc[1, "new_cases"] == 0


def test_handle_missing_values_drops_rows_with_missing_country_or_date():
    """Rows missing country or date should be dropped."""
    df = pd.DataFrame(
        {
            "date": [pd.Timestamp("2025-01-01"), None, pd.Timestamp("2025-01-03")],
            "country": ["UK", "FR", None],
            "new_cases": [5, 10, 20],
            "new_deaths": [0, 1, 2],
        }
    )

    out = handle_missing_values(df)

    assert len(out) == 1
    assert out.iloc[0]["country"] == "UK"
    assert out.iloc[0]["date"] == pd.Timestamp("2025-01-01")


def test_handle_missing_values_does_not_modify_original_dataframe():
    """Function should not modify the original DataFrame (it uses df.copy())."""
    df = pd.DataFrame(
        {
            "date": [pd.Timestamp("2025-01-01")],
            "country": ["UK"],
            "new_cases": [None],
            "new_deaths": [None],
        }
    )

    _ = handle_missing_values(df)

    assert pd.isna(df.loc[0, "new_cases"])
    assert pd.isna(df.loc[0, "new_deaths"])
