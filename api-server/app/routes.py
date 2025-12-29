import logging
from typing import Optional, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from shared.db import SessionLocal
from shared.models import RequestStatus
from shared.kafka_producer import send_message

log = logging.getLogger("api")
router = APIRouter()

class UserRequest(BaseModel):
    text: str
    num_questions: int = 5  # number of trivia questions to generate


class RequestResponse(BaseModel):
    request_id: int


class ResultResponse(BaseModel):
    status: Literal["in_progress", "done"]
    result: Optional[str] = None  # JSON string of the quiz


@router.post("/generate_quiz", response_model=RequestResponse)
def create_trivia_request(request: UserRequest):
    """
    Create a new trivia generation request.

    - Stores a request record in the database with status 'in_progress'.
    - Sends a message to Kafka so the worker can process the request.
    """
    with SessionLocal() as db:
        db_request = RequestStatus(status="in_progress", result=None)
        db.add(db_request)
        db.commit()
        db.refresh(db_request)

        send_message(
            "user_requests",
            {
                "request_id": db_request.id,
                "text": request.text,
                "num_questions": request.num_questions,
            },
        )

        log.info(f"Created trivia request {db_request.id}")
        return RequestResponse(request_id=db_request.id)


@router.get("/result/{request_id}", response_model=ResultResponse)
def get_request_result(request_id: int):
    """
    Get the status and result of a trivia generation request.

    - If status is 'in_progress': returns status only.
    - If status is 'done': returns the quiz JSON string in 'result'.
    """
    with SessionLocal() as db:
        db_request = (
            db.query(RequestStatus)
            .filter(RequestStatus.id == request_id)
            .first()
        )

        if not db_request:
            raise HTTPException(status_code=404, detail="Request not found")

        if db_request.status == "done":
            result = db_request.result
            # Optional: delete the record after it has been read
            # db.delete(db_request)
            # db.commit()
            return ResultResponse(status="done", result=result)

        return ResultResponse(status="in_progress")
