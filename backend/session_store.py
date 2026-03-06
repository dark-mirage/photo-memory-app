"""
In-memory session store with TTL eviction.

All routers interact with the singleton `store` instance.
The TTL cleanup task is started in main.py via FastAPI lifespan.
"""

import asyncio
import time
import uuid
from typing import Optional

from models.session import Answer, Question, SessionObject

# --------------------------------------------------------------------------- #
# Constants
# --------------------------------------------------------------------------- #

SESSION_TTL_SECONDS = 60 * 60       # 1 hour
EVICTION_INTERVAL_SECONDS = 60 * 10  # run cleanup every 10 minutes


# --------------------------------------------------------------------------- #
# Store
# --------------------------------------------------------------------------- #

class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, SessionObject] = {}

    # ------------------------------------------------------------------ #
    # CRUD
    # ------------------------------------------------------------------ #

    def create(
        self,
        image_b64: str,
        image_summary: str,
        questions: list[Question],
    ) -> SessionObject:
        session_id = str(uuid.uuid4())
        session = SessionObject(
            session_id=session_id,
            created_at=time.time(),
            image_b64=image_b64,
            image_summary=image_summary,
            questions=questions,
        )
        self._sessions[session_id] = session
        return session

    def get(self, session_id: str) -> Optional[SessionObject]:
        return self._sessions.get(session_id)

    def set_answers(self, session_id: str, answers: list[Answer]) -> bool:
        """Store answers for an existing session. Returns False if not found."""
        session = self._sessions.get(session_id)
        if session is None:
            return False
        session.answers = answers
        return True

    def mark_complete(self, session_id: str) -> None:
        session = self._sessions.get(session_id)
        if session is not None:
            session.story_complete = True

    def reset_complete(self, session_id: str) -> bool:
        """Clear story_complete so the story can be regenerated. Returns False if not found."""
        session = self._sessions.get(session_id)
        if session is None:
            return False
        session.story_complete = False
        return True

    def delete(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    # ------------------------------------------------------------------ #
    # TTL eviction
    # ------------------------------------------------------------------ #

    def _evict_expired(self) -> int:
        now = time.time()
        expired = [
            sid
            for sid, s in self._sessions.items()
            if now - s.created_at > SESSION_TTL_SECONDS
        ]
        for sid in expired:
            del self._sessions[sid]
        return len(expired)

    async def run_eviction_loop(self) -> None:
        """Long-running coroutine. Start once via asyncio.create_task()."""
        while True:
            await asyncio.sleep(EVICTION_INTERVAL_SECONDS)
            removed = self._evict_expired()
            if removed:
                print(f"[session_store] evicted {removed} expired session(s)")

    # ------------------------------------------------------------------ #
    # Diagnostics
    # ------------------------------------------------------------------ #

    def __len__(self) -> int:
        return len(self._sessions)


# Singleton — imported by routers and services
store = SessionStore()
