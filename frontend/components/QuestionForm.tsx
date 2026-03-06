"use client";

import { useState } from "react";
import { Loader2 } from "lucide-react";
import type { Question, Answer } from "@/types";

const MAX_CHARS = 2000;
const WARN_CHARS = 1800;
const MIN_TOTAL_CHARS = 50;

interface Props {
  questions: Question[];
  onSubmit: (answers: Answer[]) => void;
  loading?: boolean;
}

export default function QuestionForm({ questions, onSubmit, loading = false }: Props) {
  const [values, setValues] = useState<Record<number, string>>(
    () => Object.fromEntries(questions.map((q) => [q.id, ""]))
  );
  const [showShortWarning, setShowShortWarning] = useState(false);

  const handleChange = (id: number, text: string) => {
    setValues((prev) => ({ ...prev, [id]: text }));
    if (showShortWarning) setShowShortWarning(false);
  };

  const allAnswered = questions.every((q) => values[q.id]?.trim().length > 0);
  const totalChars = Object.values(values).reduce((sum, v) => sum + v.trim().length, 0);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!allAnswered || loading) return;
    if (totalChars < MIN_TOTAL_CHARS) {
      setShowShortWarning(true);
      return;
    }
    setShowShortWarning(false);
    const answers: Answer[] = questions.map((q) => ({
      question_id: q.id,
      text: values[q.id].trim(),
    }));
    onSubmit(answers);
  };

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-8 w-full">
      {questions.map((q, i) => (
        <div key={q.id} className="flex flex-col gap-2.5">
          <label
            htmlFor={`question-${q.id}`}
            className="text-sm font-medium text-brown leading-relaxed"
          >
            <span className="mr-2 text-sepia-muted">{i + 1}.</span>
            {q.text}
          </label>
          <textarea
            id={`question-${q.id}`}
            rows={4}
            value={values[q.id]}
            onChange={(e) => handleChange(q.id, e.target.value)}
            disabled={loading}
            maxLength={MAX_CHARS}
            placeholder="Поделитесь тем, что приходит на ум…"
            className={[
              "w-full resize-none rounded-xl border px-4 py-3 text-sm text-brown",
              "placeholder:text-brown-light/70 leading-relaxed shadow-sm",
              "transition-all focus:outline-none focus:ring-2 focus:ring-sepia/40 focus:border-sepia/40",
              loading
                ? "border-tan bg-parchment cursor-not-allowed"
                : "border-tan bg-cream hover:border-tan-dark hover:shadow",
            ].join(" ")}
          />
          {/* Case 14: character count, warn when approaching limit */}
          {values[q.id].length >= WARN_CHARS && (
            <p className={[
              "text-right text-xs",
              values[q.id].length >= MAX_CHARS ? "text-red-600" : "text-sepia-muted",
            ].join(" ")}>
              {values[q.id].length} / {MAX_CHARS}
            </p>
          )}
        </div>
      ))}

      <div className="flex flex-col gap-4 border-t border-tan pt-6">
        {showShortWarning && (
          <p className="text-center text-sm text-sepia">
            Добавьте немного больше деталей — история получится богаче.
          </p>
        )}
        <button
          type="submit"
          disabled={!allAnswered || loading}
          className={[
            "flex items-center justify-center gap-2 rounded-full px-8 py-3 text-sm font-semibold tracking-wide",
            "transition-all border-[1px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sepia",
            allAnswered && !loading
              ? "bg-sepia text-cream hover:bg-sepia-hover border-sepia shadow-sm hover:shadow"
              : "bg-tan text-brown-light cursor-not-allowed border-tan",
          ].join(" ")}
        >
          {loading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Создаём вашу историю…
            </>
          ) : (
            "Рассказать мою историю"
          )}
        </button>
        <p className="text-center text-xs text-brown-light">
          Чем больше вы расскажете, тем личнее получится история.
        </p>
      </div>
    </form>
  );
}
