import json, time, random
from kafka import KafkaProducer

TOTAL = 50000
producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    linger_ms=20,
    batch_size=65536,
)

start = time.time()
for i in range(TOTAL):
    producer.send("sensor-readings-load-test", value={
        "container_id": f"CONT-{(i % 10) + 1:03d}",
        "temperature_c": round(random.uniform(6, 15), 1),
        "humidity_pct": round(random.uniform(85, 95), 1),
        "vibration": round(random.uniform(0.1, 0.5), 2),
    })
producer.flush()

elapsed = time.time() - start
print(f"Sent {TOTAL} messages in {elapsed:.2f}s = {TOTAL / elapsed:,.0f} messages/second")