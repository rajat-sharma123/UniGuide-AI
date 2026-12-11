import React, { useState, useEffect } from "react";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Check,
  HelpCircle,
  LifeBuoy,
  Loader2,
  ShieldAlert,
  Sparkles,
} from "lucide-react";
import { StepProgress } from "../components/StepProgress";
import { TriageFlowchart } from "../components/TriageFlowchart";

export function AnalysisPage({
  analysis,
  formInput,
  onBack,
  onProceedToRecommend,
  onOpenUrgent,
  loading,
}) {
  const [selectedCategories, setSelectedCategories] = useState(analysis?.predicted_categories || []);

  useEffect(() => {
    setSelectedCategories(analysis?.predicted_categories || []);
  }, [analysis]);

  if (!analysis) return null;

  const allCategories = analysis.available_categories || [];
  const probs = analysis.routing_context ? {} : analysis.category_probabilities || {};
  const urgent = analysis.urgent;

  const toggleCategory = (cat) => {
    setSelectedCategories((prev) =>
      prev.includes(cat) ? prev.filter((c) => c !== cat) : [...prev, cat]
    );
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 sm:py-10">
      <StepProgress currentStep="analysis" />

      <div className="space-y-6">
        {/* Urgent Help Banner if triggered */}
        {urgent?.urgent_triggered && (
          <div className="rounded-2xl bg-amber-50 border-2 border-amber-300 p-6 space-y-3 shadow-sm">
            <div className="flex items-start gap-3">
              <ShieldAlert className="w-6 h-6 text-amber-800 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <h2 className="text-lg font-bold text-amber-950">
                  Immediate Human & Emergency Support Recommended
                </h2>
                <p className="text-sm text-amber-900">{urgent.guidance}</p>
              </div>
            </div>
            <div className="grid sm:grid-cols-3 gap-3 pt-2">
              {urgent.options?.map((opt, idx) => (
                <div key={idx} className="rounded-xl bg-white border border-amber-200 p-3.5">
                  <div className="font-semibold text-xs text-[#122B3E]">{opt.title}</div>
                  <p className="text-xs text-[#122B3E]/75 mt-1">{opt.description}</p>
                  <div className="text-[11px] font-semibold text-[#16856B] mt-2">{opt.availability}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        <TriageFlowchart urgent={urgent} />

        <div className="rounded-3xl bg-white border border-[#122B3E]/10 shadow-soft p-6 sm:p-10 space-y-7">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <div className="inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full bg-[#DCEDE5] text-[#122B3E] mb-2">
                <Sparkles className="w-3.5 h-3.5 text-[#16856B]" />
                <span>
                  Pipeline: {analysis.nlp_analysis?.pipeline_order || "NLP -> ML"} ({analysis.model_name || "Scikit-learn"})
                </span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-bold text-[#122B3E]">Intelligent Support Analysis</h1>
              <p className="text-sm text-[#122B3E]/70 mt-1">
                Review what the model identified, inspect contributing words, and confirm or adjust your needs.
              </p>
            </div>
            <button
              type="button"
              onClick={onOpenUrgent}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs font-semibold hover:bg-amber-100 transition"
            >
              <LifeBuoy className="w-4 h-4 text-amber-700" />
              Speak to Human Support
            </button>
          </div>

          {/* Submitted text summary */}
          <div className="rounded-2xl bg-[#F7F9F7] border border-[#122B3E]/10 p-4">
            <div className="text-xs font-semibold uppercase tracking-wider text-[#122B3E]/55 mb-1">
              Sanitized Input Reviewed
            </div>
            <p className="text-sm text-[#122B3E] italic">“{analysis.sanitized_text || formInput.message}”</p>
          </div>

          {/* Uncertainty guardrail */}
          {analysis.nlp_analysis?.disambiguation_note && !analysis.routing_context && (
            <p className="rounded-2xl border border-[#16856B]/25 bg-[#DCEDE5]/60 p-4 text-sm text-[#122B3E]">
              {analysis.nlp_analysis.disambiguation_note}
            </p>
          )}
          {analysis.routing_context && (
            <p className="rounded-2xl border border-[#16856B]/25 bg-[#DCEDE5]/60 p-4 text-sm text-[#122B3E]">
              {analysis.routing_context}
            </p>
          )}
          {analysis.is_uncertain && !analysis.routing_context && (
            <div className="rounded-2xl bg-amber-50/70 border border-amber-200 p-4 flex items-start gap-3">
              <HelpCircle className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
              <div className="space-y-1 text-sm">
                <div className="font-semibold text-[#122B3E]">Need a Little Clarification</div>
                <p className="text-[#122B3E]/80">{analysis.uncertainty_reason}</p>
                {analysis.clarification_prompt && (
                  <p className="text-xs text-[#122B3E]/70">{analysis.clarification_prompt}</p>
                )}
              </div>
            </div>
          )}

          {/* Confirm or correct identified support needs */}
          <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-base font-bold text-[#122B3E]">
                Confirm or Correct Support Categories
              </h2>
              {!analysis.routing_context && (
                <span className="text-xs text-[#122B3E]/60">
                  {analysis.is_calibrated
                    ? "Probabilities shown are sigmoid-calibrated."
                    : "Ranked scores shown."}
                </span>
              )}
            </div>

            <div className="grid sm:grid-cols-2 gap-3">
              {allCategories.map((cat) => {
                const active = selectedCategories.includes(cat);
                const prob = probs[cat];
                const isTrained = typeof prob === "number";
                return (
                  <button
                    key={cat}
                    type="button"
                    onClick={() => toggleCategory(cat)}
                    className={`text-left rounded-2xl p-4 border transition flex items-start justify-between gap-3 ${
                      active
                        ? "bg-[#DCEDE5]/60 border-[#16856B] ring-1 ring-[#16856B]"
                        : "bg-white border-[#122B3E]/15 hover:border-[#16856B]/50"
                    }`}
                  >
                    <div className="space-y-1">
                      <div className="font-semibold text-sm text-[#122B3E]">{cat}</div>
                      {!analysis.routing_context && (
                        <div className="text-xs text-[#122B3E]/65">
                          {isTrained
                            ? `Calibrated likelihood: ${(prob * 100).toFixed(0)}%`
                            : "Manual selection option (not ML-predicted)"}
                        </div>
                      )}
                      {isTrained && (
                        <div className="w-36 h-1.5 rounded-full bg-[#122B3E]/10 overflow-hidden mt-1">
                          <div
                            className="h-full bg-[#16856B] rounded-full transition-all"
                            style={{ width: `${Math.min(100, Math.max(3, Math.round(prob * 100)))}%` }}
                          />
                        </div>
                      )}
                    </div>
                    <div
                      className={`w-6 h-6 rounded-lg flex items-center justify-center shrink-0 border ${
                        active
                          ? "bg-[#16856B] border-[#16856B] text-white"
                          : "bg-white border-[#122B3E]/20 text-transparent"
                      }`}
                    >
                      <Check className="w-3.5 h-3.5" />
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Explainable AI Panel */}
          {!analysis.routing_context && <div className="rounded-2xl bg-[#F7F9F7] border border-[#DCEDE5] p-5 space-y-3">
            <h2 className="text-sm font-bold text-[#122B3E]">Why UniGuide AI Suggested These Needs</h2>
            {analysis.contributing_phrases?.length > 0 ? (
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs text-[#122B3E]/70">Contributing phrases from your text:</span>
                {analysis.contributing_phrases.map((phrase) => (
                  <span
                    key={phrase}
                    className="px-2.5 py-1 rounded-lg bg-white border border-[#16856B]/30 text-xs font-semibold text-[#122B3E]"
                  >
                    “{phrase}”
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-xs text-[#122B3E]/70">
                No strong domain keywords were matched; manual selection or Student Welfare triage is recommended.
              </p>
            )}

            {analysis.category_explanations?.length > 0 && (
              <ul className="space-y-1.5 text-xs text-[#122B3E]/80 pt-1">
                {analysis.category_explanations.map((exp) => (
                  <li key={exp.category}>• {exp.explanation}</li>
                ))}
              </ul>
            )}
          </div>}

          <div className="rounded-xl bg-[#F7F9F7] px-4 py-3 text-xs text-[#122B3E]/70 flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 text-[#16856B] shrink-0 mt-0.5" />
            <span>{analysis.responsible_ai_notice}</span>
          </div>

          <div className="pt-2 flex flex-wrap items-center justify-between gap-3 border-t border-[#122B3E]/10">
            <button
              type="button"
              onClick={onBack}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl border border-[#122B3E]/20 text-sm font-semibold text-[#122B3E] hover:bg-[#F7F9F7] transition"
            >
              <ArrowLeft className="w-4 h-4" />
              Edit Check-in
            </button>

            <button
              type="button"
              disabled={loading || selectedCategories.length === 0}
              onClick={() => onProceedToRecommend(selectedCategories)}
              className="inline-flex items-center gap-2 px-6 py-3 rounded-2xl bg-[#16856B] text-white font-semibold text-sm sm:text-base hover:bg-[#116A55] disabled:opacity-50 transition shadow-sm"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Finding Departments...</span>
                </>
              ) : (
                <>
                  <span>Find Support Pathways ({selectedCategories.length})</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
