import time
import json
import re
from kafka.errors import NoBrokersAvailable
from kafka import KafkaAdminClient

from shared.kafka_consumer import get_kafka_consumer
from shared.db import SessionLocal
from shared.models import RequestStatus
from ai_service import AIService


def wait_for_kafka():
    """Loop until Kafka is actually available."""
    while True:
        try:
            admin = KafkaAdminClient(bootstrap_servers="kafka:9092")
            print("Kafka is ready!")
            admin.close()
            return
        except Exception:
            print("Kafka not ready, retrying in 3 seconds...")
            time.sleep(3)


def main():
    print("Starting worker...")

    # ensure Kafka is ready before starting the consumer
    wait_for_kafka()

    consumer = get_kafka_consumer("user_requests", "logic-worker")
    ai = AIService()

    print("Worker connected to Kafka!")

    for msg in consumer:
        data = msg.value
        print("Received message:", data)

        request_id = data["request_id"]
        text = data["text"]

        db = SessionLocal()

        # Step 1 — fetch request row
        req = db.query(RequestStatus).filter(RequestStatus.id == request_id).first()

        # Step 2 — mark as processing
        req.status = "in_progress"
        db.commit()

        # Step 3 — generate quiz using AI
        raw = ai.generate_quiz(text)

        # remove markdown fences if exist
        clean = re.sub(r"^```json\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)

        quiz = json.loads(clean)

        req.status = "done"
        req.result = json.dumps(quiz)
        db.commit()

if __name__ == "__main__":
    main()
