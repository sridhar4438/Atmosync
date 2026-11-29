import os
import warnings

import snowflake.connector
from kafka import KafkaConsumer

warnings.filterwarnings("ignore", category=FutureWarning)

BATCH_SIZE = 50
TOPIC = "sensor-readings"

INSERT_SQL = """
INSERT INTO SENSOR_READINGS_RAW (KAFKA_KEY, KAFKA_PARTITION, KAFKA_OFFSET, PAYLOAD)
SELECT %s, %s, %s, PARSE_JSON(%s)
"""


def load_batch(cur, consumer, batch):
    for row in batch:
        cur.execute(INSERT_SQL, row)
    consumer.commit()


def main():
    conn = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        warehouse="ATMOSYNC_WH",
        database="ATMOSYNC",
        schema="RAW",
    )
    cur = conn.cursor()

    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers="localhost:9092",
        group_id="snowflake-loader",
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        consumer_timeout_ms=10000,
    )

    batch = []
    total = 0

    try:
        for msg in consumer:
            key = msg.key.decode("utf-8") if msg.key else None
            value = msg.value.decode("utf-8")
            batch.append((key, msg.partition, msg.offset, value))

            if len(batch) >= BATCH_SIZE:
                load_batch(cur, consumer, batch)
                total += len(batch)
                print(f"Loaded {total} rows so far")
                batch = []

        if batch:
            load_batch(cur, consumer, batch)
            total += len(batch)
            print(f"Loaded {total} rows so far")
    finally:
        cur.close()
        conn.close()
        consumer.close()

    print(f"Done. Loaded {total} rows into ATMOSYNC.RAW.SENSOR_READINGS_RAW")


if __name__ == "__main__":
    main()