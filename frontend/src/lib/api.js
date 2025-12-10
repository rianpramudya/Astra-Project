// frontend/src/lib/api.js
import { API_BASE } from './config';

async function jsonFetch(endpoint, method = 'GET', body = null) {
  const options = {
    method,
    headers: { 'Content-Type': 'application/json' }
  };
  if (body) options.body = JSON.stringify(body);

  // Melakukan request ke Backend
  const res = await fetch(`${API_BASE}${endpoint}`, options);
  
  // Jika response bukan 200 OK, lempar error
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || `API Error: ${res.statusText}`);
  }
  return res.json();
}

export const api = {
  // --- AUTH (Login) ---
  login: (email, password) => jsonFetch('/auth/login', 'POST', { email, password }),

  // --- ASSETS & CONTAINERS ---
  getAssets: () => jsonFetch('/assets/'),
  getContainers: () => jsonFetch('/containers/'),
  
  // --- SIMULATION ---
  runSimulation: (containerId, assetIds) => jsonFetch('/simulation/fit', 'POST', {
    container_id: containerId,
    asset_ids: assetIds
  }),
  getSimulationResults: (sessionId) => jsonFetch(`/simulation/${sessionId}/results`)
};