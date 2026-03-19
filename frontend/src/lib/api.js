// src/lib/api.js
// All API calls to the FastAPI backend

const BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export const api = {
  /** Run full 5-phase pipeline */
  analyze: (body) =>
    request('/analyze', { method: 'POST', body: JSON.stringify(body) }),

  /** Summarize only */
  summarize: (text) =>
    request('/summarize', { method: 'POST', body: JSON.stringify({ text }) }),

  /** List stored cases */
  getCases: (limit = 20, offset = 0) =>
    request(`/cases?limit=${limit}&offset=${offset}`),

  /** Health check */
  health: () => request('/health'),
}
