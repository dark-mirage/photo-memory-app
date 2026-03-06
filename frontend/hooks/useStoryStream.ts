"use client";

import { useCallback, useRef, useState } from "react";
import { createParser, type EventSourceMessage } from "eventsource-parser";
import { postAnswers } from "@/lib/api";
import type { Answer, SSEEvent } from "@/types";

export type StreamStatus = "idle" | "streaming" | "done" | "error";

interface UseStoryStreamReturn {
  story: string;
  status: StreamStatus;
  error: string | null;
  start: (sessionId: string, answers: Answer[]) => Promise<void>;
  reset: () => void;
}

export function useStoryStream(): UseStoryStreamReturn {
  const [story, setStory] = useState("");
  const [status, setStatus] = useState<StreamStatus>("idle");
  const [error, setError] = useState<string | null>(null);

  const abortRef = useRef<AbortController | null>(null);

  const reset = useCallback(() => {
    abortRef.current?.abort();
    setStory("");
    setStatus("idle");
    setError(null);
  }, []);

  const start = useCallback(async (sessionId: string, answers: Answer[]) => {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    setStory("");
    setError(null);
    setStatus("streaming");

    try {
      const response = await postAnswers(sessionId, { answers });

      if (!response.body) {
        throw new Error("Response body is empty.");
      }

      const parser = createParser({
        onEvent: (event: EventSourceMessage) => {
          let parsed: SSEEvent;
          try {
            parsed = JSON.parse(event.data) as SSEEvent;
          } catch {
            return;
          }

          if (parsed.type === "chunk") {
            setStory((prev) => prev + parsed.content);
          } else if (parsed.type === "done") {
            setStatus("done");
          } else if (parsed.type === "error") {
            setError(parsed.content || "Unknown error from server.");
            setStatus("error");
          }
        },
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        parser.feed(decoder.decode(value, { stream: true }));
      }

      // Stream closed without a "done" event — treat as complete
      setStatus((prev) => (prev === "streaming" ? "done" : prev));
    } catch (err: unknown) {
      if (err instanceof DOMException && err.name === "AbortError") {
        setStatus("idle");
        return;
      }
      const message = err instanceof Error ? err.message : String(err);
      setError(message);
      setStatus("error");
    }
  }, []);

  return { story, status, error, start, reset };
}
