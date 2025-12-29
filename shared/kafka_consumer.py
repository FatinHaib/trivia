import json
import os
from kafka import KafkaConsumer


def get_kafka_consumer(topic: str, group_id: str = "default_group"):
    bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")

    return KafkaConsumer(
        topic,
        bootstrap_servers=[bootstrap_servers],
        group_id=group_id,
        auto_offset_reset="earliest",  
        enable_auto_commit=True,
        value_deserializer=lambda x: json.loads(x.decode("utf-8")),
    )
