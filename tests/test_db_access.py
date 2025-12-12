# tests/test_db_access.py
from pathlib import Path
import pandas as pd
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from src import db_access
from src.db_models import Base, PublicHealthRecord


@pytest.fixture()
def tmp_db(monkeypatch, tmp_path):
    """
    Create an isolated SQLite database for each test by monkeypatching
    DB_PATH and DB_URL in db_access.
    """
    db_path = tmp_path / "test_public_health.db"
    db_url = f"sqlite:///{db_path}"

    monkeypatch.setattr(db_access, "DB_PATH", db_path)
    monkeypatch.setattr(db_access, "DB_URL", db_url)

    # Ensure tables exist
    engine = db_access.get_engine()
    Base.metadata.create_all(bind=engine)

    return db_path


def test_load_from_db_empty_returns_empty_df(tmp_db):
    df = db_access.load_from_db()
    assert isinstance(df, pd.DataFrame)
    assert df.empty


def test_clear_db_on_empty_db_keeps_empty(tmp_db):
    db_access.clear_db()
    df = db_access.load_from_db()
    assert df.empty


def test_load_from_db_returns_rows_and_parses_date(tmp_db):
    # Insert two rows directly via SQLAlchemy to test load_from_db
    engine = db_access.get_engine()
    with Session(engine) as session:
        session.add_all([
            PublicHealthRecord(date=pd.Timestamp("2020-01-01").date(), country="UK", new_cases=10, new_deaths=1, population=100),
            PublicHealthRecord(date=pd.Timestamp("2020-01-02").date(), country="FR", new_cases=5, new_deaths=0, population=None),
        ])
        session.commit()

    df = db_access.load_from_db()

    assert list(df.columns) == ["date", "country", "new_cases", "new_deaths", "population"]
    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    assert set(df["country"]) == {"UK", "FR"}


def test_csv_to_db_inserts_filtered_rows(monkeypatch, tmp_db, tmp_path):
    # Create a small CSV that matches expected columns
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    csv_text = (
        "date,country,new_cases,new_deaths,population\n"
        "2020-01-01,China,10,1,100\n"
        "2020-02-01,China,0,0,100\n"
        "2021-01-01,China,50,2,100\n"
        "2020-01-01,UK,999,9,100\n"
    )
    csv_file = data_dir / "sample.csv"
    csv_file.write_text(csv_text, encoding="utf-8")

    # Use explicit csv_path to avoid dependency on DATA_DIR/DEFAULT_FILENAME
    inserted = db_access.csv_to_db(csv_path=csv_file, country="China", year=2020, min_cases=1)
    assert inserted == 1  # only 2020-01-01 China (10 cases) passes min_cases>=1

    df = db_access.load_from_db()
    assert len(df) == 1
    assert df.loc[0, "country"] == "China"
    assert df.loc[0, "new_cases"] == 10


def test_csv_to_db_returns_0_when_no_rows_match(tmp_db, tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    csv_text = (
        "date,country,new_cases,new_deaths,population\n"
        "2020-01-01,China,0,0,100\n"
        "2020-02-01,China,0,0,100\n"
    )
    csv_file = data_dir / "sample.csv"
    csv_file.write_text(csv_text, encoding="utf-8")

    inserted = db_access.csv_to_db(csv_path=csv_file, country="China", year=2020, min_cases=1)
    assert inserted == 0

    df = db_access.load_from_db()
    assert df.empty


def test_csv_to_db_raises_file_not_found(tmp_db):
    with pytest.raises(FileNotFoundError):
        db_access.csv_to_db(csv_path=Path("does_not_exist.csv"))


def test_csv_to_db_raises_when_missing_required_column(tmp_db, tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    # Missing 'country' column
    csv_text = (
        "date,new_cases,new_deaths,population\n"
        "2020-01-01,10,1,100\n"
    )
    csv_file = data_dir / "bad.csv"
    csv_file.write_text(csv_text, encoding="utf-8")

    with pytest.raises(ValueError):
        db_access.csv_to_db(csv_path=csv_file)


def test_clear_db_removes_existing_rows(tmp_db):
    engine = db_access.get_engine()
    with Session(engine) as session:
        session.add(PublicHealthRecord(date=pd.Timestamp("2020-01-01").date(), country="UK", new_cases=1, new_deaths=0, population=100))
        session.commit()

    assert not db_access.load_from_db().empty

    db_access.clear_db()

    df = db_access.load_from_db()
    assert df.empty

