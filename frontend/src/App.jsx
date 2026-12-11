import React, { useEffect, useState } from "react";
import { api } from "./api/client";
import { Navbar } from "./components/Navbar";
import { UrgentHelpModal } from "./components/UrgentHelpModal";
import { LandingPage } from "./pages/LandingPage";
import { CheckInPage } from "./pages/CheckInPage";
import { AnalysisPage } from "./pages/AnalysisPage";
import { PathwayPage } from "./pages/PathwayPage";
import { ReferralConsentPage } from "./pages/ReferralConsentPage";
import { TrackingPage } from "./pages/TrackingPage";
import { TechnicalDemoPage } from "./pages/TechnicalDemoPage";

const SAVED_REFERRAL_KEY = "uniguide.activeReferral";

function readSavedReferralCredentials() {
  try {
    const saved = window.sessionStorage.getItem(SAVED_REFERRAL_KEY);
    if (!saved) return null;

    const credentials = JSON.parse(saved);
    if (
      typeof credentials?.reference_number === "string" &&
      credentials.reference_number.trim() &&
      typeof credentials?.access_token === "string" &&
      credentials.access_token.trim()
    ) {
      return credentials;
    }

    window.sessionStorage.removeItem(SAVED_REFERRAL_KEY);
  } catch (err) {
    console.error("Could not read saved referral lookup details.", err);
  }

  return null;
}

function saveReferralCredentials(referenceNumber, token) {
  try {
    window.sessionStorage.setItem(
      SAVED_REFERRAL_KEY,
      JSON.stringify({ reference_number: referenceNumber, access_token: token })
    );
  } catch (err) {
    console.error("Could not save referral lookup details for this tab.", err);
  }
}

export default function App() {
  const [savedReferralCredentials] = useState(readSavedReferralCredentials);
  const [page, setPage] = useState("landing");
  const [urgentModalOpen, setUrgentModalOpen] = useState(false);

  const [formInput, setFormInput] = useState({
    message: "",
    preferredChannel: "Video Call",
    studentType: "all",
    accessibility: [],
    mandatoryAccessibility: false,
    manualCategories: [],
  });
  const [analysis, setAnalysis] = useState(null);
  const [selectedCategories, setSelectedCategories] = useState([]);
  const [routingData, setRoutingData] = useState(null);
  const [selectedDept, setSelectedDept] = useState(null);
  const [referral, setReferral] = useState(null);
  const [accessToken, setAccessToken] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!savedReferralCredentials) return undefined;

    let active = true;
    setLoading(true);
    api
      .getReferral(
        savedReferralCredentials.reference_number,
        savedReferralCredentials.access_token
      )
      .then((found) => {
        if (!active) return;
        setReferral(found);
        setAccessToken(savedReferralCredentials.access_token);
        setPage("tracking");
      })
      .catch((err) => {
        if (!active) return;
        setError(`Could not restore referral tracking: ${err.message}`);
        if (err.status === 401 || err.status === 404) {
          window.sessionStorage.removeItem(SAVED_REFERRAL_KEY);
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [savedReferralCredentials]);

  const handleStatusUpdate = async (identifier, payload, token) => {
    setLoading(true);
    setError("");
    try {
      const updated = await api.updateReferralStatus(identifier, payload, token);
      setReferral(updated);
    } catch (err) {
      setError(err.message || "Could not update this referral.");
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyze = async (input) => {
    setFormInput(input);
    setLoading(true);
    setError("");
    try {
      const res = await api.analyze({
        message: input.message,
        manual_categories: input.manualCategories,
        explicit_urgent_request: false,
      });
      setAnalysis(res);
      setSelectedCategories(res.predicted_categories || []);
      setPage("analysis");
    } catch (err) {
      setError(err.message || "Unable to analyze your message right now.");
    } finally {
      setLoading(false);
    }
  };

  const handleRecommend = async (cats) => {
    setSelectedCategories(cats);
    setLoading(true);
    setError("");
    try {
      const res = await api.recommend({
        needs: cats,
        category_probabilities: analysis?.routing_context ? null : analysis?.category_probabilities || null,
        student_type: formInput.studentType,
        preferred_channel: formInput.preferredChannel,
        accessibility_requirements: formInput.accessibility,
        mandatory_accessibility: formInput.mandatoryAccessibility,
        top_k: 6,
      });
      setRoutingData(res);
      setPage("pathway");
    } catch (err) {
      setError(err.message || "Unable to load support pathways.");
    } finally {
      setLoading(false);
    }
  };

  const handleSelectDepartment = (dept) => {
    setSelectedDept(dept);
    setError("");
    setPage("consent");
  };

  const handleSubmitReferral = async (payload) => {
    setLoading(true);
    setError("");
    try {
      const created = await api.createReferral(payload);
      setReferral(created);
      setAccessToken(created.access_token || "");
      saveReferralCredentials(created.reference_number, created.access_token || "");
      setPage("tracking");
    } catch (err) {
      setError(err.message || "Unable to submit demonstration referral.");
    } finally {
      setLoading(false);
    }
  };

  const handleLookupReferral = async (identifier, token) => {
    setLoading(true);
    setError("");
    try {
      const found = await api.getReferral(identifier, token);
      setReferral(found);
      setAccessToken(token);
      saveReferralCredentials(found.reference_number, token);
    } catch (err) {
      setError(err.message || "Could not find referral or token is invalid.");
    } finally {
      setLoading(false);
    }
  };

  const handleFollowUp = async (identifier, token, note) => {
    setLoading(true);
    setError("");
    try {
      const updated = await api.followUpReferral(identifier, token, note);
      setReferral(updated);
    } catch (err) {
      setError(err.message || "Unable to send follow-up request.");
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async (identifier, token, reason) => {
    setLoading(true);
    setError("");
    try {
      const updated = await api.cancelReferral(identifier, token, reason);
      setReferral(updated);
    } catch (err) {
      setError(err.message || "Unable to cancel referral.");
    } finally {
      setLoading(false);
    }
  };

  const handleStartNew = () => {
    setError("");
    setPage("checkin");
  };

  return (
    <div className="min-h-screen flex flex-col bg-[#F7F9F7] text-[#122B3E]">
      <Navbar
        currentPage={page}
        onNavigate={(target) => {
          setError("");
          setPage(target);
        }}
        onOpenUrgent={() => setUrgentModalOpen(true)}
        hasActiveReferral={Boolean(referral)}
      />

      <main className="flex-1">
        {page === "landing" && (
          <LandingPage
            onStartJourney={() => setPage("checkin")}
            onOpenUrgent={() => setUrgentModalOpen(true)}
            onNavigate={setPage}
          />
        )}

        {page === "checkin" && (
          <CheckInPage
            initialForm={formInput}
            onAnalyze={handleAnalyze}
            onOpenUrgent={() => setUrgentModalOpen(true)}
            loading={loading}
            error={error}
          />
        )}

        {page === "analysis" && (
          <AnalysisPage
            analysis={analysis}
            formInput={formInput}
            onBack={() => setPage("checkin")}
            onProceedToRecommend={handleRecommend}
            onOpenUrgent={() => setUrgentModalOpen(true)}
            loading={loading}
          />
        )}

        {page === "pathway" && (
          <PathwayPage
            routingData={routingData}
            selectedCategories={selectedCategories}
            onSelectDepartment={handleSelectDepartment}
            onBack={() => setPage("analysis")}
          />
        )}

        {page === "consent" && (
          <ReferralConsentPage
            department={selectedDept}
            selectedCategories={selectedCategories}
            formInput={formInput}
            analysis={analysis}
            onSubmitReferral={handleSubmitReferral}
            onBack={() => setPage("pathway")}
            loading={loading}
            error={error}
          />
        )}

        {page === "tracking" && (
          <TrackingPage
            referral={referral}
            accessToken={accessToken}
            onLookup={handleLookupReferral}
            onFollowUp={handleFollowUp}
            onCancel={handleCancel}
            onUpdateStatus={handleStatusUpdate}
            onStartNew={handleStartNew}
            loading={loading}
            error={error}
          />
        )}

        {page === "tech" && <TechnicalDemoPage />}
      </main>

      <footer className="border-t border-[#122B3E]/10 bg-white mt-12">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-6 flex flex-wrap items-center justify-between gap-4 text-xs text-[#122B3E]/65">
          <div>
            <strong className="text-[#122B3E]">UniGuide AI</strong> — Intelligent Student Triage & Routing
            System (ServiceNow Co-Innovation Hackathon Prototype)
          </div>
          <div>
            Support-navigation prototype only • Not a medical diagnostic or clinical risk-scoring tool.
          </div>
        </div>
      </footer>

      <UrgentHelpModal
        isOpen={urgentModalOpen}
        onClose={() => setUrgentModalOpen(false)}
        urgentData={analysis?.urgent}
      />
    </div>
  );
}
