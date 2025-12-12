import json
import logging
from confluent_kafka import Consumer, KafkaException
from app.business import DeviceStateManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOPIC = "lorawan_uplinks"

def main():
    # Confluent Kafka configuration
    config = {
        "bootstrap.servers": "localhost:9092",
        "group.id": "lorawan-consumer-group",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": True
    }

    consumer = Consumer(config)
    consumer.subscribe([TOPIC])

    manager = DeviceStateManager(missing_frames_threshold=10)
    logger.info("Consumer started, listening to %s", TOPIC)

    try:
        while True:
            msg = consumer.poll(1.0)

            if msg is None:
                continue
            if msg.error():
                raise KafkaException(msg.error())

            # Deserialize JSON payload
            data = json.loads(msg.value().decode("utf-8"))
            summary = manager.process_message(data)

            print(
                f"device_id={summary['device_id']} "
                f"total={summary['total_messages_received']} "
                f"last_f_cnt={summary['last_f_cnt']} "
                f"status={summary['status']}"
            )

    except KeyboardInterrupt:
        logger.info("Shutting down consumer...")
    finally:
        consumer.close()


if __name__ == "__main__":
    main()