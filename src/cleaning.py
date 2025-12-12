# task1_PublicHealth/src/cleaning.py
import pandas as pd

def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Simple missing-data strategy:
    For new_cases / new_deaths: fill NaN with 0
    Drop rows where country or date is missing
    """
    df = df.copy()

    if "new_cases" in df.columns:
        df["new_cases"] = df["new_cases"].fillna(0)

    if "new_deaths" in df.columns:
        df["new_deaths"] = df["new_deaths"].fillna(0)

    df = df.dropna(subset=["country", "date"])

    return df
