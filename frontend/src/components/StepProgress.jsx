import React from "react";
import { Check } from "lucide-react";

const STEPS = [
  { id: "checkin", label: "Check-in" },
  { id: "analysis", label: "ML Analysis" },
  { id: "pathway", label: "Support Pathway" },
  { id: "consent", label: "Referral & Consent" },
  { id: "tracking", label: "Tracking" },
];

export function StepProgress({ currentStep }) {
  const activeIdx = STEPS.findIndex((s) => s.id === currentStep);
  return (
    <nav aria-label="Support journey progress" className="mb-8">
      <ol className="flex items-center justify-between gap-2 overflow-x-auto pb-1">
        {STEPS.map((step, idx) => {
          const isDone = idx < activeIdx;
          const isCurrent = idx === activeIdx;
          return (
            <li key={step.id} className="flex items-center gap-2 shrink-0">
              <div
                className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold border transition ${
                  isDone
                    ? "bg-[#16856B] border-[#16856B] text-white"
                    : isCurrent
                    ? "bg-[#122B3E] border-[#122B3E] text-white ring-4 ring-[#DCEDE5]"
                    : "bg-white border-[#122B3E]/20 text-[#122B3E]/50"
                }`}
              >
                {isDone ? <Check className="w-3.5 h-3.5" /> : idx + 1}
              </div>
              <span
                className={`text-xs sm:text-sm font-medium ${
                  isCurrent ? "text-[#122B3E] font-semibold" : isDone ? "text-[#16856B]" : "text-[#122B3E]/50"
                }`}
              >
                {step.label}
              </span>
              {idx < STEPS.length - 1 && (
                <div className={`hidden sm:block w-6 lg:w-12 h-0.5 rounded ${isDone ? "bg-[#16856B]" : "bg-[#122B3E]/15"}`} />
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
