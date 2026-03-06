"use client";

import { useEffect, useRef } from "react";
import { Loader2, AlertCircle, RotateCcw } from "lucide-react";
import type { StreamStatus } from "@/hooks/useStoryStream";

interface Props {
  story: string;
  status: StreamStatus;
  error: string | null;
  onRetry: () => void;
}

export default function StoryStream({ story, status, error, onRetry }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  // Auto-scroll as tokens arrive
  useEffect(() => {
    if (status === "streaming") {
      bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }, [story, status]);

  if (status === "idle") return null;

  return (
    <div className="flex flex-col gap-6 w-full">
      {/* Story text */}
      {(story || status === "streaming") && (
        <div className="rounded-2xl bg-cream border border-tan px-6 py-6 shadow-sm">
          <p className="font-serif text-brown text-base leading-8 whitespace-pre-wrap italic">
            {story}
            {status === "streaming" && (
              <span className="inline-block ml-0.5 h-4 w-0.5 animate-pulse bg-sepia align-middle" />
            )}
          </p>
          <div ref={bottomRef} />
        </div>
      )}

      {/* Streaming indicator (before any text arrives) */}
      {status === "streaming" && !story && (
        <div className="flex items-center gap-3 text-sm text-brown-mid">
          <Loader2 className="h-4 w-4 animate-spin text-sepia" />
          Пишем вашу историю…
        </div>
      )}

      {/* Error state */}
      {status === "error" && (
        <div className="flex flex-col gap-4">
          <div
            role="alert"
            className="flex items-start gap-2 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-800"
          >
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{error ?? "Что-то пошло не так."}</span>
          </div>
          <button
            onClick={onRetry}
            className="flex items-center gap-2 self-start rounded-full border border-tan px-5 py-2.5 text-sm font-medium text-brown-mid transition-colors hover:border-tan-dark hover:bg-cream focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sepia"
          >
            <RotateCcw className="h-4 w-4" />
            Попробовать снова
          </button>
        </div>
      )}

      {/* Done — copy button */}
      {status === "done" && story && (
        <button
          onClick={() => navigator.clipboard.writeText(story)}
          className="self-start rounded-full bg-sepia px-6 py-2.5 text-sm font-semibold text-cream transition-colors hover:bg-sepia-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sepia"
        >
          Скопировать историю
        </button>
      )}
    </div>
  );
}
