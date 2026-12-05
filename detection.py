
import pandas as pd

# Load water usage data
df = pd.read_csv("water_usage.csv")

# Convert timestamp into datetime format
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Extract hour from timestamp
df["hour"] = df["timestamp"].dt.hour

# Calculate median consumption for each hour
hourly_median = (
    df.groupby("hour")["water_usage_liters"].median()
)

# Calculate Median Absolute Deviation (MAD)
def calculate_mad(values):
    median = values.median()
    return (values - median).abs().median()

hourly_mad = (
    df.groupby("hour")["water_usage_liters"]
    .apply(calculate_mad)
)

# Attach median and MAD to each reading
df["baseline"] = df["hour"].map(hourly_median)
df["mad"] = df["hour"].map(hourly_mad)

# Convert MAD into a robust estimate of standard deviation
df["robust_std"] = 1.4826 * df["mad"]

# Calculate anomaly threshold
df["threshold"] = (
    df["baseline"] +
    3 * df["robust_std"]
).combine(
    df["baseline"] * 2.0,
    max
)

# Detect unusually high consumption
df["anomaly"] = (
    df["water_usage_liters"] > df["threshold"]
)
# Smart anomaly explanation engine

def explain_anomaly(row):

    usage = row["water_usage_liters"]
    baseline = row["baseline"]

    ratio = usage / baseline

    if ratio >= 5:
        explanation = "Extremely high consumption compared to normal usage."
        recommendation = "Inspect water fixtures and check for continuous usage."

    elif ratio >= 3:
        explanation = "Significantly higher consumption than expected."
        recommendation = "Investigate possible unexpected water usage."

    else:
        explanation = "Consumption is moderately higher than expected."
        recommendation = "Monitor the next few readings for unusual patterns."

    return pd.Series([explanation, recommendation])


# Apply explanations only to detected anomalies

df[["explanation", "recommendation"]] = df.apply(
    lambda row: explain_anomaly(row) if row["anomaly"]
    else pd.Series(["Normal consumption", "No action required"]),
    axis=1
)

# Display results
anomalies = df[df["anomaly"]]

print("WATERWISE AI - IMPROVED DETECTION")
print("--------------------------------")

print("Total readings:", len(df))
print("Unusual readings detected:", len(anomalies))

print("\nDetected unusual readings:")

print(anomalies[[
    "timestamp",
    "water_usage_liters",
    "baseline",
    "threshold",
    "explanation",
    "recommendation"
]].to_string(index=False))

# Check our deliberately inserted spikes
print("\nINJECTED SPIKE CHECK")

for index in [35, 180, 350,500,650]:
    print("\nReading index:", index)
    print("Timestamp:", df.loc[index, "timestamp"])
    print("Usage:", df.loc[index, "water_usage_liters"])
    print("Threshold:", df.loc[index, "threshold"])
    print("Detected:", df.loc[index, "anomaly"])
