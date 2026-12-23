import pandas as pd

df = pd.read_csv("cleaned_air_quality.csv")

# 10/03/2004 18.00.00 means 10 March 2004 at 18:00.
df["timestamp"] = pd.to_datetime(
    df["Date"].str.strip() + " " + df["Time"].str.strip(),
    format="%d/%m/%Y %H.%M.%S",
    errors="coerce",
)

invalid = df["timestamp"].isna()
if invalid.any():
    print(df.loc[invalid, ["Date", "Time"]].head())
    raise SystemExit(f"Found {invalid.sum()} invalid timestamps. No file written.")

df = df.sort_values("timestamp", kind="stable").reset_index(drop=True)
df.to_csv(
    "stream_readings.csv",
    index=False,
    date_format="%Y-%m-%dT%H:%M:%S",
)

print(f"Rows saved: {len(df):,}")
print(f"First reading: {df['timestamp'].iloc[0]}")
print(f"Last reading: {df['timestamp'].iloc[-1]}")
print(f"Chronological: {df['timestamp'].is_monotonic_increasing}")