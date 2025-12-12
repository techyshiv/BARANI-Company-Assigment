import sys
import json
import logging
from confluent_kafka import Producer, KafkaException

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOPIC = "lorawan_uplinks"
BOOTSTRAP = "localhost:9092"


def load_messages(path):
    """Load messages from a JSON file. Supports either a JSON array or newline-separated objects."""
    with open(path, "r") as f:
        text = f.read().strip()
        try:
            data = json.loads(text)
            if isinstance(data, dict):
                return [data]  # Wrap single message
            return data
        except json.JSONDecodeError:
            messages = []
            for line in text.splitlines():
                line = line.strip().rstrip(',')
                if not line:
                    continue
                try:
                    messages.append(json.loads(line))
                except json.JSONDecodeError:
                    logger.warning("Skipping invalid JSON line")
            return messages


def delivery_report(err, msg):
    """Delivery callback: triggered when a message is delivered or fails."""
    if err is not None:
        logger.error(f"Message delivery failed: {err}")
    else:
        logger.info(f"Message delivered to {msg.topic()} [{msg.partition()}]")


def main(path):
    messages = load_messages(path)

    producer_config = {
        "bootstrap.servers": BOOTSTRAP
    }
    producer = Producer(producer_config)

    logger.info("Publishing %d messages to topic %s", len(messages), TOPIC)

    for msg in messages:
        try:
            producer.produce(
                TOPIC,
                value=json.dumps(msg).encode("utf-8"),
                callback=delivery_report
            )
            producer.poll(0)  # Trigger delivery callbacks
        except KafkaException as exc:
            logger.exception(f"Failed to send message: {exc}")

    producer.flush()
    logger.info("All messages sent!")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m app.producer <path-to-json>")
        sys.exit(1)
    main(sys.argv[1])
