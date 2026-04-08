const DEFAULT_API_BASE = "http://127.0.0.1:8000";

function resolveApiBase() {
  const fromWindow = window.DEUTSCHLAB_API_BASE;
  if (typeof fromWindow === "string" && fromWindow.trim()) {
    return fromWindow.trim().replace(/\/$/, "");
  }
  return DEFAULT_API_BASE;
}

const API_BASE = resolveApiBase();

async function requestJson(path) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
  });

  if (!response.ok) {
    let message = `HTTP ${response.status}`;
    try {
      const payload = await response.json();
      message = payload.error || payload.details || message;
    } catch (_error) {
      // ignore JSON parse errors and keep fallback HTTP message
    }
    throw new Error(message);
  }

  return response.json();
}

async function requestJsonPost(path, payload) {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    let message = `HTTP ${response.status}`;
    try {
      const responsePayload = await response.json();
      message = responsePayload.error || responsePayload.details || message;
    } catch (_error) {
      // ignore JSON parse errors and keep fallback HTTP message
    }
    throw new Error(message);
  }

  return response.json();
}

export async function fetchTrainers() {
  const payload = await requestJson("/api/trainers");
  return payload.trainers || [];
}

export async function fetchTrainerConfig(trainerId) {
  return requestJson(`/api/trainers/${trainerId}/config`);
}

export async function launchBlock(trainerId, launchPayload) {
  return requestJsonPost(`/api/trainers/${trainerId}/blocks`, launchPayload);
}

export async function checkAnswer(trainerId, checkPayload) {
  return requestJsonPost(`/api/trainers/${trainerId}/check`, checkPayload);
}
