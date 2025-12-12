# task1_PublicHealth/src/cli.py
from datetime import datetime
import pandas as pd
from .db_access import load_from_db, csv_to_db, clear_db
from .filtering import filter_by_country, filter_by_date_range
from .summaries import summary_overall, summary_by_country, trend_by_date
from .charts import plot_trend
from .export_utils import export_dataframe_to_csv
from .logging_utils import log_action
from .data_access import load_public_health_data
from .cleaning import handle_missing_values


def _load_data_with_source_choice():
    """
    Select the data source at startup:
    1. CSV
    2. SQLite (if the database is empty, let the user choose whether to import data
       instead of importing all CSV files by default)
    """

    from .db_access import load_from_db, csv_to_db

    print("=== Public Health Data Insights Dashboard (CLI) ===")
    print("Data source options:")
    print("1. Load directly from CSV")
    print("2. Load from SQLite database")

    src_choice = input("Choose data source (1/2): ").strip()

    # -------------------------------
    # Directly load from CSV
    # -------------------------------
    if src_choice == "1":
        df = load_public_health_data()
        df = handle_missing_values(df)
        return df

    # -------------------------------
    # Load from SQLite
    # -------------------------------
    elif src_choice == "2":
        df = load_from_db()

        # ---- SQLite is empty: require selective import ----
        if df.empty or df.shape[1] == 0:
            print("\n The SQLite database is empty or not initialised.")
            print("You must import SOME data before using the database as a source.\n")

            print("Options:")
            print("  a) Import filtered CSV data into SQLite")
            print("  b) Exit without importing")

            while True:
                action = input("Choose (a/b): ").strip().lower()

                # Option a → selective import
                if action == "a":
                    print("\n--- Import filtered CSV into SQLite ---")

                    # (1) Country filter
                    country = input("  Country to import (blank = all): ").strip()
                    country = country or None

                    # (2) Year filter
                    year_str = input("  Year to import (blank = all): ").strip()
                    year = int(year_str) if year_str else None

                    # (3) Case threshold filter
                    min_cases_str = input(
                        "  Minimum new_cases (blank = no filter): "
                    ).strip()
                    min_cases = int(min_cases_str) if min_cases_str else None

                    try:
                        rows = csv_to_db(
                            country=country,
                            year=year,
                            min_cases=min_cases,
                        )
                        print(f"\nImported {rows} rows. Reloading from database...\n")

                        # Reload from DB after successful import
                        df = load_from_db()

                        if df.empty or df.shape[1] == 0:
                            print("Import completed, but database is still empty. Exiting.")
                            exit(0)

                        df = handle_missing_values(df)
                        return df

                    except Exception as e:
                        print(f"Import failed: {e}")
                        print("Cannot continue without data. Exiting.")
                        exit(0)

                # Option b → exit
                elif action == "b":
                    print("Exiting dashboard.")
                    exit(0)

                else:
                    print("Invalid choice. Please enter 'a' or 'b'.")

        # ---- SQLite already has data ----
        df = handle_missing_values(df)
        return df

    # -------------------------------
    # Invalid input → default to CSV
    # -------------------------------
    print("Invalid choice, defaulting to CSV")
    df = load_public_health_data()
    df = handle_missing_values(df)
    return df


def _print_menu():
    """Print the main menu"""
    print("\nMenu:")
    print("1. View overall summary")
    print("2. Filter by country and show summary")
    print("3. Generate overall trend chart (all countries)")
    print("4. Export filtered data to CSV")
    print("5. Show summary by country (table)")
    print("6. Import filtered CSV data into SQLite database")
    print("7. Reload data from SQLite database")
    print("8. Clear ALL data in SQLite database")
    print("9. Exit")


def main():
    # 1. Choose data source and load data
    df = _load_data_with_source_choice()

    while True:
        _print_menu()
        choice = input("Enter choice (1–9): ").strip()

        # 1) Overall summary
        if choice == "1":
            if df.empty:
                print("No data loaded. Please import data or load from CSV/DB first.")
            else:
                stats = summary_overall(df)
                if not stats:
                    print("No numeric columns to summarise.")
                else:
                    print("\nOverall summary:")
                    for col, s in stats.items():
                        print(f"  {col}:")
                        print(f"    count = {s['count']}")
                        print(f"    mean  = {s['mean']:.2f}")
                        print(f"    min   = {s['min']}")
                        print(f"    max   = {s['max']}")
            log_action("view_overall_summary")

        # 2) Filter by country
        elif choice == "2":
            country = input("Country name: ").strip()
            df_c = filter_by_country(df, country)
            if df_c.empty:
                print("No data for that country.")
            else:
                stats = summary_overall(df_c)
                print(f"\nSummary for {country}:")
                for col, s in stats.items():
                    print(f"  {col}:")
                    print(f"    count = {s['count']}")
                    print(f"    mean  = {s['mean']:.2f}")
                    print(f"    min   = {s['min']}")
                    print(f"    max   = {s['max']}")
            log_action(f"filter_country:{country}")

        # 3) Overall trend chart
        elif choice == "3":
            df_trend = trend_by_date(df)
            if df_trend.empty:
                print("No data available to plot trend.")
            else:
                out_path = plot_trend(df_trend)
                print(f"Trend chart saved to: {out_path}")
            log_action("generate_trend_chart")

        # 4) Export filtered data to CSV
        elif choice == "4":
            country = input("Country to export: ").strip()
            df_c = filter_by_country(df, country)
            if df_c.empty:
                print("No data for that country. Nothing exported.")
            else:
                date_filter = input(
                    "Filter by date range? (y/n): "
                ).strip().lower()
                if date_filter == "y":
                    start_str = input(" Start date (YYYY-MM-DD): ").strip()
                    end_str = input(" End date (YYYY-MM-DD): ").strip()
                    try:
                        start = datetime.fromisoformat(start_str)
                        end = datetime.fromisoformat(end_str)
                        df_c = filter_by_date_range(df_c, start, end)
                    except ValueError:
                        print("Invalid date format, skipping date filter.")

                if df_c.empty:
                    print("No records after applying filters. Nothing exported.")
                else:
                    fname = f"filtered_{country.lower()}.csv"
                    path = export_dataframe_to_csv(df_c, fname)
                    print(f"Filtered data saved to: {path}")

            log_action(f"export_country:{country}")

        # 5) Summary by country
        elif choice == "5":
            grouped = summary_by_country(df)
            if grouped.empty:
                print("No data to summarise by country.")
            else:
                print("\nTotal cases/deaths by country:")
                for _, row in grouped.iterrows():
                    country = row["country"]
                    cases = row.get("new_cases", None)
                    deaths = row.get("new_deaths", None)
                    print(
                        f"  {country}: "
                        f"cases={cases if cases is not None else 'N/A'}, "
                        f"deaths={deaths if deaths is not None else 'N/A'}"
                    )
            log_action("view_summary_by_country")

        # 6) Import filtered CSV into SQLite
        elif choice == "6":
            print("Import filtered CSV into SQLite database")
            country = input("  Country to import (blank = all): ").strip()
            country = country or None

            year_str = input("  Year to import (blank = all): ").strip()
            year = int(year_str) if year_str else None

            min_cases_str = input("  Min new_cases (blank = no filter): ").strip()
            min_cases = int(min_cases_str) if min_cases_str else None

            try:
                rows = csv_to_db(country=country, year=year, min_cases=min_cases)
                print(f"Imported {rows} rows into database.")

                df_db = load_from_db()
                if df_db.empty:
                    print("WARNING: Database is empty even after import.")
                else:
                    df = handle_missing_values(df_db)
                    print("In-memory data updated from SQLite database.")

                log_action(
                    f"import_to_db:country={country},year={year},min_cases={min_cases}"
                )

            except Exception as e:
                print(f"Failed to import CSV into database: {e}")
                log_action(f"import_to_db_failed:{e}")


        # 7) Reload from SQLite
        elif choice == "7":
            df_db = load_from_db()
            if df_db.empty:
                print("Database is empty. Nothing to load.")
                df = pd.DataFrame()
            else:
                df = handle_missing_values(df_db)
                print("Data reloaded from SQLite database.")
            log_action("reload_from_db")

        # 8) Clear SQLite database
        elif choice == "8":
            confirm = input(
                "Are you sure you want to delete ALL records in SQLite DB? (yes/no): "
            ).strip().lower()

            if confirm == "yes":
                try:
                    clear_db()
                    print("All records deleted from SQLite database.")
                    df = pd.DataFrame()
                except Exception as e:
                    print(f"Failed to clear database: {e}")
            else:
                print("Cancelled. Database not changed.")
            log_action("clear_db")

        # 9) Exit
        elif choice == "9":
            log_action("exit_dashboard")
            print("Goodbye.")
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 9.")
