const API_BASE = "";

async function request(path, options = {}) {
  const { headers: requestHeaders, ...requestOptions } = options;
  const res = await fetch(`${API_BASE}${path}`, {
    ...requestOptions,
    headers: {
      "Content-Type": "application/json",
      ...(requestHeaders || {}),
    },
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = data?.detail || `Request failed (${res.status})`;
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
