"""
Step 1: Generate a sample Excel file with realistic business data.
We'll create 8 weeks of daily data with a few anomalies baked in
so we have something interesting to detect later.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

# --- Generate 8 weeks (56 days) of daily business data ---
start_date = datetime(2026, 6, 15)
dates = [start_date + timedelta(days=i) for i in range(56)]

# Base values (normal ranges for a small e-commerce business)
base_revenue = 12000
base_orders = 300
base_conversion_rate = 0.035  # 3.5%
base_traffic = 8500
base_cost = 4000
base_refunds = 150

data = {
    "Date": dates,
    "Revenue": [],
    "Orders": [],
    "Conversion_Rate": [],
    "Traffic": [],
    "Cost": [],
    "Refunds": [],
}

for i in range(56):
    # Normal daily fluctuation
    revenue = base_revenue + np.random.normal(0, 800)
    orders = base_orders + np.random.normal(0, 20)
    conversion = base_conversion_rate + np.random.normal(0, 0.003)
    traffic = base_traffic + np.random.normal(0, 500)
    cost = base_cost + np.random.normal(0, 300)
    refunds = base_refunds + np.random.normal(0, 20)

    # === INJECT ANOMALIES in the last 3 days ===
    if i == 53:  # Day 54: Revenue drops hard
        revenue = base_revenue * 0.55
        orders = base_orders * 0.6

    if i == 54:  # Day 55: Refunds spike
        refunds = base_refunds * 3.5

    if i == 55:  # Day 56 (latest): Traffic crashes, conversion spikes
        traffic = base_traffic * 0.4
        conversion = base_conversion_rate * 1.8

    # Ensure no negative values
    data["Revenue"].append(round(max(revenue, 0), 2))
    data["Orders"].append(int(max(orders, 0)))
    data["Conversion_Rate"].append(round(max(conversion, 0), 4))
    data["Traffic"].append(int(max(traffic, 0)))
    data["Cost"].append(round(max(cost, 0), 2))
    data["Refunds"].append(round(max(refunds, 0), 2))

df = pd.DataFrame(data)

# Save to Excel
output_path = "business_data.xlsx"
df.to_excel(output_path, index=False, sheet_name="Daily_Metrics")

print(f"Sample data created: {output_path}")
print(f"Shape: {df.shape}")
print(f"\nFirst 5 rows:")
print(df.head())
print(f"\nLast 5 rows (anomalies live here):")
print(df.tail())
