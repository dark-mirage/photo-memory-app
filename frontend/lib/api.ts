import type { UploadResponse, QuestionsResponse, StoryRequest } from "@/types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API ${res.status}: ${body}`);
  }
  return res.json() as Promise<T>;
}

export async function uploadPhoto(file: File): Promise<UploadResponse> {
  const form = new FormData();
  form.append("image", file);

  const res = await fetch(`${BASE_URL}/upload`, {
    method: "POST",
    body: form,
  });

  return handleResponse<UploadResponse>(res);
}

export async function fetchQuestions(sessionId: string): Promise<QuestionsResponse> {
  const res = await fetch(`${BASE_URL}/questions/${encodeURIComponent(sessionId)}`);
  return handleResponse<QuestionsResponse>(res);
}

export async function resetStory(sessionId: string): Promise<void> {
  const res = await fetch(
    `${BASE_URL}/story/${encodeURIComponent(sessionId)}/reset`,
    { method: "PATCH" }
  );
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${res.status}: ${text}`);
  }
}

// Returns the raw Response so the caller can consume the SSE stream.
export async function postAnswers(sessionId: string, body: StoryRequest): Promise<Response> {
  const res = await fetch(`${BASE_URL}/story/${encodeURIComponent(sessionId)}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${res.status}: ${text}`);
  }

  return res;
}
