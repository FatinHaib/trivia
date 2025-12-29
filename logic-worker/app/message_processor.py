import logging

from shared.db import SessionLocal
from shared.models import RequestStatus
from ai_service import AIService

log = logging.getLogger("message_processor")


class MessageProcessor:
    def __init__(self):
        self.ai_service = AIService()

    def process_request(self, text: str, num_questions: int) -> str:
        """
        Use the AI service to generate a trivia quiz based on the given text.

        Returns:
            A JSON string representing the quiz.
        """
        log.info(f"Processing trivia request (questions={num_questions})")
        return self.ai_service.generate_quiz(text, num_questions=num_questions)

    def handle_message(self, message_data: dict):
        """
        Handle a single Kafka message.

        Expected message_data:
            {
                "request_id": int,
                "text": str,
                "num_questions": int
            }
        """
        try:
            request_id = message_data["request_id"]
            text = message_data["text"]
            num_questions = message_data.get("num_questions", 5)

            log.info(f"Received request {request_id}: {text[:60]}...")

            result = self.process_request(text, num_questions)

            with SessionLocal() as db:
                db_request = (
                    db.query(RequestStatus)
                    .filter(RequestStatus.id == request_id)
                    .first()
                )

                if db_request:
                    db_request.status = "done"
                    db_request.result = result
                    db.commit()
                    log.info(f"Completed request {request_id}")
                else:
                    log.warning(f"Request {request_id} not found in database")

        except Exception as e:
            log.error(f"Error handling message: {e}")
