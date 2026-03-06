"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import ProgressStepper from "@/components/ProgressStepper";
import QuestionForm from "@/components/QuestionForm";
import { loadSessionId } from "@/lib/session";
import { fetchQuestions } from "@/lib/api";
import type { Answer, Question } from "@/types";

export default function QuestionsPage() {
  const router = useRouter();
  const [questions, setQuestions] = useState<Question[]>([]);
  const [loading, setLoading]     = useState(false);
  const [hydrated, setHydrated]   = useState(false);

  useEffect(() => {
    // Prefer questions passed from the upload page (already in sessionStorage)
    const raw = sessionStorage.getItem("photo_memory_questions");
    if (raw) {
      try {
        setQuestions(JSON.parse(raw) as Question[]);
        setHydrated(true);
        return;
      } catch {
        // fall through to fetch
      }
    }

    // Fallback: re-fetch from the API (e.g. page refresh)
    const sessionId = loadSessionId();
    if (!sessionId) {
      router.replace("/");
      return;
    }

    fetchQuestions(sessionId)
      .then((data) => {
        setQuestions(data.questions);
        sessionStorage.setItem("photo_memory_questions", JSON.stringify(data.questions));
      })
      .catch(() => router.replace("/"))
      .finally(() => setHydrated(true));
  }, [router]);

  const handleSubmit = (answers: Answer[]) => {
    sessionStorage.setItem("photo_memory_answers", JSON.stringify(answers));
    setLoading(true);
    router.push("/story");
  };

  if (!hydrated) return null;

  return (
    <div className="flex flex-col gap-10">
      <ProgressStepper current="questions" />

      <div className="flex flex-col gap-2">
        <h1 className="font-serif text-2xl font-semibold text-brown">
          Поделитесь воспоминаниями
        </h1>
        <p className="text-sm text-brown-mid">
          Отвечайте столько, сколько захочется — неправильных ответов не бывает.
        </p>
      </div>

      <QuestionForm
        questions={questions}
        onSubmit={handleSubmit}
        loading={loading}
      />
    </div>
  );
}
