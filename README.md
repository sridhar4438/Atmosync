# AtmoSync: Micro-Climate Arbitrage Analytics

Infotact Solutions internship project (Data Analytics).

## Overview
Detects how hyper-local conditions inside shipping containers (temperature, humidity, vibration) degrade perishable goods, and calculates "Spoilage Arbitrage" so a trader can reroute shipments to a closer market.

## Architecture
Python IoT simulator -> Apache Kafka -> Snowflake (raw) -> dbt (staging and marts) -> Apache Superset

## Project structure
- `sensor_simulator.py`: generates container telemetry and reference data
- `kafka_producer.py`: streams readings to Kafka
- `kafka_to_snowflake.py`: loads Kafka messages into Snowflake
- `docker-compose.yml`: Kafka
- `superset/`: Superset Docker setup
- `dbt_atmosync/`: dbt project (seeds, models, tests)

## Setup
Credentials are read from environment variables (`SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, `DBT_PASSWORD`). No passwords are stored in the repo.

## Status
- Week 1: ingestion and Superset setup complete
- Week 2: dbt models and first dashboards complete
- Week 3: spoilage and arbitrage models complete (`spoilage_by_reading`, `container_arbitrage`), with configurable assumptions
- Week 4: pipeline automation (`run_pipeline.py`), email/Slack alerting (`alert_arbitrage.py`) and Snowflake clustering complete; final documentation and presentation prepared