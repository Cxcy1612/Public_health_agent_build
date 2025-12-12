# task1_dashboard/tests/test_export_utils.py
import pandas as pd
import pytest
from pathlib import Path

from src.export_utils import export_dataframe_to_csv


def _sample_df():
    return pd.DataFrame(
        {
            "country": ["UK", "FR"],
            "new_cases": [10, 20],
        }
    )


def test_export_dataframe_to_csv_success(tmp_path, monkeypatch):
    """
    Normal case: CSV is written successfully and the original filename is used.
    """
    df = _sample_df()

    # Redirect EXPORT_DIR to a temporary directory
    from src import export_utils
    monkeypatch.setattr(export_utils, "EXPORT_DIR", tmp_path)

    out_path = export_dataframe_to_csv(df, "test.csv")

    assert out_path.exists()
    assert out_path.name == "test.csv"

    # Verify file content roughly
    loaded = pd.read_csv(out_path)
    assert len(loaded) == 2
    assert "country" in loaded.columns


def test_export_dataframe_to_csv_permission_error_creates_new_file(tmp_path, monkeypatch):
    """
    Edge case: when PermissionError occurs, a new filename with timestamp is generated.
    """

    df = _sample_df()

    from src import export_utils
    monkeypatch.setattr(export_utils, "EXPORT_DIR", tmp_path)

    # Monkeypatch df.to_csv to raise PermissionError the first time
    original_to_csv = pd.DataFrame.to_csv

    call_count = {"count": 0}

    def fake_to_csv(self, path, *args, **kwargs):
        if call_count["count"] == 0:
            call_count["count"] += 1
            raise PermissionError("File is in use")
        return original_to_csv(self, path, *args, **kwargs)

    monkeypatch.setattr(pd.DataFrame, "to_csv", fake_to_csv)

    out_path = export_dataframe_to_csv(df, "test.csv")

    assert out_path.exists()
    assert out_path.name.startswith("test_")
    assert out_path.suffix == ".csv"
