import React, { useState } from "react";
import { ArrowLeft, CheckCircle2, Eye, Lock, Loader2, ShieldCheck, AlertCircle } from "lucide-react";
import { StepProgress } from "../components/StepProgress";

export function ReferralConsentPage({
  department,
  selectedCategories,
  formInput,
  analysis,
  onSubmitReferral,
  onDeclineConsent,
  onBack,
  loading,
  error,
}) {
  const [summary, setSummary] = useState(analysis?.sanitized_text || formInput.message || "");
  const [studentName, setStudentName] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [email, setEmail] = useState("");
  const [consentGiven, setConsentGiven] = useState(false);
  const [localError, setLocalError] = useState("");
  const [declinedNotice, setDeclinedNotice] = useState(false);

  if (!department) return null;

  const sharedFields = [
    "Student name and email address for referral contact",
    "Phone number for referral contact",
    `Selected Support Categories: ${selectedCategories.join(", ")}`,
    `Preferred Communication Channel: ${formInput.preferredChannel}`,
    `Accessibility Preferences: ${
      formInput.accessibility?.length ? formInput.accessibility.join(", ") : "None specified"
    }`,
    "Your edited referral summary below (no raw browsing history or internal ML logs)",
  ];

  const contactPreviewFields = [
    `Name: ${studentName.trim() || "Not entered"}`,
    `Phone: ${phoneNumber.trim() || "Not entered"}`,
    `Email: ${email.trim() || "Not entered"}`,
  ];

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!studentName.trim()) {
      setLocalError("Please enter your name.");
      return;
    }
    if (!/^\+?[0-9][0-9 .()\-]{5,30}$/.test(phoneNumber.trim())) {
      setLocalError("Please enter a valid phone number, including country code if needed.");
      return;
    }
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.trim())) {
      setLocalError("Please enter a valid email address.");
      return;
    }
    if (!summary.trim() || summary.trim().length < 10) {
      setLocalError("Please provide a brief referral summary of at least 10 characters.");
      return;
    }
    if (!consentGiven) {
      setLocalError("Please check the explicit consent box before submitting your demonstration referral.");
      return;
    }
    setLocalError("");
    onSubmitReferral({
      department_id: department.department_id,
      student_name: studentName.trim(),
      phone_number: phoneNumber.trim(),
      email: email.trim(),
      support_categories: selectedCategories,
      referral_summary: summary.trim(),
      shared_fields: sharedFields,
      preferred_channel: formInput.preferredChannel,
      accessibility_needs: formInput.accessibility || [],
      consent_given: true,
    });
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 sm:py-10">
      <StepProgress currentStep="consent" />

      <div className="rounded-3xl bg-white border border-[#122B3E]/10 shadow-soft p-6 sm:p-10 space-y-7">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full bg-[#DCEDE5] text-[#122B3E] mb-2">
              <ShieldCheck className="w-3.5 h-3.5 text-[#16856B]" />
              Simulated Demonstration Referral
            </span>
            <h1 className="text-2xl sm:text-3xl font-bold text-[#122B3E]">Review & Explicit Consent</h1>
            <p className="text-sm text-[#122B3E]/70 mt-1">
              Selected Department:{" "}
              <span className="font-semibold text-[#122B3E]">{department.department_name}</span> (
              {department.estimated_waiting_label})
            </p>
          </div>
          <button
            type="button"
            onClick={onBack}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-[#122B3E]/20 text-xs font-semibold text-[#122B3E] hover:bg-[#F7F9F7] transition"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            Choose Another Service
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-4">
            <div>
              <h2 className="text-sm font-semibold text-[#122B3E]">Referral Contact Details</h2>
              <p className="text-xs text-[#122B3E]/65 mt-1">
                These details are saved with this simulated referral so its status can be followed up.
              </p>
            </div>
            <div className="grid sm:grid-cols-3 gap-3">
              <div className="space-y-1.5">
                <label htmlFor="student-name" className="block text-xs font-semibold text-[#122B3E]">
                  Full Name
                </label>
                <input
                  id="student-name"
                  type="text"
                  autoComplete="name"
                  required
                  maxLength={128}
                  value={studentName}
                  onChange={(e) => {
                    setStudentName(e.target.value);
                    if (localError) setLocalError("");
                  }}
                  className="w-full rounded-xl border border-[#122B3E]/20 bg-white px-3.5 py-2.5 text-sm text-[#122B3E]"
                />
              </div>
              <div className="space-y-1.5">
                <label htmlFor="student-phone" className="block text-xs font-semibold text-[#122B3E]">
                  Phone Number
                </label>
                <input
                  id="student-phone"
                  type="tel"
                  autoComplete="tel"
                  required
                  maxLength={32}
                  value={phoneNumber}
                  onChange={(e) => {
                    setPhoneNumber(e.target.value);
                    if (localError) setLocalError("");
                  }}
                  placeholder="+1 555 123 4567"
                  className="w-full rounded-xl border border-[#122B3E]/20 bg-[#F7F9F7] px-3.5 py-2.5 text-sm text-[#122B3E]"
                />
              </div>
              <div className="space-y-1.5">
                <label htmlFor="student-email" className="block text-xs font-semibold text-[#122B3E]">
                  Email Address
                </label>
                <input
                  id="student-email"
                  type="email"
                  autoComplete="email"
                  required
                  maxLength={254}
                  value={email}
                  onChange={(e) => {
                    setEmail(e.target.value);
                    if (localError) setLocalError("");
                  }}
                  className="w-full rounded-xl border border-[#122B3E]/20 bg-white px-3.5 py-2.5 text-sm text-[#122B3E]"
                />
              </div>
            </div>
          </div>

          {/* Editable referral summary */}
          <div className="space-y-2">
            <label htmlFor="referral-summary" className="block text-sm font-semibold text-[#122B3E]">
              Editable Referral Summary
            </label>
            <p className="text-xs text-[#122B3E]/65">
              Edit or shorten this summary so you share only what you feel comfortable sharing.
            </p>
            <textarea
              id="referral-summary"
              rows={4}
              value={summary}
              onChange={(e) => {
                setSummary(e.target.value);
                if (localError) setLocalError("");
              }}
              className="w-full rounded-2xl border border-[#122B3E]/20 bg-[#F7F9F7] px-4 py-3 text-sm text-[#122B3E] focus:outline-none focus:ring-2 focus:ring-[#16856B] focus:bg-white transition"
            />
          </div>

          {/* Information-sharing preview */}
          <div className="rounded-2xl bg-[#F7F9F7] border border-[#DCEDE5] p-5 space-y-3">
            <div className="flex items-center gap-2 text-sm font-bold text-[#122B3E]">
              <Eye className="w-4 h-4 text-[#16856B]" />
              <span>Information-Sharing Preview</span>
            </div>
            <ul className="space-y-1.5 text-xs sm:text-sm text-[#122B3E]/80">
              {[...contactPreviewFields, ...sharedFields].map((item) => (
                <li key={item} className="flex items-start gap-2">
                  <CheckCircle2 className="w-4 h-4 text-[#16856B] shrink-0 mt-0.5" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
            <div className="pt-2 border-t border-[#122B3E]/10 text-xs text-[#122B3E]/70 flex items-start gap-2">
              <Lock className="w-4 h-4 text-[#16856B] shrink-0 mt-0.5" />
              <span>
                <strong>Privacy & Prototype Notice:</strong> Your details and referral summary are saved in the
                local demonstration database after consent. This prototype does not send them to a university
                system or notify real staff.
              </span>
            </div>
          </div>

          {/* Explicit consent checkbox */}
          <label className="flex items-start gap-3 rounded-2xl border border-[#122B3E]/20 p-4 cursor-pointer hover:border-[#16856B] transition bg-white">
            <input
              type="checkbox"
              required
              checked={consentGiven}
              onChange={(e) => {
                setConsentGiven(e.target.checked);
                setDeclinedNotice(false);
                if (localError) setLocalError("");
              }}
              className="mt-1 rounded border-[#122B3E]/30 text-[#16856B] focus:ring-[#16856B]"
            />
            <span className="text-xs sm:text-sm text-[#122B3E]/85 leading-relaxed">
              I have reviewed the information-sharing preview above and give my{" "}
              <strong>explicit consent</strong> to submit this simulated demonstration referral to{" "}
              <strong>{department.department_name}</strong>.
            </span>
          </label>

          {declinedNotice && (
            <div className="rounded-2xl bg-[#DCEDE5]/60 border border-[#16856B]/30 p-4 text-xs sm:text-sm text-[#122B3E]">
              <strong>No referral submitted.</strong> Your choice is respected — you can still use the service
              details and interim resources from your Support Pathway without sharing anything.
            </div>
          )}

          {(localError || error) && (
            <div
              role="alert"
              className="rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-800 flex items-center gap-2"
            >
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{localError || error}</span>
            </div>
          )}

          <div className="pt-2 flex flex-wrap items-center justify-between gap-3 border-t border-[#122B3E]/10">
            <button
              type="button"
              onClick={() => {
                setDeclinedNotice(true);
                if (onDeclineConsent) onDeclineConsent();
              }}
              className="px-4 py-2.5 rounded-xl border border-[#122B3E]/20 text-xs sm:text-sm font-semibold text-[#122B3E]/80 hover:bg-[#F7F9F7] transition"
            >
              Explore Without Consenting
            </button>

            <button
              type="submit"
              disabled={loading}
              className="inline-flex items-center gap-2 px-6 py-3 rounded-2xl bg-[#16856B] text-white font-semibold text-sm sm:text-base hover:bg-[#116A55] disabled:opacity-60 transition shadow-sm"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Submitting Referral...</span>
                </>
              ) : (
                <span>Submit Referral</span>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
