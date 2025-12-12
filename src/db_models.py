# task1_PublicHealth/src/db_models.py
from sqlalchemy import Column, Integer, String, Date
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class PublicHealthRecord(Base):
    __tablename__ = "public_health_records"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    country = Column(String, nullable=False)

    # Allow NULL values: rows with missing data are stored as NULL rather than being forced to have values
    new_cases = Column(Integer, nullable=True)
    new_deaths = Column(Integer, nullable=True)
    population = Column(Integer, nullable=True)
