"""
Pydantic schemas for API request and response bodies.

These are the shapes the frontend sees — kept separate from internal
SessionObject so the two can evolve independently.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


# --------------------------------------------------------------------------- #
# Shared sub-types
# --------------------------------------------------------------------------- #

class QuestionOut(BaseModel):
    id: int
    text: str


class AnswerIn(BaseModel):
    question_id: int
    text: str = Field(..., min_length=1)


# --------------------------------------------------------------------------- #
# POST /upload
# --------------------------------------------------------------------------- #

class UploadResponse(BaseModel):
    session_id: str
    questions: list[QuestionOut]


# --------------------------------------------------------------------------- #
# GET /questions/{session_id}
# --------------------------------------------------------------------------- #

class QuestionsResponse(BaseModel):
    session_id: str
    questions: list[QuestionOut]


# --------------------------------------------------------------------------- #
# POST /story/{session_id}
# --------------------------------------------------------------------------- #

class StoryRequest(BaseModel):
    answers: list[AnswerIn] = Field(..., min_length=1)


# Story endpoint returns text/event-stream — no Pydantic response model.
# Each SSE event is a JSON string matching one of these shapes:
#
#   {"type": "chunk", "content": "...token..."}
#   {"type": "done",  "content": ""}
#   {"type": "error", "content": "...message..."}
#
# Defined here as a reference / for documentation purposes.

class SSEChunk(BaseModel):
    type: str   # "chunk" | "done" | "error"
    content: str
