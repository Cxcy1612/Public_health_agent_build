# Task 1 – Public Health Data Insights Dashboard

## Project Overview

This project implements a command line Public Health Data Insights Dashboard developed as Task 1 of the assignment.

The system loads public health data from CSV files or a SQLite database, and provides summary statistics, filtering, trend analysis, visualisation, and data export functionality.
The project is designed following software engineering best practices, including a modular architecture, Test Driven Development, automated testing with pytest, and version control using Git.

---

## Project Structure

```
task1_PublicHealth/
│
├── main.py                 Entry point for the CLI dashboard
├── README.md               Project documentation
├── pytest.ini              Pytest configuration
│
├── src/                    Application source code
│   ├── cli.py              Command line interface logic
│   ├── data_access.py      CSV loading and column normalisation
│   ├── db_access.py        SQLite database operations
│   ├── db_models.py        SQLAlchemy ORM models
│   ├── filtering.py        Data filtering utilities
│   ├── summaries.py        Statistical summaries
│   ├── charts.py           Trend plotting
│   ├── cleaning.py         Missing data handling
│   ├── export_utils.py     CSV export utilities
│   └── logging_utils.py    Logging utilities
│
├── tests/                  Automated tests
│   ├── test_cli_smoke.py
│   ├── test_data_access.py
│   ├── test_db_access.py
│   ├── test_filtering.py
│   ├── test_summaries.py
│   ├── test_charts.py
│   ├── test_cleaning.py
│   ├── test_export_utils.py
│   └── test_logging_utils.py
│
├── data/                   Ignored large CSV dataset
├── outputs/                Generated charts
├── exports/                Exported CSV files
├── logs/                   Application logs
└── public_health.db        SQLite database generated at runtime
```

---

## Dataset Handling

Due to file size limitations, the original CSV dataset is not included in this repository.

Please place the dataset file at:

```
data/public_health_sample.csv
```

This directory is excluded via the gitignore file, following standard data science practice.

---

## How to Run the Application

Activate the virtual environment if applicable:

```bash
.venv1\Scripts\activate
```

Run the dashboard:

```bash
python main.py
```

You will be prompted to choose the data source:

```
1. Load directly from CSV
2. Load from SQLite database
```

You can then interact with the menu driven dashboard.

---

## Running Tests

This project follows a Test Driven Development approach. Each core feature is supported by one or more automated tests.

Run all tests using:

```bash
pytest
```

All tests are located in the tests directory and cover CSV loading and column normalisation, edge cases such as missing data and invalid types, database import and retrieval, statistical summaries, trend aggregation, chart generation, data cleaning, CSV export, logging functionality, and basic CLI smoke testing.

---

## Key Features

Automatic column normalisation for different CSV formats
Robust handling of missing and invalid data
Country and date based filtering
Overall and per country statistical summaries
Trend analysis over time
Line chart generation using Matplotlib
CSV export with collision safe filenames
SQLite database integration
Logging of user actions
Fully automated test suite

---

## Technologies Used

Python 3
pandas
matplotlib
SQLAlchemy
SQLite
pytest
Git and GitHub using SSH

---

## Notes on Version Control

Git was used throughout development. The commit history reflects incremental development and testing. Tests were written before or alongside implementation following Test Driven Development principles. The repository is private and shared with module tutors as collaborators.

---

## References

pandas documentation
SQLAlchemy documentation
pytest documentation
Course provided example code, used without citation as permitted

---

## Status

Fully implemented
All tests passing
Ready for submission

---



