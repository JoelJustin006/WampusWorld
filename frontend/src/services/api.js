const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000';

export class ApiError extends Error {
  constructor(message, status, payload = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.payload = payload;
  }
}

export async function apiRequest(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  const config = {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  };

  const response = await fetch(url, config);
  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json')
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const message =
      (typeof data === 'object' && data?.error) ||
      `Request failed with status ${response.status}`;
    throw new ApiError(message, response.status, data);
  }

  return data;
}

export function checkHealth() {
  return apiRequest('/api/health');
}

export function createNewGame(payload) {
  return apiRequest('/api/game/new', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function getActiveGame() {
  return apiRequest('/api/game/active');
}

export function getGameState(sessionId) {
  return apiRequest(`/api/game/${sessionId}`);
}

export function sendGameAction(sessionId, action, elapsedMs = 0) {
  return apiRequest(`/api/game/${sessionId}/action`, {
    method: 'POST',
    body: JSON.stringify({ action, elapsed_ms: elapsedMs }),
  });
}

export function abortGame(sessionId) {
  return apiRequest(`/api/game/${sessionId}/abort`, {
    method: 'POST',
  });
}

export function getSettings() {
  return apiRequest('/api/settings');
}

export function updateSettings(payload) {
  return apiRequest('/api/settings', {
    method: 'PUT',
    body: JSON.stringify(payload),
  });
}

export function listAlgorithms() {
  return apiRequest('/api/algorithms');
}

export function compareAlgorithms(payload) {
  return apiRequest('/api/algorithms/compare', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function runExperiment(payload) {
  return apiRequest('/api/experiments', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function listExperiments() {
  return apiRequest('/api/experiments');
}

export function createAISession(payload) {
  return apiRequest('/api/ai/new', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function stepAISession(sessionId) {
  return apiRequest(`/api/ai/${sessionId}/step`, {
    method: 'POST',
  });
}

export function getAISession(sessionId) {
  return apiRequest(`/api/ai/${sessionId}`);
}

export function getAnalyticsOverview(filters = {}) {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') {
      params.set(k, String(v));
    }
  });
  return apiRequest(`/api/analytics/overview?${params.toString()}`);
}

export function trainAndCompareRL(payload) {
  return apiRequest('/api/ai/rl/train-and-compare', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function listHistory(filters = {}) {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([k, v]) => {
    if (v) params.set(k, String(v));
  });
  return apiRequest(`/api/history?${params.toString()}`);
}

export function getSessionReplay(sessionId) {
  return apiRequest(`/api/history/${sessionId}/replay`);
}

export function deleteHistorySession(sessionId) {
  return apiRequest(`/api/history/${sessionId}`, { method: 'DELETE' });
}

export { API_BASE_URL };
