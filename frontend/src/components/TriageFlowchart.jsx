import React from "react";
import { ArrowRight, Check, Circle, ShieldAlert } from "lucide-react";

const STEPS = [
  "Share your concern",
  "AI suggests support areas",
  "You confirm or edit needs",
  "Find matching campus services",
  "Review consent before referral",
];

export function TriageFlowchart({ urgent }) {
  const activeStep = 2;

  return (
    <section className="rounded-2xl border border-[#122B3E]/10 bg-white p-5 sm:p-6 shadow-sm">
      <div className="flex flex-wrap items-end justify-between gap-2 mb-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-[#16856B]">Your next steps</p>
          <h2 className="text-lg font-bold text-[#122B3E] mt-1">How your support journey works</h2>
        </div>
        <span className="text-xs text-[#122B3E]/55">You stay in control at every step</span>
      </div>

      <div className="overflow-x-auto pb-2">
        <ol aria-label="Student support triage flowchart" className="flex min-w-[760px] items-stretch">
          {STEPS.map((step, index) => {
            const complete = index < activeStep;
            const current = index === activeStep;
            return (
              <li key={step} className="flex flex-1 items-center">
                <div
                  className={`min-h-[112px] w-full rounded-xl border p-3 flex flex-col justify-between ${
                    complete
                      ? "border-[#16856B]/30 bg-[#DCEDE5]/50"
                      : current
                      ? "border-[#16856B] bg-[#F3FAF6] ring-2 ring-[#DCEDE5]"
                      : "border-[#122B3E]/10 bg-[#F7F9F7]"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className={`text-[10px] font-bold uppercase tracking-wider ${complete || current ? "text-[#16856B]" : "text-[#122B3E]/45"}`}>
                      {complete ? "Complete" : current ? "You are here" : "Next"}
                    </span>
                    {complete ? (
                      <Check className="w-4 h-4 text-[#16856B]" />
                    ) : (
                      <Circle className={`w-4 h-4 ${current ? "text-[#16856B]" : "text-[#122B3E]/30"}`} />
                    )}
                  </div>
                  <span className={`text-xs sm:text-sm font-semibold leading-snug ${complete || current ? "text-[#122B3E]" : "text-[#122B3E]/60"}`}>
                    {step}
                  </span>
                </div>
                {index < STEPS.length - 1 && (
                  <ArrowRight className={`w-5 h-5 mx-1.5 shrink-0 ${complete ? "text-[#16856B]" : "text-[#122B3E]/25"}`} />
                )}
              </li>
            );
          })}
        </ol>
      </div>

      <div
        className={`mt-3 flex items-start gap-2 rounded-xl border px-3.5 py-3 text-xs ${
          urgent?.urgent_triggered
            ? "border-amber-300 bg-amber-50 text-amber-950"
            : "border-[#122B3E]/10 bg-[#F7F9F7] text-[#122B3E]/70"
        }`}
      >
        <ShieldAlert className={`w-4 h-4 shrink-0 ${urgent?.urgent_triggered ? "text-amber-800" : "text-[#16856B]"}`} />
        <p>
          {urgent?.urgent_triggered
            ? "Urgent support is shown separately from automated classification. Contact local emergency services or a trusted person if anyone is in immediate danger."
            : "Safety check: if you indicate immediate danger, urgent human-support guidance is shown independently of the AI classification."}
        </p>
      </div>
    </section>
  );
}
