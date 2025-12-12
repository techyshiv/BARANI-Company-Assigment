# LoRaWAN Kafka Assignment

This project implements a minimal Kafka producer and consumer in Python for the provided LoRaWAN example messages.

## What's included

- `docker-compose.yml` — starts Zookeeper, Kafka broker, and Kafka UI (reachable at http://localhost:8080)
- `app/producer.py` — reads the provided JSON file and publishes each message to topic `lorawan_uplinks`
- `app/consumer.py` — consumes messages from `lorawan_uplinks`, deserializes, and passes to the business logic
- `app/business.py` — per-device in-memory state manager and anomaly detection (counter reset + missing frames)
- `tests/test_business.py` — unit tests for the business logic (run with `pytest`)
- `requirements.txt` — Python dependencies
- Sample messages file (you provided): `/mnt/data/lorawan-example-messages.json` (do not duplicate)

## Quick start

1. Start Kafka environment:

```bash
docker-compose up -d
```

Wait a few seconds for Kafka to be ready. Kafka UI will be at http://localhost:8080 (cluster name: local).

2. Create topic (optional)

The producer will attempt to publish to `lorawan_uplinks`. If your Kafka auto-creates topics it's fine. Otherwise create the topic manually:

```bash
docker exec -it $(docker ps --filter "ancestor=confluentinc/cp-kafka" -q) kafka-topics --create --topic lorawan_uplinks --bootstrap-server kafka:9092 --partitions 1 --replication-factor 1
```

3. Install Python dependencies (recommended in a virtualenv)

```bash
pip install -r requirements.txt
```

4. Run the producer

```bash
python3 -m app.producer lorawan-example-messages.json
```

This will publish each JSON object to `lorawan_uplinks` as an individual message.

5. Run the consumer (in another terminal)

```bash
python3 -m app.consumer
```

The consumer will print per-device summaries and anomaly status lines like:

```
device_id=2402lw105 total=15 last_f_cnt=343 status=OK
device_id=2308lw028 total=23 last_f_cnt=79 status=MISSING_FRAMES
```

## Configuration

- Topic name is `lorawan_uplinks` (change in code if needed).
- Missing frames threshold default is `10` (configurable in `app/business.py` or by creating an instance with a different threshold).

## Tests

Run:

```bash
pytest -q
```

## Notes & assumptions

- The producer expects the input file to be a JSON array or newline-separated JSON objects. The included sample file you uploaded is used as-is.
- Business logic is kept separate from Kafka I/O (see `app/business.py`) for easier testing.
- The project uses `kafka-python` for simplicity (synchronous).