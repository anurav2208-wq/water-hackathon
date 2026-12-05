import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="WaterWise AI",
    page_icon="💧",
    layout="wide"
)

# Custom dashboard styling

st.markdown("""
<style>

.stApp {
    background-color: #0E1117;
    color: #E5E7EB;
}

[data-testid="stMetric"] {
    background-color: #1C2331;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #293548;
}

h1 {
    color: #38D9A9;
}

h2, h3 {
    color: #D1FAE5;
}

</style>
""", unsafe_allow_html=True)

# Load data
df = pd.read_csv("water_usage.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Calculate detection values
df["hour"] = df["timestamp"].dt.hour

hourly_median = df.groupby("hour")["water_usage_liters"].median()

def calculate_mad(values):
    median = values.median()
    return (values - median).abs().median()

hourly_mad = df.groupby("hour")["water_usage_liters"].apply(calculate_mad)

df["baseline"] = df["hour"].map(hourly_median)
df["mad"] = df["hour"].map(hourly_mad)
df["robust_std"] = 1.4826 * df["mad"]

statistical_threshold = df["baseline"] + 3 * df["robust_std"]
relative_threshold = df["baseline"] * 2.0

df["threshold"] = pd.concat(
    [statistical_threshold, relative_threshold], axis=1
).max(axis=1)

df["anomaly"] = df["water_usage_liters"] > df["threshold"]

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


df[["explanation", "recommendation"]] = df.apply(
    lambda row: explain_anomaly(row) if row["anomaly"]
    else pd.Series(["Normal consumption", "No action required"]),
    axis=1
)

# Dashboard heading
st.title("💧 WaterWise AI")
st.subheader("Smart Water Usage & Anomaly Monitoring")
st.caption("Monitoring simulated water meter readings")

# Sidebar

st.sidebar.title("💧 WaterWise AI")

st.sidebar.write("### Monitoring System")

st.sidebar.info(
    "WaterWise AI analyses water consumption "
    "and identifies unusual usage patterns."
)

st.sidebar.write("### Detection Method")

st.sidebar.write(
    "Hourly median baseline + "
    "Median Absolute Deviation (MAD)"
)

st.sidebar.write("### Data Source")

st.sidebar.caption(
    f"Simulated water meter readings ({len(df)} hourly records)"
)

# Date range filter

st.sidebar.write("### 📅 Filter Data")

start_date = st.sidebar.date_input(
    "Start Date",
    df["timestamp"].min().date()
)

end_date = st.sidebar.date_input(
    "End Date",
    df["timestamp"].max().date()
)

filtered_df = df[
    (df["timestamp"].dt.date >= start_date) &
    (df["timestamp"].dt.date <= end_date)
]

if filtered_df.empty:
    st.warning("No readings available for this date range.")
    st.stop()

# Calculate metrics
total_usage = filtered_df["water_usage_liters"].sum()
average_usage = filtered_df["water_usage_liters"].mean()
anomaly_count = int(filtered_df["anomaly"].sum())

# Display metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Water Used", f"{total_usage:.1f} L")
col2.metric("Average Hourly Usage", f"{average_usage:.1f} L")
col3.metric("Unusual Readings", anomaly_count)
col4.metric(
    "Monitoring Status",
    "Attention Required" if anomaly_count > 0 else "Normal"
)

st.divider()

# Water usage graph
st.write("## 📊 Water Consumption Analysis")

fig = px.line(
    filtered_df,
    x="timestamp",
    y="water_usage_liters",
    title="Hourly Water Consumption",
    labels={
        "timestamp": "Time",
        "water_usage_liters": "Water Usage (Litres)"
    }
)

# Add anomaly markers
anomalies = filtered_df[filtered_df["anomaly"]]

fig.add_scatter(
    x=anomalies["timestamp"],
    y=anomalies["water_usage_liters"],
    mode="markers",
    name="Unusual Consumption",
    marker=dict(
        color="red",
        size=12,
        symbol="x"
    )
)

fig.update_layout(
    template="plotly_dark",
    hovermode="x unified"
)

st.plotly_chart(fig, width="stretch")

# Daily Water Consumption Analytics

st.divider()

st.write("## 📅 Daily Consumption Analytics")

# Calculate total consumption for each day

daily_usage = (
    filtered_df
    .groupby(filtered_df["timestamp"].dt.date)["water_usage_liters"]
    .sum()
    .reset_index()
)

daily_usage.columns = ["date", "total_usage"]

# Calculate daily statistics

average_daily = daily_usage["total_usage"].mean()

highest_day = daily_usage.loc[
    daily_usage["total_usage"].idxmax()
]

# Display daily metrics

col1, col2 = st.columns(2)

col1.metric(
    "Average Daily Consumption",
    f"{average_daily:.2f} L"
)

col2.metric(
    "Highest Daily Consumption",
    f"{highest_day['total_usage']:.2f} L"
)

# Daily consumption chart

fig_daily = px.bar(
    daily_usage,
    x="date",
    y="total_usage",
    title="Daily Water Consumption",
    labels={
        "date": "Date",
        "total_usage": "Total Water Usage (Litres)"
    }
)

fig_daily.update_layout(
    template="plotly_dark",
    xaxis_title="Date",
    yaxis_title="Water Usage (Litres)"
)

st.plotly_chart(fig_daily, width="stretch")
# Peak Hour Analysis

st.divider()

st.write("## ⏰ Peak Hour Analysis")

# Calculate average consumption for each hour

hourly_usage = (
    filtered_df
    .groupby(filtered_df["timestamp"].dt.hour)["water_usage_liters"]
    .mean()
    .reset_index()
)

hourly_usage.columns = ["hour", "average_usage"]

# Identify peak consumption hour

peak_hour = hourly_usage.loc[
    hourly_usage["average_usage"].idxmax()
]

# Display peak hour metric

st.metric(
    "Peak Consumption Hour",
    f"{int(peak_hour['hour']):02d}:00",
    f"{peak_hour['average_usage']:.2f} L/hour"
)

# Display hourly consumption chart

fig_hourly = px.bar(
    hourly_usage,
    x="hour",
    y="average_usage",
    title="Average Water Consumption by Hour",
    labels={
        "hour": "Hour of the Day",
        "average_usage": "Average Water Usage (Litres)"
    }
)

fig_hourly.update_layout(
    template="plotly_dark",
    xaxis=dict(
        tickmode="linear",
        dtick=1
    )
)

st.plotly_chart(fig_hourly, width="stretch")


# Water Conservation Insights

st.divider()
st.write("## 🌱 Water Conservation Insights")

total_usage = filtered_df["water_usage_liters"].sum()
average_daily_usage = daily_usage["total_usage"].mean()

st.write(
    f"Total water consumed during the selected period: "
    f"**{total_usage:.2f} Litres**"
)

st.write(
    f"Average daily consumption: "
    f"**{average_daily_usage:.2f} Litres**"
)

if not anomalies.empty:
    st.warning(
        f"WaterWise AI detected {len(anomalies)} unusual "
        "consumption readings. Investigate these readings "
        "to identify possible wastage."
    )
else:
    st.success(
        "No unusual consumption readings were detected "
        "during this period."
    )

if average_daily_usage > 200:
    st.info(
        "Consider reviewing daily water usage and checking "
        "for opportunities to reduce unnecessary consumption."
    )
else:
    st.info(
        "Daily consumption is within the prototype's "
        "configured reference level."
    )
# Display data
st.write("### Water Usage Dataset")
st.dataframe(filtered_df.head(10), width="stretch")

# Anomaly Alert System

st.divider()

st.write("## 🚨 Unusual Consumption Alerts")

anomalies = filtered_df[filtered_df["anomaly"]]
st.subheader("🔍 Smart Anomaly Explanations")

if not anomalies.empty:

    for _, row in anomalies.iterrows():

        with st.expander(
            f"⚠️ {row['timestamp']} — {row['water_usage_liters']:.2f} Litres"
        ):

            st.write("**Why was this flagged?**")
            st.write(row["explanation"])

            st.write("**Recommended action:**")
            st.info(row["recommendation"])

            st.write(
                f"Typical usage: {row['baseline']:.2f} Litres"
            )

else:
    st.success("No unusual consumption detected in this period.")

# WaterWise AI Insights

st.divider()

st.write("## 🧠 WaterWise AI Insights")

if anomaly_count > 0:

    st.write(
        f"Our system identified {anomaly_count} unusual consumption readings "
        "in the monitored dataset."
    )

    highest_usage = anomalies["water_usage_liters"].max()

    st.write(
        f"### Highest unusual reading: {highest_usage:.1f} litres/hour"
    )

    st.write("### Possible explanations")

    st.markdown("""
    - A tap or water outlet may have been left running.
    - Multiple water-consuming activities may have occurred simultaneously.
    - A possible plumbing leak may require inspection.
    """)

    st.write("### 💡 Water Conservation Recommendations")

    st.markdown("""
    1. Check taps and plumbing connections for unexpected water flow.
    2. Monitor consumption during hours with repeated unusual readings.
    3. Avoid leaving taps running when they are not needed.
    4. Investigate sudden increases in water usage promptly.
    """)

else:

    st.success("Your water consumption patterns appear normal.")

    st.write("Continue monitoring your water usage to identify future changes.")

# Download Anomaly Report

st.divider()

st.write("## 📥 Download Report")

if not anomalies.empty:

    report = anomalies[[
        "timestamp",
        "water_usage_liters",
        "baseline",
        "threshold"
    ]].copy()

    report.columns = [
        "Timestamp",
        "Recorded Usage (L/hr)",
        "Normal Baseline (L/hr)",
        "Alert Threshold (L/hr)"
    ]

    csv_report = report.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Anomaly Report",
        data=csv_report,
        file_name="WaterWise_Anomaly_Report.csv",
        mime="text/csv"
    )

else:
    st.info("No unusual readings available for this period.")

    # WATER WASTE SCORE

st.divider()
st.write("## 💧 Water Waste Score")

# Factor 1: Anomaly frequency
total_readings = len(filtered_df)

if total_readings > 0:
    anomaly_frequency = (
        len(anomalies) / total_readings
    ) * 100
else:
    anomaly_frequency = 0

frequency_score = min(
    100,
    anomaly_frequency * 10
)

# Factor 2: Excess consumption
filtered_df["excess_usage"] = (
    filtered_df["water_usage_liters"]
    - filtered_df["baseline"]
).clip(lower=0)

total_excess = filtered_df["excess_usage"].sum()
total_consumption = filtered_df["water_usage_liters"].sum()

if total_consumption > 0:
    excess_score = min(
        100,
        (total_excess / total_consumption) * 100 * 5
    )
else:
    excess_score = 0

# Factor 3: Persistence
anomaly_count = len(anomalies)

if total_readings > 0:
    persistence_score = min(
        100,
        (anomaly_count / total_readings) * 100 * 20
    )
else:
    persistence_score = 0

# Calculate final score
water_waste_score = (
    0.40 * frequency_score
    + 0.35 * excess_score
    + 0.25 * persistence_score
)

# Display score
st.metric(
    "Water Waste Score",
    f"{water_waste_score:.1f}/100"
)

if water_waste_score < 25:
    st.success("Low unusual consumption risk")

elif water_waste_score < 50:
    st.info("Moderate unusual consumption risk")

elif water_waste_score < 75:
    st.warning("High unusual consumption risk")

else:
    st.error("Very high unusual consumption risk")

# Display individual factors
col1, col2, col3 = st.columns(3)

col1.metric("Anomaly Frequency", f"{frequency_score:.1f}/100")
col2.metric("Excess Usage", f"{excess_score:.1f}/100")
col3.metric("Persistence", f"{persistence_score:.1f}/100")