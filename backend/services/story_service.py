"""
story_service.py

Streams a cohesive personal story from GPT-4o based on:
  - The image summary produced by vision_service
  - The user's answers to the memory questions

Yields SSE-formatted strings that the story router forwards directly
to the client as a StreamingResponse.
"""

from __future__ import annotations

import asyncio
import json

from openai import AsyncOpenAI, RateLimitError, APIError

from config import settings
from models.session import SessionObject

_client = AsyncOpenAI(api_key=settings.openai_api_key)

_SYSTEM_PROMPT = """\
Ты — талантливый рассказчик, который превращает личные воспоминания в живые, \
трогательные истории. Тебе будет дано описание фотографии и ответы человека \
на вопросы о воспоминаниях, связанных с этим снимком.

Твоя задача — сплести эти ответы в единую цельную историю, написанную \
от первого лица, как будто сам человек её рассказывает. История должна:

- Быть тёплой, личной и эмоционально живой
- Точно передавать детали и чувства, которыми поделился человек
- Течь естественно — не как список ответов, склеенных вместе
- Быть длиной 150–250 слов
- Завершаться размышлением или значимой нотой

Не придумывай фактов, о которых человек не упоминал. Избегай банальных клише. \
Пиши так, будто разговариваешь с близким другом. История должна быть на русском языке.
"""


def _build_user_prompt(session: SessionObject) -> str:
    lines = [
        f"Описание фотографии: {session.image_summary}",
        "",
        "Ответы человека на вопросы о воспоминаниях:",
    ]
    q_by_id = {q.id: q.text for q in session.questions}
    for answer in (session.answers or []):
        question_text = q_by_id.get(answer.question_id, f"Вопрос {answer.question_id}")
        lines.append(f"В: {question_text}")
        lines.append(f"О: {answer.text}")
        lines.append("")
    lines.append("Пожалуйста, напиши личную историю воспоминания.")
    return "\n".join(lines)


def _sse(type_: str, content: str) -> str:
    """Format a single SSE data line."""
    payload = json.dumps({"type": type_, "content": content})
    return f"data: {payload}\n\n"


async def stream_story(session: SessionObject):
    """
    Async generator that yields SSE strings.

    Usage in a FastAPI router:
        return StreamingResponse(stream_story(session), media_type="text/event-stream")
    """
    _kwargs = dict(
        model="gpt-4o",
        max_tokens=512,
        stream=True,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt(session)},
        ],
    )

    try:
        try:
            stream = await _client.chat.completions.create(**_kwargs)
        except RateLimitError:
            # Case 10: retry once after 2 seconds
            await asyncio.sleep(2)
            try:
                stream = await _client.chat.completions.create(**_kwargs)
            except RateLimitError:
                yield _sse("error", "AI service is busy, please try again in a moment")
                return
        except APIError:
            # Case 11: other OpenAI API error
            yield _sse("error", "AI service unavailable, please try again")
            return

        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield _sse("chunk", delta)

        yield _sse("done", "")

    except asyncio.CancelledError:
        # Case 12: client disconnected mid-stream — let it propagate silently
        raise
    except Exception as exc:
        yield _sse("error", str(exc))
