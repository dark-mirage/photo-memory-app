"""
GET /questions/{session_id}

Returns the questions for an existing session.
Used by the frontend to restore state on page refresh.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from models.api_schemas import QuestionsResponse, QuestionOut
from session_store import store

router = APIRouter()


@router.get("/questions/{session_id}", response_model=QuestionsResponse)
async def get_questions(session_id: str):
    session = store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found or expired.")

    return QuestionsResponse(
        session_id=session.session_id,
        questions=[QuestionOut(id=q.id, text=q.text) for q in session.questions],
    )
