"""
Step 2: Data Reader
- Reads the Excel file
- Cleans missing or inconsistent values
- Returns a clean DataFrame ready for analysis
"""

import pandas as pd


def load_data(file_path: str) -> pd.DataFrame:
    """Load the Excel file and return a raw DataFrame."""
    df = pd.read_excel(file_path, sheet_name="Daily_Metrics")
    print(f"Loaded {len(df)} rows from {file_path}")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean the data: handle missing values, fix types, sort by date."""

    # 1. Make sure Date column is proper datetime
    df["Date"] = pd.to_datetime(df["Date"])

    # 2. Sort by date (oldest first)
    df = df.sort_values("Date").reset_index(drop=True)

    # 3. Define which columns are our metrics
    metric_columns = ["Revenue", "Orders", "Conversion_Rate", "Traffic", "Cost", "Refunds"]

    # 4. Fill missing values with the column median (safe default)
    for col in metric_columns:
        if df[col].isnull().any():
            median_val = df[col].median()
            null_count = df[col].isnull().sum()
            df[col] = df[col].fillna(median_val)
            print(f"  Filled {null_count} missing values in '{col}' with median ({median_val:.2f})")

    # 5. Ensure no negative values (they don't make sense for these metrics)
    for col in metric_columns:
        negative_count = (df[col] < 0).sum()
        if negative_count > 0:
            df[col] = df[col].clip(lower=0)
            print(f"  Clipped {negative_count} negative values in '{col}' to 0")

    print(f"Data cleaned. Final shape: {df.shape}")
    return df


def get_latest_data(df: pd.DataFrame, days: int = 1) -> pd.DataFrame:
    """Get the most recent N days of data."""
    return df.tail(days)


def get_metric_columns() -> list:
    """Return the list of metric columns we care about."""
    return ["Revenue", "Orders", "Conversion_Rate", "Traffic", "Cost", "Refunds"]


# --- Quick test ---
if __name__ == "__main__":
    file_path = "business_data.xlsx"

    df = load_data(file_path)
    df = clean_data(df)

    print("\n--- Data Summary ---")
    print(df[get_metric_columns()].describe().round(2))

    print("\n--- Latest Day ---")
    print(get_latest_data(df))
