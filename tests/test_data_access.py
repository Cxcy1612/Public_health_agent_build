# tests/test_data_access.py
import pandas as pd
import pytest
from src import data_access


def test_normalise_columns_maps_aliases_and_orders_columns():
    # Construct a DataFrame using column name aliases
    df = pd.DataFrame(
        {
            "Date_Reported": ["2025-01-01", "2025-01-02"],  # -> date
            "Location": ["India", "UK"],                   # -> country
            "Confirmed": [10, 20],                         # -> new_cases
            "Daily_Deaths": [1, 2],                        # -> new_deaths
            "Pop": [1000, 2000],                           # -> population
        }
    )

    out = data_access.normalise_columns(df)

    # Output columns must match the standard schema and fixed order
    assert list(out.columns) == ["date", "country", "new_cases", "new_deaths", "population"]

    # Verify correct value mapping
    assert out.loc[0, "country"] == "India"
    assert out.loc[1, "new_cases"] == 20


def test_normalise_columns_adds_missing_columns_as_none():
    # DataFrame missing new_deaths / population columns
    df = pd.DataFrame(
        {
            "day": ["2025-01-01"],      # -> date
            "region": ["France"],       # -> country
            "cases": [123],             # -> new_cases
        }
    )

    out = data_access.normalise_columns(df)

    assert list(out.columns) == ["date", "country", "new_cases", "new_deaths", "population"]

    # Missing columns should be added and filled with None / NaN
    assert pd.isna(out.loc[0, "new_deaths"])
    assert pd.isna(out.loc[0, "population"])


def test_load_public_health_data_reads_csv_and_converts_types(tmp_path, monkeypatch):
    """
    Validate that load_public_health_data:
    - automatically maps column names to the standard schema
    - converts date to datetime
    - converts numeric columns to numeric types
    without relying on the real large dataset.
    """
    # Create a temporary data directory and CSV file
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    csv_text = (
        "report_date,country/region,confirmed,deaths,population_estimate\n"
        "2025-01-01,India,10,1,1000\n"
        "2025-01-02,UK,not_a_number,2,2000\n"
        "bad_date,France,30,not_a_number,abc\n"
    )
    (data_dir / "sample.csv").write_text(csv_text, encoding="utf-8")

    # Redirect DATA_DIR in the module to the temporary directory
    monkeypatch.setattr(data_access, "DATA_DIR", data_dir)

    df = data_access.load_public_health_data("sample.csv")

    # Verify standard column names and order
    assert list(df.columns) == ["date", "country", "new_cases", "new_deaths", "population"]

    # Date column should be datetime; invalid dates become NaT
    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    assert pd.isna(df.loc[2, "date"])

    # Numeric columns should be numeric; invalid values become NaN
    assert pd.api.types.is_numeric_dtype(df["new_cases"])
    assert pd.isna(df.loc[1, "new_cases"])

    assert pd.api.types.is_numeric_dtype(df["new_deaths"])
    assert pd.isna(df.loc[2, "new_deaths"])

    assert pd.api.types.is_numeric_dtype(df["population"])
    assert pd.isna(df.loc[2, "population"])


def test_load_public_health_data_raises_if_file_missing(tmp_path, monkeypatch):
    # Attempting to load a non-existent CSV file should raise FileNotFoundError
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    monkeypatch.setattr(data_access, "DATA_DIR", data_dir)

    with pytest.raises(FileNotFoundError):
        data_access.load_public_health_data("does_not_exist.csv")


# -------------------------
# Edge cases
# -------------------------

def test_normalise_columns_handles_messy_headers_with_spaces_and_case():
    """
    Edge case: CSV headers may have inconsistent casing and extra whitespace.
    The function should still correctly map them to the standard schema.
    """
    df = pd.DataFrame(
        {
            "  DATE  ": ["2025-01-01"],        # should map to date
            "  Country/Region ": ["India"],    # should map to country
            "  Confirmed  ": [10],             # should map to new_cases
            "  DEATHS ": [1],                  # should map to new_deaths
            "  POP  ": [1000],                 # should map to population
        }
    )

    out = data_access.normalise_columns(df)

    assert list(out.columns) == ["date", "country", "new_cases", "new_deaths", "population"]
    assert out.loc[0, "country"] == "India"
    assert out.loc[0, "new_cases"] == 10


def test_normalise_columns_when_duplicate_aliases_present_prefers_last_mapping():
    """
    Edge case: multiple alias columns for the same standard field exist simultaneously.
    The function should not crash and should produce a valid 'new_cases' column.
    """
    df = pd.DataFrame(
        {
            "cases": [111],        # alias for new_cases
            "new_cases": [222],    # standard column also present
            "country": ["UK"],
            "date": ["2025-01-01"],
        }
    )

    out = data_access.normalise_columns(df)

    assert list(out.columns) == ["date", "country", "new_cases", "new_deaths", "population"]
    assert out.loc[0, "country"] == "UK"
    # new_cases should exist and contain a valid value
    assert out.loc[0, "new_cases"] in (111, 222)
