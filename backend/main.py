from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from routers import upload, questions, story
from session_store import store


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start TTL eviction loop as a background task
    task = asyncio.create_task(store.run_eviction_loop())
    yield
    task.cancel()


app = FastAPI(title="Photo Memory Story API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.cors_origin],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type"],
)

app.include_router(upload.router)
app.include_router(questions.router)
app.include_router(story.router)


@app.get("/health")
async def health():
    return {"status": "ok", "sessions": len(store)}
