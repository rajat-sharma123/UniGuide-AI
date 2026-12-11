import React from "react";
import { motion } from "framer-motion";
import {
  ArrowRight,
  BookOpen,
  Briefcase,
  Building2,
  CheckCircle2,
  HeartHandshake,
  Home,
  LifeBuoy,
  Lock,
  ShieldCheck,
  Sparkles,
  Users,
  Wallet,
  Accessibility,
} from "lucide-react";

const SUPPORT_CATEGORIES = [
  {
    name: "Academic Support",
    desc: "Course advising, exam accommodations, grading, and study recovery.",
    icon: BookOpen,
    trained: true,
  },
  {
    name: "Financial Assistance",
    desc: "Tuition payment plans, bursaries, scholarships, and emergency aid.",
    icon: Wallet,
    trained: true,
  },
  {
    name: "Emotional Wellbeing & Counselling",
    desc: "Stress, anxiety, burnout, and confidential campus counselling intake.",
    icon: HeartHandshake,
    trained: true,
  },
  {
    name: "Accommodation & Housing",
    desc: "Hostel issues, room transfers, lease questions, and roommate mediation.",
    icon: Home,
    trained: true,
  },
  {
    name: "Career & Placement Support",
    desc: "Internships, CV feedback, career uncertainty, and interview readiness.",
    icon: Briefcase,
    trained: true,
  },
  {
    name: "Administrative & Campus Support",
    desc: "Enrolment letters, IT/WiFi, campus facilities, and registrar tasks.",
    icon: Building2,
    trained: true,
  },
  {
    name: "Accessibility & Disability Support",
    desc: "Exam adjustments, mobility access, and sensory accommodations (manual selection).",
    icon: Accessibility,
    trained: false,
  },
  {
    name: "Social Connection & Belonging",
    desc: "Peer mentorship, clubs, and first-year transition circles (manual selection).",
    icon: Users,
    trained: false,
  },
];

export function LandingPage({ onStartJourney, onOpenUrgent, onNavigate }) {
  return (
    <div className="space-y-16 pb-16">
      {/* Hero Section */}
      <section className="pt-8 sm:pt-14">
        <div className="max-w-6xl mx-auto px-4 sm:px-6">
          <div className="rounded-3xl bg-white border border-[#122B3E]/10 shadow-soft p-8 sm:p-12 lg:p-14 relative overflow-hidden">
            <div className="absolute -right-24 -top-24 w-72 h-72 rounded-full bg-[#DCEDE5]/60 blur-2xl pointer-events-none" />
            <div className="relative z-10 grid lg:grid-cols-12 gap-10 items-center">
              <div className="lg:col-span-7 space-y-6">
                <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-[#DCEDE5] text-[#122B3E] text-xs font-semibold">
                  <Sparkles className="w-3.5 h-3.5 text-[#16856B]" />
                  <span>Every Student. The Right Support. The Right Time.</span>
                </div>

                <h1 className="text-3xl sm:text-5xl font-extrabold text-[#122B3E] leading-[1.12]">
                  The Right Support Starts Here.
                </h1>

                <p className="text-base sm:text-lg text-[#122B3E]/75 leading-relaxed max-w-2xl">
                  Finding help is not the outcome. Receiving help is. UniGuide AI helps university
                  students navigate 12 fragmented support departments in minutes — with explainable
                  machine learning, waiting-time bridges, and consent-first referral tracking.
                </p>

                <div className="flex flex-wrap items-center gap-3 pt-2">
                  <button
                    type="button"
                    onClick={onStartJourney}
                    className="inline-flex items-center gap-2 px-6 py-3.5 rounded-2xl bg-[#16856B] text-white font-semibold text-base shadow-md hover:bg-[#116A55] transition"
                  >
                    <span>Start My Support Journey</span>
                    <ArrowRight className="w-4 h-4" />
                  </button>

                  <button
                    type="button"
                    onClick={() => onNavigate("tracking")}
                    className="inline-flex items-center gap-2 px-5 py-3.5 rounded-2xl bg-[#F7F9F7] border border-[#122B3E]/15 text-[#122B3E] font-semibold text-sm hover:bg-[#DCEDE5]/50 transition"
                  >
                    Track Existing Referral
                  </button>
                </div>

                <div className="pt-2 flex flex-wrap items-center gap-x-6 gap-y-2 text-xs text-[#122B3E]/65">
                  <span className="inline-flex items-center gap-1.5">
                    <ShieldCheck className="w-4 h-4 text-[#16856B]" />
                    Consent-based referrals only
                  </span>
                  <span className="inline-flex items-center gap-1.5">
                    <Lock className="w-4 h-4 text-[#16856B]" />
                    No clinical diagnosis or risk scoring
                  </span>
                </div>
              </div>

              <div className="lg:col-span-5">
                <div className="rounded-2xl bg-[#F7F9F7] border border-[#DCEDE5] p-6 space-y-4">
                  <div className="text-xs font-bold uppercase tracking-wider text-[#16856B]">
                    Why Campus Navigation Matters
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="rounded-xl bg-white p-4 border border-[#122B3E]/10">
                      <div className="text-2xl font-extrabold text-[#122B3E]">12</div>
                      <div className="text-xs text-[#122B3E]/70 mt-1">
                        University support departments unified
                      </div>
                    </div>
                    <div className="rounded-xl bg-white p-4 border border-[#122B3E]/10">
                      <div className="text-2xl font-extrabold text-[#16856B]">~3 wks</div>
                      <div className="text-xs text-[#122B3E]/70 mt-1">
                        Typical wait bridged with interim human support
                      </div>
                    </div>
                  </div>
                  <div className="rounded-xl bg-white p-4 border border-[#122B3E]/10 space-y-2">
                    <div className="text-xs font-semibold text-[#122B3E]">
                      Need immediate human assistance right now?
                    </div>
                    <p className="text-xs text-[#122B3E]/70">
                      Urgent support options are always one click away — never gated behind forms or AI predictions.
                    </p>
                    <button
                      type="button"
                      onClick={onOpenUrgent}
                      className="inline-flex items-center gap-1.5 text-xs font-semibold text-amber-800 hover:underline"
                    >
                      <LifeBuoy className="w-3.5 h-3.5" />
                      View Immediate Human & Emergency Options
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="mb-8">
          <h2 className="text-2xl sm:text-3xl font-bold text-[#122B3E]">How UniGuide AI Works</h2>
          <p className="text-sm sm:text-base text-[#122B3E]/70 mt-1.5">
            One clear pathway from sharing your concern to connecting with the right human support.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-5">
          {[
            {
              step: "01",
              title: "Share in Your Own Words",
              desc: "Describe overlapping academic, financial, housing, career, or wellbeing concerns — and pick your communication & accessibility preferences.",
            },
            {
              step: "02",
              title: "Explainable Multi-Need Analysis",
              desc: "Our Scikit-learn classifier highlights matching support needs and exact contributing phrases — and lets you correct or add categories anytime.",
            },
            {
              step: "03",
              title: "Adaptive Routing & Waiting-Time Bridge",
              desc: "Compare eligible departments ranked by relevance, availability, preference, and accessibility — with interim resources if waits are long.",
            },
          ].map((item, i) => (
            <motion.div
              key={item.step}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.08 }}
              className="rounded-2xl bg-white border border-[#122B3E]/10 p-6 shadow-card"
            >
              <div className="inline-flex items-center justify-center w-9 h-9 rounded-xl bg-[#DCEDE5] text-[#16856B] font-bold text-sm mb-4">
                {item.step}
              </div>
              <h3 className="text-lg font-bold text-[#122B3E]">{item.title}</h3>
              <p className="text-sm text-[#122B3E]/70 mt-2 leading-relaxed">{item.desc}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Support Categories */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
          <div>
            <h2 className="text-2xl sm:text-3xl font-bold text-[#122B3E]">Support Areas Covered</h2>
            <p className="text-sm sm:text-base text-[#122B3E]/70 mt-1.5">
              Six categories backed by real-world ML training data, plus two explicit manual-selection pathways.
            </p>
          </div>
          <button
            type="button"
            onClick={() => onNavigate("tech")}
            className="text-sm font-semibold text-[#16856B] hover:underline"
          >
            Inspect ML Model & Datasets →
          </button>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {SUPPORT_CATEGORIES.map((cat) => {
            const Icon = cat.icon;
            return (
              <div
                key={cat.name}
                className="rounded-2xl bg-white border border-[#122B3E]/10 p-5 shadow-card flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <div className="w-9 h-9 rounded-xl bg-[#DCEDE5] flex items-center justify-center text-[#16856B]">
                      <Icon className="w-4 h-4" />
                    </div>
                    <span
                      className={`text-[11px] font-semibold px-2 py-0.5 rounded-full ${
                        cat.trained ? "bg-[#DCEDE5] text-[#122B3E]" : "bg-[#122B3E]/5 text-[#122B3E]/70"
                      }`}
                    >
                      {cat.trained ? "ML Trained" : "Manual Option"}
                    </span>
                  </div>
                  <h3 className="font-bold text-[#122B3E] text-sm">{cat.name}</h3>
                  <p className="text-xs text-[#122B3E]/70 mt-1.5 leading-relaxed">{cat.desc}</p>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Privacy & Responsible AI */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="rounded-3xl bg-[#122B3E] text-white p-8 sm:p-10 grid md:grid-cols-12 gap-8 items-center">
          <div className="md:col-span-8 space-y-3">
            <div className="text-xs font-bold uppercase tracking-wider text-[#DCEDE5]">
              Responsible AI & Student Privacy
            </div>
            <h2 className="text-2xl font-bold">Built with Guardrails, Transparency & Human Oversight</h2>
            <p className="text-sm text-white/80 leading-relaxed">
              UniGuide AI is a support-navigation prototype — not a diagnostic medical tool. Nothing is shared with
              any university department unless you review the exact referral summary and give explicit consent.
            </p>
            <div className="grid sm:grid-cols-2 gap-2.5 pt-2 text-xs text-white/85">
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#16856B] shrink-0" />
                No clinical diagnosis or automated risk scores
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#16856B] shrink-0" />
                Zero raw student messages stored in logs
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#16856B] shrink-0" />
                Students can edit or decline every referral
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#16856B] shrink-0" />
                Immediate urgent human support always visible
              </div>
            </div>
          </div>
          <div className="md:col-span-4 flex md:justify-end">
            <button
              type="button"
              onClick={onStartJourney}
              className="w-full md:w-auto inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-2xl bg-[#16856B] text-white font-semibold hover:bg-[#116A55] transition"
            >
              <span>Begin Check-in</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </section>
    </div>
  );
}
