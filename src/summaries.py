# task1_PublicHealth/src/summaries.py
import pandas as pd

def summary_overall(df: pd.DataFrame) -> dict:
    """Return simple stats for new_cases & new_deaths."""
    result = {}
    for col in ["new_cases", "new_deaths"]:
        if col in df.columns:
            series = df[col]
            result[col] = {
                "count": int(series.count()),
                "mean": float(series.mean()),
                "min": float(series.min()),
                "max": float(series.max())
            }
    return result

import pandas as pd

def summary_by_country(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty or "country" not in df.columns:
        return pd.DataFrame()

    group_cols = [c for c in ["new_cases", "new_deaths"] if c in df.columns]
    if not group_cols:
        return pd.DataFrame()

    return df.groupby("country")[group_cols].sum().reset_index()


def trend_by_date(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate by date, to show trends over time."""
    group_cols = [c for c in ["new_cases", "new_deaths"] if c in df.columns]
    return df.groupby("date")[group_cols].sum().reset_index().sort_values("date")
