import pandas as pd

df = pd.read_csv("sensor_readings.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])

df = df.sort_values(["container_id", "timestamp"])
df.to_csv("sensor_readings_clean.csv", index=False)

print("Cleaned file saved: sensor_readings_clean.csv")
print("Timestamp type:", df["timestamp"].dtype)
print("Rows:", len(df))