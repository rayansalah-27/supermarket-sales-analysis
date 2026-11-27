from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent

RAW_PATH = PROJECT_DIR / "data" / "supermarket_sales.csv"

CLEAN_PATH = PROJECT_DIR / "data" / "supermarket_sales_clean.csv"

df = pd.read_csv(RAW_PATH)

df.columns = df.columns.str.strip()

df["Date"] = pd.to_datetime(
    df["Date"],
    format="%m/%d/%Y",
    errors="coerce"
)

CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(CLEAN_PATH, index=False, date_format="%Y-%m-%d")

print("Cleaned dataset saved!")
print(CLEAN_PATH)