import React from "react";
import {
  ArrowLeft,
  ArrowRight,
  Clock,
  CheckCircle2,
  Info,
  Shield,
  SlidersHorizontal,
  Users,
} from "lucide-react";
import { StepProgress } from "../components/StepProgress";

export function PathwayPage({
  routingData,
  selectedCategories,
  onSelectDepartment,
  onBack,
}) {
  if (!routingData) return null;

  const recs = routingData.recommendations || [];
  const filteredOut = routingData.filtered_out || [];

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-8 sm:py-10">
      <StepProgress currentStep="pathway" />

      <div className="space-y-6">
        <div className="rounded-3xl bg-white border border-[#122B3E]/10 shadow-soft p-6 sm:p-8 space-y-4">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <h1 className="text-2xl sm:text-3xl font-bold text-[#122B3E]">
                Personalized Support Pathway
              </h1>
              <p className="text-sm text-[#122B3E]/70 mt-1">
                Ranked eligible departments for:{" "}
                <span className="font-semibold text-[#122B3E]">{selectedCategories.join(", ")}</span>
              </p>
            </div>
            <button
              type="button"
              onClick={onBack}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-[#122B3E]/20 text-xs font-semibold text-[#122B3E] hover:bg-[#F7F9F7] transition"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              Adjust Categories
            </button>
          </div>

          <div className="rounded-xl bg-[#F7F9F7] border border-[#DCEDE5] px-4 py-3 text-xs text-[#122B3E]/75 flex items-start gap-2">
            <SlidersHorizontal className="w-4 h-4 text-[#16856B] shrink-0 mt-0.5" />
            <span>
              <strong>Transparent Ranking (Demo Prototype):</strong> {routingData.weights_note} Services with
              zero support relevance are never recommended solely for shorter waiting times.
            </span>
          </div>
        </div>

        {recs.length === 0 ? (
          <div className="rounded-3xl bg-white border border-[#122B3E]/10 p-8 text-center space-y-3">
            <p className="text-base font-semibold text-[#122B3E]">
              No departments matched all strict filter constraints.
            </p>
            <p className="text-sm text-[#122B3E]/70">
              Try relaxing the mandatory accessibility filter or adjusting your selected categories.
            </p>
            <button
              type="button"
              onClick={onBack}
              className="px-5 py-2.5 rounded-xl bg-[#16856B] text-white text-sm font-semibold"
            >
              Return & Adjust
            </button>
          </div>
        ) : (
          <div className="space-y-5">
            {recs.map((dept, index) => {
              const bridge = dept.waiting_time_bridge;
              return (
                <div
                  key={dept.department_id}
                  className={`rounded-3xl bg-white border p-6 sm:p-8 shadow-card space-y-5 ${
                    index === 0 ? "border-[#16856B] ring-1 ring-[#16856B]/30" : "border-[#122B3E]/10"
                  }`}
                >
                  <div className="flex flex-wrap items-start justify-between gap-4">
                    <div className="space-y-1.5 max-w-2xl">
                      <div className="flex flex-wrap items-center gap-2">
                        {index === 0 && (
                          <span className="px-2.5 py-0.5 rounded-full bg-[#16856B] text-white text-xs font-semibold">
                            Top Recommended Match
                          </span>
                        )}
                        <span className="px-2.5 py-0.5 rounded-full bg-[#DCEDE5] text-[#122B3E] text-xs font-semibold">
                          Routing Score: {(dept.routing_score * 100).toFixed(0)} / 100
                        </span>
                        <span className="text-[11px] font-medium text-[#122B3E]/55">
                          Demonstration Service
                        </span>
                      </div>
                      <h2 className="text-xl font-bold text-[#122B3E]">{dept.department_name}</h2>
                      <p className="text-sm text-[#122B3E]/75">{dept.description}</p>
                    </div>

                    <button
                      type="button"
                      onClick={() => onSelectDepartment(dept)}
                      className="inline-flex items-center gap-2 px-5 py-3 rounded-2xl bg-[#16856B] text-white font-semibold text-sm hover:bg-[#116A55] transition shadow-sm shrink-0"
                    >
                      <span>Request Support</span>
                      <ArrowRight className="w-4 h-4" />
                    </button>
                  </div>

                  {/* Explanation */}
                  <div className="rounded-2xl bg-[#F7F9F7] border border-[#122B3E]/10 px-4 py-3 text-xs sm:text-sm text-[#122B3E]/85 flex items-start gap-2">
                    <CheckCircle2 className="w-4 h-4 text-[#16856B] shrink-0 mt-0.5" />
                    <span>
                      <strong>Why recommended:</strong> {dept.relevance_explanation}
                    </span>
                  </div>

                  {/* Metadata Grid */}
                  <div className="grid sm:grid-cols-3 gap-3 text-xs">
                    <div className="rounded-xl border border-[#122B3E]/10 p-3.5">
                      <div className="flex items-center gap-1.5 font-semibold text-[#122B3E]">
                        <Clock className="w-3.5 h-3.5 text-[#16856B]" />
                        Estimated Wait & Availability
                      </div>
                      <div className="text-[#122B3E]/80 mt-1 font-medium">{dept.estimated_waiting_label}</div>
                      <div className="text-[#122B3E]/60 mt-0.5">{dept.appointment_availability}</div>
                    </div>

                    <div className="rounded-xl border border-[#122B3E]/10 p-3.5">
                      <div className="flex items-center gap-1.5 font-semibold text-[#122B3E]">
                        <Users className="w-3.5 h-3.5 text-[#16856B]" />
                        Channels & Hours
                      </div>
                      <div className="text-[#122B3E]/80 mt-1">{dept.communication_methods.join(", ")}</div>
                      <div className="text-[#122B3E]/60 mt-0.5">{dept.opening_hours}</div>
                    </div>

                    <div className="rounded-xl border border-[#122B3E]/10 p-3.5">
                      <div className="flex items-center gap-1.5 font-semibold text-[#122B3E]">
                        <Shield className="w-3.5 h-3.5 text-[#16856B]" />
                        Accessibility Options
                      </div>
                      <div className="text-[#122B3E]/80 mt-1">{dept.accessibility_options.join(", ")}</div>
                    </div>
                  </div>

                  {/* Waiting-Time Bridge */}
                  {bridge?.triggered && (
                    <div className="rounded-2xl bg-amber-50/70 border border-amber-200 p-5 space-y-4">
                      <div className="flex items-start gap-2.5">
                        <Info className="w-5 h-5 text-amber-800 shrink-0 mt-0.5" />
                        <div>
                          <h3 className="text-sm font-bold text-[#122B3E]">
                            Waiting-Time Bridge Active ({bridge.estimated_waiting_label})
                          </h3>
                          <p className="text-xs sm:text-sm text-[#122B3E]/80 mt-1">{bridge.message}</p>
                        </div>
                      </div>

                      <div className="grid md:grid-cols-2 gap-4">
                        <div className="space-y-2">
                          <div className="text-xs font-bold uppercase tracking-wider text-[#122B3E]/70">
                            Verified Interim Resources (Demo)
                          </div>
                          {bridge.interim_resources?.map((res, rIdx) => (
                            <div key={rIdx} className="rounded-xl bg-white border border-amber-200 p-3 text-xs">
                              <div className="font-semibold text-[#122B3E]">{res.title}</div>
                              <p className="text-[#122B3E]/75 mt-1">{res.description}</p>
                              <p className="text-[11px] text-amber-900 mt-1 italic">{res.disclaimer}</p>
                            </div>
                          ))}
                        </div>

                        <div className="space-y-2">
                          <div className="text-xs font-bold uppercase tracking-wider text-[#122B3E]/70">
                            Alternative Human Support While You Wait
                          </div>
                          {bridge.alternative_human_options?.map((alt) => (
                            <div
                              key={alt.department_id}
                              className="rounded-xl bg-white border border-amber-200 p-3 text-xs flex items-start justify-between gap-3"
                            >
                              <div>
                                <div className="font-semibold text-[#122B3E]">{alt.department_name}</div>
                                <div className="text-[#16856B] font-medium mt-0.5">
                                  {alt.estimated_waiting_label}
                                </div>
                                <p className="text-[#122B3E]/70 mt-1">{alt.description}</p>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                      <p className="text-[11px] text-[#122B3E]/70">{bridge.disclaimer}</p>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}

        {filteredOut.length > 0 && (
          <div className="rounded-2xl bg-white border border-[#122B3E]/10 p-4 text-xs text-[#122B3E]/70">
            <strong>Filtered out due to constraints:</strong>{" "}
            {filteredOut.map((f) => `${f.department_name} (${f.reason})`).join("; ")}
          </div>
        )}
      </div>
    </div>
  );
}
