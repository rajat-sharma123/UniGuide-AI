import React from "react";
import { AlertTriangle, PhoneCall, ShieldAlert, X, MapPin, HeartHandshake } from "lucide-react";

export function UrgentHelpModal({ isOpen, onClose, urgentData }) {
  if (!isOpen) return null;

  const options = urgentData?.options?.length
    ? urgentData.options
    : [
        {
          title: "Local Official Emergency Services",
          description:
            "If you or someone else is in immediate physical danger, call your country's official emergency number (e.g., 112 in India/EU, 911 in US/Canada, 999 in UK) or go to the nearest emergency department.",
          channel: "Official Emergency Dispatch",
          availability: "24/7 Immediate",
        },
        {
          title: "Campus Security & Duty Welfare Officer (Demo Reference)",
          description:
            "Contact your university's official 24/7 Campus Security Desk or Duty Welfare Officer listed on your university ID card or official campus portal.",
          channel: "Official Campus Directory",
          availability: "24/7 (Verify your institution's official number)",
        },
        {
          title: "Walk-In Student Health & Counselling Triage",
          description:
            "Visit your campus Student Health or Counselling reception in person during operating hours and request an urgent same-day human check-in.",
          channel: "Walk-In Human Support",
          availability: "Campus Hours",
        },
      ];

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#122B3E]/60 backdrop-blur-sm p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="urgent-help-title"
    >
      <div className="w-full max-w-2xl rounded-2xl bg-white shadow-2xl border border-amber-200 overflow-hidden">
        <div className="flex items-start justify-between gap-4 bg-amber-50 border-b border-amber-200 px-6 py-5">
          <div className="flex items-start gap-3">
            <div className="rounded-xl bg-amber-100 p-2.5 text-amber-800">
              <ShieldAlert className="w-6 h-6" />
            </div>
            <div>
              <h2 id="urgent-help-title" className="text-lg font-bold text-[#122B3E]">
                Immediate Human & Emergency Support Options
              </h2>
              <p className="text-sm text-[#122B3E]/80 mt-1">
                You do not have to wait for an online form or automated analysis to reach human help.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close urgent help dialog"
            className="rounded-lg p-1.5 text-[#122B3E]/60 hover:bg-amber-100 hover:text-[#122B3E] transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 space-y-4 max-h-[75vh] overflow-y-auto">
          <div className="rounded-xl bg-[#F7F9F7] border border-[#DCEDE5] p-3.5 text-xs text-[#122B3E]/80 flex items-start gap-2.5">
            <AlertTriangle className="w-4 h-4 text-[#16856B] shrink-0 mt-0.5" />
            <span>
              <strong>Responsible AI Notice:</strong> UniGuide AI is a student support-navigation prototype. It
              does not diagnose conditions, generate clinical risk scores, or operate as an emergency dispatch service.
            </span>
          </div>

          <div className="space-y-3">
            {options.map((opt, i) => (
              <div
                key={i}
                className="rounded-xl border border-[#122B3E]/10 bg-white p-4 shadow-sm hover:border-[#16856B]/40 transition"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2 font-semibold text-[#122B3E]">
                    {i === 0 ? (
                      <PhoneCall className="w-4 h-4 text-amber-700" />
                    ) : i === 1 ? (
                      <MapPin className="w-4 h-4 text-[#16856B]" />
                    ) : (
                      <HeartHandshake className="w-4 h-4 text-[#16856B]" />
                    )}
                    <span>{opt.title}</span>
                  </div>
                  <span className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-[#DCEDE5] text-[#122B3E]">
                    {opt.availability}
                  </span>
                </div>
                <p className="text-sm text-[#122B3E]/75 mt-2 leading-relaxed">{opt.description}</p>
                <p className="text-xs font-medium text-[#16856B] mt-2">Channel: {opt.channel}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="flex items-center justify-end gap-3 bg-[#F7F9F7] border-t border-[#122B3E]/10 px-6 py-4">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 rounded-xl bg-[#122B3E] text-white text-sm font-semibold hover:bg-[#122B3E]/90 transition"
          >
            Return to UniGuide AI
          </button>
        </div>
      </div>
    </div>
  );
}
