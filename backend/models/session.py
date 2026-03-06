"""
Internal domain models — the shape of data held in the session store.
Not exposed directly in API responses; api_schemas.py handles that.
"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class Question(BaseModel):
    id: int
    text: str


class Answer(BaseModel):
    question_id: int
    text: str


class SessionObject(BaseModel):
    session_id: str

    # Timestamps
    created_at: float  # time.time() — used for TTL eviction

    # Image data (resized to ≤1024px before storage)
    image_b64: str       # base64-encoded JPEG/PNG
    image_summary: str   # GPT-4o's textual description of the photo

    # Conversation state
    questions: list[Question]
    answers: Optional[list[Answer]] = None  # None until the story step

    # Lifecycle flag
    story_complete: bool = False
