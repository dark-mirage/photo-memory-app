const SESSION_KEY = "photo_memory_session_id";

export function saveSessionId(id: string): void {
  sessionStorage.setItem(SESSION_KEY, id);
}

export function loadSessionId(): string | null {
  return sessionStorage.getItem(SESSION_KEY);
}

export function clearSessionId(): void {
  sessionStorage.removeItem(SESSION_KEY);
}
