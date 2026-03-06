"""
vision_service.py

Sends the uploaded image to GPT-4o Vision and returns:
  - image_summary: a concise textual description of the photo
  - questions: 3-5 emotional/memory-oriented questions about the image

The two pieces are returned from a single API call to minimise latency and cost.
GPT-4o is instructed to respond with structured JSON so parsing is reliable.
"""

from __future__ import annotations

import asyncio
import json
import time

from openai import AsyncOpenAI, RateLimitError

from config import settings
from models.session import Question

# Fallback questions used when the image yields no meaningful description (case 3)
_FALLBACK_QUESTIONS = [
    Question(id=1, text="Что происходило в вашей жизни в то время, когда была сделана эта фотография?"),
    Question(id=2, text="Кто был рядом с вами в этот момент, и что этот человек значил для вас?"),
    Question(id=3, text="Какой запах или звук первым приходит на ум, когда вы смотрите на это фото?"),
    Question(id=4, text="Если бы вы могли вернуться в этот день, что бы вы сказали или сделали иначе?"),
    Question(id=5, text="Что осталось за кадром — что камера не успела или не смогла поймать?"),
]

_client = AsyncOpenAI(api_key=settings.openai_api_key)

_SYSTEM_PROMPT = """\
Ты — опытный собиратель устной истории, который помогает людям извлекать воспоминания \
через фотографии. Получив снимок, ты должен:

1. Написать краткое фактическое описание того, что видишь (2–4 предложения). \
   Сосредоточься на людях, обстановке, предметах, настроении и эпохе, если это различимо.

2. Сгенерировать от 3 до 5 вопросов, которые раскрывают конкретное воспоминание, \
   скрытое в ЭТОМ снимке — а не в любом другом. Каждый вопрос должен опираться \
   на конкретную визуальную деталь, которую ты действительно видишь на фото \
   (лицо, предмет, место, жест, свет, задний план).

   Что делает вопрос работающим:
   - Он тянется к тому, что камера не могла запечатлеть: звук, запах, разговор, \
     фактура, температура воздуха, что происходило за пять минут до или после щелчка.
   - Он спрашивает об отношениях и невысказанном: о чём на самом деле думал \
     человек на фото, что осталось несказанным, что значили друг для друга \
     два человека в кадре.
   - Он открывает дверь, о которой человек не подозревал: «Я замечаю X — \
     что тогда происходило?»
   - Он достаточно конкретен, чтобы ответить на него мог только тот, кто там был.

   Чего избегать — никогда не задавай такие вопросы:
   - Банальные открывашки: «Что ты чувствовал?», «О чём ты думал?», \
     «Какое твоё любимое воспоминание об этом дне?»
   - Вопросы, на которые может ответить любой, кто видит фото: «Кто эти люди?», \
     «Где это снято?»
   - Психологические клише: «Как этот момент повлиял на тебя?», \
     «Какие эмоции у тебя возникают?»
   - Расплывчатые приглашения: «Расскажи об этом дне.», \
     «Что для тебя значит эта фотография?»

   Задавай каждый вопрос так, будто ты сидишь напротив человека, \
   мягко и с любопытством потягивая за нить, которую заметил на снимке.
   Вопросы пиши на русском языке.

Отвечай ТОЛЬКО валидным JSON строго в таком виде (без markdown-обёрток, без лишних ключей):
{
  "summary": "<описание фотографии>",
  "questions": [
    "<вопрос 1>",
    "<вопрос 2>",
    "<вопрос 3>"
  ]
}
"""


async def analyze_image(image_b64: str, mime_type: str = "image/jpeg") -> tuple[str, list[Question]]:
    """
    Call GPT-4o Vision with the base64-encoded image.

    Returns:
        (image_summary, questions)

    Raises:
        ValueError: if the model returns malformed JSON or missing keys.
        openai.OpenAIError: on API failures (let routers handle these).
    """
    _kwargs = dict(
        model="gpt-4o",
        max_tokens=800,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{image_b64}",
                            "detail": "low",
                        },
                    },
                    {
                        "type": "text",
                        "text": "Please analyze this photo and generate the memory questions.",
                    },
                ],
            },
        ],
    )

    t0 = time.perf_counter()
    try:
        response = await _client.chat.completions.create(**_kwargs)
    except RateLimitError:
        # Case 10: retry once after 2 seconds
        await asyncio.sleep(2)
        response = await _client.chat.completions.create(**_kwargs)
    print(f"[vision] OpenAI call took {time.perf_counter() - t0:.2f}s", flush=True)

    raw = response.choices[0].message.content or ""

    try:
        data = json.loads(raw)
        summary: str = data["summary"]
        raw_questions: list[str] = data["questions"]
    except (json.JSONDecodeError, KeyError) as exc:
        raise ValueError(f"Unexpected model response format: {raw!r}") from exc

    questions = [
        Question(id=i + 1, text=q.strip())
        for i, q in enumerate(raw_questions)
        if q.strip()
    ]

    # Case 3: blank/unrecognisable image — use fallback questions instead of failing
    if not questions:
        return summary or "Фотография не содержит распознаваемого содержания.", _FALLBACK_QUESTIONS

    return summary, questions
