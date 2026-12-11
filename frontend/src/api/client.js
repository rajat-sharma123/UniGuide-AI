const API_BASE = (import.meta.env.VITE_API_URL ?? "").trim().replace(/\/+$/, "");

export function backendUrl(path) {
  return path?.startsWith("/") ? `${API_BASE}${path}` : path;
}

function formatErrorDetail(detail, status) {
  if (!detail) return `Request failed (${status})`;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item?.msg || JSON.stringify(item)).join("; ");
  }
  return String(detail);
}

async function request(path, options = {}) {
  const { headers: requestHeaders, ...requestOptions } = options;
  const res = await fetch(backendUrl(path), {
    ...requestOptions,
    headers: {
      "Content-Type": "application/json",
      ...(requestHeaders || {}),
    },
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = formatErrorDetail(data?.detail, res.status);
    const err = new Error(msg);
    err.status = res.status;
    throw err;
  }
  return data;
}

export const api = {
  health: () => request("/health"),
  services: () => request("/api/services"),
  chatStatus: () => request("/api/chat/status"),
  chat: (payload) =>
    request("/api/chat", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  analyze: (payload) =>
    request("/api/analyze", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  recommend: (payload) =>
    request("/api/recommend", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  createReferral: (payload) =>
    request("/api/referrals", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getReferral: (identifier, token) =>
    request(`/api/referrals/${encodeURIComponent(identifier)}`, {
      headers: { "X-Referral-Token": token },
    }),
  followUpReferral: (identifier, token, note) =>
    request(`/api/referrals/${encodeURIComponent(identifier)}/follow-up`, {
      method: "POST",
      headers: { "X-Referral-Token": token },
      body: JSON.stringify({ note }),
    }),
  cancelReferral: (identifier, token, reason) =>
    request(`/api/referrals/${encodeURIComponent(identifier)}/cancel`, {
      method: "POST",
      headers: { "X-Referral-Token": token },
      body: JSON.stringify({ reason }),
    }),
  updateReferralStatus: (identifier, payload, token) =>
    request(`/api/referrals/${encodeURIComponent(identifier)}/status`, {
      method: "PATCH",
      headers: { "X-Referral-Token": token },
      body: JSON.stringify(payload),
    }),
  modelInfo: () => request("/api/model-info"),
};
