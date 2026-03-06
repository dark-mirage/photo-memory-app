import { Check } from "lucide-react";
import type { AppStep } from "@/types";

const STEPS: { id: AppStep; label: string }[] = [
  { id: "upload",    label: "Фото" },
  { id: "questions", label: "Воспоминания" },
  { id: "story",     label: "История" },
];

const STEP_INDEX: Record<AppStep, number> = {
  upload:    0,
  questions: 1,
  story:     2,
};

interface Props {
  current: AppStep;
}

export default function ProgressStepper({ current }: Props) {
  const currentIndex = STEP_INDEX[current];

  return (
    <nav aria-label="Progress" className="flex items-center justify-center gap-0">
      {STEPS.map((step, i) => {
        const isDone    = i < currentIndex;
        const isActive  = i === currentIndex;

        return (
          <div key={step.id} className="flex items-center">
            {/* Circle */}
            <div className="flex flex-col items-center gap-1.5">
              <div
                aria-current={isActive ? "step" : undefined}
                className={[
                  "flex h-8 w-8 items-center justify-center rounded-full border-2 text-sm font-semibold transition-colors",
                  isDone
                    ? "border-sepia bg-sepia text-cream"
                    : isActive
                    ? "border-sepia bg-cream text-sepia"
                    : "border-tan bg-cream text-brown-light",
                ].join(" ")}
              >
                {isDone ? <Check className="h-4 w-4" strokeWidth={2.5} /> : i + 1}
              </div>
              <span
                className={[
                  "text-xs font-medium",
                  isActive ? "text-brown" : isDone ? "text-brown-mid" : "text-brown-light",
                ].join(" ")}
              >
                {step.label}
              </span>
            </div>

            {/* Connector line (not after last step) */}
            {i < STEPS.length - 1 && (
              <div
                className={[
                  "mb-5 h-px w-16 transition-colors",
                  isDone ? "bg-sepia" : "bg-tan",
                ].join(" ")}
              />
            )}
          </div>
        );
      })}
    </nav>
  );
}
