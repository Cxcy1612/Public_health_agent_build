# task1_PublicHealth/tests/test_charts.py
import pandas as pd
import pytest

from src.charts import plot_trend


def test_plot_trend_raises_error_on_empty_dataframe():
    """plot_trend should raise ValueError when given an empty DataFrame."""
    df = pd.DataFrame()
    with pytest.raises(ValueError):
        plot_trend(df)


def test_plot_trend_creates_output_file(tmp_path, monkeypatch):
    """
    plot_trend should save a PNG file and return a Path to the created file.

    Uses tmp_path + monkeypatch to avoid writing into the real outputs/ folder.
    """
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-01", "2025-01-02"]),
            "new_cases": [10, 20],
            "new_deaths": [1, 2],
        }
    )

    # Redirect OUTPUT_DIR in charts module to a temporary test directory
    from src import charts
    monkeypatch.setattr(charts, "OUTPUT_DIR", tmp_path)

    out_path = plot_trend(df, filename="test_trend.png")

    assert out_path.exists()
    assert out_path.is_file()
    assert out_path.suffix.lower() == ".png"
    assert out_path.name == "test_trend.png"


def test_plot_trend_works_with_cases_only(tmp_path, monkeypatch):
    """
    Edge case: if only 'new_cases' exists, it should still generate a plot file.
    """
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-01", "2025-01-02"]),
            "new_cases": [5, 15],
        }
    )

    from src import charts
    monkeypatch.setattr(charts, "OUTPUT_DIR", tmp_path)

    out_path = plot_trend(df, filename="test_cases_only.png")

    assert out_path.exists()
    assert out_path.is_file()
    assert out_path.name == "test_cases_only.png"


def test_plot_trend_works_with_deaths_only(tmp_path, monkeypatch):
    """
    Edge case: if only 'new_deaths' exists, it should still generate a plot file.
    """
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-01", "2025-01-02"]),
            "new_deaths": [0, 1],
        }
    )

    from src import charts
    monkeypatch.setattr(charts, "OUTPUT_DIR", tmp_path)

    out_path = plot_trend(df, filename="test_deaths_only.png")

    assert out_path.exists()
    assert out_path.is_file()
    assert out_path.name == "test_deaths_only.png"
