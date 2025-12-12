# task1_PublicHealth/src/export_utils.py
from pathlib import Path
import pandas as pd
from datetime import datetime

EXPORT_DIR = Path(__file__).resolve().parents[1] / "exports"
EXPORT_DIR.mkdir(exist_ok=True)


def export_dataframe_to_csv(df: pd.DataFrame, filename: str) -> Path:
    """
    Attempt to export to CSV:
      - Use the provided filename by default
      - If the file is in use (PermissionError), automatically generate a new filename with a timestamp
    """
    path = EXPORT_DIR / filename

    try:
        df.to_csv(path, index=False)
        return path
    except PermissionError:
        base = Path(filename).stem
        suffix = Path(filename).suffix

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_name = f"{base}_{timestamp}{suffix}"
        new_path = EXPORT_DIR / new_name

        df.to_csv(new_path, index=False)
        print(f" Original file in use, saved as: {new_path}")
        return new_path
