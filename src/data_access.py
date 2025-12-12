# task1_PublicHealth/src/data_access.py
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DEFAULT_FILENAME = "public_health_sample.csv"

# Define “standard column names” and their acceptable aliases
COLUMN_ALIASES = {
    "date": ["date", "date_reported", "report_date", "day"],
    "country": ["country", "location", "region", "country/region"],
    "new_cases": ["new_cases", "cases", "confirmed", "daily_cases"],
    "new_deaths": ["new_deaths", "deaths", "daily_deaths"],
    "population": ["population", "pop", "people", "population_estimate"],
}

def normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Automatically map column names from different CSV formats
    to a unified standard schema.

    Handles:
    - mixed casing
    - leading/trailing whitespace
    - missing columns
    - duplicate aliases
    """

    df = df.rename(columns=lambda c: c.strip().lower())

    new_names = {}

    for std_col, aliases in COLUMN_ALIASES.items():
        if std_col in df.columns:
            continue

        for alias in aliases:
            key = alias.strip().lower()
            if key in df.columns:
                new_names[key] = std_col
                break

    df = df.rename(columns=new_names)

    for std_col in COLUMN_ALIASES.keys():
        if std_col not in df.columns:
            df[std_col] = None

    return df[list(COLUMN_ALIASES.keys())]



def load_public_health_data(filename: str = DEFAULT_FILENAME) -> pd.DataFrame:
    """
    Automatically detect column names in public health CSV files
    and return a normalised DataFrame with the following fields:
    date / country / new_cases / new_deaths / population
    """

    csv_path = DATA_DIR / filename
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    df = pd.read_csv(csv_path)

    # Automatic column normalisation
    df = normalise_columns(df)

    # Type cleaning and conversion
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ["new_cases", "new_deaths", "population"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


