# task1_PublicHealth/src/filtering.py
import pandas as pd
from datetime import datetime


def filter_by_country(df: pd.DataFrame, country: str) -> pd.DataFrame:
    """Filter by country name (case-insensitive)."""
    if "country" not in df.columns:
        return df.iloc[0:0]
    return df[df["country"].str.lower() == country.lower()]


def filter_by_date_range(df: pd.DataFrame, start: datetime, end: datetime) -> pd.DataFrame:
    """Filter by date range (inclusive of start and end)."""
    if "date" not in df.columns:
        return df.iloc[0:0]
    mask = (df["date"] >= start) & (df["date"] <= end)
    return df[mask]


def filter_by_min_cases(df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    """Keep only records where new_cases ≥ threshold."""
    if "new_cases" not in df.columns:
        return df.iloc[0:0]
    return df[df["new_cases"] >= threshold]
