import React, { useState } from "react";
import { ArrowRight, LifeBuoy, Loader2, Sparkles, AlertCircle } from "lucide-react";
import { StepProgress } from "../components/StepProgress";
import { ConversationChatbot } from "../components/ConversationChatbot";

const EXAMPLE_PROMPTS = [
  {
    label: "Fees & Exam Stress",
    text: "I am struggling to pay my university fees and cannot concentrate on my examinations.",
  },
  {
    label: "Speak to a Counsellor",
    text: "I would like to speak with a university counsellor.",
  },
  {
    label: "Hostel Accommodation",
    text: "I am facing problems with my hostel accommodation.",
  },
  {
    label: "Career & Internships",
    text: "I am confused about internships and career opportunities.",
  },
  {
    label: "Uncertain Input",
    text: "I do not know what to do.",
  },
];

const CHANNELS = ["Video Call", "In-person", "Phone", "Email/Portal"];
const STUDENT_TYPES = [
  { value: "all", label: "General Enrolled Student" },
  { value: "undergraduate", label: "Undergraduate Student" },
  { value: "postgraduate", label: "Postgraduate Student" },
  { value: "international", label: "International / Exchange Student" },
  { value: "hostel_resident", label: "On-Campus Hostel Resident" },
];
const ACCESSIBILITY_OPTIONS = [
  "Wheelchair Access",
  "Quiet Sensory Room",
  "Screen-Reader Portal",
  "Extended Appointment Time",
  "Captioning / Interpreter on Request",
];

const ALL_CATEGORIES = [
  "Academic Support",
  "Financial Assistance",
  "Emotional Wellbeing and Counselling",
  "Accommodation and Housing",
  "Career and Placement Support",
  "Administrative and Campus Support",
  "Accessibility and Disability Support",
  "Social Connection and Student Belonging",
];

export function CheckInPage({ initialForm, onAnalyze, onOpenUrgent, loading, error }) {
  const [message, setMessage] = useState(initialForm.message || "");
  const [preferredChannel, setPreferredChannel] = useState(initialForm.preferredChannel || "Video Call");
  const [studentType, setStudentType] = useState(initialForm.studentType || "all");
  const [accessibility, setAccessibility] = useState(initialForm.accessibility || []);
  const [mandatoryAccessibility, setMandatoryAccessibility] = useState(
    initialForm.mandatoryAccessibility || false
  );
  const [manualCategories, setManualCategories] = useState(initialForm.manualCategories || []);
  const [localError, setLocalError] = useState("");
  const [inputMode, setInputMode] = useState(initialForm.message ? "manual" : "chat");

  const toggleItem = (list, setList, value) => {
    setList(list.includes(value) ? list.filter((item) => item !== value) : [...list, value]);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!message.trim()) {
      setLocalError("Please describe your situation in a sentence or two before analysing.");
      return;
    }
    setLocalError("");
    onAnalyze({
      message: message.trim(),
      preferredChannel,
      studentType,
      accessibility,
      mandatoryAccessibility,
      manualCategories,
    });
  };

  const handleChatFinish = (concern) => {
    setLocalError("");
    onAnalyze({
      message: concern,
      preferredChannel,
      studentType,
      accessibility,
      mandatoryAccessibility,
      manualCategories,
    });
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 sm:py-10">
      <StepProgress currentStep="checkin" />

      <div className="rounded-3xl bg-white border border-[#122B3E]/10 shadow-soft p-6 sm:p-10 space-y-7">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold text-[#122B3E]">Student Support Check-in</h1>
            <p className="text-sm sm:text-base text-[#122B3E]/70 mt-1.5">
              Share what is on your mind in your own words. You can revise everything before anything is sent.
            </p>
          </div>
          <button
            type="button"
            onClick={onOpenUrgent}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs font-semibold hover:bg-amber-100 transition"
          >
            <LifeBuoy className="w-4 h-4 text-amber-700" />
            Need Urgent Help Now?
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="flex w-fit rounded-xl border border-[#122B3E]/10 bg-[#F7F9F7] p-1">
            <button
              type="button"
              onClick={() => setInputMode("chat")}
              aria-pressed={inputMode === "chat"}
              className={`rounded-lg px-3 py-2 text-xs font-semibold transition ${
                inputMode === "chat" ? "bg-white text-[#16856B] shadow-sm" : "text-[#122B3E]/65"
              }`}
            >
              Chat with Gemini
            </button>
            <button
              type="button"
              onClick={() => setInputMode("manual")}
              aria-pressed={inputMode === "manual"}
              className={`rounded-lg px-3 py-2 text-xs font-semibold transition ${
                inputMode === "manual" ? "bg-white text-[#16856B] shadow-sm" : "text-[#122B3E]/65"
              }`}
            >
              Write a check-in
            </button>
          </div>

          <div className={inputMode === "chat" ? "" : "hidden"}>
            <ConversationChatbot
              onFinish={handleChatFinish}
              onUseManualCheckIn={() => setInputMode("manual")}
            />
          </div>
          {inputMode === "manual" && (
            <>
              <div className="space-y-2.5">
                <label htmlFor="concern-input" className="block text-sm font-semibold text-[#122B3E]">
                  What would you like support with today? <span className="text-[#16856B]">*</span>
                </label>
                <textarea
                  id="concern-input"
                  rows={4}
                  value={message}
                  onChange={(e) => {
                    setMessage(e.target.value);
                    if (localError) setLocalError("");
                  }}
                  placeholder="Example: I am struggling to pay my university fees and cannot concentrate on my examinations..."
                  className="w-full rounded-2xl border border-[#122B3E]/20 bg-[#F7F9F7] px-4 py-3.5 text-sm sm:text-base text-[#122B3E] placeholder:text-[#122B3E]/40 focus:outline-none focus:ring-2 focus:ring-[#16856B] focus:bg-white transition"
                />
                <div className="flex flex-wrap items-center gap-2 pt-1">
                  <span className="inline-flex items-center gap-1 text-xs font-medium text-[#122B3E]/60">
                    <Sparkles className="w-3.5 h-3.5 text-[#16856B]" />
                    Try a demo scenario:
                  </span>
                  {EXAMPLE_PROMPTS.map((ex) => (
                    <button
                      key={ex.label}
                      type="button"
                      onClick={() => {
                        setMessage(ex.text);
                        setLocalError("");
                      }}
                      className="text-xs px-2.5 py-1 rounded-full bg-[#DCEDE5]/70 text-[#122B3E] hover:bg-[#DCEDE5] transition font-medium"
                    >
                      {ex.label}
                    </button>
                  ))}
                </div>
              </div>
              {(localError || error) && (
                <div
                  role="alert"
                  className="rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-800 flex items-center gap-2"
                >
                  <AlertCircle className="w-4 h-4 shrink-0" />
                  <span>{localError || error}</span>
                </div>
              )}
              <div className="pt-2 flex justify-end border-t border-[#122B3E]/10">
                <button
                  type="submit"
                  disabled={loading}
                  className="inline-flex items-center gap-2 px-6 py-3 rounded-2xl bg-[#16856B] text-white font-semibold text-sm sm:text-base hover:bg-[#116A55] disabled:opacity-60 transition shadow-sm"
                >
                  {loading ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      <span>Analysing Needs...</span>
                    </>
                  ) : (
                    <>
                      <span>Analyse My Needs</span>
                      <ArrowRight className="w-4 h-4" />
                    </>
                  )}
                </button>
              </div>
            </>
          )}

          {/* Preferences Grid */}
          <div className="grid sm:grid-cols-2 gap-5">
            <div className="space-y-2">
              <label htmlFor="channel-select" className="block text-sm font-semibold text-[#122B3E]">
                Preferred Communication Method
              </label>
              <select
                id="channel-select"
                value={preferredChannel}
                onChange={(e) => setPreferredChannel(e.target.value)}
                className="w-full rounded-xl border border-[#122B3E]/20 bg-white px-3.5 py-2.5 text-sm text-[#122B3E] focus:outline-none focus:ring-2 focus:ring-[#16856B]"
              >
                {CHANNELS.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-2">
              <label htmlFor="student-type-select" className="block text-sm font-semibold text-[#122B3E]">
                Student Context (Eligibility Filter)
              </label>
              <select
                id="student-type-select"
                value={studentType}
                onChange={(e) => setStudentType(e.target.value)}
                className="w-full rounded-xl border border-[#122B3E]/20 bg-white px-3.5 py-2.5 text-sm text-[#122B3E] focus:outline-none focus:ring-2 focus:ring-[#16856B]"
              >
                {STUDENT_TYPES.map((st) => (
                  <option key={st.value} value={st.value}>
                    {st.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Accessibility Requirements */}
          <div className="space-y-2.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-sm font-semibold text-[#122B3E]">
                Accessibility Requirements (Optional)
              </span>
              <label className="inline-flex items-center gap-2 text-xs text-[#122B3E]/80 cursor-pointer">
                <input
                  type="checkbox"
                  checked={mandatoryAccessibility}
                  onChange={(e) => setMandatoryAccessibility(e.target.checked)}
                  className="rounded border-[#122B3E]/30 text-[#16856B] focus:ring-[#16856B]"
                />
                Require departments to meet all selected options
              </label>
            </div>
            <div className="flex flex-wrap gap-2">
              {ACCESSIBILITY_OPTIONS.map((opt) => {
                const selected = accessibility.includes(opt);
                return (
                  <button
                    key={opt}
                    type="button"
                    onClick={() => toggleItem(accessibility, setAccessibility, opt)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-medium border transition ${
                      selected
                        ? "bg-[#122B3E] text-white border-[#122B3E]"
                        : "bg-[#F7F9F7] text-[#122B3E]/80 border-[#122B3E]/15 hover:border-[#16856B]"
                    }`}
                  >
                    {opt}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Manual Support Category Selection */}
          <div className="space-y-2.5">
            <span className="block text-sm font-semibold text-[#122B3E]">
              Manual Support Categories (Optional — supplement or override AI detection)
            </span>
            <div className="flex flex-wrap gap-2">
              {ALL_CATEGORIES.map((cat) => {
                const selected = manualCategories.includes(cat);
                return (
                  <button
                    key={cat}
                    type="button"
                    onClick={() => toggleItem(manualCategories, setManualCategories, cat)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-medium border transition ${
                      selected
                        ? "bg-[#16856B] text-white border-[#16856B]"
                        : "bg-white text-[#122B3E]/80 border-[#122B3E]/15 hover:border-[#16856B]"
                    }`}
                  >
                    {cat}
                  </button>
                );
              })}
            </div>
          </div>

          <p className="border-t border-[#122B3E]/10 pt-3 text-xs text-[#122B3E]/60">
            Messages used for analysis are scrubbed for obvious emails/phone numbers and never create a clinical diagnosis.
          </p>
        </form>
      </div>
    </div>
  );
}
