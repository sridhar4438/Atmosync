import json
import time
import pandas as pd
from kafka import KafkaProducer

df = pd.read_csv("sensor_readings.csv")

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    key_serializer=lambda k: k.encode("utf-8"),
)

for row in df.to_dict(orient="records"):
    row["timestamp"] = str(row["timestamp"])
    producer.send("sensor-readings", key=row["container_id"], value=row)
    print(f"Sent {row['container_id']} at {row['timestamp']} - {row['temperature_c']}°C")
    time.sleep(0.2)

producer.flush()
producer.close()
print(f"Sent {len(df)} readings to Kafka topic 'sensor-readings'.")