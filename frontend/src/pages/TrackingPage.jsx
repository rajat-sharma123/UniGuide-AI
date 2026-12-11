import React, { useEffect, useState } from "react";
import {
  CheckCircle2,
  Clock,
  Search,
  XCircle,
  AlertCircle,
  KeyRound,
  BellRing,
  Download,
  Printer,
  FileText,
  CalendarCheck,
} from "lucide-react";
import { StepProgress } from "../components/StepProgress";
import {
  appointmentTotal,
  downloadReceiptPng,
  printReceiptPdf,
  receiptDetails,
  receiptDownloadUrl,
} from "../utils/receipt";

const LIFECYCLE = ["Draft", "Submitted", "Accepted", "Appointment Scheduled", "Connected"];
const APPOINTMENT_FIELDS = [
  { name: "date", label: "Appointment Date", type: "date" },
  { name: "time", label: "Appointment Time (campus local)", type: "time" },
  { name: "venue", label: "Where (Venue / Room)", type: "text", maxLength: 160 },
  { name: "route_head", label: "Head of Council", type: "text", maxLength: 128 },
  { name: "with_whom", label: "With Whom (Counselor / Specialist)", type: "text", maxLength: 128 },
];

function defaultAppointmentState(referral) {
  const fallback = referral?.default_appointment || {};
  return {
    date: referral?.appointment?.date || fallback.date || "",
    time: (referral?.appointment?.time || fallback.time || "").slice(0, 5),
    venue: referral?.appointment?.venue || fallback.venue || referral?.default_venue || "",
    route_head: referral?.appointment?.route_head || fallback.route_head || referral?.council_head || "",
    with_whom: referral?.appointment?.with_whom || fallback.with_whom || referral?.default_specialist || "",
  };
}

const NEXT_STATUS_OPTIONS = {
  Submitted: ["Accepted", "Follow-up Required", "Cancelled", "Declined"],
  Accepted: ["Appointment Scheduled", "Follow-up Required", "Cancelled", "Declined"],
  "Appointment Scheduled": ["Connected", "Follow-up Required", "Cancelled", "Declined"],
  "Follow-up Required": ["Accepted", "Appointment Scheduled", "Connected", "Cancelled", "Declined"],
  Connected: ["Follow-up Required"],
};

export function TrackingPage({
  referral,
  accessToken,
  onLookup,
  onFollowUp,
  onCancel,
  onUpdateStatus,
  onStartNew,
  loading,
  error,
}) {
  const [lookupRef, setLookupRef] = useState(referral?.reference_number || "");
  const [lookupToken, setLookupToken] = useState(accessToken || "");
  const [followUpNote, setFollowUpNote] = useState(
    "Checking in for an update or interim human support slot."
  );
  const [appointment, setAppointment] = useState(() => defaultAppointmentState(referral));
  const [printNotice, setPrintNotice] = useState("");
  useEffect(() => {
    setAppointment(defaultAppointmentState(referral));
    setPrintNotice("");
  }, [
    referral?.reference_number,
    referral?.council_head,
    referral?.default_venue,
    referral?.default_specialist,
    referral?.default_appointment?.date,
  ]);
  useEffect(() => {
    if (referral?.reference_number) setLookupRef(referral.reference_number);
    if (accessToken) setLookupToken(accessToken);
  }, [referral?.reference_number, accessToken]);

  const statusBadgeColor = (st) => {
    if (st === "Connected") return "bg-[#16856B] text-white";
    if (st === "Cancelled" || st === "Declined") return "bg-red-100 text-red-900";
    if (st === "Follow-up Required") return "bg-amber-100 text-amber-900";
    return "bg-[#DCEDE5] text-[#122B3E]";
  };

  const currentIdx = referral ? LIFECYCLE.indexOf(referral.status) : -1;
  const nextStatusOptions = NEXT_STATUS_OPTIONS[referral?.status] || [];
  const appointmentReady = Object.values(appointment).every((value) => String(value || "").trim());
  const totalAppointments = appointmentTotal(referral);
  const totalOverallAppointments = referral?.total_appointments_all_referrals ?? totalAppointments;
  const details = referral ? receiptDetails(referral) : [];
  const handleLookupSubmit = (e) => {
    e.preventDefault();
    if (!lookupRef.trim() || !lookupToken.trim()) return;
    onLookup(lookupRef.trim(), lookupToken.trim());
  };
  const handleStatusUpdate = (nextStatus) => {
    onUpdateStatus(referral.reference_number, {
      status: nextStatus,
      actor: "Demo Support Staff",
      ...(nextStatus === "Appointment Scheduled" && {
        appointment,
        appointment_window: appointment.date + " " + appointment.time,
      }),
    }, accessToken);
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8 sm:py-10 space-y-6">
      <StepProgress currentStep="tracking" />

      {/* Lookup box */}
      <div className="rounded-3xl bg-white border border-[#122B3E]/10 shadow-card p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h1 className="text-xl sm:text-2xl font-bold text-[#122B3E]">Closed-Loop Referral Tracking</h1>
            <p className="text-xs sm:text-sm text-[#122B3E]/70">
              Track progress using your unique reference number and private access token.
            </p>
          </div>
          <button
            type="button"
            onClick={onStartNew}
            className="text-xs font-semibold text-[#16856B] hover:underline"
          >
            + Start New Check-in
          </button>
        </div>

        <form onSubmit={handleLookupSubmit} className="grid sm:grid-cols-12 gap-3 items-end">
          <div className="sm:col-span-5 space-y-1">
            <label htmlFor="ref-id-input" className="text-xs font-semibold text-[#122B3E]">
              Reference Number
            </label>
            <input
              id="ref-id-input"
              type="text"
              required
              value={lookupRef}
              onChange={(e) => setLookupRef(e.target.value)}
              placeholder="e.g. SR-261210-A1B2C3"
              className="w-full rounded-xl border border-[#122B3E]/20 bg-[#F7F9F7] px-3.5 py-2 text-sm text-[#122B3E]"
            />
          </div>
          <div className="sm:col-span-5 space-y-1">
            <label htmlFor="ref-token-input" className="text-xs font-semibold text-[#122B3E]">
              Private Access Token
            </label>
            <input
              id="ref-token-input"
              type="text"
              required
              value={lookupToken}
              onChange={(e) => setLookupToken(e.target.value)}
              placeholder="Paste access token"
              className="w-full rounded-xl border border-[#122B3E]/20 bg-[#F7F9F7] px-3.5 py-2 text-sm text-[#122B3E]"
            />
          </div>
          <div className="sm:col-span-2">
            <button
              type="submit"
              disabled={loading}
              className="w-full inline-flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-xl bg-[#122B3E] text-white text-sm font-semibold hover:bg-[#122B3E]/90 transition"
            >
              <Search className="w-4 h-4" />
              <span>Lookup</span>
            </button>
          </div>
        </form>

        {error && (
          <div
            role="alert"
            className="rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-800 flex items-center gap-2"
          >
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </div>

      {!referral ? (
        <div className="rounded-3xl bg-white border border-[#122B3E]/10 p-10 text-center space-y-3">
          <p className="text-base font-semibold text-[#122B3E]">No active referral loaded yet.</p>
          <p className="text-sm text-[#122B3E]/70">
            Complete a Support Check-in to create a simulated demonstration referral, or enter an existing
            reference number and access token above.
          </p>
        </div>
      ) : (
        <div className="rounded-3xl bg-white border border-[#122B3E]/10 shadow-soft p-6 sm:p-9 space-y-7">
          {/* Header */}
          <div className="flex flex-wrap items-start justify-between gap-4 border-b border-[#122B3E]/10 pb-5">
            <div className="space-y-1.5">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-[#F7F9F7] border border-[#122B3E]/15 text-[#122B3E]">
                  {referral.reference_number}
                </span>
                <span className={`text-xs font-bold px-3 py-0.5 rounded-full ${statusBadgeColor(referral.status)}`}>
                  {referral.status}
                </span>
                <span className="text-[11px] text-[#122B3E]/55">Simulated Referral</span>
              </div>
              <h2 className="text-2xl font-bold text-[#122B3E]">{referral.department_name}</h2>
              {referral.council_head && (
                <p className="text-xs font-medium text-[#122B3E]/75">
                  Head of Council: <span className="font-semibold text-[#122B3E]">{referral.council_head}</span>
                </p>
              )}
              <div className="flex flex-wrap items-center gap-2 pt-1">
                <span className="inline-flex items-center gap-1.5 rounded-lg bg-[#DCEDE5]/80 px-2.5 py-1 text-xs font-semibold text-[#122B3E]">
                  <CalendarCheck className="w-3.5 h-3.5 text-[#16856B]" />
                  Appointments (This Referral): {totalAppointments}
                </span>
                <span className="inline-flex items-center gap-1.5 rounded-lg bg-[#F7F9F7] border border-[#122B3E]/15 px-2.5 py-1 text-xs font-semibold text-[#122B3E]">
                  Total Appointments (All Referrals): {totalOverallAppointments}
                </span>
                {details.length > 0 && (
                  <a href="#appointment-receipt" className="text-xs font-semibold text-[#16856B] underline">
                    View & Download Receipt
                  </a>
                )}
              </div>
              <p className="text-xs text-[#122B3E]/65">
                Categories: {referral.support_categories?.join(", ")} • Channel: {referral.preferred_channel}
              </p>
              <div className="mt-3 rounded-xl bg-[#F7F9F7] border border-[#122B3E]/10 p-3 text-xs">
                <div className="font-semibold text-[#122B3E] mb-1">Referral Contact</div>
                <div>{referral.student_name || "Name not provided"}</div>
                <div>{referral.phone_number || "Phone not provided"}</div>
                <div>{referral.email || "Email not provided"}</div>
              </div>
            </div>

            {accessToken && (
              <div className="rounded-xl bg-[#F7F9F7] border border-[#122B3E]/10 px-3.5 py-2 text-xs">
                <div className="flex items-center gap-1 font-semibold text-[#122B3E]">
                  <KeyRound className="w-3.5 h-3.5 text-[#16856B]" />
                  <span>Private Access Token (Keep Safe)</span>
                </div>
                <code className="text-[11px] text-[#122B3E]/75 break-all">{accessToken}</code>
                <div className="mt-1 text-[10px] text-[#122B3E]/55">
                  Lookup details are kept in this browser tab for reloads and cleared when the tab closes.
                </div>
              </div>
            )}
          </div>

          {/* Visual Lifecycle Bar */}
          <div className="space-y-3">
            <div className="text-xs font-bold uppercase tracking-wider text-[#122B3E]/60">
              Referral Progress
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5">
              {LIFECYCLE.map((step, i) => {
                const completed =
                  currentIdx >= i ||
                  (referral.status === "Follow-up Required" && i <= 1) ||
                  referral.status === "Connected";
                const isCurrent = referral.status === step;
                return (
                  <div
                    key={step}
                    className={`rounded-2xl p-3 border text-xs transition ${
                      isCurrent
                        ? "bg-[#122B3E] text-white border-[#122B3E]"
                        : completed
                        ? "bg-[#DCEDE5]/70 text-[#122B3E] border-[#16856B]/40"
                        : "bg-[#F7F9F7] text-[#122B3E]/50 border-[#122B3E]/10"
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-bold">0{i + 1}</span>
                      {completed && <CheckCircle2 className="w-3.5 h-3.5 text-[#16856B]" />}
                    </div>
                    <div className="font-semibold leading-tight">{step}</div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Next Action */}
          <div className="rounded-2xl bg-[#F7F9F7] border border-[#DCEDE5] p-4 flex items-start gap-3">
            <Clock className="w-5 h-5 text-[#16856B] shrink-0 mt-0.5" />
            <div>
              <div className="text-xs font-bold uppercase tracking-wider text-[#16856B]">Next Action</div>
              <p className="text-sm text-[#122B3E] font-medium mt-0.5">{referral.next_action}</p>
            </div>
          </div>

          {nextStatusOptions.length > 0 && (
            <section className="rounded-2xl border border-[#16856B]/25 bg-[#DCEDE5]/40 p-5 space-y-3">
              <div>
                <h3 className="text-sm font-bold text-[#122B3E]">Demo Staff Status Simulator</h3>
                <p className="mt-1 text-xs text-[#122B3E]/70">
                  Simulate the next support-desk update for this referral. No real university staff are notified.
                  {referral.status === "Submitted" && (
                    <span className="block mt-1 font-semibold text-[#16856B]">
                      Step 1: Click “Advance to Accepted” to unlock appointment scheduling.
                    </span>
                  )}
                </p>
              </div>
              {nextStatusOptions.includes("Appointment Scheduled") && (
                <div className="grid gap-3 sm:grid-cols-2">
                  {APPOINTMENT_FIELDS.map(({ name, label, type, maxLength }) => (
                    <label key={name} className="space-y-1 text-xs font-semibold text-[#122B3E]">
                      <span>{label}</span>
                      <input
                        type={type}
                        maxLength={maxLength}
                        value={appointment[name]}
                        onChange={(event) =>
                          setAppointment({ ...appointment, [name]: event.target.value })
                        }
                        className="w-full rounded-xl border border-[#122B3E]/20 bg-white px-3.5 py-2 text-sm font-normal"
                      />
                    </label>
                  ))}
                </div>
              )}
              <div className="flex flex-wrap gap-2">
                {nextStatusOptions.map((nextStatus) => (
                  <button
                    key={nextStatus}
                    type="button"
                    disabled={loading || (nextStatus === "Appointment Scheduled" && !appointmentReady)}
                    onClick={() => handleStatusUpdate(nextStatus)}
                    className="rounded-xl bg-[#16856B] px-3.5 py-2 text-xs font-semibold text-white hover:bg-[#116A55] disabled:opacity-50"
                  >
                    {nextStatus === "Appointment Scheduled" ? "Book Appointment" : "Advance to " + nextStatus}
                  </button>
                ))}
              </div>
            </section>
          )}

          {/* Event Timeline */}
          <div className="space-y-3">
            <h3 className="text-sm font-bold text-[#122B3E]">Activity Timeline</h3>
            <ol className="space-y-3 border-l-2 border-[#DCEDE5] pl-4 ml-1.5">
              {referral.events?.map((ev) => (
                <li key={ev.id} className="relative">
                  <span className="absolute -left-[22px] top-1 w-2.5 h-2.5 rounded-full bg-[#16856B] ring-4 ring-white" />
                  <div className="flex flex-wrap items-center gap-2 text-xs">
                    <span className="font-bold text-[#122B3E]">{ev.status}</span>
                    <span className="text-[#122B3E]/55">by {ev.actor}</span>
                    <span className="text-[#122B3E]/45">
                      {ev.created_at ? new Date(ev.created_at).toLocaleString() : ""}
                    </span>
                  </div>
                  <p className="text-xs sm:text-sm text-[#122B3E]/80 mt-0.5">{ev.note}</p>
                </li>
              ))}
            </ol>
          </div>

          {/* Student Actions: Follow-up & Cancel */}
          {!["Cancelled", "Declined"].includes(referral.status) && (
            <div className="rounded-2xl border border-[#122B3E]/15 p-5 space-y-4 bg-[#F7F9F7]/60">
              <div className="text-sm font-bold text-[#122B3E]">Student Actions</div>
              <div className="flex flex-col sm:flex-row gap-3">
                <input
                  type="text"
                  value={followUpNote}
                  onChange={(e) => setFollowUpNote(e.target.value)}
                  aria-label="Follow-up note"
                  className="flex-1 rounded-xl border border-[#122B3E]/20 bg-white px-3.5 py-2 text-sm text-[#122B3E]"
                />
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => onFollowUp(referral.reference_number, accessToken, followUpNote)}
                  className="inline-flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-xl bg-[#16856B] text-white text-sm font-semibold hover:bg-[#116A55] transition"
                >
                  <BellRing className="w-4 h-4" />
                  <span>Request Follow-up</span>
                </button>
                <button
                  type="button"
                  disabled={loading}
                  onClick={() =>
                    onCancel(referral.reference_number, accessToken, "Student cancelled this referral.")
                  }
                  className="inline-flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-xl border border-red-300 bg-white text-red-700 text-sm font-semibold hover:bg-red-50 transition"
                >
                  <XCircle className="w-4 h-4" />
                  <span>Cancel Referral</span>
                </button>
              </div>
            </div>
          )}

          {details.length > 0 && (
            <section id="appointment-receipt" className="scroll-mt-24 space-y-4 rounded-2xl border border-[#16856B]/25 bg-[#F7F9F7] p-5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h3 className="text-base font-bold text-[#122B3E]">Appointment Receipt</h3>
                  <p className="text-xs text-[#122B3E]/70">
                    {referral.is_simulated ? "Simulated appointment record" : "Appointment record"}
                    {totalAppointments === 0 && " • Pre-assigned slot (update anytime via Staff Status Simulator above)"}
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    type="button"
                    onClick={() => downloadReceiptPng(referral, details)}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-[#16856B] px-3.5 py-2 text-xs sm:text-sm font-semibold text-white hover:bg-[#116A55] transition"
                  >
                    <Download className="h-4 w-4" />
                    Download Receipt (PNG)
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      const opened = printReceiptPdf(referral, details);
                      if (!opened) {
                        setPrintNotice("Popup was blocked by the browser. Use Download HTML or PNG instead.");
                      } else {
                        setPrintNotice("");
                      }
                    }}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#122B3E]/20 bg-white px-3.5 py-2 text-xs sm:text-sm font-semibold text-[#122B3E] hover:bg-[#DCEDE5]/50 transition"
                  >
                    <Printer className="h-4 w-4 text-[#16856B]" />
                    Print / Save PDF
                  </button>
                  <a
                    href={receiptDownloadUrl(referral, details)}
                    download={referral.reference_number + "-appointment-receipt.html"}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-[#122B3E]/20 bg-white px-3.5 py-2 text-xs sm:text-sm font-semibold text-[#122B3E] hover:bg-[#DCEDE5]/50 transition"
                  >
                    <FileText className="h-4 w-4 text-[#16856B]" />
                    Download HTML
                  </a>
                </div>
              </div>
              {printNotice && (
                <p className="text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-xl px-3 py-2">
                  {printNotice}
                </p>
              )}
              <dl className="grid gap-3 rounded-xl bg-white border border-[#122B3E]/10 p-4 text-sm text-[#122B3E] sm:grid-cols-2">
                {details.map(([label, value]) => (
                  <div key={label} className="border-b border-[#122B3E]/5 pb-2 last:border-b-0">
                    <dt className="text-xs font-semibold text-[#122B3E]/65">{label}</dt>
                    <dd className="break-words font-medium mt-0.5">{value}</dd>
                  </div>
                ))}
              </dl>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
