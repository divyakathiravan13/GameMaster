/**
 * services/api.js — All backend API communication
 *
 * WHY CENTRALIZE API CALLS?
 * Instead of fetching from many components (which becomes a mess),
 * all HTTP communication lives here. Components call functions like
 * `checkHealth()` and don't need to know the URL or error handling details.
 *
 * This also makes it trivial to add auth headers, logging, or retry
 * logic in one place later.
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || '';

/**
 * Core fetch wrapper with error handling.
 * Returns { data, error, status } — never throws.
 */
async function apiFetch(path, options = {}) {
  const url = `${API_BASE_URL}${path}`;

  try {
    const response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    });

    const data = await response.json();

    if (!response.ok) {
      return {
        data: null,
        error: data?.detail || `HTTP ${response.status}`,
        status: response.status,
      };
    }

    return { data, error: null, status: response.status };
  } catch (err) {
    // Network error — server unreachable
    return {
      data: null,
      error: err.message || 'Network error — is the backend running?',
      status: 0,
    };
  }
}

// ============================================================
// Health API
// ============================================================

/** Basic health check — just checks server is alive. */
export async function checkHealth() {
  return apiFetch('/health');
}

/** Detailed health check — includes database connectivity. */
export async function checkDetailedHealth() {
  return apiFetch('/health/detailed');
}

/** Root endpoint — returns app metadata. */
export async function getAppInfo() {
  return apiFetch('/');
}

// ============================================================
// Future API modules (added in later stages)
// ============================================================

// Stage 1: Send player action to game master
export async function sendAction(actionText) {
  return apiFetch('/api/game/action', {
    method: 'POST',
    body: JSON.stringify({ action: actionText }),
  });
}

// Stage 2: export async function getGameState(sessionId) { ... }
// Stage 3: export async function getMemories(sessionId, query) { ... }
// Stage 4: export async function getNpcState(sessionId, npcId) { ... }
