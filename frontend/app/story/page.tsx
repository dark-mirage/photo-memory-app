"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { RefreshCw } from "lucide-react";
import ProgressStepper from "@/components/ProgressStepper";
import StoryStream from "@/components/StoryStream";
import { loadSessionId, clearSessionId } from "@/lib/session";
import { resetStory } from "@/lib/api";
import { useStoryStream } from "@/hooks/useStoryStream";
import type { Answer } from "@/types";

export default function StoryPage() {
  const router  = useRouter();
  const { story, status, error, start, reset } = useStoryStream();
  const startedRef = useRef(false);
  const [regenerating, setRegenerating] = useState(false);
  const [regenError, setRegenError] = useState<string | null>(null);

  useEffect(() => {
    // Guard: only fire once even under React strict-mode double-invoke
    if (startedRef.current) return;

    const sessionId = loadSessionId();
    const raw       = sessionStorage.getItem("photo_memory_answers");

    if (!sessionId || !raw) {
      router.replace("/");
      return;
    }

    let answers: Answer[];
    try {
      answers = JSON.parse(raw) as Answer[];
    } catch {
      router.replace("/questions");
      return;
    }

    startedRef.current = true;
    start(sessionId, answers);
  }, [router, start]);

  const handleRetry = () => {
    startedRef.current = false;
    reset();

    const sessionId = loadSessionId();
    const raw       = sessionStorage.getItem("photo_memory_answers");

    if (!sessionId || !raw) {
      router.replace("/");
      return;
    }

    let answers: Answer[];
    try {
      answers = JSON.parse(raw) as Answer[];
    } catch {
      router.replace("/questions");
      return;
    }

    startedRef.current = true;
    start(sessionId, answers);
  };

  const handleRegenerate = async () => {
    const sessionId = loadSessionId();
    const raw = sessionStorage.getItem("photo_memory_answers");
    if (!sessionId || !raw) { router.replace("/"); return; }

    let answers: Answer[];
    try { answers = JSON.parse(raw) as Answer[]; }
    catch { router.replace("/questions"); return; }

    setRegenerating(true);
    setRegenError(null);
    try {
      await resetStory(sessionId);
    } catch (err) {
      setRegenError(err instanceof Error ? err.message : "Не удалось сбросить историю");
      setRegenerating(false);
      return;
    }

    reset();
    startedRef.current = true;
    setRegenerating(false);
    start(sessionId, answers);
  };

  const handleStartOver = () => {
    clearSessionId();
    sessionStorage.removeItem("photo_memory_questions");
    sessionStorage.removeItem("photo_memory_answers");
    router.push("/");
  };

  return (
    <div className="flex flex-col gap-10">
      <ProgressStepper current="story" />

      <div className="flex flex-col gap-2">
        <h1 className="font-serif text-2xl font-semibold text-brown">
          Ваша история
        </h1>
        <p className="text-sm text-brown-mid">
          Личное воспоминание, рассказанное вашими словами.
        </p>
      </div>

      <StoryStream
        story={story}
        status={status}
        error={error}
        onRetry={handleRetry}
      />

      {status === "done" && (
        <div className="flex flex-col gap-3">
          {regenError && (
            <p className="text-sm text-red-600">{regenError}</p>
          )}
          <div className="flex flex-wrap items-center gap-4">
            <button
              onClick={handleRegenerate}
              disabled={regenerating}
              className={[
                "flex items-center gap-2 rounded-full px-6 py-2.5 text-sm font-semibold",
                "transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sepia",
                regenerating
                  ? "bg-tan text-brown-light cursor-not-allowed"
                  : "bg-sepia text-cream hover:bg-sepia-hover ring-2 ring-white/60",
              ].join(" ")}
            >
              <RefreshCw className={["h-4 w-4", regenerating ? "animate-spin" : ""].join(" ")} />
              {regenerating ? "Создаём…" : "Создать другую версию"}
            </button>
            <button
              onClick={handleStartOver}
              className="rounded-full px-6 py-2.5 text-sm font-semibold bg-tan text-brown hover:bg-tan-dark ring-2 ring-white/60 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sepia"
            >
              Начать заново с другим фото
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
