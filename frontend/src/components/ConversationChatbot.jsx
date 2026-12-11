import React, { useEffect, useRef, useState } from "react";
import { AlertCircle, ArrowRight, Loader2, MessageCircle, RotateCcw, Send, ShieldAlert } from "lucide-react";
import { api } from "../api/client";

const GREETING =
  "Hi, I’m here to help you find the right kind of student support. What’s been going on?";
const MAX_TURNS = 6;

export function ConversationChatbot({ onFinish, onUseManualCheckIn }) {
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [consentGiven, setConsentGiven] = useState(false);
  const [configured, setConfigured] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [urgent, setUrgent] = useState(null);
  const transcriptRef = useRef(null);

  useEffect(() => {
    let active = true;
    api
      .chatStatus()
      .then((result) => {
        if (active) setConfigured(result.configured);
      })
      .catch(() => {
        if (active) setConfigured(false);
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (transcriptRef.current) {
      transcriptRef.current.scrollTop = transcriptRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const turnsRemaining = MAX_TURNS - Math.ceil(messages.length / 2);
  const canSend = configured && consentGiven && !loading && !urgent && turnsRemaining > 0;

  const sendMessage = async () => {
    const text = draft.trim();
    if (!text || !canSend) return;
    setError("");
    setDraft("");
    const nextMessages = [...messages, { role: "user", content: text }];
    setMessages(nextMessages);
    setLoading(true);
    try {
      const result = await api.chat({ messages: nextMessages, consent_given: consentGiven });
      setMessages([...nextMessages, { role: "assistant", content: result.reply }]);
      if (result.urgent?.urgent_triggered) setUrgent(result.urgent);
    } catch (err) {
      setError(err.message || "Could not reach Gemini. Please try again.");
      setMessages(messages);
      setDraft(text);
    } finally {
      setLoading(false);
    }
  };

  const startOver = () => {
    setMessages([]);
    setDraft("");
    setError("");
    setUrgent(null);
  };

  const finishChat = () => {
    const concern = messages
      .filter((message) => message.role === "user")
      .map((message) => message.content)
      .join(" ")
      .trim();
    if (concern) onFinish(concern);
  };

  return (
    <section className="rounded-2xl border border-[#16856B]/25 bg-[#F7F9F7] p-4 sm:p-5 space-y-4">
      <div className="flex items-start gap-3">
        <div className="w-9 h-9 rounded-xl bg-[#DCEDE5] flex items-center justify-center shrink-0">
          <MessageCircle className="w-5 h-5 text-[#16856B]" />
        </div>
        <div>
          <h2 className="font-bold text-sm text-[#122B3E]">Talk it through with UniGuide</h2>
          <p className="text-xs text-[#122B3E]/65 mt-1">
            Share only what you’re comfortable sharing. You can finish and review your support needs at any time.
          </p>
        </div>
      </div>

      {configured === null ? (
        <div className="flex items-center gap-2 text-sm text-[#122B3E]/70">
          <Loader2 className="w-4 h-4 animate-spin" /> Checking chatbot availability...
        </div>
      ) : configured ? (
        <>
          <label className="flex items-start gap-2 rounded-xl bg-white border border-[#122B3E]/10 p-3 text-xs text-[#122B3E]/75 cursor-pointer">
            <input
              type="checkbox"
              checked={consentGiven}
              onChange={(event) => setConsentGiven(event.target.checked)}
              className="mt-0.5 rounded border-[#122B3E]/30 text-[#16856B] focus:ring-[#16856B]"
            />
            <span>
              I agree to send my messages, after obvious email/phone/ID scrubbing, to Google Gemini for a reply.
              The chat is not saved by UniGuide AI.
            </span>
          </label>

          <div
            ref={transcriptRef}
            role="log"
            aria-live="polite"
            aria-label="Chat conversation"
            className="h-64 overflow-y-auto rounded-xl bg-white border border-[#122B3E]/10 p-3 space-y-3"
          >
            <div className="max-w-[90%] rounded-2xl rounded-tl-sm bg-[#DCEDE5] px-3.5 py-2.5 text-sm text-[#122B3E]">
              {GREETING}
            </div>
            {messages.map((message, index) => (
              <div
                key={`${message.role}-${index}`}
                className={`max-w-[90%] rounded-2xl px-3.5 py-2.5 text-sm whitespace-pre-wrap ${
                  message.role === "user"
                    ? "ml-auto rounded-tr-sm bg-[#122B3E] text-white"
                    : "rounded-tl-sm bg-[#DCEDE5] text-[#122B3E]"
                }`}
              >
                {message.content}
              </div>
            ))}
            {loading && (
              <div className="flex items-center gap-2 text-xs text-[#122B3E]/60">
                <Loader2 className="w-4 h-4 animate-spin" /> UniGuide AI is replying...
              </div>
            )}
          </div>

          {urgent?.urgent_triggered && (
            <div role="alert" className="rounded-xl border border-amber-300 bg-amber-50 p-4 space-y-3">
              <div className="flex items-start gap-2 text-sm font-semibold text-amber-950">
                <ShieldAlert className="w-5 h-5 shrink-0" />
                <span>Immediate human support guidance</span>
              </div>
              <p className="text-xs text-amber-950">{urgent.guidance}</p>
              <ul className="space-y-2">
                {urgent.options?.map((option) => (
                  <li key={option.title} className="text-xs text-amber-950">
                    <strong>{option.title}:</strong> {option.description}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {error && (
            <div role="alert" className="flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 px-3 py-2.5 text-xs text-red-800">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {!urgent && (
            <div className="flex gap-2">
              <textarea
                value={draft}
                maxLength={480}
                rows={2}
                onChange={(event) => setDraft(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" && !event.shiftKey) {
                    event.preventDefault();
                    sendMessage();
                  }
                }}
                disabled={!consentGiven || loading || turnsRemaining <= 0}
                placeholder={consentGiven ? "Type a message (Enter to send)..." : "Agree above to start chatting..."}
                className="min-w-0 flex-1 resize-y rounded-xl border border-[#122B3E]/20 bg-white px-3 py-2.5 text-sm text-[#122B3E] placeholder:text-[#122B3E]/40 focus:outline-none focus:ring-2 focus:ring-[#16856B] disabled:opacity-60"
              />
              <button
                type="button"
                onClick={sendMessage}
                disabled={!canSend || !draft.trim()}
                aria-label="Send message"
                className="self-end inline-flex items-center gap-2 rounded-xl bg-[#16856B] px-4 py-3 text-sm font-semibold text-white hover:bg-[#116A55] disabled:opacity-50"
              >
                <Send className="w-4 h-4" />
                <span className="hidden sm:inline">Send</span>
              </button>
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#122B3E]/10 pt-3">
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={startOver}
                disabled={loading || messages.length === 0}
                className="inline-flex items-center gap-1.5 rounded-lg px-2 py-1.5 text-xs font-medium text-[#122B3E]/70 hover:bg-white disabled:opacity-40"
              >
                <RotateCcw className="w-3.5 h-3.5" /> Start over
              </button>
              <button
                type="button"
                onClick={onUseManualCheckIn}
                className="rounded-lg px-2 py-1.5 text-xs font-medium text-[#122B3E]/70 hover:bg-white"
              >
                Use text check-in instead
              </button>
            </div>
            <button
              type="button"
              onClick={finishChat}
              disabled={loading || messages.every((message) => message.role !== "user")}
              className="inline-flex items-center gap-2 rounded-xl border border-[#16856B] bg-white px-4 py-2.5 text-sm font-semibold text-[#116A55] hover:bg-[#DCEDE5]/50 disabled:opacity-50"
            >
              Finish &amp; review support needs <ArrowRight className="w-4 h-4" />
            </button>
          </div>
          <p className="text-[11px] text-[#122B3E]/55">
            {turnsRemaining > 0 ? `${turnsRemaining} message ${turnsRemaining === 1 ? "turn" : "turns"} left in this chat.` : "You can now review your support needs."}
            {" "}For urgent help, use “Need Urgent Help Now?” above.
          </p>
        </>
      ) : (
        <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 space-y-2">
          <p className="text-sm font-semibold text-amber-950">Gemini chatbot is not configured yet.</p>
          <p className="text-xs text-amber-900">
            Add your key as the backend <code>GEMINI_API_KEY</code> environment variable, then restart the backend.
            Your key is never entered in or sent from this browser.
          </p>
          <button
            type="button"
            onClick={onUseManualCheckIn}
            className="inline-flex items-center gap-2 rounded-lg bg-white px-3 py-2 text-xs font-semibold text-[#122B3E] border border-amber-200 hover:bg-amber-100"
          >
            Use text check-in instead <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      )}
    </section>
  );
}
