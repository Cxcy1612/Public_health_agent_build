# task1_PublicHealth/src/db_access.py
from pathlib import Path
from typing import Optional
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from .db_models import Base, PublicHealthRecord

# Database file path
DB_PATH = Path(__file__).resolve().parents[1] / "public_health.db"
DB_URL = f"sqlite:///{DB_PATH}"


def get_engine():
    """Create a SQLAlchemy Engine connected to the local SQLite database."""
    return create_engine(DB_URL, echo=False)


def init_db():
    """Initialise the database and create tables if they do not exist."""
    engine = get_engine()
    Base.metadata.create_all(bind=engine)


def clear_db():
    """
    Remove all records from the public_health_records table
    without deleting the database file itself.
    """
    engine = get_engine()
    with Session(engine) as session:
        session.query(PublicHealthRecord).delete()
        session.commit()
    print("All records deleted from public_health_records table.")


def csv_to_db(
    csv_path: Optional[Path] = None,
    *,
    country: Optional[str] = None,
    year: Optional[int] = None,
    min_cases: Optional[int] = None,
) -> int:
    """
    Read public health data from a CSV file and write it into the SQLite database.

    Supports selective import:
       country:   import only data for a specific country (e.g. "India")
       year:      import only data for a specific year (e.g. 2021)
       min_cases: import only records where new_cases >= min_cases
    """

    from .data_access import DATA_DIR, DEFAULT_FILENAME

    # Resolve CSV path
    if csv_path is None:
        csv_path = DATA_DIR / DEFAULT_FILENAME

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    # Read CSV and perform basic cleaning
    df = pd.read_csv(csv_path)
    df.columns = [c.strip().lower() for c in df.columns]

    # Require at least these columns
    expected_cols = ["date", "country", "new_cases", "new_deaths", "population"]
    for col in expected_cols:
        if col not in df.columns:
            raise ValueError(f"CSV missing column: {col}")

    # Type conversion
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["new_cases"] = pd.to_numeric(df["new_cases"], errors="coerce")
    df["new_deaths"] = pd.to_numeric(df["new_deaths"], errors="coerce")
    df["population"] = pd.to_numeric(df["population"], errors="coerce")

    # Apply selective import filters
    # Filter by country
    if country:
        df = df[df["country"].str.lower() == country.lower()]

    # Filter by year
    if year is not None:
        df = df[df["date"].dt.year == year]

    # Filter by minimum case threshold
    if min_cases is not None:
        df = df[df["new_cases"].fillna(0) >= min_cases]

    # Drop rows missing date or country
    df = df.dropna(subset=["date", "country"])

    if df.empty:
        print("No rows match the filter conditions, nothing written to DB.")
        return 0

    # Write to database: safely convert NaN to None
    engine = get_engine()
    init_db()

    inserted_rows = 0

    with Session(engine) as session:
        # Do not clear the table; support incremental imports
        for _, row in df.iterrows():
            # Use pandas.isna to check for NaN / None
            nc = None if pd.isna(row["new_cases"]) else int(row["new_cases"])
            nd = None if pd.isna(row["new_deaths"]) else int(row["new_deaths"])
            pop = None if pd.isna(row["population"]) else int(row["population"])

            record = PublicHealthRecord(
                date=row["date"].date(),
                country=str(row["country"]),
                new_cases=nc,
                new_deaths=nd,
                population=pop,
            )
            session.add(record)
            inserted_rows += 1

        session.commit()

    print(f"Loaded {inserted_rows} filtered rows into database: {DB_PATH}")
    return inserted_rows


def load_from_db() -> pd.DataFrame:
    """
    Load all public health records from the SQLite database
    and return them as a pandas DataFrame.
    """
    engine = get_engine()
    with Session(engine) as session:
        stmt = select(PublicHealthRecord)
        rows = session.scalars(stmt).all()

    data = []
    for r in rows:
        data.append(
            {
                "date": r.date,
                "country": r.country,
                "new_cases": r.new_cases,
                "new_deaths": r.new_deaths,
                "population": r.population,
            }
        )

    df = pd.DataFrame(data)
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
    return df
