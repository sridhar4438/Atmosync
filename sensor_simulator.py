import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)

# Known city coordinates (lat, lon)
CITIES = {
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai":    (19.0760, 72.8777),
    "Chennai":   (13.0827, 80.2707),
    "Hyderabad": (17.3850, 78.4867),
    "Pune":      (18.5204, 73.8567),
}

# Static container info: id, commodity, origin, destination
destinations = ["Mumbai", "Chennai", "Hyderabad", "Pune", "Mumbai",
                "Chennai", "Hyderabad", "Pune", "Mumbai", "Chennai"]
drifting_ids = {"CONT-003", "CONT-006", "CONT-008"}   # these will become at-risk

start_time = datetime.now()
container_rows = []
reading_rows = []

for i in range(1, 11):
    cid = f"CONT-{i:03d}"
    origin, dest = "Bengaluru", destinations[i - 1]
    container_rows.append({
        "container_id": cid,
        "commodity": "avocado",
        "origin": origin,
        "destination": dest,
        "departure_time": start_time,
    })

    o_lat, o_lon = CITIES[origin]
    d_lat, d_lon = CITIES[dest]
    temp = random.uniform(6, 9)

    for n in range(10):
        # temperature: drifting containers heat up, others stay stable
        if cid in drifting_ids:
            temp += random.uniform(1.0, 2.0)
        else:
            temp += random.uniform(-0.3, 0.3)

        # position moves gradually from origin toward destination
        progress = n / 9
        reading_rows.append({
            "container_id": cid,
            "timestamp": start_time + timedelta(hours=2 * n),
            "temperature_c": round(temp, 1),
            "humidity_pct": round(random.uniform(85, 95), 1),
            "vibration": round(random.uniform(0.1, 0.5), 2),
            "latitude": round(o_lat + (d_lat - o_lat) * progress, 4),
            "longitude": round(o_lon + (d_lon - o_lon) * progress, 4),
        })

pd.DataFrame(reading_rows).to_csv("sensor_readings.csv", index=False)
pd.DataFrame(container_rows).to_csv("containers.csv", index=False)

print(f"Generated {len(reading_rows)} sensor readings and {len(container_rows)} containers.")
print(pd.DataFrame(reading_rows).head())