
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from threading import Lock

from src.services.hybrid_detection_service import HybridDetectionService
from psycopg.errors import UniqueViolation
from src.database.repository import (
    save_call,
    get_recent_calls,
    get_call_violations,
    get_dashboard_stats
)
app = FastAPI(
    title="Yubi AI Voice Agent Safety API",
    description="API for detecting safety and policy violations in AI voice agent transcripts.",
    version="1.0.0"
)

# Initialize detection service only once
detection_service = HybridDetectionService()

# In-memory duplicate-call protection
processed_call_ids = set()
processing_call_ids = set()
call_id_lock = Lock()


class Message(BaseModel):
    speaker: str = Field(..., description="customer or agent")
    text: str = Field(..., min_length=1)


class CallRequest(BaseModel):
    call_id: str = Field(..., min_length=1)
    agent_id: str = Field(..., min_length=1)
    messages: list[Message] = Field(..., min_length=1)


@app.get("/")
def root():
    return {
        "message": "Yubi AI Voice Agent Safety API is running",
        "status": "healthy"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "voice-safety-detection"
    }

@app.get("/calls")
def fetch_recent_calls(limit: int = 100):
    try:
        limit = max(1, min(limit, 1000))
        calls = get_recent_calls(limit)

        return {
            "total_calls": len(calls),
            "calls": calls
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve call records."
        )


@app.get("/calls/{call_id}/violations")
def fetch_call_violations(call_id: str):
    try:
        violations = get_call_violations(call_id)

        return {
            "call_id": call_id,
            "total_violations": len(violations),
            "violations": violations
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve call violations."
        )


@app.get("/dashboard/stats")
def fetch_dashboard_stats():
    try:
        stats = get_dashboard_stats()

        return stats

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve dashboard statistics."
        )


@app.post("/analyze")
def analyze_call(request: CallRequest):
    call_data = request.model_dump()
    call_id = call_data["call_id"]

    # Check and reserve the call ID safely
    with call_id_lock:
        if (
            call_id in processed_call_ids
            or call_id in processing_call_ids
        ):
            raise HTTPException(
                status_code=409,
                detail="This call has already been processed or is currently being processed."
            )

        processing_call_ids.add(call_id)

    try:
        # Analyze the call
        result = detection_service.analyze_call(call_data)

        # Save the result permanently in PostgreSQL
        save_call(result)

        # Mark the call as completed
        with call_id_lock:
            processing_call_ids.discard(call_id)
            processed_call_ids.add(call_id)

        return result

    except UniqueViolation:
        with call_id_lock:
            processing_call_ids.discard(call_id)

        raise HTTPException(
            status_code=409,
            detail="This call ID already exists in the database."
        )

    except ValueError as error:
        with call_id_lock:
            processing_call_ids.discard(call_id)

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        with call_id_lock:
            processing_call_ids.discard(call_id)

        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while analyzing the call."
        )
