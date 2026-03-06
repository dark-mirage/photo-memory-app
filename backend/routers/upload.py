"""
POST /upload

Accepts a multipart image, validates it, resizes it via Pillow,
calls GPT-4o Vision, creates a session, and returns the session_id
plus the generated questions.
"""

from __future__ import annotations

import base64
import io

from fastapi import APIRouter, HTTPException, UploadFile
from openai import RateLimitError, APIError
from PIL import Image

from config import settings
from models.api_schemas import UploadResponse, QuestionOut
from services.vision_service import analyze_image
from session_store import store

router = APIRouter()

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


def _resize_and_encode(data: bytes, content_type: str) -> tuple[str, str]:
    """
    Resize image so its longest edge is ≤ max_image_px, then base64-encode.

    Returns (base64_string, mime_type).
    """
    img = Image.open(io.BytesIO(data))

    # Convert palette / RGBA → RGB for JPEG compatibility
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")

    max_px = settings.max_image_px
    w, h = img.size
    if max(w, h) > max_px:
        scale = max_px / max(w, h)
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)

    buf = io.BytesIO()
    # Always save as JPEG for consistent downstream handling
    img.save(buf, format="JPEG", quality=85)
    encoded = base64.b64encode(buf.getvalue()).decode()
    return encoded, "image/jpeg"


@router.post("/upload", response_model=UploadResponse)
async def upload_image(image: UploadFile):
    # Validate content type (case 1)
    if not image.content_type or image.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=422,
            detail="Only image files are supported (JPEG, PNG, WEBP)",
        )

    data = await image.read()

    # Validate size (case 2)
    if len(data) > settings.max_image_bytes:
        raise HTTPException(
            status_code=422,
            detail="File too large. Maximum size is 10MB",
        )

    # Resize + encode
    try:
        image_b64, mime_type = _resize_and_encode(data, image.content_type)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Could not process image: {exc}") from exc

    # Call GPT-4o Vision (cases 10, 11)
    try:
        summary, questions = await analyze_image(image_b64, mime_type)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RateLimitError:
        raise HTTPException(
            status_code=503,
            detail="AI service is busy, please try again in a moment",
        )
    except APIError:
        raise HTTPException(
            status_code=503,
            detail="AI service unavailable, please try again",
        )

    # Create session
    session = store.create(
        image_b64=image_b64,
        image_summary=summary,
        questions=questions,
    )

    return UploadResponse(
        session_id=session.session_id,
        questions=[QuestionOut(id=q.id, text=q.text) for q in session.questions],
    )
