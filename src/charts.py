# task1_PublicHealth/src/charts.py
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def plot_trend(df_trend: pd.DataFrame, filename: str = "trend_cases.png") -> Path:
    """
    Plot the results of trend_by_date() as a line chart.
    X-axis: date and Y-axis: new_cases / new_deaths
    """
    if df_trend.empty:
        raise ValueError("Empty DataFrame passed to plot_trend")

    plt.figure(figsize=(10, 5))

    if "new_cases" in df_trend.columns:
        plt.plot(df_trend["date"], df_trend["new_cases"], label="New cases")
    if "new_deaths" in df_trend.columns:
        plt.plot(df_trend["date"], df_trend["new_deaths"], label="New deaths")

    plt.xlabel("Date")
    plt.ylabel("Count")
    plt.title("Public health trend over time")
    plt.legend()
    plt.tight_layout()

    out_path = OUTPUT_DIR / filename
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    return out_path
