"""
POST /story/{session_id}
PATCH /story/{session_id}/reset

POST receives the user's answers, stores them in the session, then streams
the generated story back as Server-Sent Events.

PATCH /reset clears story_complete so the story can be regenerated.

SSE event shapes (each line: "data: <json>\n\n"):
  {"type": "chunk", "content": "...token..."}
  {"type": "done",  "content": ""}
  {"type": "error", "content": "...message..."}
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from models.api_schemas import StoryRequest
from models.session import Answer
from services.story_service import stream_story
from session_store import store

router = APIRouter()

ANSWER_MAX_CHARS = 2000


@router.post("/story/{session_id}")
async def generate_story(session_id: str, body: StoryRequest):
    # Case 8: session not found or expired
    session = store.get(session_id)
    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session expired. Please upload your photo again.",
        )

    # Case 9: story already generated
    if session.story_complete:
        raise HTTPException(
            status_code=409,
            detail="Story already generated for this session.",
        )

    # Validate that every answer references a real question
    valid_ids = {q.id for q in session.questions}
    for answer in body.answers:
        if answer.question_id not in valid_ids:
            raise HTTPException(
                status_code=422,
                detail=f"answer.question_id={answer.question_id} does not match any question.",
            )

    # Cases 6 + 7: trim to max chars and strip whitespace
    cleaned = [
        Answer(
            question_id=a.question_id,
            text=a.text.strip()[:ANSWER_MAX_CHARS],
        )
        for a in body.answers
    ]

    # Case 5: require at least one non-empty answer
    if not any(a.text for a in cleaned):
        raise HTTPException(
            status_code=422,
            detail="Please answer at least one question before generating your story.",
        )

    # Case 15: total answer length too short
    total_chars = sum(len(a.text) for a in cleaned)
    if total_chars < 50:
        raise HTTPException(
            status_code=422,
            detail="Please share a bit more — your answers are too short to create a meaningful story",
        )

    # Case 16: junk input (digits-only or single repeated character)
    import re

    def _is_junk(text: str) -> bool:
        return bool(re.fullmatch(r"\d+", text)) or (len(set(text)) == 1 and len(text) > 0)

    junk_count = sum(1 for a in cleaned if a.text and _is_junk(a.text))
    if junk_count > 2:
        raise HTTPException(
            status_code=422,
            detail="Please describe your memories in words so we can craft your story",
        )

    # Persist answers into session
    store.set_answers(session_id, cleaned)

    async def event_stream():
        async for chunk in stream_story(session):
            yield chunk
        store.mark_complete(session_id)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # disable Nginx buffering if behind a proxy
        },
    )


@router.patch("/story/{session_id}/reset")
async def reset_story(session_id: str):
    session = store.get(session_id)
    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session expired. Please upload your photo again.",
        )
    store.reset_complete(session_id)
    return {"ok": True}
