
import pandas as pd
import numpy as np

# Generate 30 days of hourly timestamps
np.random.seed(42)

timestamps = pd.date_range(
    start="2026-12-01",
    periods=30 * 24,
    freq="h"
)

usage = []

# Generate simulated water consumption
for timestamp in timestamps:

    hour = timestamp.hour
    day = timestamp.dayofweek

    # Consumption based on time of day
    if 5 <= hour <= 10:
        base_usage = 12
    elif 10 < hour <= 17:
        base_usage = 5
    elif 17 < hour <= 22:
        base_usage = 10
    else:
        base_usage = 2

    # Slightly higher consumption on weekends
    weekend_factor = 1.10 if day >= 5 else 1.0

    # Add random variation
    consumption = (
        base_usage * weekend_factor
        + np.random.normal(0, 1)
    )

    usage.append(max(0.5, consumption))

# Create dataframe
df = pd.DataFrame({
    "timestamp": timestamps,
    "water_usage_liters": usage
})

# Insert five simulated unusual readings
anomaly_indices = [35, 180, 350, 500, 650]

df.loc[anomaly_indices, "water_usage_liters"] = 35

# Save dataset
df.to_csv("water_usage.csv", index=False)

print("WATERWISE AI - DATASET GENERATED")
print("--------------------------------")
print("Total readings:", len(df))
print("Duration: 30 days")
print("Unusual readings inserted:", len(anomaly_indices))
print("CSV file saved successfully!")
